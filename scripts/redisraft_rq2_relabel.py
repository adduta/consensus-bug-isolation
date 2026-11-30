"""Rerun original ISOLATION on saved observations after an audited label update.

Reuse requires exactly the same scenario identities, source inventories, and
classifications. Updated bug names never enter isolation, only evaluation.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.redisraft_isolation import save
from scripts.redisraft_rq2_evaluate import evaluate
from scripts.redisraft_rq2_replay import replay
from scripts.redisraft_rq2_smoke import explanations
from src.protocols.redisraft_labels import RedisRaftLabels


def audit_labels(source, labels):
    source, labels = Path(source), Path(labels)
    meta = json.loads((source/'metadata.json').read_text())
    old_path = source/'labels.jsonl'
    old, new = RedisRaftLabels(old_path), RedisRaftLabels(labels)
    if old.sha256 != meta['labels_sha256']:
        raise ValueError('Archived extraction labels do not match metadata hash')
    if old.rows.keys() != new.rows.keys():
        raise ValueError('Scenario inventory changed; fresh extraction required')
    fields, changed = Counter(), []
    for key, before in sorted(old.rows.items()):
        after = new.rows[key]
        if before['files'] != after['files']:
            raise ValueError('Source inventory changed; fresh extraction required')
        if (before['classification'] != after['classification'] or
                before.get('failure_detected') != after.get('failure_detected')):
            raise ValueError('Classification changed; fresh extraction required')
        differences = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        fields.update(differences)
        if differences:
            changed.append(dict(run=key[0], iteration=key[1], fields=differences,
                before={k: before.get(k) for k in differences},
                after={k: after.get(k) for k in differences}))
    return dict(source=str(source.resolve()), previous_labels_sha256=old.sha256,
        labels=str(labels.resolve()), labels_sha256=new.sha256,
        scenarios=len(new.rows), identity_preserved=True, files_preserved=True,
        classifications_preserved=True, changed_fields=dict(fields), changes=changed)


def run(source, labels, out):
    source, labels, out = Path(source), Path(labels), Path(out)
    meta = json.loads((source/'metadata.json').read_text())
    if (not meta.get('receiver') or meta.get('receiver_grammar') != 'v1.5' or
            meta.get('stopping') != 'original' or meta.get('max_comparisons') != 1):
        raise ValueError('Expected v1.5 receiver observations with original stopping and one comparison')
    audit = audit_labels(source, labels)
    out.mkdir(parents=True, exist_ok=False)
    save(out/'label-update-audit.json', audit)
    target = out/'receiver-original'
    summary = replay(source, target)
    original = json.loads((source/'groups.json').read_text())
    rerun = json.loads((target/'groups.json').read_text())
    if original != rerun:
        raise AssertionError('Fixed observations produced different original-isolation groups')
    evaluate([target], labels, out/'evaluation', reference='root-causes')
    evaluate([target], labels, out/'evaluation-paper', reference='paper')
    save(out/'selected-predicates.json', explanations(target))
    catalog = labels.with_name('root_cause_catalog.json')
    save(out/'rerun.json', dict(summary, groups_identical_to_previous=True,
        method='Original isolate rerun from unchanged saved message observations',
        extraction_labels_sha256=audit['previous_labels_sha256'],
        evaluation_labels_sha256=audit['labels_sha256'],
        catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()))
    return summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--labels',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.source,args.labels,args.out),indent=2))
