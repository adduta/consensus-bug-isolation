"""Run the existing label adapter on the collection-certified cohort only.

Only inventory selection changes; labelling rules and raw files are unchanged.
The adapted adapter source and exact exclusions are saved for reproducibility.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'redisraft/full-25000-20260910'
OUT = Path(__file__).resolve().parent
validation_raw = (DATA / 'validation.json').read_bytes()
validation = json.loads(validation_raw)
valid = set(map(int, validation['receipt_sha256']))
failed = {row['iteration'] for row in validation['measurement_failures']}
statuses = {int(p.name[4:-12]) for p in (DATA/'run/0').glob('tlc_*.status.json')}
traces = {int(p.stem[4:]) for p in (DATA/'run/tlc_traces').glob('tlc_*.json')}
assert len(statuses) == 25000 and len(valid) == 24534
assert failed == traces - valid and not valid - statuses
excluded = [{'iteration': i, 'reason': 'receiver_logging_failure' if i in failed
             else 'startup_missing_model_trace'} for i in sorted(statuses-valid)]
with (OUT/'exclusions.json').open('x', encoding='utf-8') as stream:
    json.dump({'validation_sha256': hashlib.sha256(validation_raw).hexdigest(),
               'total': len(statuses), 'eligible': len(valid), 'excluded': excluded}, stream, indent=2)
adapter = ROOT/'scripts/label_redisraft_directory.py'
source = adapter.read_text(encoding='utf-8')
old = "statuses = sorted((source / '0').glob('tlc_*.status.json'))"
new = "statuses = sorted(p for p in (source / '0').glob('tlc_*.status.json') if int(p.name[4:-12]) in VALID_IDS)"
assert source.count(old) == 1
source = source.replace(old, new)
old = 'if actual != ids:'
assert source.count(old) == 1
source = source.replace(old, 'if actual & VALID_IDS != ids:')
adapted = OUT/'label_adapter_snapshot.py'
with adapted.open('x', encoding='utf-8') as stream:
    stream.write(source)
sys.path.insert(0, str(ROOT/'scripts'))
sys.argv = [str(adapted), '--input', str(DATA/'run'), '--out', str(OUT/'labels'),
            '--expected-count', str(len(valid)), '--run-id', '0']
exec(compile(source, str(adapted), 'exec'),
     {'__name__': '__main__', '__file__': str(adapted), 'VALID_IDS': valid})
