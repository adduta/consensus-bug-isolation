import json
from pathlib import Path
import numpy as np
from scripts.redisraft_isolation import init_worker, evaluate_scenario
from scripts.run_redisraft_raw_ablation import observation_vectors, project_states
from src.analysis.ablation_redisraft import build_context, evaluate_streams
from src.protocols.redisraft_local_v5 import read_local_events, project_local_events

config = json.loads(Path('configs/redisraft-rq3-raw-ablation.json').read_bytes())
protocol, contexts = build_context(config)
names = contexts[config['full_view']]['names']
lookup = {name:i for i,name in enumerate(names)}
masks = {view:np.array([lookup[n] for n in ctx['names']],dtype=int) for view,ctx in contexts.items()}
hashes = json.loads(Path(config['receipt_validation_file']).read_bytes())['receipt_sha256']
rows = [r for r in map(json.loads,Path(config['labels_file']).open()) if r['iteration'] in (0,313)]
raw = Path(config['raw_data_dir']).resolve()
init_worker(1,None,True,'read-decode')
checks=[]
for row in rows:
    row['_receipt_hashes']=hashes[str(row['iteration'])]
    reasons,mapping=evaluate_scenario((raw,row))
    assert not reasons
    observed,true=observation_vectors(mapping,names)
    projected=project_states(observed,true,masks)
    streams=project_local_events(read_local_events(raw/'0'/f"tlc_{row['iteration']}.receipts",
        row['iteration'],row['_receipt_hashes']),'read-decode')
    for view,ctx in contexts.items():
        direct=evaluate_streams(protocol,ctx,streams)
        assert np.array_equal(projected[view][0],direct[0])
        assert np.array_equal(projected[view][1],direct[1])
        checks.append(dict(iteration=row['iteration'],view=view,observed_equal=True,true_equal=True))
result=dict(status='passed',scope='Fresh raw-worker projection versus separate native view evaluation on identical raw histories',checks=checks)
output=Path('results/redisraft-rq3-raw-20261025-full/run/raw-projection-check.json')
output.open('x').write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
