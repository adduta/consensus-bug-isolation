"""Replay saved scenario observations with original isolation and grammar ablations."""
import argparse
from contextlib import redirect_stdout
import gzip
import hashlib
import json
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.main import LightweightReport, aggregate_predicate_observations
from scripts.redisraft_isolation import save
from src.analysis.fault_localization import Report, isolate
from src.analysis.redisraft_grammar import SchedulerGrammar, receiver_protocol, clear_predicate_name
from src.protocols.redisraft_evidence import PRED_OBSERVATION_SEMANTICS


def selected_names(names, variant, max_comparisons=1, exclude_sites=()):
    allowed = set(SchedulerGrammar(max_comparisons, receiver_protocol('v1.5')).names) if variant == 'v1.5' else None
    result = {}
    for i, name in enumerate(names):
        if name.startswith('PRED ') and name.rsplit(' ', 1)[0] in exclude_sites:
            continue
        clear = clear_predicate_name(name)
        if variant == 'v1.5' and clear not in allowed:
            continue
        if variant == 'no-request-term' and 'request_term' in name and 'IntraPredicate' not in name:
            continue
        if variant == 'same-response-reject' and 'reject' in name and any(pair in name for pair in (
                'AppendEntriesResp -> RequestVoteResp', 'RequestVoteResp -> AppendEntriesResp')):
            continue
        result[i] = clear if variant != 'original' else name
    return result


def replay(source, out, variant='original', cohort=None, exclude_sites=()):
    source, out = Path(source), Path(out)
    out.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    meta = json.loads((source/'metadata.json').read_text())
    if meta['status'] != 'complete':
        raise ValueError('Cannot replay incomplete run')
    if variant != 'original' and not meta.get('receiver'):
        raise ValueError('Grammar ablations require receiver observations')
    names = json.loads((source/'predicates.json').read_text())
    if len(names) != len(set(names)):
        raise ValueError('Duplicate cached predicate names')
    if set(exclude_sites) - {n.rsplit(' ',1)[0] for n in names if n.startswith('PRED ')}:
        raise ValueError('Unknown diagnostic site in exclusion list')
    mapping = selected_names(names, variant, meta.get('max_comparisons') or 1, exclude_sites)
    reports, aggregation, seen = [], {}, set()
    valid_ids = set(range(len(names)))
    with gzip.open(source/'observations.jsonl.gz', 'rt', encoding='utf-8') as stream:
        for line in stream:
            row = json.loads(line)
            if cohort is not None and row['name'] not in cohort:
                continue
            if row['name'] in seen:
                raise ValueError('Duplicate cached scenario')
            seen.add(row['name'])
            observed, truth = set(row['observed']), set(row['true'])
            if not truth <= observed or not observed <= valid_ids:
                raise ValueError('Invalid cached observation IDs')
            observations = {mapping[i]: i in truth for i in observed if i in mapping}
            observations = dict(sorted(observations.items()))
            report = Report(row['successful'], observations, row['name'])
            aggregate_predicate_observations([report], aggregation)
            reports.append(LightweightReport(row['successful'], row['name']))
    if cohort is not None and seen != set(cohort):
        raise ValueError('Frozen cohort missing from observation cache')
    groups = []
    if meta.get('pred_observation_semantics') == PRED_OBSERVATION_SEMANTICS:
        aggregation = {name: aggregation[name] for name in mapping.values() if name in aggregation}
    with (out/'isolation.log').open('w', encoding='utf-8') as log, redirect_stdout(log):
        isolate(reports, aggregation, lambda g: groups.append(set(g)))
    failed = {r.name for r in reports if not r.successful}
    assigned = set().union(*groups) if groups else set()
    summary = dict(selected=len(reports), failed=len(failed), successful=len(reports)-len(failed),
                   groups=len(groups), unassigned=sorted(failed-assigned), predicate_count=len(mapping),
                   low_support_groups=sum(len(g) < 20 for g in groups))
    save(out/'summary.json', summary)
    save(out/'groups.json', [dict(group=i, members=sorted(g)) for i,g in enumerate(groups,1)])
    save(out/'predicates.json', list(mapping.values()))
    with (out/'cohort.jsonl').open('w', encoding='utf-8') as ledger:
        for line in (source/'cohort.jsonl').read_text().splitlines():
            row = json.loads(line)
            if row['name'] in seen:
                ledger.write(json.dumps(row)+'\n')
    provenance = {}
    for name in ('observations.jsonl.gz', 'predicates.json', 'metadata.json', 'cohort.jsonl'):
        with (source/name).open('rb') as stream:
            provenance[name] = hashlib.file_digest(stream, 'sha256').hexdigest()
    metadata = dict(meta, source=str(source.resolve()), source_files_sha256=provenance,
                   grammar_ablation=variant, stopping='original',
                   excluded_pred_sites=sorted(exclude_sites), elapsed_seconds=time.monotonic()-start,
                   extraction_elapsed_seconds=meta['elapsed_seconds'], status='complete')
    metadata.pop('stopping_config', None)
    metadata.update(algorithm='src.analysis.fault_localization.isolate (unchanged)', seed=None)
    metadata['replay_source_sha256'] = {str(p.relative_to(Path(__file__).resolve().parents[1])):
        hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(__file__),
        Path(__file__).resolve().parents[1]/'src/analysis/fault_localization.py']}
    save(out/'metadata.json', metadata)
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--variant', choices=('original', 'display-only', 'no-request-term', 'same-response-reject', 'v1.5'), default='original')
    p.add_argument('--cohort', type=Path)
    p.add_argument('--exclude-sites', type=Path, help='JSON list of exact PRED site keys without values')
    args = p.parse_args()
    print(json.dumps(replay(args.source, args.out, args.variant,
        set(json.loads(args.cohort.read_text())) if args.cohort else None,
        json.loads(args.exclude_sites.read_text()) if args.exclude_sites else ()), indent=2))


if __name__ == '__main__':
    main()
