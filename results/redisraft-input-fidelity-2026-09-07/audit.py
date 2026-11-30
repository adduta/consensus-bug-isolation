"""Read-only, deterministic 200-scenario raw-message / TLC projection audit.

Run from repo root with .venv/Scripts/python.exe -B <this file>.
Reports JSON to stdout; does not modify inputs or the isolation pipeline.
"""
from collections import Counter
import json
from pathlib import Path


TYPES = {'append_entries_request': 'MsgApp', 'append_entries_response': 'MsgAppResp',
         'request_vote_request': 'MsgVote', 'request_vote_response': 'MsgVoteResp'}


def raw_signature(m):
    d, typ = m['data'], m['type']
    p = dict(term=d['term'], type=TYPES[typ], **{'from': m['from'], 'to': m['to']},
             log_term=0, index=0, commit=0, reject=False, entry_terms=[])
    if typ == 'append_entries_request':
        p.update(log_term=d['prev_log_term'], index=d['prev_log_idx'], commit=d['leader_commit'],
                 entry_terms=[e['term'] for e in d['entries'] if e.get('data') and 'term' in e])
    elif typ == 'append_entries_response':
        p.update(index=d['current_idx'], reject=d['success'] == 0)
    elif typ == 'request_vote_request':
        p.update(index=d['last_log_idx'], log_term=d['last_log_term'])
    else:
        p.update(reject=d['vote_granted'] == 0)
    return m['direction'], p


def event_signature(e):
    p = dict(e['Params'])
    p['entry_terms'] = [x['Term'] for x in p.pop('entries')]
    return ('send' if e['Name'] == 'SendMessage' else 'deliver'), p


def main():
    root = Path('redisraft/runs_2_5')
    counts, directions, events, fields, values = Counter(), Counter(), Counter(), {}, {}
    mismatches = []
    for run in (2, 5):
        for iteration in range(0, 25000, 250):
            raw = json.loads((root/f'run_{run}/0/tlc_{iteration}.messages.json').read_bytes())
            path = root/f'run_{run}/tlc_traces/tlc_{iteration}.json'
            counts['sampled_scenarios'] += 1
            if not path.exists():
                counts['missing_tlc'] += 1
                continue
            trace = json.loads(path.read_bytes())['event_trace']['Events']
            network = [e for e in trace if e['Name'] in ('SendMessage', 'DeliverMessage')]
            a, b = list(map(raw_signature, raw)), list(map(event_signature, network))
            if a == b:
                counts['matching_network_sequences_on_checked_fields'] += 1
            else:
                mismatches.append({'run': run, 'iteration': iteration, 'raw_count': len(a), 'tlc_count': len(b),
                                   'common_prefix_matches': a[:min(len(a), len(b))] == b[:min(len(a), len(b))]})
            directions.update(m['direction'] for m in raw)
            events.update(e['Name'] for e in trace)
            ids = Counter(m['id'] for m in raw if m['direction'] == 'deliver')
            counts['repeated_deliver_id_occurrences'] += sum(n - 1 for n in ids.values())
            counts['scenarios_with_repeated_deliver_ids'] += any(n > 1 for n in ids.values())
            attempts = Counter(json.dumps({k: m[k] for k in ('from', 'to', 'type', 'id', 'data')}, sort_keys=True)
                               for m in raw if m['direction'] == 'deliver')
            counts['repeated_identical_deliver_envelope_and_payload_occurrences'] += sum(n - 1 for n in attempts.values())
            for m in raw:
                fields.setdefault(m['type'], set()).update(m['data'])
                for key in ('prevote', 'vote_granted', 'success'):
                    if key in m['data']:
                        values.setdefault(key, Counter())[str(m['data'][key])] += 1
                if m['direction'] == 'deliver' and m['type'] == 'append_entries_request':
                    entries = m['data']['entries']
                    retained = [e for e in entries if e.get('data') and 'term' in e]
                    counts['append_entries_deliveries'] += 1
                    counts['append_entries_deliveries_with_dropped_entries'] += len(entries) != len(retained)
                    counts['dropped_entry_occurrences'] += len(entries) - len(retained)
    print(json.dumps(dict(counts=counts, directions=directions, event_names=events,
                         fields={k: sorted(v) for k, v in fields.items()}, values=values,
                         mismatches=mismatches,
                         caveat='Checks projected scalar fields and entry terms/order, not normalized entry Data IDs or receipt order.'), indent=2))


if __name__ == '__main__':
    main()
