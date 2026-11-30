import re
import json
import os
from .base import ConsensusProtocol
from .pbft_identity import SemanticMessage, message_body_key

# ---- Message types ----
class PrePrepare(SemanticMessage):
    __slots__ = ['view_no', 'seq_no', 'digest', 'operation_first',
                 'operation_second', 'timestamp', 'replica_id', 'peers']

    def __init__(self, sender: int, msg: dict) -> None:
        self._body_key = message_body_key(msg)
        self.view_no          = msg.get('view-number', 0)
        self.seq_no           = msg.get('seq-number', 0)
        self.digest           = msg.get('digest', '')
        op                    = msg.get('operation', {})
        self.operation_first  = op.get('first', 0)
        self.operation_second = op.get('second', 0)
        self.timestamp        = msg.get('timestamp', 0)
        self.replica_id       = sender
        self.peers            = {sender}

    def __str__(self):
        return (f'PrePrepare(v={self.view_no}, s={self.seq_no}, '
                f'op=({self.operation_first},{self.operation_second}))')

class Prepare(SemanticMessage):
    __slots__ = ['view_no', 'seq_no', 'digest', 'replica_id', 'peers']

    def __init__(self, sender: int, msg: dict) -> None:
        self._body_key = message_body_key(msg)
        self.view_no    = msg.get('view-number', 0)
        self.seq_no     = msg.get('seq-number', 0)
        self.digest     = msg.get('digest', '')
        self.replica_id = msg.get('replica-id', sender)
        self.peers      = {sender}

    def __str__(self):
        return f'Prepare(v={self.view_no}, s={self.seq_no}, r={self.replica_id})'

class Commit(SemanticMessage):
    __slots__ = ['view_no', 'seq_no', 'digest', 'replica_id', 'peers']

    def __init__(self, sender: int, msg: dict) -> None:
        self._body_key = message_body_key(msg)
        self.view_no    = msg.get('view-number', 0)
        self.seq_no     = msg.get('seq-number', 0)
        self.digest     = msg.get('digest', '')
        self.replica_id = msg.get('replica-id', sender)
        self.peers      = {sender}

    def __str__(self):
        return f'Commit(v={self.view_no}, s={self.seq_no}, r={self.replica_id})'

class ViewChange(SemanticMessage):
    __slots__ = ['new_view_no', 'last_seq_no', 'replica_id', 'peers']

    def __init__(self, sender: int, msg: dict) -> None:
        self._body_key = message_body_key(msg)
        self.new_view_no = msg.get('new-view-number', 0)
        self.last_seq_no = msg.get('last-seq-number', 0)
        self.replica_id  = sender
        self.peers       = {sender}

    def __str__(self):
        return f'ViewChange(new_v={self.new_view_no}, last_s={self.last_seq_no})'

# ---- Replica-level commit (parsed from LOG-Replica-Commit lines) ----

class ReplicaCommit(SemanticMessage):
    """Represents a committed operation as logged by a replica."""
    __slots__ = ['view_no', 'seq_no', 'replica_id',
                 'operation_first', 'operation_second', 'timestamp', 'peers']

    def __init__(self, replica_id: int, view_no: int, seq_no: int,
                 op_first: int, op_second: int, timestamp: int, client_id: str | None = None) -> None:
        self._body_key = message_body_key({
            "view-number": view_no, "seq-number": seq_no,
            "operation": {"first": op_first, "second": op_second},
            "timestamp": timestamp, "client": client_id,
        })
        self.view_no          = view_no
        self.seq_no           = seq_no
        self.replica_id       = replica_id
        self.operation_first  = op_first
        self.operation_second = op_second
        self.timestamp        = timestamp
        self.peers            = {replica_id}

    def __str__(self):
        return (f'ReplicaCommit(v={self.view_no}, s={self.seq_no}, r={self.replica_id}, '
                f'op=({self.operation_first},{self.operation_second}))')

# ---- Parsing helpers ----

