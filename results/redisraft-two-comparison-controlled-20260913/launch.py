"""Launch one controlled run with exclusive logs and the frozen capture wrapper."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
parser = argparse.ArgumentParser()
parser.add_argument('--day', choices=('08','10'), required=True)
parser.add_argument('--output-root', type=Path, default=Path(__file__).resolve().parent)
args = parser.parse_args()
args.output_root = args.output_root.resolve()
args.output_root.mkdir(parents=True, exist_ok=True)
old = ROOT/f'results/redisraft-rq2-fresh-20260913/sep{args.day}-isolation'
previous = json.loads((old/'metadata.json').read_text())
for relative, digest in previous['source_sha256'].items():
    assert hashlib.sha256((ROOT/relative).read_bytes()).hexdigest() == digest, relative
destination = args.output_root/f'sep{args.day}-isolation'
assert not destination.exists(), 'Refusing to overwrite a previous run'
capture = ROOT/'results/redisraft-rq2-fresh-20260913/run_capture.py'
command = [sys.executable, '-B', str(capture), '--data-dir', previous['data_dir'],
           '--labels', previous['labels'], '--out', str(destination), '--receiver',
           '--receipt-validation', previous['receipt_validation'], '--workers', '3',
           '--max-comparisons', '2']
env = os.environ.copy()
env.update(PYTHONPATH=str(ROOT/'.venv/Lib/site-packages'), GIT_CONFIG_COUNT='1',
           GIT_CONFIG_KEY_0='safe.directory', GIT_CONFIG_VALUE_0=ROOT.as_posix())
metadata = dict(command=command, started_at=datetime.now(timezone.utc).isoformat(),
                status='running', capture_sha256=hashlib.sha256(capture.read_bytes()).hexdigest(),
                launcher_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                previous_metadata_sha256=hashlib.sha256((old/'metadata.json').read_bytes()).hexdigest())
record = args.output_root/f'sep{args.day}-launch.json'
with record.open('x') as stream:
    json.dump(metadata,stream,indent=2)
with Path(str(destination)+'.stdout.log').open('x') as stdout, Path(str(destination)+'.stderr.log').open('x') as stderr:
    code = subprocess.call(command, cwd=ROOT, env=env, stdout=stdout, stderr=stderr)
metadata.update(status='complete' if code==0 else 'failed', exit_code=code,
                completed_at=datetime.now(timezone.utc).isoformat())
record.write_text(json.dumps(metadata,indent=2)+'\n')
print(json.dumps(metadata),flush=True)
sys.exit(code)
