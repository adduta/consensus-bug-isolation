"""RedisRaft protocol adapter for the ModelFuzz dataset.

See `redisraft/protocol.md` for vocabulary, storage layout, and bug taxonomy.
"""

import hashlib
import json
import os
import re
from pathlib import Path
from .redisraft_evidence import VERSION, FAMILIES, parse_reports, feedback_errors, derive_outcome, digest

from .base import ConsensusProtocol


# ---- Message types ----
#
# Parsed occurrences retain their order and singleton source. Like XRPL/PBFT,
# network-message equality ignores the sender so the shared evaluator can gather
# distinct senders of identical bodies within each destination stream.


def _node_id(value) -> int:
    if isinstance(value, bool) or str(value) not in ('1', '2', '3'):
        raise ValueError(f'invalid RedisRaft node ID: {value!r}')
    return int(value) - 1



class _NetworkMessage:
    __slots__ = ['_body_key']

    def __init__(self, params):
        # PBFT's exact-body convention: exclude only outer routing metadata;
        # retain nested payloads, list order, and missing vs explicit defaults.
        self._body_key = json.dumps(
            {k: v for k, v in params.items() if k not in ('from', 'to')},
            sort_keys=True, separators=(',', ':'), allow_nan=False)

    def __eq__(self, other):
        return type(self) is type(other) and self._body_key == other._body_key

    def __hash__(self):
        return hash((type(self), self._body_key))


