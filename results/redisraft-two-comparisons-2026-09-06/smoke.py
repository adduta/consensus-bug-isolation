import json
import time
from pathlib import Path
from scripts.redisraft_pilot import catalog, evaluate
from src.analysis.redisraft_grammar import SchedulerGrammar

root = Path(__file__).resolve().parent
single, double = SchedulerGrammar(1), SchedulerGrammar(2)
rows = []
for campaign in (0, 1, 2, 5):
    paths = sorted(Path(f'redisraft/results/audit-v2/samples/run_{campaign}').glob('iter_*/trace.json'))[:10]
    for path in paths:
        events = json.loads(path.read_bytes())['event_trace']['Events']
        start = time.perf_counter()
        true, observed = double.evaluate(events)
        seconds = time.perf_counter()-start
        original = evaluate(events, catalog())
        assert (true & set(single.names), observed & set(single.names)) == original
        assert single.evaluate(events) == original
        rows.append(dict(path=str(path), seconds=seconds, true=len(true), observed=len(observed),
            serialized_bytes=len(json.dumps(dict(true=sorted(double.names.index(n) for n in true),
                observed=sorted(double.names.index(n) for n in observed))))))
result = dict(single_predicates=len(single.names), double_predicates=len(double.names), samples=rows,
    sample_seconds=sum(r['seconds'] for r in rows),
    projected_feature_seconds=sum(r['seconds'] for r in rows)/len(rows)*97054,
    projected_feature_bytes=sum(r['serialized_bytes'] for r in rows)/len(rows)*97054,
    caution='First ten available audit samples per campaign; rough projection, not representative runtime measurement.')
(root/'smoke.json').write_text(json.dumps(result, indent=2))
print(json.dumps(result, indent=2))
