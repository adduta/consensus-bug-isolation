"""Read-only inventory of extracted XRPL recordings (never extracts archives)."""
import csv
import hashlib
import json
import os
import re
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath

import yaml

ACTION_COLUMNS = {'timestamp', 'action', 'send_amount', 'from_node_id',
                  'to_node_id', 'message_type', 'packet_data',
                  'possibly_mutated_packet_data'}


def long_path(path):
    path = Path(path).absolute()
    if os.name == 'nt' and not str(path).startswith('\\\\?\\'):
        return Path('\\\\?\\' + str(path))
    return path


def sha256(path):
    digest = hashlib.sha256()
    with long_path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def read_json(path):
    return json.loads(long_path(path).read_text(encoding='utf-8-sig'))


def safe_relative(value):
    path = PurePosixPath(value)
    if not value or path.is_absolute() or '..' in path.parts or '\\' in value or ':' in value:
        raise ValueError('Unsafe index path')
    return path


def trust_evidence(path, limit=2000):
    """Bounded startup scan; retain only public trust counters and own public key.

    Absence of a matching record is unknown, never evidence of an empty UNL.
    """
    patterns = {
        'own_key': r'Added own master key (\S+)',
        'configured_entries': r'Loaded (\d+) entries',
        'trusted_set': r'Using quorum of (\d+) for new set of (\d+) trusted validators',
    }
    evidence = {}
    digest = hashlib.sha256()
    scanned = 0
    with path.open(encoding='utf-8', errors='replace') as stream:
        for line_no, line in enumerate(stream, 1):
            if line_no > limit:
                break
            scanned = line_no
            digest.update(line.encode('utf-8'))
            if 'ValidatorList:' not in line:
                continue
            for name, pattern in patterns.items():
                match = re.search(pattern, line)
                if match:
                    evidence[name] = dict(line=line_no, values=list(match.groups()))
            if 'trusted_set' in evidence:
                break
    evidence['scan'] = dict(lines=scanned, normalized_utf8_sha256=digest.hexdigest(), limit=limit)
    return evidence


