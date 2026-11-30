"""Run the authorized one-comparison cohort, then verify and score it offline."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import traceback

BASE = Path(__file__).resolve().parent
PREVIOUS = BASE.parent
ROOT = BASE.parents[2]
RAW = Path('C:/modelfuzz_artifact/results/local-events-integration-20260915/isolation_local_events_run_1/run')


def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    with (BASE/'pipeline-launch.lock').open('x') as stream:
        stream.write(str(os.getpid()))
    state = dict(status='running', pid=os.getpid(), started_at=now(),
                 total=24968, max_comparisons=1, workers=6, commands=[])

    def save():
        state['updated_at'] = now()
        temporary = BASE/'analysis-pipeline.tmp'
        temporary.write_text(json.dumps(state, indent=2)+'\n', encoding='utf-8')
        temporary.replace(BASE/'analysis-pipeline.json')

    env = os.environ.copy()
    env.update(PYTHONPATH=str(ROOT/'.venv/Lib/site-packages'), PYTHONIOENCODING='utf-8',
               GIT_CONFIG_COUNT='1', GIT_CONFIG_KEY_0='safe.directory',
               GIT_CONFIG_VALUE_0=ROOT.as_posix())

    def execute(name, arguments):
        command = [sys.executable, '-B', *map(str, arguments)]
        record = dict(name=name, command=command, started_at=now())
        state['stage'] = name
        state['commands'].append(record)
        save()
        output = BASE/(name+'.stdout.log')
        with output.open('x', encoding='utf-8') as stdout, (BASE/(name+'.stderr.log')).open('x', encoding='utf-8') as stderr:
            process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=stdout,
                                       stderr=stderr, creationflags=subprocess.CREATE_NO_WINDOW)
            record['pid'] = process.pid
            save()
            while process.poll() is None:
                if name == 'isolation':
                    matches = re.findall(r'(\d+)/(\d+) scenarios; (\d+) eligible; ([\d.]+)s',
                                         output.read_text(encoding='utf-8'))
                    if matches:
                        done, total, eligible, seconds = matches[-1]
                        state['progress'] = dict(completed=int(done), total=int(total),
                                                 eligible=int(eligible), reported_elapsed_seconds=float(seconds))
                save()
                time.sleep(15)
            record.update(exit_code=process.returncode, finished_at=now())
            save()
            if process.returncode:
                raise RuntimeError(f'{name} exited {process.returncode}; inspect saved stderr')

    save()
    try:
        benchmark = json.loads((PREVIOUS/'one-comparison-benchmark-20260916-2000/result-summary.json').read_text())
        assert benchmark['status'] == 'complete_verified'
        execute('isolation', [ROOT/'scripts/redisraft_isolation.py', '--data-dir', RAW,
            '--labels', PREVIOUS/'labels/scenarios.jsonl', '--out', BASE/'run',
            '--receiver', '--receipt-validation', PREVIOUS/'validation.json',
            '--local-events', 'read-decode', '--max-comparisons', '1', '--workers', '6',
            '--save-observations', '--observations-gzip', '--progress-every', '100'])
        execute('analysis', [PREVIOUS/'analyze_run.py', '--run', BASE/'run', '--out', BASE/'analysis'])
        result = json.loads((BASE/'analysis/results.json').read_text())
        verification = json.loads((BASE/'analysis/verification.json').read_text())
        assert verification['status'] == 'passed'
        with (BASE/'final-results.json').open('x', encoding='utf-8') as stream:
            json.dump(dict(status='verified_pending_interpretation', max_comparisons=1,
                workers=6, summary=result['summary'], partition=result['partition'],
                excluded_from_partition=result['excluded_from_partition'],
                top_predicates=result['selected'][:5], verification=verification,
                limitation='Restoration full run used two comparisons; comparison to it changes both vocabulary and comparison bound.'), stream, indent=2)
        state.update(status='complete', finished_at=now())
        save()
    except BaseException as error:
        state.update(status='failed', error=repr(error), traceback=traceback.format_exc(), failed_at=now())
        save()
        raise


if __name__ == '__main__':
    main()
