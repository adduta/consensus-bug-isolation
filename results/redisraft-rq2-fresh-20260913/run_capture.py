"""Run the unchanged current pipeline, saving its actual input observations."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts import redisraft_isolation as runner


def main():
    out = Path(sys.argv[sys.argv.index('--out') + 1])
    original = runner.aggregate_predicate_observations
    stream = None
    indices = None

    def capture(reports, aggregation):
        nonlocal stream, indices
        if stream is None:
            stream = (out / 'observations.jsonl').open('w', encoding='utf-8')
            names = json.loads((out / 'predicates.json').read_text(encoding='utf-8'))
            indices = {name: i for i, name in enumerate(names)}
        for report in reports:
            record = dict(name=report.name, successful=report.successful,
                          true=sorted(indices[p] for p, value in report.observations.items() if value))
            if '--baseline' not in sys.argv:
                record['observed'] = sorted(indices[p] for p in report.observations)
            else:
                record['observed'] = 'all'
            stream.write(json.dumps(record, separators=(',', ':')) + '\n')
        return original(reports, aggregation)

    runner.aggregate_predicate_observations = capture
    try:
        runner.main()
    finally:
        if stream is not None:
            stream.close()


if __name__ == '__main__':
    main()
