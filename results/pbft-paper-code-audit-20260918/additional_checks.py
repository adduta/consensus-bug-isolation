"""Check upstream generation and actual upstream unobserved aggregation."""
import ast
import io
import itertools
import json
import operator
from pathlib import Path
import sys
from collections import Counter

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
sys.path.insert(0, str(ROOT))
from src.analysis import pbft_paper
from src.models.predicates import Predicate, Assertion
from src.protocols.pbft import PBFTProtocol
from src.analysis.cache import CachedPredicate
from src.analysis.fault_localization import Report


def run():
    source = (OUT / 'upstream/src/analysis/cache.py').read_text()
    tree = ast.parse(source)
    selected = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ('fields', 'OPERATORS_BY_TYPE') for t in node.targets):
            selected.append(node)
        if isinstance(node, ast.For) and isinstance(node.target, ast.Name) and node.target.id == 'threshold':
            selected.append(node)
    class Proposal:
        pass
    class Validation:
        pass
    namespace = dict(Proposal=Proposal, Validation=Validation, op=operator,
                     itertools=itertools, Predicate=Predicate, Assertion=Assertion, predicates=[])
    exec(compile(ast.Module(body=selected, type_ignores=[]), 'upstream-grammar', 'exec'), namespace)
    class SameFields:
        def get_fields(self):
            return namespace['fields']
    local, _ = pbft_paper.build_predicates(SameFields())
    assert Counter(map(str, local)) == Counter(map(str, namespace['predicates']))
    source = (OUT / 'upstream/scripts/main.py').read_text()
    node = next(n for n in ast.parse(source).body if getattr(n, 'name', None) == 'process_run_to_report')
    import os
    namespace = dict(it=itertools, load_predicate_cache=lambda _: [CachedPredicate(False, False, 'p')],
                     _SET_LOW=set(range(5)), _SET_HIGH=set(range(2,7)), os=os,
                     open=lambda *args: io.StringIO('reason: all committed'), Report=Report)
    exec(compile(ast.Module(body=[node], type_ignores=[]), 'upstream-report', 'exec'), namespace)
    report = namespace['process_run_to_report']('unused')
    assert report.observations == {f'"p" > {i}': False for i in range(5)}
    p = PBFTProtocol()
    original, _ = pbft_paper.build_predicates(p)
    p.get_excluded_type_pairs = lambda: set()
    unrestricted, _ = pbft_paper.build_predicates(p)
    result = dict(upstream_field_schema_predicates=len(local), generator_multiset_identical=True,
                  upstream_unobserved_report=report.observations,
                  pbft_base_candidates=len(original), pbft_without_local_commit_self_pair_exclusion=len(unrestricted),
                  omitted_local_commit_self_pair_candidates=len(unrestricted)-len(original))
    (OUT / 'additional-verification.json').write_text(json.dumps(result, indent=2))
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    run()
