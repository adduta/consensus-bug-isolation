"""Record the fixed design and source versions before looking at pilot results."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]
sys.path.insert(0, str(ROOT))
from local_v5 import LocalNetworkProtocol, LocalAugmentedProtocol
from src.analysis.redisraft_grammar import SchedulerGrammar


def git(*args):
    return subprocess.check_output(['git','-c','safe.directory='+ROOT.as_posix(),*args],cwd=ROOT,text=True).strip()


record=dict(created_at=datetime.now(timezone.utc).isoformat(),budget_seconds=1200,
    container='rr-decode-events-20260914-b',commit=git('rev-parse','HEAD'),branch=git('branch','--show-current'),
    dirty=bool(git('status','--porcelain','--untracked-files=no')),
    comparison='network+original restoration versus network+original restoration+restore results+disk read/decode',
    max_comparisons=2,ranking_changed=False,labels_used_for_selection=False,
    features={name:len(SchedulerGrammar(2,cls()).names) for name,cls in
              [('control',LocalNetworkProtocol),('extended',LocalAugmentedProtocol)]},
    sources={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in
        [BASE/'instrument.py',BASE/'local_v5.py',BASE/'run_local_capture.py',BASE/'prepare_pilot.py',BASE/'collect_timed.py',
         ROOT/'src/analysis/fault_localization.py',ROOT/'scripts/label_redisraft.py']},
    verification=dict(reader_tests=10,reader_tests_passed=True,mixed_collector_test_passed=True,
        concurrent_transport_sigkill_test_passed=True),
    categorical_fields=dict(context='op: 0 other, 1 restoration, 2 application',
        read_outcome='op_second: -1 attempted, 0 returned NULL, 1 returned entry',
        restoration_outcome='action: actual raft_restore_log return code; 0 normal completion'),
    observation_limits=['Read events cover disk-backed LogGet, not cache hits.',
        'Decode events wrap pageReadEntry for active main log pages; CRC validation outside this routine is not represented as decode success.',
        'Logging requires initialized collector and Raft context; early startup before initialization is unobserved.',
        'Call IDs are validation metadata and are excluded from predicate fields.',
        'Return status is an observation, not proof of root cause; missing returns are not absence predicates.'])
with (BASE/'experiment.json').open('x') as stream:
    json.dump(record,stream,indent=2)
print(record['features'])
