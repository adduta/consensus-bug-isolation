"""Compare completed states/witnesses with the retained original evaluator run."""
import gzip
import hashlib
import json
import zlib
from pathlib import Path

original = Path('results/xrpl-new-full-20261027/run')
current = Path('results/xrpl-new-full-20261027-fast/run')


def completed_prefix(path):
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS)
    text = decoder.decompress(path.read_bytes()).decode('utf-8')
    return [json.loads(line) for line in text.rsplit('\n', 1)[0].splitlines()]


prior = completed_prefix(original / 'states.jsonl.gz')
actual = completed_prefix(current / 'states.jsonl.gz')
assert len(prior) >= 9 and len(actual) >= 9
checks = []
for before, after in zip(prior[:9], actual[:9]):
    assert before == after
    name = f"witness-candidates-{after['evidence_key']}.json.gz"
    old_witness = gzip.decompress((original / name).read_bytes())
    new_witness = gzip.decompress((current / name).read_bytes())
    assert old_witness == new_witness
    checks.append(dict(id=after['id'], states_equal=True, earliest_witnesses_equal=True,
                       witness_sha256=hashlib.sha256(new_witness).hexdigest()))
receipt = dict(all_equal=True, cases=checks)
target = current.parent / 'first-nine-reference-comparison.json'
target.write_text(json.dumps(receipt, indent=2) + '\n')
print('Nine real cases have identical states and earliest witnesses.')