def inventory(roots, index_path):
    """Join one supplied global index to physically present cases across parts.

    A candidate disposition is provisional until decoding and policy gates pass.
    Metadata errors are recorded per case, without exposing node_info secrets.
    """
    indexes = defaultdict(list)
    with long_path(index_path).open(newline='', encoding='utf-8-sig') as stream:
        for row_no, row in enumerate(csv.DictReader(stream), 2):
            safe_relative(row['path'])
            indexes[row['path']].append(dict(row, index_row=row_no))
    cases, seen_roots, parts = [], set(), set()
    for root_config in roots:
        part, root = root_config['part'], long_path(root_config['path'])
        if str(root) in seen_roots or part in parts:
            raise ValueError('Repeated input root or source part')
        if not root.is_dir():
            raise ValueError(f'Missing input root: {part}')
        seen_roots.add(str(root))
        parts.add(part)
        # Discover directories independently of index and network_input presence.
        for directory, dirs, _ in os.walk(root):
            dirs.sort()
            case = Path(directory)
            if not re.fullmatch(r'G\d+T\d+', case.name):
                continue
            dirs[:] = []
            relative = case.relative_to(root).as_posix()
            matches = indexes.get(relative, [])
            row = matches[0] if matches else {}
            record = dict(id=row.get('run_id'), source_part=part, path=relative,
                          index=dict(row), outcome=row.get('outcome'),
                          violation_type=row.get('violation_type'),
                          label_source=row.get('label_source'),
                          image=next((p for p in case.parts if p.startswith('xrpld')), None),
                          files=[], iterations=[], missing=[], conflicts=[],
                          incomplete=[], metadata_hashes={}, trust_evidence={}, public_identities={})
            cases.append(record)
            if len(matches) != 1:
                record['conflicts'].append(f'index_matches:{len(matches)}')
            for p in sorted(case.rglob('*')):
                if p.is_file():
                    record['files'].append(dict(path=p.relative_to(case).as_posix(), bytes=p.stat().st_size))
            for name in ('network_input.yaml', 'aggregated_spec_check_log.json', 'spec_check_log.csv', 'error.log'):
                p = case / name
                if not p.is_file():
                    record['missing'].append(name)
                else:
                    record['metadata_hashes'][name] = sha256(p)
            try:
                network = yaml.safe_load((case / 'network_input.yaml').read_text())
                record['network'] = {key: network.get(key) for key in
                                     ('number_of_nodes', 'unl_partition', 'network_partition', 'byzz_nodes')}
                count = network['number_of_nodes']
                if type(count) is not int or count < 1:
                    raise ValueError('node count')
                unl = network.get('unl_partition')
                if unl != [] and (not isinstance(unl, list) or len(unl) != count or any(
                        not isinstance(group, list) or len(group) != len(set(group)) or
                        any(type(node) is not int or not 0 <= node < count for node in group)
                        for group in unl)):
                    record['conflicts'].append('invalid_unl_configuration')
            except (OSError, ValueError, TypeError, KeyError, yaml.YAMLError):
                record['incomplete'].append('unreadable_network_configuration')
            iterations = sorted(p for p in case.glob('iteration-*') if p.is_dir())
            record['iterations'] = [p.name for p in iterations]
            if not iterations:
                record['missing'].append('iteration-*')
            for iteration in iterations:
                number = iteration.name.removeprefix('iteration-')
                for kind in ('action', 'node_info'):
                    p = iteration / f'{kind}-{number}.csv'
                    rel = p.relative_to(case).as_posix()
                    if not p.is_file():
                        record['missing'].append(rel)
                        continue
                    with p.open(newline='', encoding='utf-8-sig') as stream:
                        reader = csv.DictReader(stream)
                        columns = set(reader.fieldnames or [])
                        required = ACTION_COLUMNS if kind == 'action' else {'node_id', 'public_key'}
                        if not required <= columns:
                            record['incomplete'].append(f'{rel}:missing_columns')
                        if next(reader, None) is None:
                            record['incomplete'].append(f'{rel}:empty')
                    if kind == 'node_info':
                        record['metadata_hashes'][rel] = sha256(p)
                evidence = {}
                for log in sorted((iteration / 'validator_logs').glob('*_validator_*_log.txt')):
                    evidence[log.name] = trust_evidence(log)
                record['trust_evidence'][iteration.name] = evidence
                try:
                    from .xrpl_new_codec import public_key
                    with (iteration / f'node_info-{number}.csv').open(newline='', encoding='utf-8-sig') as stream:
                        public = [(int(r['node_id']), public_key(r['public_key']).hex()) for r in csv.DictReader(stream)]
                    count = record['network']['number_of_nodes']
                    if set(n for n, _ in public) != set(range(count)) or len(public) != count or len({k for _,k in public}) != count:
                        raise ValueError('duplicate_or_incomplete_identity')
                    mapping = {key:node for node,key in public}
                    record['public_identities'][iteration.name] = mapping
                    verified_nodes = set()
                    for name, entry in evidence.items():
                        match = re.search(r'_validator_(\d+)_log.txt$', name)
                        node = int(match[1])
                        key = public_key(entry.get('own_key', {}).get('values', [''])[0]).hex()
                        unl = record['network']['unl_partition']
                        group = set(unl[node]) if unl else set(range(count))
                        if (mapping.get(key) != node or node in verified_nodes or
                                int(entry['trusted_set']['values'][1]) != len(group) or
                                int(entry['configured_entries']['values'][0]) != len(group - {node})):
                            raise ValueError('trust_identity_conflict')
                        verified_nodes.add(node)
                    if verified_nodes != set(range(count)):
                        raise ValueError('incomplete_trust_evidence')
                except (OSError, ValueError, TypeError, KeyError, IndexError, AttributeError):
                    record['conflicts'].append('public_identity_or_trust_evidence_conflict')
            try:
                spec = read_json(case / 'aggregated_spec_check_log.json')
                record['specification'] = spec
                if spec.get('total_iterations') != len(iterations):
                    record['conflicts'].append('specification_iteration_count')
                outcome = row.get('outcome')
                expected = {'violation': 'true', 'ok': 'false', 'invalid': ''}.get(outcome)
                if expected is None or row.get('is_violation', '').lower() != expected:
                    record['conflicts'].append('index_outcome_boolean')
                if outcome == 'ok' and (spec.get('correct_runs') != len(iterations) or any(
                        spec.get(k, 0) for k in ('failed_termination', 'failed_agreement',
                                               'failed_final_agreement', 'errors', 'timeout_before_startup'))):
                    record['conflicts'].append('ok_disagrees_with_specification')
                if outcome == 'violation' and not any(spec.get(k, 0) for k in
                        ('failed_termination', 'failed_agreement', 'failed_final_agreement')):
                    record['conflicts'].append('violation_without_specification_failure')
                with (case / 'spec_check_log.csv').open(newline='', encoding='utf-8-sig') as stream:
                    per_iteration = list(csv.DictReader(stream))
                record['specification_csv'] = per_iteration
                if len(per_iteration) != len(iterations):
                    record['conflicts'].append('specification_csv_iteration_count')
                checks = ('reached_goal_ledger', 'same_ledger_hashes', 'same_ledger_indexes', 'same_goal_ledger_hash')
                if outcome == 'ok' and any(r.get(k, '').lower() != 'true' for r in per_iteration for k in checks):
                    record['conflicts'].append('ok_disagrees_with_specification_csv')
                error_text = (case / 'error.log').read_text(errors='replace')
                # Preserve only known verdict markers, never arbitrary log contents.
                record['error_log_verdicts'] = [v for v in ('CORRECT RUN', 'FAILED RUN') if v in error_text]
                if outcome == 'ok' and 'FAILED RUN' in error_text or outcome == 'violation' and 'CORRECT RUN' in error_text:
                    record['conflicts'].append('index_disagrees_with_error_log')
            except (OSError, ValueError, TypeError):
                record['incomplete'].append('unreadable_specification')
            if row.get('outcome') == 'invalid':
                record['invalidity_reason'] = 'Supplied index: invalid; supplied scripts/README.md: interceptor panicked'
            record['disposition'] = ('indexed_invalid' if row.get('outcome') == 'invalid' else
                                     'conflict' if record['conflicts'] else
                                     'incomplete' if record['missing'] or record['incomplete'] else
                                     'candidate_pending_decode_and_policy')
    by_id = defaultdict(list)
    for case in cases:
        if case['id'] is not None:
            by_id[case['id']].append(case)
    duplicates = {key: [dict(source_part=c['source_part'], path=c['path']) for c in values]
                  for key, values in by_id.items() if len(values) > 1}
    for key in duplicates:
        for case in by_id[key]:
            case['conflicts'].append('duplicate_id')
            case['disposition'] = 'conflict'
    cases.sort(key=lambda c: (c['source_part'], c['path']))
    present = {c['path'] for c in cases}
    summary = dict(total=len(cases), outcomes=dict(Counter(c['outcome'] for c in cases)),
                   dispositions=dict(Counter(c['disposition'] for c in cases)),
                   by_part={part: dict(Counter(c['outcome'] for c in cases if c['source_part'] == part))
                            for part in sorted(parts)},
                   absent_index_paths=len(set(indexes) - present), duplicate_ids=duplicates,
                   conflicts=[dict(id=c['id'], source_part=c['source_part'], reasons=c['conflicts'])
                              for c in cases if c['conflicts']],
                   iteration_counts=dict(Counter(len(c['iterations']) for c in cases)),
                   topologies=dict(Counter(json.dumps(c.get('network'), sort_keys=True) for c in cases)),
                   index_sha256=sha256(index_path))
    return cases, summary
