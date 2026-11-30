"""Select illustrative close/far vectors, not a representative similarity study."""
import json
import itertools
from pathlib import Path

out = Path(__file__).resolve().parent
base = out.parent/'redisraft-representation-2026-09-06/two'
names = json.loads((out.parent/'redisraft-two-comparisons-2026-09-06/data/metadata.json').read_text())['grammar']
eligible = {}
with (base/'assignments.jsonl').open() as stream:
    for row in map(json.loads, stream):
        if row['campaign']=='run_2' and row['families']==['log_entry_read']:
            eligible[row['id']] = row['vector']
selected = sorted(eligible)[:200]
vectors = {}
with (base/'failure-vectors.jsonl').open() as stream:
    for row in map(json.loads, stream):
        if row['vector'] in {eligible[i] for i in selected}:
            vectors[row['vector']] = tuple(int.from_bytes(bytes.fromhex(row[field]),'little')
                for field in ('truth_bits_hex','observed_bits_hex'))
def distance(a,b):
    ta,oa = vectors[eligible[a]]; tb,ob = vectors[eligible[b]]
    return ((ta^tb)|(oa^ob)).bit_count()
pairs = [(distance(a,b),a,b) for a,b in itertools.combinations(selected,2) if eligible[a]!=eligible[b]]
result = dict(selection='First 200 lexicographically sorted exclusive log_entry_read failures in run_2; closest distinct and most different pair by ternary Hamming distance within that bounded set. Illustrative selection, not an estimate of overall similarity.', examples={})
for label, (_,a,b) in [('closest',min(pairs)),('most_different',max(pairs))]:
    ta,oa = vectors[eligible[a]]; tb,ob = vectors[eligible[b]]
    differences = []
    for i,name in enumerate(names):
        def state(t,o):
            return 'true' if t & (1<<i) else ('false' if o & (1<<i) else 'unobserved')
        sa,sb = state(ta,oa),state(tb,ob)
        if sa!=sb:
            differences.append(dict(predicate=name,a=sa,b=sb))
    result['examples'][label] = dict(a=a,b=b,different_answers=distance(a,b),
        equal_answers=len(names)-distance(a,b),both_unobserved=len(names)-(oa|ob).bit_count(),
        observed_in_either=(oa|ob).bit_count(),
        examples=sorted(differences,key=lambda r: (' AND ' in r['predicate'],len(r['predicate']),r['predicate']))[:15])
(out/'examples.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
