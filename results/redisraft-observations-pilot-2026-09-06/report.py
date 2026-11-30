"""Regenerate the observation-coverage pilot report from completed artifacts."""
import json
from pathlib import Path

root=Path(__file__).resolve().parent
def read(name):
    return json.loads((root/name).read_text(encoding='utf-8'))
s,m,c=read('summary.json'),read('metadata.json'),read('census.json')
assert m['status']=='complete'
lines=['# RedisRaft omitted-observation audit and isolation pilot', '',
    f"Completed {m['finished_at']} in {m['seconds']:.2f} seconds. Commit `{m['commit']}`, dirty working tree. Inputs: unpacked `redisraft/runs_2_5/`, matched by SHA-256 against the frozen audit manifest.", '',
    '## Scope and controls', '',
    f"Audited all {s['audited']:,} eligible episodes from runs 2/5. The isolation ablation uses {s['sampled']:,} episodes: 2,000 sampled uniformly without replacement within each campaign using seed 20260906, before seeing ablation scores. It is a bounded exploratory pilot, not a full-cohort mining run or held-out evaluation. Excluded/ineligible episodes were not audited in this run.", '',
    'The original 3,212 predicate observations and outcome/symptom labels are retained exactly. Six selected raw traces independently reproduce all original observation/truth bits. Each added family uses the same <=2 comparisons on a single ordered event pair and existing field-category operators. Native Increase/importance ranking, greedy failure removal, thresholds and lexical ties are unchanged. Grouping is freshly run on the matched sampled cohort; size comparators are identical across variants.', '',
    '| Variant | Added observations | Total predicates |', '|---|---|---:|',
    f"| baseline | Existing forwarded-message and selected event representation | {s['grammar_sizes']['baseline']:,} |",
    f"| sends | Four separate Send message types, ordered in destination scheduler streams | {s['grammar_sizes']['sends']:,} |",
    f"| lifecycle | ProcessStart/Add and ProcessStop/Remove, on the affected node | {s['grammar_sizes']['lifecycle']:,} |",
    f"| payload | Delivered nonempty AppendEntries: first/last/min/max normalized entry term, count and destination | {s['grammar_sizes']['payload']:,} |",
    f"| combined | Union of those three additions | {s['grammar_sizes']['combined']:,} |", '',
    'Added types interact with original types or other types in their own addition family. Combined does not add send/lifecycle/payload cross-family interactions. Send is not receipt. Lifecycle records describe injected starts/stops, not proof of process completion. Empty payloads have no payload-view event; no fictitious term is substituted. Views of one event cannot pair with each other. Payload terms retain the existing log-term field category. Neither raw IDs nor symptom labels are predicate inputs.', '',
    '## Coverage census', '',
    '| Campaign | Episodes | Raw send-entry total | Normalized send-entry total | Difference |',
    '|---|---:|---:|---:|---:|']
for campaign,a in c.items():
    lines.append(f"| {campaign} | {a['episodes']:,} | {a['raw_entry_count']:,} | {a['normalized_entry_count']:,} | {a['raw_entry_count']-a['normalized_entry_count']:,} |")
