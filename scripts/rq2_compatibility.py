"""Check every selected raw event for fields used by the shared representation."""
import argparse
import collections
import json
import tarfile
from pathlib import Path

REQUIRED = {
    'MsgApp': ('from','to','term','index','log_term','commit','entries'),
    'MsgAppResp': ('from','to','term','index','reject'),
    'MsgVote': ('from','to','term','index','log_term'),
    'MsgVoteResp': ('from','to','term','reject'),
    'BecomeLeader': ('node','term'), 'Timeout': ('node',),
    'MembershipChange': ('node','action'), 'ClientRequest': ('leader','request'),
}


def errors(events):
    result = []
    for index, event in enumerate(events):
        params = event.get('Params') or {}
        kind = params.get('type') if event['Name']=='DeliverMessage' else event['Name']
        if kind not in REQUIRED:
            continue
        for field in REQUIRED[kind]:
            if field not in params:
                result.append((index, kind, field, 'missing'))
                continue
            value = params[field]
            valid = (value is None or isinstance(value, list)) if field=='entries' else (
                isinstance(value, str) if field=='action' else (
                isinstance(value, bool) if field=='reject' else type(value) is int))
            if not valid:
                result.append((index, kind, field, 'wrong_type'))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--data', type=Path, required=True)
    p.add_argument('--archives', type=Path, default=Path('redisraft'))
    p.add_argument('--out', type=Path, required=True)
    args = p.parse_args()
    if args.out.exists():
        raise ValueError('Output exists')
    rows = [r for r in map(json.loads, (args.data/'manifest.jsonl').open()) if r['primary_eligible']]
    summary = {}
    for run in (0,1,2,5):
        campaign = f'run_{run}'
        wanted = {r['available']['trace.json']['member']:r['id'] for r in rows if r['campaign']==campaign}
        checked = 0
        failed = []
        with tarfile.open(args.archives/f'{campaign}.tar.gz', 'r|gz') as tar:
            for member in tar:
                if member.name not in wanted:
                    continue
                events = json.loads(tar.extractfile(member).read())['event_trace']['Events']
                problems = errors(events)
                if problems:
                    failed.append(dict(id=wanted[member.name], problems=problems))
                checked += 1
        assert checked == len(wanted)
        summary[campaign] = dict(checked=checked, invalid=failed)
        print(campaign, checked, 'checked', len(failed), 'invalid', flush=True)
    args.out.write_text(json.dumps(summary, indent=2))
    if any(v['invalid'] for v in summary.values()):
        raise ValueError('Representation compatibility not established; review invalid rows')


if __name__ == '__main__':
    main()
