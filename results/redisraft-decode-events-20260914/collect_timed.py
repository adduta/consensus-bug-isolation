"""Bounded pilot: 30 minutes of fuzzing after TLC startup, then bounded cleanup."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import signal
import subprocess
import time
import urllib.request

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--name', required=True)
parser.add_argument('--seconds', type=int, default=1800)
parser.add_argument('--heap', default='6g', choices=['6g'])
args = parser.parse_args()
assert 0 < args.seconds <= 1800 and args.name.replace('-', '').isalnum()
out = Path('/output') / args.name
out.mkdir(exist_ok=False)
run = out / 'run'
run.mkdir()
server_args = ['java', '-Xms512m', '-Xmx'+args.heap, '-jar', 'dist/tla2tools_server.jar',
    '../tlc-controlled-with-benchmarks/tla-benchmarks/Raft/model/RAFT_5_3.tla',
    '-config', '../tlc-controlled-with-benchmarks/tla-benchmarks/Raft/model/RAFT_5_3.cfg',
    '-mapperparams', 'name=raft;abstract']
fuzz_args = ['/Fuzzing/redisraft-fuzzing/redisraft-fuzzing', 'compare', '--bench', 'tlc',
    '-e', '1000000', '--runs', '1', '-w', '4', '-n', '3', '-r', '5', '--horizon', '100',
    '-s', str(run), '--work-path', '/tmp/local-events-'+args.name]
config = dict(status='starting', seconds=args.seconds, heap=args.heap, schema=5,
    workers=4, nodes=3, requests=5, horizon=100, seed=None, repetitions=1,
    started_at=datetime.now(timezone.utc).isoformat(), platform=platform.platform(),
    script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    server_command=server_args, fuzzer_command=fuzz_args,
    stop_policy='SIGINT at budget; 45s cleanup grace; terminate owned process group if needed',
    build=json.loads(Path('/output/build/build.json').read_text()))
Path(out/'collector-source.py').write_bytes(Path(__file__).read_bytes())

def save():
    (out/'config.json').write_text(json.dumps(config, indent=2)+'\n')

def stop_group(process):
    if process is None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        process.wait(timeout=10)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()

save()
server = fuzzer = None
try:
    with (out/'tlc.log').open('w') as server_log, (run/'_run.log').open('w') as fuzz_log:
        server = subprocess.Popen(server_args, cwd='/Fuzzing/tlc-controlled',
            stdout=server_log, stderr=subprocess.STDOUT, start_new_session=True)
        startup_deadline = time.monotonic()+240
        while True:
            if server.poll() is not None:
                raise RuntimeError('TLC startup failed')
            try:
                with urllib.request.urlopen('http://127.0.0.1:2023/health', timeout=2) as response:
                    if response.status == 200:
                        break
            except OSError:
                pass
            if time.monotonic() >= startup_deadline:
                raise RuntimeError('TLC startup timed out')
            time.sleep(1)
        fuzzer = subprocess.Popen(fuzz_args, cwd='/Fuzzing/redisraft-fuzzing',
            stdout=fuzz_log, stderr=subprocess.STDOUT, start_new_session=True,
            env={**os.environ, 'REDISRAFT_RECEIPTS':'1'})
        started = time.monotonic()
        config.update(status='collecting', fuzzing_started_at=datetime.now(timezone.utc).isoformat())
        save()
        last = -1
        while fuzzer.poll() is None:
            elapsed = time.monotonic()-started
            if elapsed >= args.seconds:
                config.update(status='stopping_at_budget', stop_elapsed_seconds=elapsed,
                    stop_requested_at=datetime.now(timezone.utc).isoformat())
                save()
                fuzzer.send_signal(signal.SIGINT)
                try:
                    fuzzer.wait(timeout=45)
                    config['graceful_exit'] = True
                except subprocess.TimeoutExpired:
                    config['graceful_exit'] = False
                    stop_group(fuzzer)
                break
            minute = int(elapsed//60)
            if minute != last:
                last = minute
                count = len(list((run/'0').glob('tlc_*.receipts/manifest.json')))
                config.update(elapsed_seconds=elapsed, finalized_manifests=count)
                save()
                print(f'{minute} min: {count} finalized manifests', flush=True)
            if server.poll() is not None:
                raise RuntimeError('TLC exited during collection')
            time.sleep(min(2, max(.01, args.seconds-elapsed)))
        if 'stop_elapsed_seconds' not in config:
            raise RuntimeError(f'Fuzzer exited before time budget: {fuzzer.returncode}')
        config.update(status='collected_pending_validation', fuzzer_exit_code=fuzzer.returncode)
except BaseException as error:
    config.update(status='failed', error=repr(error))
    raise
finally:
    stop_group(fuzzer)
    stop_group(server)
    config.update(finished_at=datetime.now(timezone.utc).isoformat(),
        finalized_manifests=len(list((run/'0').glob('tlc_*.receipts/manifest.json'))))
    save()
