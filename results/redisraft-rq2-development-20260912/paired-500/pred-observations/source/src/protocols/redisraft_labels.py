"""Read the evidence-preserving labeller's scenario inventory without relabelling."""
import hashlib
import json
from pathlib import Path
import re


BUG_IDS = tuple(str(i) for i in range(1, 14))
CLASSIFICATIONS = {'paper_matched', 'partial_paper_match', 'unmatched_failure',
                   'diagnostic_only', 'execution_error', 'no_recorded_failure',
                   'unparsed_log_failure', 'status_redis_bug'}


class RedisRaftLabels:
    def __init__(self, path):
        self.path = Path(path).resolve()
        self.sha256 = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.rows = {}
        with self.path.open(encoding='utf-8') as stream:
            for line in stream:
                row = json.loads(line)
                key = row['run'], row['iteration']
                if key in self.rows:
                    raise ValueError(f'Duplicate label identity: {key}')
                if row['classification'] not in CLASSIFICATIONS:
                    raise ValueError(f'Unknown classification: {row["classification"]}')
                if any(type(b) is not int or not 1 <= b <= 13 for b in row['bug_ids']):
                    raise ValueError(f'Invalid Bug IDs: {key}')
                matched = row['classification'] in ('paper_matched', 'partial_paper_match')
                if bool(row['bug_ids']) != matched:
                    raise ValueError(f'Inconsistent classification and Bug IDs: {key}')
                self.rows[key] = row

    def for_path(self, path):
        path = Path(path)
        run = re.fullmatch(r'run_(\d+)', path.parent.name)
        iteration = re.fullmatch(r'iter_(\d+)', path.name)
        if not run or not iteration:
            raise ValueError(f'Expected run_N/iter_N label identity: {path}')
        return self.rows[int(run[1]), int(iteration[1])]

    @staticmethod
    def positives(row):
        return {str(b) for b in row['bug_ids']}

    @staticmethod
    def known(row):
        # Missing labels on partial/unmatched evidence are unknown, not negatives.
        if row['classification'] in ('paper_matched', 'no_recorded_failure'):
            return set(BUG_IDS)
        return RedisRaftLabels.positives(row)

    @staticmethod
    def successful(row):
        return row['classification'] == 'no_recorded_failure'

    @staticmethod
    def verify(row, kind, data):
        expected = row['files'].get(kind)
        if expected is None or hashlib.sha256(data).hexdigest() != expected['sha256']:
            raise ValueError(f'Label/source hash mismatch: run {row["run"]}, '
                             f'iteration {row["iteration"]}, {kind}')
