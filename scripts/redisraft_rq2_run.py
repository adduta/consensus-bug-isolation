"""Run paired retrospective RQ2 analysis; this NEVER collects new scenarios.

Extract each representation, freeze their eligibility intersection, then replay
both on that exact cohort using only the original stopping method.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.redisraft_isolation import run, save
from scripts.redisraft_rq2_evaluate import evaluate, load_cohort
from scripts.redisraft_rq2_replay import replay
from scripts.redisraft_rq2_smoke import explanations


def paired_run(data_dir, labels, receipt_validation, pred_manifest, out, config_path,
               workers=4, limit=None):
    config_path, out = Path(config_path), Path(out)
    config = json.loads(config_path.read_text())
    if (config['boundary'] != 'complete_certified_scenario' or config['grammar'] != 'v1.5'
            or config.get('stopping') != 'original' or config.get('reference', 'paper') not in ('paper', 'root-causes')):
        raise ValueError('Unsupported final evaluation configuration')
    manifest_raw = Path(pred_manifest).read_bytes()
    if hashlib.sha256(manifest_raw).hexdigest() != config['diagnostic_ablation_manifest_sha256']:
        raise ValueError('PRED source/manifest changed: review diagnostic site mapping before analysis')
    out.mkdir(parents=True, exist_ok=False)
    save(out/'config.json', dict(config, development_only=limit is not None))
    run(data_dir, labels, out/'receiver-observations', limit=limit, workers=workers,
        receiver=True, receipt_validation=receipt_validation, grammar_version=config['grammar'],
        max_comparisons=config['max_comparisons'], save_observations=True)
    run(data_dir, labels, out/'pred-observations', limit=limit, workers=workers,
        baseline=True, pred_manifest=pred_manifest, save_observations=True)
    finish_comparison(out/'receiver-observations', out/'pred-observations', labels, out, config)
    return out


def finish_comparison(receiver_source, pred_source, labels, out, config):
    """Finish an existing extraction without collecting or re-evaluating messages."""
    sources = {'receiver': Path(receiver_source), 'pred': Path(pred_source)}
    out = Path(out)
    receiver = load_cohort(sources['receiver']/'cohort.jsonl')
    pred = load_cohort(sources['pred']/'cohort.jsonl')
    included = set(receiver) & set(pred)
    if not included:
        raise ValueError('Empty paired cohort')
    save(out/'included.json', sorted(included))
    save(out/'eligibility.json', dict(receiver_only=sorted(set(receiver)-set(pred)),
                                    pred_only=sorted(set(pred)-set(receiver))))
    methods = []
    for representation in ('receiver', 'pred'):
        target = out/f'{representation}-original'
        replay(sources[representation], target, cohort=included)
        methods.append(target)
    target = out/'pred-diagnostic-ablation'
    replay(sources['pred'], target, cohort=included,
           exclude_sites=config['diagnostic_ablation_sites'])
    methods.append(target)
    reference = config.get('reference', 'paper')
    evaluate(methods, labels, out/'evaluation', config['min_bug_support'], reference)
    if reference == 'root-causes':
        evaluate(methods, labels, out/'evaluation-paper', config['min_bug_support'], 'paper')
    review = []
    for method in methods:
        members = json.loads((method/'groups.json').read_text())
        for item in explanations(method):
            review.append(dict(method=method.name, **item,
                examples=members[item['group']-1]['members'][:3],
                protocol_explanation=None, source_evidence=None, alternative_explanation=None,
                review_status='pending_manual_review'))
    save(out/'predicate-review.json', review)


def compare_saved(receiver_source, pred_source, labels, out, config_path):
    config = json.loads(Path(config_path).read_text())
    if config.get('stopping') != 'original' or config['grammar'] != 'v1.5':
        raise ValueError('Unsupported final evaluation configuration')
    receiver_meta = json.loads((Path(receiver_source)/'metadata.json').read_text())
    pred_meta = json.loads((Path(pred_source)/'metadata.json').read_text())
    if not receiver_meta.get('receiver') or receiver_meta.get('receiver_grammar') != config['grammar']:
        raise ValueError('Saved receiver observations do not match the requested grammar')
    if receiver_meta.get('max_comparisons') != config['max_comparisons']:
        raise ValueError('Saved receiver comparison depth differs from configuration')
    if any(m.get('status') != 'complete' or m.get('stopping') != 'original'
           for m in (receiver_meta, pred_meta)):
        raise ValueError('Saved observations must be completed original-stopping runs')
    if not pred_meta.get('baseline') or set(pred_meta['manifest_sha256'].values()) != {
            config['diagnostic_ablation_manifest_sha256']}:
        raise ValueError('Saved PRED observations do not match the reviewed manifest')
    if any(m.get('failure_boundary') != config['boundary'] for m in (receiver_meta, pred_meta)):
        raise ValueError('Saved observation boundary differs from configuration')
    if receiver_meta.get('data_dir') != pred_meta.get('data_dir') or not receiver_meta.get('data_dir'):
        raise ValueError('Saved observations come from different data sources')
    label_hash = hashlib.sha256(Path(labels).read_bytes()).hexdigest()
    if any(m.get('labels_sha256') != label_hash for m in (receiver_meta, pred_meta)):
        raise ValueError('Saved observations do not use this audited label inventory')
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    save(out/'config.json', dict(config, receiver_source=str(Path(receiver_source).resolve()),
                               pred_source=str(Path(pred_source).resolve())))
    finish_comparison(receiver_source, pred_source, labels, out, config)
    return out


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data-dir', type=Path)
    p.add_argument('--labels', type=Path, required=True)
    p.add_argument('--receipt-validation', type=Path)
    p.add_argument('--pred-manifest', type=Path)
    p.add_argument('--receiver-observations', type=Path, help='Compare existing completed extraction')
    p.add_argument('--pred-observations', type=Path, help='Compare existing completed extraction')
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--config', type=Path, required=True)
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--limit', type=int, help='Development smoke only; omit for final analysis')
    args = p.parse_args()
    if args.receiver_observations or args.pred_observations:
        if not (args.receiver_observations and args.pred_observations) or any(
                (args.data_dir, args.receipt_validation, args.pred_manifest, args.limit)):
            p.error('Saved comparison requires both observation directories and no extraction options')
        compare_saved(args.receiver_observations, args.pred_observations, args.labels, args.out, args.config)
    else:
        if not (args.data_dir and args.receipt_validation and args.pred_manifest):
            p.error('Extraction requires --data-dir, --receipt-validation and --pred-manifest')
        paired_run(args.data_dir, args.labels, args.receipt_validation, args.pred_manifest,
                   args.out, args.config, args.workers, args.limit)