_SENT_RE    = re.compile(r'^Sent:\s+(\d+)\s+->\s+(\d+)\s+(\{.+\})\s+##\d+')
_DROPPED_RE = re.compile(r'^\s+-\s+Dropped:\s+(\d+)\s+->\s+(\d+)')
_MUTATED_RE = re.compile(r'^\s+-\s+Mutated:\s+(\d+)\s+->\s+(\d+)(\{.+\})\s+#\d+')
# Delivery callbacks can follow intervening PRED/local-event lines. Keep these
# separate from the historical mutation regex used by the unchanged labeller.
_DELIVERY_CALLBACK_RE = re.compile(
    r'^\s+-\s+(Dropped|Omitted|Mutated):\s+(\d+)\s+->\s+(\d+)'
    r'\s*(\{.*\})?(?:\s+#+(\d+))?\s*$'
)
_SEND_ROUND_RE = re.compile(r'\s+##(\d+)\s*$')
_VIOLATION_RE = re.compile(r'Violation of (\w+) at Replica:\s*(\d+).*viewNo:\s*(\d+).*seqNo:\s*(\d+)')
_REPLICA_COMMIT_RE = re.compile(
    r'^LOG-Replica-Commit:(\d+)\s+viewNo:\s*(\d+)\s+seqNo:\s*(\d+)\s+'
    r'request:.*operation=AddOp\{first=(-?\d+),\s*second=(-?\d+)\},\s*timestamp=(-?\d+)'
)

class NewView(SemanticMessage):
    __slots__ = ['new_view_no', 'num_vc_proofs', 'num_prepared_proofs', 'replica_id', 'peers']

    def __init__(self, sender: int, msg: dict) -> None:
        self._body_key = message_body_key(msg)
        self.new_view_no         = msg.get('new-view-number', 0)
        self.num_vc_proofs       = len(msg.get('view-change-proofs', []))
        self.num_prepared_proofs = len(msg.get('prepared-proofs', []))
        self.replica_id          = sender
        self.peers               = {sender}

    def __str__(self):
        return f'NewView(new_v={self.new_view_no}, vc={self.num_vc_proofs}, prep={self.num_prepared_proofs})'

_TYPE_CLASSES = {
    'PRE-PREPARE': PrePrepare,
    'PREPARE':     Prepare,
    'COMMIT':      Commit,
    'VIEW-CHANGE': ViewChange,
    'NEW-VIEW':    NewView,
}

def _parse_inboxes_from_log(text: str) -> dict[int, list]:
    """Parse a PBFT log into per-replica inboxes.

    Returns a dict mapping replica_id -> list of messages that replica received.
    Match fault callbacks within each send block by endpoints and, when logged,
    round. Dropped/omitted messages are excluded; delivered mutations replace
    the original body. Keep send-position ordering and local commit placement.
    A send without a loss callback is inferred delivered by this harness format;
    it is not an independent receipt acknowledgement.
    """
    lines = text.splitlines()
    # Replies also end a block, although they remain outside the mining grammar.
    boundaries = [i for i, line in enumerate(lines)
                  if line.startswith(('Sent:', 'Sent reply:'))] + [len(lines)]
    block_ends = dict(zip(boundaries, boundaries[1:]))

    inboxes: dict[int, list] = {}
    for i, line in enumerate(lines):
        m = _SENT_RE.match(line)
        if m:
            sender_str, receiver_str, json_str = m.groups()
            sender = int(sender_str)
            receiver = int(receiver_str)

            send_round = _SEND_ROUND_RE.search(line).group(1)
            lost = False
            for callback_line in lines[i + 1:block_ends[i]]:
                callback = _DELIVERY_CALLBACK_RE.match(callback_line)
                if not callback:
                    continue
                kind, source, destination, body, callback_round = callback.groups()
                if (int(source), int(destination)) != (sender, receiver):
                    continue
                if callback_round is not None and callback_round != send_round:
                    continue
                if kind in ('Dropped', 'Omitted'):
                    lost = True
                elif body is not None:
                    json_str = body
                else:
                    raise ValueError(f'Mutation has no message body after send at line {i + 1}')
            if lost:
                continue

            try:
                msg = json.loads(json_str)
            except json.JSONDecodeError:
                continue

            msg_type = msg.get('type', '')
            cls = _TYPE_CLASSES.get(msg_type)
            if not cls:
                continue

            inboxes.setdefault(receiver, []).append(cls(sender, msg))
            continue

        # LOG-Replica-Commit goes into the committing replica's inbox
        m = _REPLICA_COMMIT_RE.match(line)
        if m:
            replica_id = int(m.group(1))
            view_no, seq_no = int(m.group(2)), int(m.group(3))
            op_first, op_second, timestamp = int(m.group(4)), int(m.group(5)), int(m.group(6))
            inboxes.setdefault(replica_id, []).append(
                ReplicaCommit(replica_id, view_no, seq_no, op_first, op_second, timestamp,
                              client.group(1) if (client := re.search(r"clientId='([^']*)'", line)) else None)
            )

    return inboxes

