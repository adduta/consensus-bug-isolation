"""Schema-v4 input adapter around the unchanged native ISOLATION runner."""
import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import redisraft_isolation as runner
from src.protocols.redisraft_local_events import (
    LocalAugmentedProtocol, LocalNetworkProtocol, LogPersist, read_local_events,
)

MODE = os.environ.get('RR_LOCAL_MODE')
if MODE not in ('network', 'all'):
    raise ValueError('RR_LOCAL_MODE must be network or all')
class RestorationApplicationProtocol(LocalAugmentedProtocol):
    CACHE_VERSION = 'v4-network-restoration-application-v1'
    def get_fields(self):
        return [field for field in super().get_fields() if field[0] is not LogPersist]

runner.ReceiverProtocol = LocalNetworkProtocol if MODE == 'network' else RestorationApplicationProtocol

def reader(directory, iteration, hashes):
    streams = read_local_events(directory, iteration, hashes, include_local=MODE == 'all')
    return {key:[event for event in events if not isinstance(event,LogPersist)] for key,events in streams.items()}

runner.read_receipts = reader
original_save = runner.save

def save(path, value):
    if path.name == 'metadata.json':
        projection = 'network-only' if MODE == 'network' else 'network+restoration+application'
        value.update(representation='Schema-v4 shared network/local observation order; '+projection,
            local_event_projection=projection,
            receipt_boundary_caveat='Observation handoff order is not handler causality; exit does not imply success',
            adapter_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            adapter_source=str(Path(__file__).resolve()))
    return original_save(path, value)

runner.save = save

def main():
    if '--baseline' in sys.argv or '--receiver' not in sys.argv:
        raise ValueError('This adapter requires --receiver and no --baseline')
    out = Path(sys.argv[sys.argv.index('--out')+1])
    aggregate = runner.aggregate_predicate_observations
    stream = None
    indices = None

    def capture(reports, aggregation):
        nonlocal stream, indices
        if stream is None:
            stream = (out/'observations.jsonl').open('w', encoding='utf-8')
            names = json.loads((out/'predicates.json').read_text())
            indices = {name:i for i, name in enumerate(names)}
            (out/'adapter-source.py').write_bytes(Path(__file__).read_bytes())
        for report in reports:
            row = dict(name=report.name, successful=report.successful,
                true=sorted(indices[p] for p, value in report.observations.items() if value),
                observed=sorted(indices[p] for p in report.observations))
            stream.write(json.dumps(row, separators=(',', ':'))+'\n')
        return aggregate(reports, aggregation)

    runner.aggregate_predicate_observations = capture
    try:
        runner.main()
    finally:
        if stream is not None:
            stream.close()

if __name__ == '__main__':
    main()
