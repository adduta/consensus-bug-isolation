"""Read-only differential and corpus audit. No production changes or caches."""
import ast
from collections import Counter, defaultdict
import contextlib
import copy
import hashlib
import importlib.util
import io
import itertools
import json
import operator
from pathlib import Path
import random
import re
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis import pbft_paper, fault_localization as local_fl
from src.models.predicates import Predicate, Assertion
from src.protocols import pbft


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2), encoding='utf-8')


def source_node(source, name):
    return next(n for n in ast.parse(source).body if getattr(n, 'name', None) == name)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class A:
    def __init__(self, sender, value):
        self.value, self.peers = value, {sender}
    def __eq__(self, other):
        return type(self) is type(other) and self.value == other.value
    def __hash__(self):
        return hash((type(self), self.value))


class B:
    __init__ = A.__init__
    __eq__ = A.__eq__
    __hash__ = A.__hash__


def literal(messages, pred):
    observed = truth = False
    for index, right in enumerate(messages):
        prior = messages[:index]
        rs = set(right.peers)
        for message in prior:
            if message == right:
                rs |= message.peers
        for left in prior:
            ls = set().union(*(m.peers for m in prior if m == left))
            if not isinstance(left, pred.typeL) or not isinstance(right, pred.typeR) or len(ls) < pred.threshold:
                continue
            observed = True
            def field(m, peers, key):
                return peers if key == 'peers' else getattr(m, key)
            truth |= all(a.op(field(left, ls, a.fieldL), field(right, rs, a.fieldR)) for a in pred.assertions)
    return bool(observed), bool(truth)


def evaluate_checks():
    upstream = (OUT / 'upstream/src/analysis/cache.py').read_text()
    state = source_node(upstream, 'PredicateState')
    namespace = dict(Predicate=Predicate, Proposal=A, Validation=B)
    exec(compile(ast.Module(body=[state], type_ignores=[]), 'upstream-state', 'exec'), namespace)
    start = upstream.index('    active_predicates_by_type:', upstream.index('def generate_predicate_cache'))
    end = upstream.index('    # Write results to cache file', start)
    extracted = 'def evaluate(messages, predicates_by_type):\n' + upstream[start:end] + '    return all_predicate_states\n'
    exec(extracted, namespace)
    (OUT / 'upstream-evaluator-extracted.py').write_text(extracted)
    evaluate_upstream = namespace['evaluate']
    own = (ROOT / 'src/analysis/pbft_paper.py').read_text()
    assert ast.dump(state) == ast.dump(source_node(own, 'PredicateState'))
    assertions = [[], [Assertion('value', 'value', operator.eq)], [Assertion('value', 'value', operator.ne)]]
    assertions += [[Assertion('peers', 'peers', op)] for op in
                   (operator.eq, operator.ne, set.isdisjoint, set.issubset, set.issuperset)]
    predicates = [Predicate(l, r, t, a) for l, r in itertools.product((A, B), repeat=2)
                  for t in (1, 2, 3) for a in assertions]
    catalog = defaultdict(list)
    for pred in predicates:
        catalog[pred.typeL, pred.typeR].append(pred)
    ordered = [p for values in catalog.values() for p in values]
    alphabet = [(A, 0, 0), (A, 1, 0), (B, 0, 1), (B, 1, 1)]
    traces = 0
    for length in range(5):
        for trace in itertools.product(alphabet, repeat=length):
            messages = [cls(sender, val) for cls, sender, val in trace]
            expected = [literal(messages, p) for p in ordered]
            local = pbft_paper.evaluate_messages(copy.deepcopy(messages), catalog)
            remote = evaluate_upstream(copy.deepcopy(messages), catalog)
            assert [(x.observed, x.observed_true) for x in local] == expected
            assert [(x.observed, x.observed_true) for x in remote] == expected
            traces += 1
    # Reusing already evaluated objects is a different, inherited hazard.
    p = Predicate(A, A, 2, [])
    reuse = {}
    for label, evaluate in [('local', pbft_paper.evaluate_messages), ('upstream', evaluate_upstream)]:
        messages = [A(0, 0), A(1, 0), B(0, 1)]
        results = []
        for _ in range(2):
            result = evaluate(messages, {(A, A): [p]})[0]
            results.append([result.observed, result.observed_true])
        reuse[label] = results
    assert reuse['local'] == reuse['upstream'] == [[False, False], [True, True]]
    return dict(fresh_traces=traces, predicates_per_trace=len(predicates),
                comparisons=traces*len(predicates), all_match_upstream_and_paper_reference=True,
                state_class_ast_identical=True, reused_objects_counterexample=reuse)