def _parse_mutations_from_log(text: str) -> list[dict]:
    """Extract all mutated messages from a PBFT execution log."""

    mutations = []
    for line in text.splitlines():
        m = _MUTATED_RE.match(line)
        if not m:
            continue
        # The mutated JSON may be incomplete in the log; try best-effort parse
        try:
            msg = json.loads(m.group(3))
        except json.JSONDecodeError:
            print(f"Failed to parse JSON: {m.group(3)}")
            continue
        mutations.append(msg)
    return mutations

def _parse_violations_from_log(text: str) -> list[dict]:
    """Extract all violations from a PBFT execution log."""
    violations = []
    for line in text.splitlines():
        m = _VIOLATION_RE.search(line)
        if not m:
            continue
        vtype, replica, view_no, seq_no = m.groups()
        violations.append({
            'type': vtype, 'replica': int(replica),
            'view_no': int(view_no), 'seq_no': int(seq_no),
        })
    return violations

# ---- Protocol class ----

def _commit_effect_labels(text: str) -> set[str]:
    """Classify recorded effects independently of the message-mining parser.

    The first original (pre-injection) PRE-PREPARE for a client/timestamp is
    the request reference in this harness. Missing references cannot establish
    operation corruption. Only commits by designated nonfaulty replicas count.
    """
    faulty = None
    originals = {}
    commits = []
    for line in text.splitlines():
        if line.startswith('{'):
            try:
                config = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(config, dict) and 'byzantineReplicaId' in config:
                faulty = config['byzantineReplicaId']
        sent = _SENT_RE.match(line)
        if sent:
            try:
                message = json.loads(sent.group(3))
            except json.JSONDecodeError:
                continue
            if message.get('type') == 'PRE-PREPARE':
                operation = message.get('operation', {})
                if all(k in message for k in ('client', 'timestamp')) and all(
                    k in operation for k in ('first', 'second')
                ):
                    originals.setdefault(
                        (message['client'], message['timestamp']),
                        (operation['first'], operation['second']),
                    )
        commit = _REPLICA_COMMIT_RE.match(line)
        client = re.search(r"clientId='([^']*)'", line) if commit else None
        if commit and client:
            node, view, seq, first, second, timestamp = map(int, commit.groups())
            commits.append((node, seq, client.group(1), timestamp, first, second))

    # Without the configuration we cannot identify nonfaulty commit witnesses.
    if type(faulty) is not int or faulty not in range(PBFTProtocol.NUM_REPLICAS):
        return set()
    labels = set()
    slots = {}
    for node, seq, client, timestamp, first, second in commits:
        if node == faulty or node not in range(PBFTProtocol.NUM_REPLICAS):
            continue
        original = originals.get((client, timestamp))
        if original is not None and (first, second) != original:
            labels.add('Operation Corruption')
        request = (client, timestamp, first, second)
        witnesses = slots.setdefault(seq, set())
        if any(other != node and value != request for other, value in witnesses):
            labels.add('Split Brain')
        witnesses.add((node, request))
    return labels

