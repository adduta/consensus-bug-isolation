"""Preserve current source and restore PBFT's paper-era implementation only."""
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
out = root / 'results/pbft-paper-reset-20260918'
out.mkdir(exist_ok=False)
commit = 'ba5b6d82c0dc73dccd7090a18decb4d37c3c43e0'

def git_file(revision, rel):
    return subprocess.check_output(['git', 'show', f'{revision}:{rel}'], cwd=root)

def save(rel, data):
    path = out / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)

manifest = {}
for folder in ('src', 'scripts', 'tests', 'configs'):
    for path in (root / folder).rglob('*'):
        if not path.is_file() or '__pycache__' in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        data = path.read_bytes()
        save('before/' + rel, data)
        manifest[rel] = hashlib.sha256(data).hexdigest()
for rel in ('RESEARCH.md', 'HANDOFF.md'):
    save('before/' + rel, (root / rel).read_bytes())
save('working-tree.patch', subprocess.check_output(['git', 'diff', '--binary'], cwd=root))
save('backup-manifest.json', json.dumps(manifest, indent=2).encode())
for rel in ('src/protocols/pbft.py', 'src/analysis/cache.py', 'scripts/main.py',
            'src/analysis/fault_localization.py', 'src/models/predicates.py',
            'pbft_results/PBFT_NEW_TAXONOMY_RESULTS.md'):
    save('historical/' + rel, git_file(commit, rel))
save('metadata.json', json.dumps(dict(restored_commit=commit,
    started=datetime.now(timezone.utc).isoformat(),
    original_head=subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=root, text=True).strip(),
    historical_report_matches_paper_top_group_sizes=[233,49,45,9],
    full_fresh_reproduction=False), indent=2).encode())

# Remove the last client-extension integration, leaving committed RedisRaft work.
for rel in ('src/protocols/base.py', 'scripts/main.py'):
    (root / rel).write_bytes(git_file('HEAD', rel))

# Preserve later PBFT-specific tests outside discovery before replacing them.
for rel in ('tests/test_predicate_semantics.py', 'tests/test_pbft_client_observations.py',
            'tests/test_pbft_omissions.py'):
    path = (root / rel).resolve()
    assert path.is_relative_to(root / 'tests')
    assert (out / 'before' / rel).read_bytes() == path.read_bytes()
    path.unlink()

pbft = git_file(commit, 'src/protocols/pbft.py').decode()
anchor = '    NUM_REPLICAS = 4'
assert anchor in pbft
pbft = pbft.replace(anchor, anchor + '''
    # User-requested return to the version associated with the thesis table.
    PAPER_BASELINE = 'ba5b6d82'
    CACHE_VERSION = 'pbft-paper-ba5b6d82-v1'

    @staticmethod
    def evaluate_messages(messages, predicates_by_type):
        from ..analysis.pbft_paper import evaluate_messages
        return evaluate_messages(messages, predicates_by_type)
''', 1)
old_path = "return f'{stem}-predicates-cache-{node_id}.txt'"
assert old_path in pbft
pbft = pbft.replace(old_path, "return f'{stem}-predicates-cache-{self.CACHE_VERSION}-{node_id}.txt.gz'")
(root / 'src/protocols/pbft.py').write_text(pbft, encoding='utf-8')

# Extract the exact historical grammar and evaluator, excluding unused globals
# and old I/O. The shared RedisRaft evaluator remains unchanged.
source = git_file(commit, 'src/analysis/cache.py').decode()
tree = ast.parse(source)
parts = []
for node in tree.body:
    if (isinstance(node, (ast.ClassDef, ast.FunctionDef)) and node.name in ('PredicateState', 'build_predicates')) or (
            isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'OPERATORS_BY_TYPE' for t in node.targets)):
        parts.append(ast.get_source_segment(source, node))
start = source.index('    active_predicates_by_type: dict', source.index('def generate_predicate_cache'))
end = source.index('    output_lines = [', start)
evaluator = 'def evaluate_messages(messages, predicates_by_type):\n' + source[start:end] + '    return all_predicate_states\n'
header = '''"""PBFT paper-era grammar and evaluator from commit ba5b6d82.

Restored for reproducibility at the user's request. Historical peer mutation
and observation behavior are intentional here. RedisRaft uses cache.py's
current evaluator. Original files and the pre-reset working tree are archived
under results/pbft-paper-reset-20260918.
"""
import itertools
import operator as op
from ..models.predicates import Assertion, Predicate

'''
(root / 'src/analysis/pbft_paper.py').write_text(header + '\n\n'.join(parts) + '\n\n' + evaluator, encoding='utf-8')
save('restore-script.py', Path(__file__).read_bytes())
print(out)
