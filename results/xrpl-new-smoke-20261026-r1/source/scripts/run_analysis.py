#!/usr/bin/env python3
"""
Unified analysis entry point.

Usage:
    .venv/bin/python scripts/run_analysis.py --protocol xrpl
    .venv/bin/python scripts/run_analysis.py --protocol pbft
    .venv/bin/python scripts/run_analysis.py --protocol xrpl --baseline
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

def get_protocol(name: str, scope: str | None = None, data_dir: str | None = None,
                  filter_vc: bool = False):
    if name == 'xrpl':
        from src.protocols.xrpl import XRPLProtocol
        return XRPLProtocol()
    elif name == 'xrpl_new':
        from src.protocols.xrpl_new import XRPLNewProtocol
        return XRPLNewProtocol()
    elif name == 'pbft':
        from src.protocols.pbft import PBFTProtocol
        return PBFTProtocol(scope=scope, data_dir=data_dir, filter_vc=filter_vc)
    elif name == 'redisraft':
        from src.protocols.redisraft import RedisRaftProtocol
        return RedisRaftProtocol(data_dir=data_dir)
    else:
        print(f"Unknown protocol '{name}'. Choose from: xrpl, xrpl_new, pbft, redisraft", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description='Run the ISOLATION fault-localization algorithm.'
    )
    parser.add_argument(
        '--protocol', required=True, choices=['xrpl', 'xrpl_new', 'pbft', 'redisraft'],
        help='Consensus protocol to analyse.'
    )
    parser.add_argument(
        '--baseline', action='store_true',
        help='Use PRED-based baseline pipeline instead of message-based pipeline.'
    )
    parser.add_argument(
        '--scope', choices=['ss', 'as'], default=None,
        help='PBFT only: restrict to small-scope (ss) or all-scope (as) configs.'
    )
    parser.add_argument(
        '--data-dir', default=None,
        help='Override the default data directory (e.g. "out copy").'
    )
    parser.add_argument(
        '--filter-vc', action='store_true',
        help='PBFT only: exclude ViewChange/NewView predicates from isolation.'
    )
    parser.add_argument('--limit', type=int, default=None)
    parser.add_argument('--labels', help='RedisRaft labeller scenarios.jsonl inventory')
    parser.add_argument('--out', help='Fresh output directory for labelled RedisRaft isolation')
    parser.add_argument('--max-comparisons', type=int, choices=(1, 2), default=1)
    parser.add_argument('--workers', type=int, default=1, help='Labelled RedisRaft feature workers')
    parser.add_argument('--xrpl-new-config', help='xrpl_new independent runner configuration')
    parser.add_argument('--xrpl-new-inventory', help='xrpl_new retained inventory directory')
    args = parser.parse_args()

    if args.protocol == 'xrpl_new':
        if args.baseline or args.labels:
            parser.error('xrpl_new is a network-trace adapter without a PRED baseline')
        if not args.xrpl_new_config or not args.out:
            parser.error('xrpl_new requires --xrpl-new-config and --out')
        from scripts.xrpl_new_isolation import main as run_xrpl_new
        command = ['run', '--config', args.xrpl_new_config, '--out', args.out]
        if args.xrpl_new_inventory:
            command += ['--inventory', args.xrpl_new_inventory]
        run_xrpl_new(command)
        return

    if args.labels:
        if args.protocol != 'redisraft':
            parser.error('--labels currently supports RedisRaft')
        if not args.data_dir or not args.out:
            parser.error('--labels requires --data-dir and --out')
        from scripts.redisraft_isolation import run
        run(args.data_dir, args.labels, args.out, args.limit, args.max_comparisons, args.workers, args.baseline)
        return

    protocol = get_protocol(args.protocol, scope=args.scope, data_dir=args.data_dir,
                            filter_vc=args.filter_vc)

    if args.baseline and args.protocol == 'redisraft':
        if args.limit is None or args.limit < 1:
            parser.error('RedisRaft requires a positive --limit')
        protocol.select_cohort(protocol.get_run_paths()[:args.limit])
    if args.baseline:
        from scripts.baseline import run_baseline_analysis
        run_baseline_analysis(protocol=protocol)
    else:
        from scripts.main import run_message_based_analysis
        run_message_based_analysis(protocol=protocol, limit=args.limit)

if __name__ == '__main__':
    main()