def score_checks():
    upstream = load_module('upstream_fl', OUT / 'upstream/src/analysis/fault_localization.py')
    checks = 0
    for ft, ff, st, sf in itertools.product(range(1, 5), range(4), range(5), range(5)):
        local, remote = local_fl.Aggregation(), upstream.Aggregation()
        for a in (local, remote):
            a.failure_true = {f'f{i}' for i in range(ft)}
            a.failure_false = {f'x{i}' for i in range(ff)}
        local.successful_true_count, local.successful_false_count = st, sf
        remote.successful_true = {f'p{i}' for i in range(st)}
        remote.successful_false = {f'q{i}' for i in range(sf)}
        for method in ('failure', 'context', 'increase'):
            assert getattr(local, method)() == getattr(remote, method)()
        if local.increase() > 0:
            assert local.importance(max(ft+ff, 2)) == remote.importance(max(ft+ff, 2))
        checks += 1

    def replay(module, records):
        reports = [module.Report(success, obs, name) for success, obs, name in records]
        selected, calls = [], []
        original_select, original_isolate = module.most_important, module.isolate
        def select(aggregations, total):
            key, a = original_select(aggregations, total)
            selected.append([key, a.importance(total), sorted(a.failure_true)])
            return key, a
        def isolate(reports, *args, **kwargs):
            calls.append([r.name for r in reports if r.successful])
            return original_isolate(reports, *args, **kwargs)
        module.most_important, module.isolate = select, isolate
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                isolate(reports)
        finally:
            module.most_important, module.isolate = original_select, original_isolate
        return selected, calls
    for seed in range(40):
        rng = random.Random(seed)
        rows = [(i >= 10, {f'p{k}': rng.random() < (.65 if i < 10 else .15)
                          for k in range(6)}, f'r{i}') for i in range(30)]
        assert replay(local_fl, rows) == replay(upstream, rows)
    rows = [(False, {'p': True}, 'f0'), (False, {'p': True}, 'f1'),
            (True, {'p': True}, 'passing_true')] + [(True, {'p': False}, f's{i}') for i in range(8)]
    local = replay(local_fl, rows)
    assert local == replay(upstream, rows)
    assert 'passing_true' in local[1][1]
    return dict(score_configurations=checks, greedy_cohorts=40,
                all_scores_and_selections_match=True, passing_true_retained_by_both=True,
                greedy_example=local)


def context_check():
    from scripts import main
    from src.analysis.cache import CachedPredicate
    p = pbft.PBFTProtocol()
    original = main.load_predicate_cache
    original_success = p.is_successful
    try:
        p.is_successful = lambda _: True
        main.load_predicate_cache = lambda _: [CachedPredicate(False, False, 'p')]
        actual = main.process_run_to_report(('unused', p)).observations
    finally:
        main.load_predicate_cache = original
        p.is_successful = original_success
    assert actual == {f'"p" > {i}': False for i in range(4)}
    return dict(unobserved_run_becomes_false=actual,
                illustrative_counts=dict(failing_true=2, passing_observed_false=2, passing_unobserved=96),
                paper_increase=.5, implemented_increase=.98)


CALLBACK = re.compile(r'^\s+-\s+(Dropped|Omitted|Mutated):\s+(\d+)\s+->\s+(\d+)\s*(\{.*\})?(?:\s+#+(\d+))?')


