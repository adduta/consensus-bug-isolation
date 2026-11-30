"""Reproduce the established reduced-grammar RedisRaft experiment from archives."""
import datetime
import hashlib
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parent.parent
def git(*args):
    return subprocess.check_output(['git', *args], cwd=PROJECT, text=True).strip()

status = git('status', '--porcelain')
(ROOT / 'git-status-before.txt').write_text(status, encoding='utf-8')
meta = dict(started_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    git_commit=git('rev-parse', 'HEAD'), branch=git('branch', '--show-current'),
    git_dirty=bool(status), python=sys.version, executable=sys.executable,
    platform=platform.platform(), machine=platform.node(), processor=platform.processor(),
    scope='Fresh archive extraction; 3212 predicates with up to two same-pair comparisons; no new fuzzing',
    seeds=[20260905, 20260906, 20260907], steps=[])
steps = [
    ('tests', ['-m', 'pytest', 'tests/test_redisraft_grammar.py', 'tests/test_group_quality.py', 'tests/test_redisraft_protocol.py',
        'tests/test_run_analysis_cli.py', 'tests/test_cache_protocol.py', 'tests/test_predicates_generic.py', '-q']),
    ('features', ['-m', 'scripts.rq2_redisraft_features', '--max-comparisons', '2', '--out', str(ROOT/'data')]),
    ('compatibility', ['-m', 'scripts.rq2_compatibility', '--data', str(ROOT/'data'), '--out', str(ROOT/'compatibility.json')]),
    ('isolation', ['-m', 'scripts.rq2_evaluate', '--stream-features', '--data', str(ROOT/'data'), '--out', str(ROOT/'groups')]),
    ('verification', ['-m', 'scripts.rq2_verify', '--data', str(ROOT/'data'), '--results', str(ROOT/'groups')]),
    ('tables', ['-m', 'scripts.rq2_tables', '--results', str(ROOT/'groups'), '--out', str(ROOT/'tables')]),
    ('single-control', ['-m', 'scripts.rq2_evaluate', '--stream-features', '--data', 'results/redisraft-isolation-2026-09-06-fresh/data', '--out', str(ROOT/'single-control')]),
]
for name, args in steps:
    command = [sys.executable, *args]
    print('Starting', name, flush=True)
    started = time.perf_counter()
    with (ROOT/f'{name}.stdout.log').open('w', encoding='utf-8') as out, (ROOT/f'{name}.stderr.log').open('w', encoding='utf-8') as err:
        result = subprocess.run(command, cwd=PROJECT, stdout=out, stderr=err)
    meta['steps'].append(dict(name=name, command=command, exit_code=result.returncode,
        elapsed_seconds=time.perf_counter()-started))
    (ROOT/'run-metadata.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
    print('Finished', name, result.returncode, flush=True)
    if result.returncode:
        sys.exit(result.returncode)
meta['completed_at'] = datetime.datetime.now(datetime.timezone.utc).isoformat()
meta['status'] = 'completed'
(ROOT/'run-metadata.json').write_text(json.dumps(meta, indent=2), encoding='utf-8')
print('All steps completed', flush=True)
