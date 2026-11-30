import gzip
import json
import shutil
import sys
import time
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.xrpl_new_isolation import analyze_case, peak_memory_bytes, provenance, snapshot_sources, write_json
from src.protocols.xrpl_new import XRPLNewProtocol

config = json.loads(Path('configs/xrpl-new.json').read_text())
cases = [json.loads(line) for line in Path('results/xrpl-new-inventory-20261026-final/cohort.jsonl').read_text().splitlines()]
included = [c for c in cases if c['outcome'] != 'invalid']
case = included[4]
out = Path('results/xrpl-new-large-case-check-20261027')
out.mkdir(exist_ok=False)
write_json(out/'provenance.json', provenance(config))
snapshot_sources(out)
shutil.copyfile(__file__, out/'check.py')
started = time.perf_counter()
state = analyze_case(case, {r['part']:r['path'] for r in config['roots']},
    XRPLNewProtocol().catalog(3),7,config['policy'],out,'0004')
write_json(out/'state.json',state)
baseline = Path('results/xrpl-new-full-20261027/run')
# The running baseline flushes complete JSON lines. It may not yet have written
# the gzip footer; decompress only its available prefix, without inventing EOF.
decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
prefix = decoder.decompress((baseline/'states.jsonl.gz').read_bytes()).decode('utf-8')
prior = next(json.loads(line) for line in prefix.splitlines() if json.loads(line)['id'] == case['id'])
assert state == prior
name = 'witness-candidates-0004.json.gz'
assert gzip.decompress((baseline/name).read_bytes()) == gzip.decompress((out/name).read_bytes())
receipt = dict(case_id=case['id'],states_identical=True,earliest_witnesses_identical=True,
               elapsed_seconds=time.perf_counter()-started,peak_working_set_bytes=peak_memory_bytes())
write_json(out/'comparison.json',receipt)
print(json.dumps(receipt,indent=2))