def corpus_check():
    cohort = json.loads((ROOT / 'results/pbft-full-omissions-20260918/cohort.json').read_text())
    counts, affected, examples = Counter(), defaultdict(set), defaultdict(list)
    broad_true, strict_true = set(), set()
    identity_examples = []
    for index, row in enumerate(cohort):
        path = ROOT / row['path']
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == row['sha256']
        lines = data.decode().splitlines()
        boundaries = [i for i, line in enumerate(lines) if line.startswith(('Sent:', 'Sent reply:'))] + [len(lines)]
        old_seen, strict_seen = defaultdict(lambda: defaultdict(set)), defaultdict(lambda: defaultdict(set))
        run_broad = run_strict = False
        for i, end in zip(boundaries, boundaries[1:]):
            match = pbft._SENT_RE.match(lines[i])
            if not match:
                continue
            sender, receiver, original_json = match.groups()
            sender, receiver = int(sender), int(receiver)
            original = json.loads(original_json)
            expected, loss, callbacks = original, None, []
            for j in range(i+1, end):
                callback = CALLBACK.match(lines[j])
                if not callback or (int(callback[2]), int(callback[3])) != (sender, receiver):
                    continue
                kind, _, _, body, _ = callback.groups()
                callbacks.append((j, kind))
                if kind in ('Dropped', 'Omitted'):
                    loss = kind
                elif body:
                    expected = json.loads(body)
            parsed = pbft._parse_inboxes_from_log('\n'.join(lines[i:end]))
            actual = [m for m in parsed.get(receiver, []) if not isinstance(m, pbft.ReplicaCommit)]
            counts['network_sends'] += 1
            if loss:
                counts['logged_' + loss.lower()] += 1
                if actual:
                    issue = loss.lower() + '_retained'
                    counts[issue] += 1
                    affected[issue].add(row['path'])
                    if len(examples[issue]) < 4:
                        examples[issue].append(dict(path=row['path'], send_line=i+1,
                            callback_lines=[j+1 for j, _ in callbacks], lines=lines[i:end]))
            # Recover the body that the active historical parser actually uses.
            actual_body = original
            mutation = pbft._MUTATED_RE.match(lines[i+1]) if i+1 < end else None
            if mutation and (int(mutation[1]), int(mutation[2])) == (sender, receiver):
                actual_body = json.loads(mutation[3])
            if expected != original:
                counts['body_changing_mutations'] += 1
                if not loss and actual and actual_body != expected:
                    issue = 'mutation_ignored'
                    counts[issue] += 1
                    affected[issue].add(row['path'])
                    if len(examples[issue]) < 4:
                        examples[issue].append(dict(path=row['path'], send_line=i+1,
                            callback_lines=[j+1 for j, _ in callbacks], original=original, delivered=expected))
            for m in actual:
                if isinstance(m, pbft.ViewChange):
                    key = (m.new_view_no, m.last_seq_no)
                    canonical = json.dumps({k:v for k,v in actual_body.items() if k != 'replica-id'}, sort_keys=True)
                    old_seen[receiver][key].add(sender)
                    strict_seen[receiver][key + (canonical,)].add(sender)
                elif isinstance(m, pbft.NewView):
                    broad = any(k[0] > m.new_view_no and len(v) >= 2 for k,v in old_seen[receiver].items())
                    strict = any(k[0] > m.new_view_no and len(v) >= 2 for k,v in strict_seen[receiver].items())
                    run_broad |= broad
                    run_strict |= strict
                    if broad and not strict and len(identity_examples) < 4:
                        identity_examples.append(dict(path=row['path'], newview_line=i+1, receiver=receiver,
                            newview_body=actual_body, prior_viewchange_bodies=[dict(view=k[0], last_seq=k[1],
                            body=json.loads(k[2]), senders=sorted(v)) for k,v in strict_seen[receiver].items()
                            if k[0] > m.new_view_no]))
        if not row['successful'] and run_broad:
            broad_true.add(row['path'])
        if not row['successful'] and run_strict:
            strict_true.add(row['path'])
        if (index+1) % 500 == 0:
            print(f'Corpus audit {index+1}/{len(cohort)}', flush=True)
    assert len(broad_true) == 233
    return dict(runs=len(cohort), counts=dict(counts), affected_runs={k:len(v) for k,v in affected.items()},
        examples=dict(examples), viewchange_identity=dict(historical_top_predicate_failing_matches=len(broad_true),
        full_record_identity_failing_matches=len(strict_true), lost=sorted(broad_true-strict_true),
        witnesses=identity_examples,
        qualification='Single-predicate sensitivity with unchanged historical delivery reconstruction. Not full ranking or a uniquely mandated identity policy.'))


if __name__ == '__main__':
    result = dict(evaluator=evaluate_checks(), scoring=score_checks(), context=context_check(), corpus=corpus_check())
    local_sources = OUT / 'local'
    assert all((ROOT / path.relative_to(local_sources)).read_bytes() == path.read_bytes()
               for path in local_sources.rglob('*.py'))
    result['production_sources_unchanged'] = True
    save('verification.json', result)
    print(json.dumps({k:v for k,v in result.items() if k != 'corpus'}, indent=2))
    print(json.dumps(dict(counts=result['corpus']['counts'], affected=result['corpus']['affected_runs'],
        identity={k:v for k,v in result['corpus']['viewchange_identity'].items() if k not in ('lost','witnesses')}),indent=2))