def _view_change_effect_labels(text: str) -> set[str]:
    """Name observed outcomes, not faults inferred from injected mutations.

    Timeout after View Change: a designated nonfaulty replica emitted a
    positive-view VIEW-CHANGE before the recorded terminal timeout (or test
    duration with no Task completed). This does not prove failed view adoption,
    lack of commits, or a causal role for view change. Send position establishes
    recorded order only, not an independently measured distributed clock.

    Agreement Violation in Later View: the harness reports an agreement
    violation at a designated nonfaulty replica in view >= 1. This does not
    establish that the view-change mechanism caused the disagreement.
    """
    lines = text.splitlines()
    faulty = None
    for line in lines:
        if line.startswith('{'):
            try:
                config = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(config, dict) and 'byzantineReplicaId' in config:
                faulty = config['byzantineReplicaId']
    if type(faulty) is not int or faulty not in range(PBFTProtocol.NUM_REPLICAS):
        return set()

    terminal = next((i for i, line in enumerate(lines)
                     if line.startswith('Timer for Request Timeout')), None)
    if terminal is None and 'Task completed' not in text:
        terminal = next((i for i, line in enumerate(lines)
                         if line.startswith('Reached test duration')), None)
    labels = set()
    for i, line in enumerate(lines):
        if terminal is not None and i < terminal:
            sent = _SENT_RE.match(line)
            if sent and int(sent.group(1)) in range(PBFTProtocol.NUM_REPLICAS) and int(sent.group(1)) != faulty:
                try:
                    message = json.loads(sent.group(3))
                except json.JSONDecodeError:
                    continue
                view = message.get('new-view-number')
                if message.get('type') == 'VIEW-CHANGE' and type(view) is int and view > 0:
                    labels.add('Timeout after View Change')
        violation = _VIOLATION_RE.match(line)
        if violation:
            kind, node, view, _ = violation.groups()
            if (kind == 'AGREEMENT' and int(view) >= 1
                    and int(node) in range(PBFTProtocol.NUM_REPLICAS) and int(node) != faulty):
                labels.add('Agreement Violation in Later View')
    return labels


