"""Write the client-observer comparison and independently locate reply witnesses."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis.cache import build_predicates
from src.protocols.pbft import PBFTProtocol, _parse_inboxes_from_log
from scripts.compare_pbft_full import save


def witness(messages, predicate):
    # Literal occurrence-based evaluation, independent of evaluate_messages.
    for right_index, right in enumerate(messages):
        previous = messages[:right_index]
        right_peers = set(right.peers)
        for prior in previous:
            if prior == right:
                right_peers |= prior.peers
        for left_index, left in enumerate(previous):
            left_peers = set().union(*(p.peers for p in previous if p == left))
            if len(left_peers) < predicate.threshold:
                continue
            def field(message, peers, name):
                return peers if name == 'peers' else getattr(message, name)
            if all(a.op(field(left, left_peers, a.fieldL), field(right, right_peers, a.fieldR))
                   for a in predicate.assertions):
                return dict(left_event=left_index, right_event=right_index,
                            left=json.loads(left._body_key), right=json.loads(right._body_key),
                            left_senders=sorted(left_peers), right_senders=sorted(right_peers))
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--pred-run', type=Path, required=True)
    args = parser.parse_args()
    out = args.run
    if (out / 'REPORT.md').exists():
        raise FileExistsError(out / 'REPORT.md')
    meta = json.loads((out / 'metadata.json').read_text())
    source = Path(meta['cohort_run'])
    summary = json.loads((out / 'summary.json').read_text())
    delivery_audit = json.loads((source / 'input-verification.json').read_text())['counts']
    expected_losses = delivery_audit.get('client:Omitted', 0) + delivery_audit.get('client:Dropped', 0)
    assert summary['counts']['old_reply_records'] - summary['counts']['retained_reply_records'] == expected_losses
    cohort = json.loads((out / 'cohort.json').read_text())
    groups = json.loads((out / 'groups.json').read_text())['groups']
    prior = json.loads((source / 'analysis-verified-v2/partition-metrics.json').read_text())['fixed']['thesis_labels']
    pred = json.loads((args.pred_run / 'partition-metrics.json').read_text())
    predicates = {str(p): p for p in build_predicates(PBFTProtocol())[0]}
    witnesses = []
    for group_index, g in enumerate(groups, 1):
        if not g['predicate'].startswith('client '):
            continue
        name = g['predicate'][len('client "'):-len('" > 0')]
        predicate = predicates[name]
        # Check every assigned failure against the raw, delivery-filtered stream.
        for path in g['assigned']:
            streams = _parse_inboxes_from_log((ROOT / path).read_text())
            matches = [(observer, witness(stream, predicate)) for observer, stream in streams.items()
                       if isinstance(observer, str)]
            matches = [(observer, match) for observer, match in matches if match is not None]
            assert matches, (group_index, path)
            observer, match = matches[0]
            witnesses.append(dict(group=group_index, predicate=g['predicate'], path=path,
                                  observer=observer, **match))
    save(out / 'client-witnesses.json', witnesses)
    (out / 'report-script.py').write_bytes(Path(__file__).read_bytes())
    report = ['# PBFT with separate client observations', '',
              'All 2,800 runs, 420 failures and the frozen diagnosis labels are unchanged. '
              'Partition metrics score 416 single-label failures. Four overlapping diagnoses remain in selection.', '',
              '| Method | Groups | Precision | Recall | F1 | F0.5 | Fragmentation |',
              '|---|---:|---:|---:|---:|---:|---:|']
    for name, count, metrics in [('Replica observations', 30, prior),
                                 ('Replica and client observations', len(groups), summary['metrics']),
                                 ('PRED', 7, pred)]:
        report.append(f'| {name} | {count} | ' + ' | '.join(
            f"{metrics['bcubed'][k]:.2%}" for k in ('precision', 'recall', 'f1', 'f0.5'))
            + f" | {metrics['fragmentation_rate']:.2%} |")
    report += ['', 'Precision and recall are B-cubed partition metrics. Fragmentation is the '
               'fraction of same-diagnosis pairs separated into different groups.', '',
               '## Selected client predicates', '',
               '| Selection | Predicate | Native importance | Assigned failures | Diagnoses |',
               '|---|---|---:|---:|---|']
    for index, g in enumerate(groups, 1):
        if g['predicate'].startswith('client '):
            report.append(f"| {index} | `{g['predicate']}` | {g['importance']:.6f} | "
                          f"{len(g['assigned'])} | {g['diagnoses']} |")
    report += ['', '## Semantics and verification', '',
               '- Each client has its own received-message history. Predicates never pair events across observers.',
               '- Client results are combined with OR after local evaluation. Their observed context is separate from replicas.',
               '- Clients do not contribute to replica tolerance. Sender thresholds within a client history still count distinct sending replicas.',
               '- Dropped and omitted replies are excluded. Mutated replies use the delivered body. Client callbacks are checked until the next send, including callbacks beyond 24 lines.',
               '- Missing client identity fails explicitly during mining rather than combining unknown clients.',
               '- The three-comparison grammar, native ranking, greedy removal, replica observations, outcomes and diagnosis labels are unchanged.',
               f"- Reply records before delivery filtering: {summary['counts']['old_reply_records']}. "
               f"Retained: {summary['counts']['retained_reply_records']}. "
               f"Excluded: {summary['counts']['old_reply_records'] - summary['counts']['retained_reply_records']}.",
               '- All 2,800 raw hashes and replica histories were verified before reusing replica masks. Removing the client columns exactly reproduces all 30 earlier selections, scores and assignments.',
               '- Independent calculations reproduce B-cubed metrics. Every failure assigned by a client predicate has a literal local-history witness saved in client-witnesses.json.', '',
               '## Limitations', '',
               'These are in-sample grouping results against heuristic diagnoses. A conflicting reply is an externally '
               'visible disagreement, not by itself proof of the upstream cause. Receipt order is reconstructed from '
               'send records and delivery callbacks, not independently timestamped client receipts. Reply sequence '
               'numbers retain the existing fallback to request timestamp when seq-number is absent. '
               'Client inclusion also requires correctly applying logged reply mutations and losses, so it is not '
               'a pure change to observer enumeration. No diagnosis labels guide selection.', '',
               'Focused tests: 45 passed and eight legacy PBFT fixture tests skipped. Additional shared tests: '
               '13 passed and three failed for pre-existing reasons. Two base-interface tests omit the existing '
               'parse_baseline_observations abstract method, reproduced against HEAD. One XRPL analysis test '
               'requires an absent data directory.', '',
               '## Reproduction', '', '```powershell',
               '.venv/Scripts/python.exe scripts/compare_pbft_clients.py --cohort-run results/pbft-full-omissions-20260918 --out results/pbft-client-observers-NEW',
               '.venv/Scripts/python.exe scripts/report_pbft_clients.py --run results/pbft-client-observers-NEW --pred-run results/pbft-pred-comparison-20260918',
               '```', '']
    (out / 'REPORT.md').write_text('\n'.join(report), encoding='utf-8')
    save(out / 'witness-verification.json', dict(passed=True, assigned_client_failures=len(witnesses),
                                               excluded_replies_match_independent_prior_audit=expected_losses))
    print('\n'.join(report[:12]))


if __name__ == '__main__':
    main()
