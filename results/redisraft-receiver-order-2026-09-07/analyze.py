"""Compare instrumented replays; only compare events within one receiver PID.

Usage: python analyze.py --input <fresh measured directory> --out <fresh JSON>
No modification of archived runs. PID separates restarts within this container.
"""
import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re


PATTERN = re.compile(r'^ORDER_AUDIT (\w+) (\d+) (\d+) (\d+) (\S+) (-?\d+)$')


def analyze_case(path):
    messages = json.loads((path/'audit_0.messages.json').read_text())
    deliveries = [m for m in messages if m['direction'] == 'deliver']
    index = {m['id']: i for i, m in enumerate(deliveries)}
    assert len(index) == len(deliveries)
    events, node = [], None
    for line_no, line in enumerate((path/'audit_0.log').read_text(errors='replace').splitlines(), 1):
        if line.startswith('logs for node: '):
            node = int(line.split(': ')[1])
        match = PATTERN.fullmatch(line)
        if match:
            stage, pid, seq, ns, aid, result = match.groups()
            assert node is not None and aid in index, (path, line_no, aid)
            assert deliveries[index[aid]]['to'] == node
            events.append(dict(stage=stage, pid=int(pid), seq=int(seq), ns=int(ns), id=aid,
                               result=int(result), node=node, line=line_no))
        elif 'ORDER_AUDIT' in line:
            raise ValueError(f'Malformed audit record: {path}:{line_no}: {line}')
    assert events, path
    by_stage = defaultdict(list)
    for e in events:
        by_stage[e['stage']].append(e)
    ids = {stage: {e['id'] for e in es} for stage, es in by_stage.items()}
    for stage, es in by_stage.items():
        assert len(ids[stage]) == len(es), (path, 'duplicate stage', stage)
    enqueued = ids.get('enqueue', set())
    entered = ids.get('handler_enter', set())
    exited = ids.get('handler_exit', set())
    assert exited <= entered <= enqueued
    counts = dict(forwarding_attempts=len(deliveries), enqueued=len(enqueued), handler_entered=len(entered),
                  handler_exited=len(exited), no_observed_enqueue=len(index.keys()-enqueued),
                  enqueued_without_handler=len(enqueued-entered), handler_without_exit=len(entered-exited),
                  enqueue_failed=len(ids.get('enqueue_failed', set())),
                  handler_nonzero_return=sum(e['result'] != 0 for e in by_stage['handler_exit']))
    comparisons, examples = {}, []
    enqueue_seq = {e['id']: e['seq'] for e in by_stage['enqueue']}
    for stage in ('enqueue', 'handler_enter'):
        groups = defaultdict(list)
        for e in by_stage[stage]:
            groups[e['node'], e['pid']].append(e)
        inversions = pairs = distinct_time = fifo_inversions = 0
        for es in groups.values():
            es.sort(key=lambda e: e['seq'])
            for i, earlier in enumerate(es):
                for later in es[i+1:]:
                    pairs += 1
                    if stage == 'handler_enter' and enqueue_seq[earlier['id']] > enqueue_seq[later['id']]:
                        fifo_inversions += 1
                    if index[earlier['id']] > index[later['id']]:
                        inversions += 1
                        first, second = deliveries[index[later['id']]], deliveries[index[earlier['id']]]
                        different = first['time_ms'] != second['time_ms']
                        distinct_time += different
                        if len(examples) < 6 or (different and not any(x['distinct_time_ms'] for x in examples)):
                            examples.append(dict(stage=stage, node=earlier['node'], pid=earlier['pid'],
                                harness_first=first['id'], harness_second=second['id'],
                                harness_time_ms=[first['time_ms'], second['time_ms']],
                                receiver_first=earlier, receiver_second=later, distinct_time_ms=different))
        comparisons[stage] = dict(comparable_pairs=pairs, inversions=inversions,
                                  inversions_with_distinct_time_ms=distinct_time,
                                  queue_to_handler_inversions=fifo_inversions if stage == 'handler_enter' else None)
    status = json.loads((path/'audit_0.status.json').read_text())
    return dict(case=path.name, counts=counts, comparisons=comparisons, examples=examples,
                reported_success=status['success'], reported_redis_bug=status['redis_bug'],
                process_instances=len({e['pid'] for e in events}))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', required=True, type=Path)
    p.add_argument('--out', required=True, type=Path)
    args=p.parse_args()
    cases=[analyze_case(path) for path in sorted(args.input.iterdir()) if path.is_dir()]
    assert len(cases)==12, len(cases)
    counts=Counter()
    for case in cases: counts.update(case['counts'])
    comparisons={stage:{key:sum(c['comparisons'][stage][key] for c in cases)
                        for key in ('comparable_pairs','inversions','inversions_with_distinct_time_ms')}
                 for stage in ('enqueue','handler_enter')}
    for stage in comparisons:
        comparisons[stage]['cases_with_inversions']=sum(c['comparisons'][stage]['inversions']>0 for c in cases)
    output=dict(cases_completed=len(cases), counts=counts, comparisons=comparisons, cases=cases,
        queue_to_handler_inversions=sum(c['comparisons']['handler_enter']['queue_to_handler_inversions'] for c in cases),
        interpretation='New instrumented replays, not historical receiver reconstruction. Missing observations are censored at teardown/crash, not proof of permanent network loss.')
    with args.out.open('x',encoding='utf-8') as f: json.dump(output,f,indent=2)
    print(json.dumps({k:v for k,v in output.items() if k!='cases'},indent=2))


if __name__=='__main__': main()