class AppendEntries(_NetworkMessage):
    __slots__ = ['from_', 'to', 'term', 'index', 'log_term',
                 'commit', 'entries_count', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        super().__init__(params)
        self.from_         = _node_id(params.get('from', 0))
        self.to            = _node_id(params.get('to', 0))
        self.term          = params.get('term', 0)
        self.index         = params.get('index', 0)
        self.log_term      = params.get('log_term', 0)
        self.commit        = params.get('commit', 0)
        self.entries_count = len(params.get('entries') or [])
        self.peers         = {self.from_}

    def __str__(self):
        return (f'AE({self.from_}->{self.to}, t={self.term}, i={self.index}, '
                f'lt={self.log_term}, c={self.commit}, n={self.entries_count})')


class AppendEntriesResp(_NetworkMessage):
    __slots__ = ['from_', 'to', 'term', 'index', 'reject', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        super().__init__(params)
        self.from_  = _node_id(params.get('from', 0))
        self.to     = _node_id(params.get('to', 0))
        self.term   = params.get('term', 0)
        self.index  = params.get('index', 0)
        self.reject = bool(params.get('reject', False))
        self.peers  = {self.from_}

    def __str__(self):
        return (f'AEResp({self.from_}->{self.to}, t={self.term}, '
                f'i={self.index}, rej={self.reject})')


class RequestVote(_NetworkMessage):
    __slots__ = ['from_', 'to', 'term', 'index', 'log_term', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        super().__init__(params)
        self.from_    = _node_id(params.get('from', 0))
        self.to       = _node_id(params.get('to', 0))
        self.term     = params.get('term', 0)
        self.index    = params.get('index', 0)
        self.log_term = params.get('log_term', 0)
        self.peers    = {self.from_}

    def __str__(self):
        return (f'RV({self.from_}->{self.to}, t={self.term}, '
                f'i={self.index}, lt={self.log_term})')


class RequestVoteResp(_NetworkMessage):
    __slots__ = ['from_', 'to', 'term', 'request_term', 'reject', 'peers',
                 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        super().__init__(params)
        self.from_  = _node_id(params.get('from', 0))
        self.to     = _node_id(params.get('to', 0))
        self.term   = params.get('term', 0)
        self.request_term = params.get('request_term', 0)
        self.reject = bool(params.get('reject', False))
        self.peers  = {self.from_}

    def __str__(self):
        return (f'RVResp({self.from_}->{self.to}, t={self.term}, '
                f'rt={self.request_term}, rej={self.reject})')


class BecomeLeader:
    __slots__ = ['node', 'term', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        self.node  = _node_id(params.get('node', 0))
        self.term  = params.get('term', 0)
        self.peers = {self.node}

    __eq__ = object.__eq__
    __hash__ = object.__hash__

    def __str__(self):
        return f'BecomeLeader(n={self.node}, t={self.term})'


class Timeout:
    __slots__ = ['node', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        self.node  = _node_id(params.get('node', 0))
        self.peers = {self.node}

    __eq__ = object.__eq__
    __hash__ = object.__hash__

    def __str__(self):
        return f'Timeout(n={self.node})'


class ClientRequest:
    __slots__ = ['leader', 'request', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        self.leader  = _node_id(params.get('leader', 0))
        self.request = params.get('request', 0)
        self.peers   = {self.leader}

    __eq__ = object.__eq__
    __hash__ = object.__hash__

    def __str__(self):
        return f'ClientRequest(leader={self.leader}, req={self.request})'


class MembershipChange:
    __slots__ = ['action', 'node', 'peers', 'event_index', 'event_name', 'raw_event']

    def __init__(self, params: dict) -> None:
        self.action = params.get('action', '')
        self.node   = _node_id(params.get('node', 0))
        self.peers  = {self.node}

    __eq__ = object.__eq__
    __hash__ = object.__hash__

    def __str__(self):
        return f'MembershipChange({self.action}, n={self.node})'


# ---- Event-trace parsing ----

_MSG_CLASSES = {
    'MsgApp':     AppendEntries,
    'MsgAppResp': AppendEntriesResp,
    'MsgVote':    RequestVote,
    'MsgVoteResp': RequestVoteResp,
}


def _parse_events(events: list) -> list:
    """Scheduler forwarding-attempt order, grouped by destination; NOT inbox order.

    Sends are retained only in the raw trace. Occurrences are not removed here;
    identical network bodies compare equal for receiver-local sender aggregation.
    Local events remain distinct singleton occurrences, not quorum messages.
    """
    messages = []
    for index, ev in enumerate(events or []):
        name = ev.get('Name', '')
        params = ev.get('Params') or {}
        cls = _MSG_CLASSES.get(params.get('type')) if name == 'DeliverMessage' else {
            'BecomeLeader': BecomeLeader, 'Timeout': Timeout,
            'ClientRequest': ClientRequest, 'MembershipChange': MembershipChange}.get(name)
        if cls is None:
            continue
        message = cls(params)
        message.peers = {message.from_} if name == 'DeliverMessage' else set(message.peers)
        message.event_index, message.event_name, message.raw_event = index, name, ev
        messages.append(message)
    return messages


# ---- TLA+ Repr parsing ----
#
# state_trace[k].Repr is a TLA+ record string like
#   "matchIndex = [[0,5,4], [0,0,0], [0,0,0]], log = [...], state = [...],
#    commitIndex = [3, 0, 0], currentTerm = [1, 0, 0], ..."
#
# We only need the currentTerm array for the term oracle in v1.
# Mirrors `redisraft-fuzzing/guider.go:parseTLCStateTrace`.

_CURRENT_TERM_RE = re.compile(r'currentTerm\s*=\s*\[([^\]]+)\]')


def _parse_current_term(repr_str: str) -> list[int] | None:
    """Extract the currentTerm per-node array from a TLA+ Repr string.

    Returns None if the field cannot be parsed (e.g. truncated Repr).
    """
    m = _CURRENT_TERM_RE.search(repr_str or '')
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(',')]
    try:
        return [int(p) for p in parts if p != '']
    except ValueError:
        return None


# ---- Term-update oracle (silent bugs 11 / 12 / 13) ----

def _term_oracle(events: list, state_trace: list, choices: list) -> set[str]:
    """Unavailable: TLC state is not RedisRaft implementation state."""
    raise NotImplementedError('Implementation term observations and processing acknowledgements are unavailable')


def _classify_crash(log_bytes: bytes) -> set[str]:
    return {r['family'] for r in parse_reports(log_bytes)}


# ---- Protocol class ----


class RedisRaftProtocol(ConsensusProtocol):
    """RedisRaft consensus protocol adapter (ModelFuzz dataset).

    Each `run_path` is an iter_<NNN> directory containing `status.json`,
    `trace.json`, and `log` (see scripts/extract_redisraft.py).
    """

    NUM_NODES = 3
    CACHE_VERSION = VERSION + '-scheduler-sender-thresholds-v3'
    predicate_thresholds = (1, 2, 3)

    BUG_TYPES = FAMILIES + ['incomplete_unknown', 'startup_infrastructure_failure']

    def __init__(self, data_dir: str | None = None):
        self.scope = self.CACHE_VERSION
        self._data_dir = data_dir
        self._cached_path: str | None = None
        self._cached_messages: list | None = None
        self._cached_status: dict | None = None
        self._cached_trace: dict | None = None

    # ---- Contract methods ----

    def get_num_nodes(self) -> int:
        return self.NUM_NODES

    def get_fields(self) -> list[tuple[type, str, str]]:
        return [
            (AppendEntries,     'peers',          set[int]),
            (AppendEntries,     'term',           'term'),
            (AppendEntries,     'index',          'log_index'),
            (AppendEntries,     'log_term',       'log_term'),
            (AppendEntries,     'commit',         'log_index'),
            (AppendEntries,     'entries_count',  'count'),

            (AppendEntriesResp, 'peers',          set[int]),
            (AppendEntriesResp, 'term',           'term'),
            (AppendEntriesResp, 'index',          'log_index'),
            (AppendEntriesResp, 'reject',         'reject'),

            (RequestVote,       'peers',          set[int]),
            (RequestVote,       'term',           'term'),
            (RequestVote,       'index',          'log_index'),
            (RequestVote,       'log_term',       'log_term'),

            (RequestVoteResp,   'peers',          set[int]),
            (RequestVoteResp,   'term',           'term'),
            (RequestVoteResp,   'reject',         'reject'),

            (BecomeLeader,      'node',           'rid'),
            (BecomeLeader,      'term',           'term'),

            (Timeout,           'node',           'rid'),

            (ClientRequest,     'leader',         'rid'),
            (ClientRequest,     'request',        'op'),

            (MembershipChange,  'action',         'action'),
            (MembershipChange,  'node',           'rid'),
        ]

    def parse_log(self, path: str) -> list:
        """Parse an iter_<NNN> directory into a flat message list.

        Reads fresh inputs so a modified extracted file cannot retain stale events.
        """
        run_path = self._iter_dir(path)
        self._load(run_path)
        return list(self._cached_messages or [])

    def filter_messages(self, messages: list, node_id: int) -> list:
        return [m for m in messages if (m.to if hasattr(m, 'to') else next(iter(m.peers))) == node_id]

    def outcome(self, run_path):
        path = Path(self._iter_dir(run_path))
        def read_json(name):
            try:
                return json.loads((path / name).read_bytes())
            except (OSError, ValueError):
                return None
        status, trace = read_json('status.json'), read_json('trace.json')
        log = (path / 'log').read_bytes() if (path / 'log').is_file() else b''
        expected = int(path.name[5:]) if path.name.startswith('iter_') and path.name[5:].isdigit() else None
        errors = feedback_errors(status, trace, expected)
        if not (path / 'messages.json').is_file():
            errors.append('missing_messages.json')
        result = derive_outcome(status if isinstance(status, dict) else {}, parse_reports(log), bool(log), errors)
        if path.parent.name == 'run_1' and int(path.name.removeprefix('iter_')) >= 22117:
            result['exclusions'].append('unverified_feedback_tail')
        if result['instrumentation']:
            result['exclusions'].append('instrumentation_episode')
        if result['outcome'] not in ('observed_target_crash', 'no_observed_target_failure'):
            result['exclusions'].append(result['outcome'])
        return result

    def is_successful(self, run_path: str) -> bool:
        return self.outcome(run_path)['outcome'] == 'no_observed_target_failure'

    def classify_run(self, run_path: str) -> set[str]:
        result = self.outcome(run_path)
        return set(result['families']) or (set() if result['outcome'] == 'no_observed_target_failure'
                                          else {result['outcome']})

    def select_cohort(self, paths):
        self.selected_paths = [p for p in paths if not self.outcome(p)['exclusions']]
        return self.selected_paths

    def get_baseline_run_paths(self):
        if not hasattr(self, 'selected_paths'):
            raise ValueError('RedisRaft baseline requires an explicit bounded cohort')
        return list(self.selected_paths)

    def cache_identity(self, paths):
        return digest({'version': self.CACHE_VERSION, 'adapter_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), 'evidence_sha256': hashlib.sha256(Path(__file__).with_name('redisraft_evidence.py').read_bytes()).hexdigest(), 'files': [
            (str(Path(p).resolve()), [(n, hashlib.sha256((Path(p)/n).read_bytes()).hexdigest())
             for n in ('status.json', 'trace.json', 'messages.json', 'log', 'provenance.json') if (Path(p)/n).is_file()])
            for p in paths]})[:20]

    def get_bug_types(self) -> list[str]:
        return list(self.BUG_TYPES)

    def wrap_observations(self, pred: str, observed_nodes: set) -> dict[str, bool]:
        if not observed_nodes <= set(range(self.NUM_NODES)):
            raise ValueError('RedisRaft observer IDs must be in 0..2')
        n = len(observed_nodes)
        return {f'"{pred}" > {i}': n > i for i in range(self.NUM_NODES)}

    def parse_baseline_observations(
        self, run_path: str
    ) -> tuple[bool, dict[str, bool], str] | None:
        from .redisraft_evidence import pred_features
        path = Path(self._iter_dir(run_path))
        manifest_path = path.parent / 'predicates.json'
        if not manifest_path.exists():
            raise ValueError('PRED manifest unavailable; extract it from the same archive')
        obj = json.loads(manifest_path.read_text())
        manifest = obj if isinstance(obj, list) else obj['predicates']
        features, unknown = pred_features((path / 'log').read_bytes(), manifest)
        if unknown:
            raise ValueError(f'PRED keys missing from manifest: {sorted(unknown)}')
        if not features or self.outcome(str(path))['exclusions']:
            return None
        observations = {f"PRED {p['kind']} {p['file']}:{p['line']}:{p['column']} {value}": False
                        for p in manifest for value in (0, 1)}
        observations.update({key: True for key in features})
        return self.is_successful(str(path)), observations, str(path).replace(chr(92), '/')

    # ---- Run discovery / path helpers ----

    def get_data_dir(self) -> str:
        return self._data_dir or 'data/redisraft'

    def get_run_paths(self) -> list[str]:
        paths = []
        root = self.get_data_dir()
        if not os.path.isdir(root):
            return paths
        for run_name in sorted(os.listdir(root)):
            run_dir = os.path.join(root, run_name)
            if not os.path.isdir(run_dir):
                continue
            for iter_name in sorted(os.listdir(run_dir)):
                iter_dir = os.path.join(run_dir, iter_name)
                if os.path.isdir(iter_dir) and iter_name.startswith('iter_'):
                    paths.append(iter_dir)
        return paths

    def iter_run_configs(self):
        root = self.get_data_dir()
        if not os.path.isdir(root):
            return
        for run_name in sorted(os.listdir(root)):
            run_dir = os.path.join(root, run_name)
            if not os.path.isdir(run_dir):
                continue
            iters = sorted(
                os.path.join(run_dir, d) for d in os.listdir(run_dir)
                if d.startswith('iter_') and os.path.isdir(os.path.join(run_dir, d))
            )
            if hasattr(self, 'selected_paths'):
                iters = [p for p in iters if p in self.selected_paths]
            yield run_name, iters

    def get_log_path(self, run_path: str, node_id: int) -> str:
        # The log is combined across nodes; the same path is returned for
        # every node_id. parse_log handles the per-node split via the
        # event_trace; filter_messages selects destination scheduling streams.
        return self._iter_dir(run_path)

    def get_cache_path(self, run_path: str, node_id: int) -> str:
        return os.path.join(self._iter_dir(run_path),
                            f'predicates-cache-{self.CACHE_VERSION}-{self.cache_identity([run_path])}-{node_id}.txt.gz')

    # ---- Internal helpers ----

    def _iter_dir(self, run_path: str) -> str:
        # Tolerate callers that hand us either the iter dir directly or
        # one of the files inside it (parse_log historically takes a file).
        if os.path.isdir(run_path):
            return run_path
        if os.path.basename(run_path) in ('status.json', 'trace.json', 'messages.json', 'log'):
            return os.path.dirname(run_path)
        return run_path

    def _load(self, run_path: str) -> None:
        status_path = os.path.join(run_path, 'status.json')
        trace_path  = os.path.join(run_path, 'trace.json')
        with open(status_path, 'r') as f:
            self._cached_status = json.load(f)
        with open(trace_path, 'r') as f:
            self._cached_trace = json.load(f)
        events = (self._cached_trace.get('event_trace') or {}).get('Events') or []
        self._cached_messages = _parse_events(events)
        self._cached_path = run_path