lines += ['', 'Entry totals compare all recorded send-side AppendEntries payloads; they are aggregate differences, not a per-message identity join. Upstream conversion filters empty-data/missing-term entries and replaces retained data with request numbers. The payload ablation uses normalized terms that survive that conversion; it does not restore discarded raw entries. A final cross-check found raw AppendEntries send counts exceed normalized counts by one per campaign (874,435 vs 874,434; 870,948 vs 870,947). Consequently the entire entry-count difference cannot be attributed solely to normalization without a complete join. The initial failed verification is preserved in verification-first-attempt.json and verify-initial.py; verification.json records the discrepancy. Its per-episode origin remains unresolved and aggregate count equality would not by itself prove identity correspondence.', '',
    'The census preserves every observed wire type and field in `census.json`. Fields present in raw network records but unavailable in the current normalized predicate view include vote `prevote`, vote-response `request_term`, AppendEntries `msg_id`, and entry `type`, `session`, `id`, `data_len` and raw `data`. Some identities may be redundant with envelope fields; availability does not prove predictive usefulness. This pilot does not yet join those raw fields back to scheduler events.', '',
    'A separate 20-episode correspondence probe matched 1,909 raw records to normalized events by direction order, endpoints, type and common fields, including filtered entry terms (`join-probe.json`). All 252 vote records in that probe had prevote=1. Thus field omission alone does not establish a useful distinction in these data; full-corpus value variation and correspondence must be checked before adding raw vote fields. The probe did not change any ablation feature or score.', '',
    '## Isolation results', '',
    'Legacy F1 is macro best-group F1 over the same two frequent symptom families as the earlier comparison. ARI and B-cubed score exclusively labelled failures only, explicitly excluding multi-label/unknown references; those failures remain in group artifacts and legacy scores. Unassigned failures contribute zero B-cubed precision/recall and singleton partitions for ARI. Read coverage and counts together.', '',
    '| Cohort | Variant | Failures | Groups | Unassigned | Legacy F1 % | B3 precision % | B3 recall % | B3 F1 % | ARI |',
    '|---|---|---:|---:|---:|---:|---:|---:|---:|---:|']
for cohort,variants in s['variants'].items():
    for variant in ['baseline','sends','lifecycle','payload','combined']:
        r=variants[variant]; q=r['partition']
        lines.append(f"| {cohort} | {variant} | {r['failures']} | {r['groups']} | {r['unassigned']} | {100*r['frequent_macro']['f1']:.2f} | {100*q['bcubed_precision']:.2f} | {100*q['bcubed_recall']:.2f} | {100*q['bcubed_f1']:.2f} | {q['ari']:.4f} |")
lines += ['', '## Added predicates selected in the pooled result', '',
    '| Variant | Selected addition families |', '|---|---|']
for v in ['sends','lifecycle','payload','combined']:
    lines.append(f"| {v} | `{s['variants']['pooled'][v]['selected_additions']}` |")
lines += ['', '## First five selected predicates per pooled addition variant', '',
    '| Variant | Selection order | Assigned failures | Predicate |', '|---|---:|---:|---|']
for v in ['sends','lifecycle','payload','combined']:
    groups=read(f'pooled/{v}/isolation-groups.json')['groups']
    for i,g in enumerate(groups[:5],1):
        lines.append(f"| {v} | {i} | {len(g['assigned'])} | `{g['predicate']}` |")
lines += ['', '## Verification and reproduction', '',
    'The 20-episode smoke run passed before the census/pilot. Twenty targeted tests passed, including same-pair conjunction semantics, stream separation, empty payload handling and partition-metric extremes. All census trace and network-record hashes matched the original manifest. Baseline projection, six full raw baseline checks, coverage/disjointness and identical size controls passed. No raw input, production parser or production grouping implementation was modified.', '',
    '```powershell',
    '.venv/Scripts/python -m pytest tests/test_redisraft_observation_test.py tests/test_redisraft_grammar.py tests/test_group_quality.py -q',
    '.venv/Scripts/python -m scripts.test_redisraft_observations --smoke --per-campaign 10 --out results/redisraft-observations-smoke-rerun',
    '.venv/Scripts/python -m scripts.test_redisraft_observations --out results/redisraft-observations-pilot-rerun',
    '```', '',
    'Use fresh output paths. `config.json`, `selection.json`, `grammars.json`, feature JSONL files, source/input hashes and per-variant group/quality files preserve reproduction. `report.py` regenerates this report. No parameter or cohort selection was changed based on ablation results. These are symptom associations, not verified root causes. Pooled sample results should not be substituted for the earlier full-cohort baseline. Candidate counts differ across variants: an improvement would not distinguish useful observation content from the effects of a larger search space without additional controls. No statistical significance or causal attribution is claimed.', '']
(root/'REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(root/'REPORT.md')
