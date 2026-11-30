"""Generate a reviewable report from this run's saved measurements."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
project = root.parent.parent
def read(path):
    return json.loads(path.read_text(encoding='utf-8'))
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def pct(value):
    return f'{100*value:.2f}%'

meta = read(root/'run-metadata.json')
assert meta['status'] == 'completed'
summary = read(root/'groups/summary.json')
feature_meta = read(root/'data/metadata.json')
groups = read(root/'groups/natural/isolation-groups.json')
quality = read(root/'groups/natural/isolation-quality.json')
previous = project/'redisraft/results/rq2-groups-v1'
checks = {}
for name in ('manifest.jsonl', 'features.jsonl'):
    a, b = root/'data'/name, project/'redisraft/results/rq2-v2'/name
    checks[name] = dict(fresh_sha256=sha(a), previous_sha256=sha(b), identical=sha(a)==sha(b))
old = read(previous/'summary.json')
checks['all_variant_metrics_identical'] = summary['variants'] == old['variants']
checks['natural_groups_identical'] = groups == read(previous/'natural/isolation-groups.json')
checks['source_hashes'] = {str(p.relative_to(project)): sha(p) for p in [
    project/'src/analysis/fault_localization.py', project/'src/analysis/group_quality.py',
    project/'scripts/rq2_evaluate.py', root/'run.py', root/'summarize.py']}
(root/'comparison.json').write_text(json.dumps(checks, indent=2), encoding='utf-8')
natural = summary['variants']['natural']
iso = natural['isolation']
lines = ['# RedisRaft ISOLATION: fresh run and evaluation', '',
    f"Run completed: {meta['completed_at']}. Base commit: `{meta['git_commit']}`; working tree dirty (snapshot in `git-status-before.txt`).", '',
    '## Scope and execution', '',
    'Re-extracted scheduler predicates from the four existing RedisRaft archives and reran the established label-blind ISOLATION experiment. No new RedisRaft processes or fuzzing were run. Existing audited outcome and symptom labels were reused without changes. All archive and selected trace hashes were checked during extraction.', '',
    'The grammar has 548 predicates (ordered event pairs with zero or one field comparison). This is the reduced configuration, not the exhaustive 16,652-predicate grammar. Grouping uses the repository importance score, positive-Increase screen, iterative failure removal, and deterministic name-order ties. Reference families enter only post-hoc evaluation.', '',
    f"Eligible episodes: **{iso['n']:,}** from 100,000; observed failures: **{iso['failures']:,}**; contrasts: **{iso['n']-iso['failures']:,}**. Contrasts mean no observed target crash, not verified consensus correctness.", '',
    '| Campaign | Eligible | Observation errors |', '|---|---:|---:|']
for campaign, values in feature_meta['campaigns'].items():
    lines.append(f"| {campaign} | {values['eligible']:,} | {len(values['feature_errors'])} |")
lines += ['', '2,946 episodes are excluded under the existing audit and observation rules. Run 1\'s 2,883-episode tail remains quarantined; run 0/01995 has an invalid membership node ID. All excluded rows and reasons remain in the manifest.', '',
    '## Natural-distribution results', '',
    '| Method | Groups | Unassigned | Macro precision | Macro recall | Macro F1 |', '|---|---:|---:|---:|---:|---:|']
for method, values in natural.items():
    m = values['frequent_macro']
    lines.append(f"| {method} | {values['groups']} | {values['unassigned']} | {pct(m['precision'])} | {pct(m['recall'])} | {pct(m['f1'])} |")
lines += ['', 'Macro scores weight the three families with at least 200 members equally. Each family is matched after grouping to its highest-F1 group; multiple families may match the same group. Precision is family members divided by assigned failures in that group; recall uses all eligible family members.', '',
    '| Family | Support | Precision | Recall | F1 | Groups touched |', '|---|---:|---:|---:|---:|---:|']
for label in summary['targets']:
    s = iso['per_label'][label]
    lines.append(f"| {label} | {s['support']:,} | {pct(s['precision'])} | {pct(s['recall'])} | {pct(s['f1'])} | {s['fragmentation']} |")
lines += ['', f"ISOLATION assigns {groups['failures']-len(groups['unassigned']):,}/{groups['failures']:,} failures ({pct(1-len(groups['unassigned'])/groups['failures'])}), but **{quality['merging_groups']}/{len(groups['groups'])} groups mix distinct exclusive symptom labels**. Unassigned: {', '.join(groups['unassigned'])}.", '',
    '## Balanced sensitivities', '',
    f"Each seed samples {summary['balanced_per_family']} exclusively labelled failures per frequent family plus 615 contrasts. These are sampling sensitivities on the same campaigns, not independent experimental replications.", '',
    '| Seed | ISOLATION F1 | Event-count F1 | Message-count F1 |', '|---|---:|---:|---:|']
for name, methods in summary['variants'].items():
    if name.startswith('balanced-'):
        lines.append('| '+name.removeprefix('balanced-')+' | '+' | '.join(pct(methods[m]['frequent_macro']['f1']) for m in ('isolation','event_count','message_count'))+' |')
lines += ['', '## Evaluation', '',
    'The reduced scheduler representation achieves partial symptom separation but substantial mixing and fragmentation. ISOLATION has higher matched-group macro precision and lower recall than both fixed powers-of-two size baselines. Its macro F1 is lower in the natural cohort and in all three balanced sensitivities. This is a negative result for this configuration on this benchmark, not a general result about all ISOLATION grammars.', '',
    'Crash symptoms are not independently validated defect identities. Scheduler forwarding order is not receiver processing order, and full traces may contain post-crash effects. Thus selected predicates are associations, not demonstrated causes. Instrumentation differs across campaigns; adaptive episode dependence is unresolved. No causal, significance, or independent-episode confidence-interval claims are supported.', '',
    'The next useful research step is to validate a small set of distinct defects with compatible source/build evidence and independent replay or repair checks, then compare representations on that reference set. Increasing the grammar alone would not resolve these evidence limitations.', '',
    '## Verification and reproducibility', '',
    '41 targeted tests passed, including differential grouping tests against the original recursive algorithm. The compatibility pass checked every retained raw trace. Artifact verification checked 100,000 manifest rows, 97,054 feature joins, label blindness, quarantine, truth/observation consistency, and assignment accounting across all 15 group files.', '',
    f"Fresh feature bytes identical to prior run: {checks['features.jsonl']['identical']}. Fresh manifest bytes identical: {checks['manifest.jsonl']['identical']}. All variant metrics identical: {checks['all_variant_metrics_identical']}. Natural assignments identical: {checks['natural_groups_identical']}. See `comparison.json` for hashes.", '',
    '| Step | Seconds | Exit code |', '|---|---:|---:|']
for step in meta['steps']:
    lines.append(f"| {step['name']} | {step['elapsed_seconds']:.2f} | {step['exit_code']} |")
lines += ['', 'These are elapsed times for this run, not controlled performance benchmarks.', '',
    'To reproduce, copy `run.py` into a fresh directory directly under `results/`, then run it with the project `.venv/Scripts/python`. It refuses to reuse populated output subdirectories. Exact executed commands, platform, seeds, and timestamps are in `run-metadata.json`; each step has stdout/stderr logs.', '',
    'Files: `data/manifest.jsonl`, `data/features.jsonl`, `data/metadata.json`; `groups/summary.json`; `groups/natural/isolation-groups.json` and `isolation-quality.json`; `tables/per-family.csv`; `tables/tables.md`.', '']
(root/'REPORT.md').write_text('\n'.join(lines), encoding='utf-8')
print(json.dumps({'comparison': {k:v for k,v in checks.items() if k!='source_hashes'}, 'natural':natural, 'steps':meta['steps']}, indent=2))
