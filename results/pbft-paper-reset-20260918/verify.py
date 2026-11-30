"""Check rollback provenance and the paper's four displayed groups on raw logs."""
import ast
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from src.protocols.pbft import PBFTProtocol
from src.analysis.cache import build_predicates

OUT = Path(__file__).resolve().parent

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    cohort = json.loads((ROOT / 'results/pbft-full-omissions-20260918/cohort.json').read_text())
    report = (OUT / 'historical/pbft_results/PBFT_NEW_TAXONOMY_RESULTS.md').read_text(encoding='utf-8')
    p = PBFTProtocol()
    all_predicates, _ = build_predicates(p)
    by_name = {str(pred): pred for pred in all_predicates}
    requested = [
        ('Predicate(at least 2 ViewChange -> NewView where new_view_no gt new_view_no)', 0, 233),
        ('Predicate(at least 1 PrePrepare -> ReplicaCommit where view_no eq view_no, seq_no eq seq_no, operation_first ne operation_first)', 0, 49),
        ('Predicate(at least 1 NewView -> PrePrepare where peers ne peers)', 3, 45),
        ('Predicate(at least 1 ReplicaCommit -> Commit where view_no ne view_no, seq_no gt seq_no)', 3, 9),
    ]
    catalog = {}
    for name, _, _ in requested:
        pred = by_name[name]
        catalog.setdefault((pred.typeL, pred.typeR), []).append(pred)
    hits = {name: set() for name, _, _ in requested}
    passing_hits = Counter()
    labels = {}
    for row in cohort:
        path = ROOT / row['path']
        assert digest(path) == row['sha256']
        success = p.is_successful(str(path))
        assert success == row['successful']
        labels[row['path']] = p.classify_run(str(path))
        parsed = p.parse_log(str(path))
        counts = Counter()
        for node in range(4):
            for state in p.evaluate_messages(p.filter_messages(parsed, node), catalog):
                if state.observed_true:
                    counts[str(state)] += 1
        for name, tolerance, _ in requested:
            if counts[name] > tolerance:
                if success:
                    passing_hits[name] += 1
                else:
                    hits[name].add(row['path'])
    removed = set()
    checked = []
    supports = Counter(label for values in labels.values() for label in values)
    for index, (name, tolerance, size) in enumerate(requested, 1):
        assigned = hits[name] - removed
        section = report.split(f'### Iteration {index} ')[1].split('### Iteration ')[0]
        archived = set(re.findall(r'- `(out copy/[^`]+)`', section))
        counts = Counter(label for path in assigned for label in labels[path])
        quality = {}
        for label, support in supports.items():
            precision = counts[label] / len(assigned) if assigned else 0
            recall = counts[label] / support
            quality[label] = dict(precision=precision, recall=recall,
                f1=2*precision*recall/(precision+recall) if precision+recall else 0,
                f05=1.25*precision*recall/(.25*precision+recall) if precision+recall else 0)
        checked.append(dict(rank=index, predicate=name, tolerance=tolerance,
            expected_size=size, actual_size=len(assigned), exact_archived_membership=assigned == archived,
            missing=sorted(archived-assigned), extra=sorted(assigned-archived),
            passing_matches=passing_hits[name], diagnosis_counts=dict(counts), metrics=quality))
        removed |= assigned

    # All original adapter method ASTs must match except cache naming. The only
    # new method is the evaluator routing hook for this historical PBFT version.
    old_tree = ast.parse((OUT / 'historical/src/protocols/pbft.py').read_text())
    new_tree = ast.parse((ROOT / 'src/protocols/pbft.py').read_text())
    for old_class in [x for x in old_tree.body if isinstance(x, ast.ClassDef)]:
        new_class = next(x for x in new_tree.body if isinstance(x, ast.ClassDef) and x.name == old_class.name)
        for method in [x for x in old_class.body if isinstance(x, ast.FunctionDef) and x.name != 'get_cache_path']:
            current = next(x for x in new_class.body if isinstance(x, ast.FunctionDef) and x.name == method.name)
            assert ast.dump(method) == ast.dump(current), method.name
    backup = json.loads((OUT / 'backup-manifest.json').read_text())
    redisraft = {rel: value for rel, value in backup.items() if 'redisraft' in rel.lower()}
    assert all(digest(ROOT / rel) == value for rel, value in redisraft.items())
    verification = dict(adapter_methods_match_historical_ast=True,
        unchanged_redisraft_files=len(redisraft), raw_hashes_checked=len(cohort),
        binary_outcomes_unchanged=True, historical_label_supports=dict(supports),
        base_predicates=len(all_predicates), wrapped_predicates=len(all_predicates)*4,
        table_predicates=checked, all_four_archived_groups_match=all(x['exact_archived_membership'] for x in checked),
        full_ranking_rerun=False, note='Only the four paper predicates evaluated, not a fresh full search.')
    (OUT / 'verification.json').write_text(json.dumps(verification, indent=2), encoding='utf-8')
    print(json.dumps({k:v for k,v in verification.items() if k != 'table_predicates'}, indent=2))
    for row in checked:
        print(row['rank'], row['actual_size'], row['expected_size'], row['exact_archived_membership'])

if __name__ == '__main__':
    main()