class PBFTProtocol(ConsensusProtocol):
    """PBFT consensus protocol adapter (ByzzFuzz test format)."""

    NUM_REPLICAS = 4
    # User-requested return to the version associated with the thesis table.
    PAPER_BASELINE = 'ba5b6d82'
    CACHE_VERSION = 'pbft-paper-ba5b6d82-delivery-v2-operands-v1-semantic-v1'
    LABEL_VERSION = 'observed-view-outcomes-v1'
    TIE_POLICY = 'lexical-predicate-v1'
    # Run-level context differs from the historical supplied-code baseline.
    # Per-node caches still contain the same observed/true states.
    CONTEXT_VERSION = 'observed-only-v1'

    @staticmethod
    def evaluate_messages(messages, predicates_by_type):
        from ..analysis.pbft_paper import evaluate_messages
        return evaluate_messages(messages, predicates_by_type)


    def __init__(self, scope: str | None = None, data_dir: str | None = None,
                 filter_vc: bool = False):
        # scope: None = all configs, 'ss' = only -ss configs, 'as' = only -as configs
        self.scope = scope
        self._data_dir = data_dir
        self._filter_vc = filter_vc
        self._cached_path: str | None = None
        self._cached_inboxes: dict[int, list] | None = None

    def _config_matches_scope(self, config: str) -> bool:
        if self.scope is None:
            return True
        if self.scope == 'ss':
            return config.endswith('-ss')
        if self.scope == 'as':
            return config.endswith('-as')
        return True

    def get_excluded_type_pairs(self) -> set[tuple[type, type]]:
        """Type pairs to exclude from predicate generation.

        Excluded:
        - ReplicaCommitâ†’ReplicaCommit: self-comparisons add noise
        """
        return {(ReplicaCommit, ReplicaCommit)}

    def get_fields(self) -> list[tuple[type, str, str]]:
        # AddOp's two operands share an integer value domain. Allow comparisons
        # between either position, without changing the generic predicate method.
        return [
            (PrePrepare, 'view_no',             'view_current'),
            (PrePrepare, 'seq_no',              'seqno'),
            (PrePrepare, 'operation_first',     'op'),
            (PrePrepare, 'operation_second',    'op'),
            (PrePrepare, 'timestamp',           'time'),
            (PrePrepare, 'peers',               set[int]),
            (Prepare,    'view_no',             'view_current'),
            (Prepare,    'seq_no',              'seqno'),
            (Prepare,    'peers',               set[int]),
            (Commit,     'view_no',             'view_current'),
            (Commit,     'seq_no',              'seqno'),
            (Commit,     'peers',               set[int]),
            (ViewChange, 'new_view_no',         'view_next'),
            (ViewChange, 'last_seq_no',         'seqno'),
            (ViewChange, 'peers',               set[int]),
            (NewView,    'new_view_no',         'view_next'),
            (NewView,    'num_vc_proofs',       'vc_proof_count'),
            (NewView,    'num_prepared_proofs', 'prep_proof_count'),
            (NewView,    'peers',               set[int]),
            (ReplicaCommit, 'view_no',          'view_current'),
            (ReplicaCommit, 'seq_no',           'seqno'),
            (ReplicaCommit, 'operation_first',  'op'),
            (ReplicaCommit, 'operation_second', 'op'),
            (ReplicaCommit, 'timestamp',        'time'),
            (ReplicaCommit, 'peers',            set[int]),
        ]

    def _ensure_inboxes(self, path: str) -> None:
        """Parse and cache per-replica inboxes for the given log file."""
        if self._cached_path != path:
            with open(path, 'r') as f:
                text = f.read()
            self._cached_inboxes = _parse_inboxes_from_log(text)
            self._cached_path = path

    def parse_log(self, path: str) -> list:
        self._ensure_inboxes(path)
        # Flat list for backward compat (used by classify_run helpers)
        all_msgs = []
        for msgs in self._cached_inboxes.values():
            all_msgs.extend(msgs)
        return all_msgs

    def get_num_nodes(self) -> int:
        return self.NUM_REPLICAS

    def filter_messages(self, messages: list, node_id: int) -> list:
        """Return the inbox for a specific replica."""
        if self._cached_inboxes is None:
            return messages
        return self._cached_inboxes.get(node_id, [])

    def is_successful(self, run_path: str) -> bool:
        with open(run_path, 'r') as f:
            text = f.read()
        if 'Violation of' in text:
            return False
        # A run that reached the test duration but then completed successfully
        # (after delivering pending messages) is NOT a failure.
        if 'Timer for Request Timeout' in text:
            return False
        if 'Reached test duration' in text and 'Task completed' not in text:
            return False
        return True

    _CONFIG_RE = re.compile(r'tests-D(\d+)-C(\d+)')

    def _config_has_partition(self, run_path: str) -> bool:
        m = self._CONFIG_RE.search(run_path.replace('\\', '/'))
        return bool(m and int(m.group(1)) > 0)

    def classify_run(self, run_path: str) -> set[str]:
        with open(run_path, 'r') as f:
            text = f.read()

        has_violation = 'Violation of' in text
        has_timer_timeout = 'Timer for Request Timeout' in text
        has_reached_no_complete = ('Reached test duration' in text
                                  and 'Task completed' not in text)
        is_failing = has_violation or has_timer_timeout or has_reached_no_complete

        if not is_failing:
            return set()

        groups = _commit_effect_labels(text)
        groups.update(_view_change_effect_labels(text))
        if not groups:
            groups.add('Unclassified Failure')
        return groups

    def get_bug_types(self) -> list[str]:
        return ['Operation Corruption', 'Timeout after View Change',
                'Agreement Violation in Later View', 'Unclassified Failure', 'Split Brain']

    def wrap_observations(self, pred: str, observed_nodes: set) -> dict[str, bool]:
        # The report builder calls this only when some replica observed the base
        # predicate. All tolerance variants share that run-level context.
        # Tolerance dimension: predicate true for the run if observed by > i replicas
        n = len(observed_nodes)
        return {f'"{pred}" > {i}': n > i for i in range(self.NUM_REPLICAS)}

    def filter_aggregation(self, aggregation: dict) -> dict:
        # Native max() keeps the first exact Importance tie. Lexical order makes
        # that choice independent of worker completion and generator ordering.
        return {key: aggregation[key] for key in sorted(aggregation)
                if not self._filter_vc or
                ('ViewChange' not in key and 'NewView' not in key)}

    def get_data_dir(self) -> str:
        return self._data_dir or 'out'

    def get_run_paths(self) -> list[str]:
        paths = []
        data_dir = self.get_data_dir()
        for config in sorted(os.listdir(data_dir)):
            config_dir = os.path.join(data_dir, config)
            if not os.path.isdir(config_dir):
                continue
            if not self._config_matches_scope(config):
                continue
            for f in sorted(os.listdir(config_dir)):
                if f.endswith('.txt') and '-predicates-cache-' not in f:
                    paths.append(os.path.join(config_dir, f))
        return paths

    def get_log_path(self, run_path: str, node_id: int) -> str:
        return run_path  # Each PBFT run is a single file

    def get_cache_path(self, run_path: str, node_id: int) -> str:
        stem = run_path[:-4]  # Strip .txt
        return f'{stem}-predicates-cache-{self.CACHE_VERSION}-{node_id}.txt.gz'

    def iter_run_configs(self):
        for config in sorted(os.listdir(self.get_data_dir())):
            config_dir = os.path.join(self.get_data_dir(), config)
            if not os.path.isdir(config_dir):
                continue
            if not self._config_matches_scope(config):
                continue
            match = re.search(r'tests-D(\d)-C(\d)(?:-(.*))?$', config)
            if match is None:
                continue
            d, c = match.group(1), match.group(2)
            scope = match.group(3) or ''
            run_paths = sorted([
                os.path.join(config_dir, f)
                for f in os.listdir(config_dir)
                if f.endswith('.txt') and '-predicates-cache-' not in f
            ])
            label = f'd={d} c={c} {scope}'.rstrip()
            yield label, run_paths

    # ---- Baseline (PRED-annotation) methods ----

    def parse_baseline_observations(self, run_path: str) -> tuple[bool, dict[str, bool], str] | None:
        with open(run_path, 'r') as f:
            text = f.read()

        has_violation = 'Violation of' in text
        has_timer_timeout = 'Timer for Request Timeout' in text
        has_reached_no_complete = ('Reached test duration' in text
                                  and 'Task completed' not in text)
        correct = not has_violation and not has_timer_timeout and not has_reached_no_complete

        observations: dict[str, bool] = {}

        for line in text.splitlines():
            if not line.startswith('PRED '):
                continue

            parts = line.strip().split()
            if len(parts) < 5:
                continue

            pred_id = parts[1] + ' ' + parts[2]

            # Skip test-harness predicates (PropertyChecker is the violation
            # oracle, not consensus logic â€” including it would be circular).
            if 'PropertyChecker' in pred_id:
                continue

            observation = parts[4] == '1'

            key_true = pred_id + ' is true'
            key_false = pred_id + ' is false'

            if key_true not in observations:
                observations[key_true] = observation
                observations[key_false] = not observation
            else:
                observations[key_true] = observation or observations[key_true]
                observations[key_false] = (not observation) or observations[key_false]

        run_name = run_path.replace("\\", "/")
        return (correct, observations, run_name)

    def get_baseline_data_dir(self) -> str:
        """Data directory containing PBFT logs with PRED annotations."""
        return 'out copy'

    def get_baseline_run_paths(self) -> list[str]:
        """Run paths from the 'out copy' directory containing PRED-instrumented logs."""
        data_dir = self.get_baseline_data_dir()
        paths = []
        for config in sorted(os.listdir(data_dir)):
            config_dir = os.path.join(data_dir, config)
            if not os.path.isdir(config_dir):
                continue
            if not self._config_matches_scope(config):
                continue
            for f in sorted(os.listdir(config_dir)):
                if f.endswith('.txt') and '-predicates-cache-' not in f:
                    paths.append(os.path.join(config_dir, f))
        return paths

    def iter_baseline_run_configs(self):
        """Yield (config_label, run_paths) pairs from the baseline data directory."""
        data_dir = self.get_baseline_data_dir()
        for config in sorted(os.listdir(data_dir)):
            config_dir = os.path.join(data_dir, config)
            if not os.path.isdir(config_dir):
                continue
            if not self._config_matches_scope(config):
                continue
            match = re.search(r'tests-D(\d)-C(\d)(?:-(.*))?$', config)
            if match is None:
                continue
            d, c = match.group(1), match.group(2)
            scope = match.group(3) or ''
            run_paths = sorted([
                os.path.join(config_dir, f)
                for f in os.listdir(config_dir)
                if f.endswith('.txt') and '-predicates-cache-' not in f
            ])
            label = f'd={d} c={c} {scope}'.rstrip()
            yield label, run_paths
