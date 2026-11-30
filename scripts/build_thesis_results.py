"""Regenerate thesis RQ1/RQ2 tables from the recorded, completed analyses.

No trace collection, predicate selection, or labelling is performed here.
Run without --write to validate source counts and metrics. With --write, update
only the Results sources and their result appendices in --thesis-dir.
"""
import argparse
import ast
import csv
import hashlib
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / 'results/redisraft-local-full-20260916-run1'
ISO = BASE / 'read-decode-one-comparison-20260916'
PRED = BASE / 'pred-comparison-20260916-full'
PB_LABELS = ['Operation Corruption', 'Split Brain', 'Timeout after View Change',
             'Agreement Violation in Later View', 'Unclassified Failure']
PB_CODES = dict(zip(PB_LABELS, ['OC', 'SB', 'TV', 'AV', 'UF']))
PB_SUPPORT = dict(zip(PB_LABELS, [45, 46, 366, 8, 0]))
RR_NAMES = {
    'model_fuzz_appendentries_deserialization_failure': 'Harness AppendEntries decoding',
    'model_fuzz_http_handler_lifecycle_failure': 'Harness HTTP handler',
    'model_fuzz_http_poll_memory_failure': 'Harness HTTP polling',
    'model_fuzz_message_id_registry_concurrency_failure': 'Harness message-ID registry',
    'model_fuzz_message_queue_mutex_corruption': 'Harness message-queue mutex',
    'process_heap_corruption_detected_by_allocator': 'Heap corruption',
    'redis_crash_report_memory_test_failure': 'Crash-report memory test',
    'redis_crash_report_thread_shutdown_failure': 'Crash-report thread shutdown',
    'redisraft_appendentries_log_file_write_failure': 'AppendEntries log write',
    'redisraft_appendentries_receive_log_entry_decode_failure': 'Receive decode',
    'redisraft_appendentries_send_log_entry_decode_failure': 'Send decode',
    'redisraft_apply_log_entry_decode_failure': 'Apply decode',
    'redisraft_flush_error_assertion': 'Flush-error assertion',
    'redisraft_info_log_entry_decode_failure': 'INFO callback decode',
    'redisraft_membership_node_allocation_failure': 'Membership allocation',
    'redisraft_missing_membership_node_on_apply': 'Missing member on apply',
    'redisraft_peer_connection_state_failure': 'Peer connection',
    'redisraft_persisted_log_entry_decode_failure_unknown_caller': 'Decode, unknown caller',
    'redisraft_post_restore_empty_log_index_failure': 'Empty log after restoration',
    'redisraft_requestvote_last_log_entry_decode_failure': 'RequestVote decode',
    'redisraft_restore_log_entry_decode_failure': 'Restore decode',
    'redisraft_restore_membership_reconstruction_failure': 'Restore membership',
}


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def metrics(tp, fp, fn, support):
    if support == 0:
        return dict(precision=None, recall=None, f1=None, f0_5=None)
    return dict(precision=tp / (tp + fp) if tp + fp else None,
                recall=tp / support, f1=2 * tp / (2 * tp + fp + fn),
                f0_5=1.25 * tp / (1.25 * tp + fp + .25 * fn))


def pbft_records():
    text = (ROOT / 'RESEARCH.md').read_text(encoding='utf-8')
    iso = text.split('#### Complete selected predicates: combined\n', 1)[1]
    iso = iso.split('#### Source fingerprints', 1)[0]
    pred = text.split('## 2026-09-28: Final corrected PBFT ISOLATION versus freshly replayed PRED', 1)[1]
    variants = {}
    for name, section, expected in [('B-I', iso, 19), ('B-P', pred, 7)]:
        records = []
        for line in section.splitlines():
            if not re.match(r'\| \d+ \| `', line):
                continue
            cells = [c.strip() for c in line.strip('|').split('|')]
            rank = int(cells[0])
            rec = dict(rank=rank, id=f'{name}{rank}', predicate=cells[1].strip('`'),
                       assigned_failures=int(cells[2]), all_failure_hits=int(cells[3]),
                       successful_true=int(cells[4]), remaining_false_failures=int(cells[5]),
                       successful_false=int(cells[6]), increase=float(cells[7]),
                       importance=float(cells[8]), counts=ast.literal_eval(cells[-1]))
            rec['scores'] = {}
            for label in PB_LABELS:
                tp = rec['counts'].get(label, 0)
                support = PB_SUPPORT[label]
                rec['scores'][label] = dict(TP=tp, FP=rec['assigned_failures']-tp,
                    FN=support-tp, support=support, unknown_selected=0,
                    **metrics(tp, rec['assigned_failures']-tp, support-tp, support))
            records.append(rec)
        assert len(records) == expected
        assert [r['rank'] for r in records] == list(range(1, expected+1))
        assert sum(r['assigned_failures'] for r in records) == 420
        assert {l: sum(r['counts'].get(l, 0) for r in records) for l in PB_LABELS} == PB_SUPPORT
        # Check the recomputed per-label metrics against every recorded table row.
        for line in section.splitlines():
            if not re.match(r'\| \d+ \| (Operation|Split|Timeout|Agreement)', line):
                continue
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) != 7:
                continue
            s = records[int(cells[0])-1]['scores'][cells[1]]
            assert s['TP'] == int(cells[2])
            for field, cell in zip(('precision','recall','f1','f0_5'), cells[3:]):
                assert abs(s[field]*100-float(cell.rstrip('%'))) <= .00501
        variants[name] = records
    return variants


def redisraft_records():
    data = read(ISO / 'analysis/results.json')
    comparison = read(PRED / 'analysis/comparison.json')['pred-site-observed']
    label_path = ISO / 'run/labels.jsonl'
    assert sha(label_path) == sha(PRED / 'pred-current/labels.jsonl')
    assert sha(ISO/'run/cohort.jsonl') == sha(PRED/'pred-current/cohort.jsonl')
    rows = [json.loads(line) for line in label_path.open(encoding='utf-8')]
    by_name = {f"run_{r['run']}/iter_{r['iteration']:05d}": r for r in rows}
    assert len(by_name) == 24968
    failures = {n for n,r in by_name.items() if r['failure_detected']}
    assert len(failures) == 2618
    complete = {n for n,r in by_name.items()
                if r['review_status'] in ('confirmed','supported','not_applicable')}
    positives = {label: {n for n,r in by_name.items() if label in r['root_cause_labels']}
                 for label in RR_NAMES}
    assert set().union(*(set(r['root_cause_labels']) for r in rows)) == set(RR_NAMES)
    variants = {}
    for name, selection, group_path, score_path in [
        ('R-I', data['selected'], ISO/'run/groups.json', ISO/'analysis/selected-scores.csv'),
        ('R-P', comparison['selected'], PRED/'pred-site-observed/groups.json',
         PRED/'analysis/selected-scores.csv')]:
        groups = read(group_path)
        saved = {(int(r['rank']),r['label']):r for r in csv.DictReader(score_path.open(encoding='utf-8'))
                 if r['axis']=='diagnosis' and r['scope']=='assigned_group'
                 and (name=='R-I' or r['variant']=='pred-site-observed')}
        assert len(saved) == len(groups)*len(RR_NAMES)
        assert len(groups) == len(selection) == (5 if name=='R-I' else 21)
        assigned = set()
        records = []
        for entry,group in zip(selection, groups):
            rec = dict(entry, id=f"{name}{entry['rank']}")
            members = set(group['members'])
            assert not members & assigned and members <= failures
            assigned |= members
            assert len(members) == rec['assigned_failures']
            rec['scores'] = {}
            for label in RR_NAMES:
                pos = positives[label]
                known = complete | pos
                tp = len(members & pos)
                fp = len((members & known)-pos)
                fn = len(pos-members)
                unknown = len(members-known)
                s = dict(TP=tp,FP=fp,FN=fn,support=len(pos),unknown_selected=unknown,
                         **metrics(tp,fp,fn,len(pos)))
                old = saved[entry['rank'],label]
                for key in ('TP','FP','FN','support','unknown_selected'):
                    assert s[key] == int(old[key]), (name,entry['rank'],label,key)
                for key in ('precision','recall','f1','f0_5'):
                    expected = float(old[key]) if old[key] else None
                    assert (s[key] is None and expected is None) or (
                        s[key] is not None and expected is not None and abs(s[key]-expected)<1e-12)
                rec['scores'][label] = s
            records.append(rec)
        assert assigned == failures
        variants[name] = records
    # The requested display rule is fixed using ISOLATION, and then shared by PRED.
    labels = [l for l in RR_NAMES if any(r['scores'][l]['TP'] for r in variants['R-I'])]
    assert len(labels) == 22
    return variants, labels


def check_native(records, failures):
    remaining = failures
    for r in records:
        ft, ff, st, sf = (r[k] for k in ('assigned_failures','remaining_false_failures',
                                        'successful_true','successful_false'))
        inc = ft/(ft+st) - (ft+ff)/(ft+ff+st+sf)
        imp = 0 if ft==1 or remaining==1 else 2/(1/inc+1/(math.log(ft)/math.log(remaining)))
        assert abs(inc-r['increase']) < 1e-9, r['id']
        assert abs(imp-r['importance']) < 1e-9, r['id']
        remaining -= ft
    assert remaining == 0


def tex(value):
    return ''.join({'_':r'\_', '&':r'\&', '%':r'\%', '#':r'\#', '$':r'\$',
                    '{':r'\{','}':r'\}'}.get(c,c) for c in str(value))


def pct(value):
    return '--' if value is None else f'{100*value:.2f}'


def best_label(record):
    return max(record['scores'], key=lambda label: record['scores'][label]['f1'] or 0)


def best_group(records, label):
    return max(records, key=lambda r:r['scores'][label]['f1'] or 0)


def predicate_tex(r):
    p = r['predicate']
    m = re.fullmatch(r'"Predicate\(at least (\d+) (\w+) -> (\w+) where (.*?)\)" > (\d+)',p)
    if m:
        k,left,right,assertions,t = m.groups()
        lines = [rf'\texttt{{at least {k} {left}}} $\rightarrow$ \texttt{{{right}}}']
        symbols = {'eq':'=', 'ne':r'\neq','gt':'>','lt':'<', 'issubset':r'\subseteq',
                   'issuperset':r'\supseteq','isdisjoint':r'\perp'}
        for assertion in assertions.split(', ') if assertions else []:
            l,op,rr = assertion.split()
            lines.append(rf'$\mathtt{{{tex(l)}}}_L {symbols[op]} \mathtt{{{tex(rr)}}}_R$')
        if not assertions:
            lines.append('no field comparisons')
        lines.append(rf'observers $>{t}$')
        return r'\newline '.join(lines)
    if p.startswith('PRED '):
        _,kind,source,value = p.split()
        source = source.removeprefix('redisraft/src/').replace('_',r'\_\allowbreak ')
        return rf'\texttt{{{kind}}} \texttt{{{source}}}\newline outcome = \texttt{{{str(value=="1").lower()}}}'
    kind,source,_,value = p.split()
    return rf'\texttt{{{kind} {tex(source)}}}\newline outcome = \texttt{{{value}}}'


def table(caption,label,columns,header,rows,note='',size=r'\footnotesize',stretch=None):
    return '\n'.join([r'\begin{table*}[p]',r'\centering',size,
        (rf'\renewcommand{{\arraystretch}}{{{stretch}}}' if stretch else ''),
        r'\setlength{\tabcolsep}{3pt}',rf'\caption{{{caption}}}',rf'\label{{{label}}}',
        r'\begin{threeparttable}',rf'\begin{{tabular}}{{{columns}}}',r'\toprule',
        header+r' \\',r'\midrule',*rows,r'\bottomrule',r'\end{tabular}',
        (r'\begin{tablenotes}\footnotesize\item[] '+note+r'\end{tablenotes}') if note else '',
        r'\end{threeparttable}',r'\end{table*}',''])


def summary_table(records,label,caption,rr=False,limit=5):
    rows=[]
    for r in records[:limit]:
        best=best_label(r);s=r['scores'][best]
        name=RR_NAMES[best] if rr else best
        known=s['TP']+s['FP']
        counts=f"{r['assigned_failures']} / {known}" if rr else str(r['assigned_failures'])
        rows.append(rf"\textbf{{{r['id']}}}\newline {predicate_tex(r)} & {counts} & {tex(name)} & "+
                    ' & '.join(pct(s[k]) for k in ('precision','recall','f1','f0_5'))+r' \\')
        if r!=records[:limit][-1]: rows.append(r'\midrule')
    return table(caption,label,r'p{0.35\textwidth} r p{0.18\textwidth} rrrr',
        r'\textbf{Predicate} & \textbf{'+('All / known' if rr else 'Assigned')+
        r'} & \textbf{Best label} & \textbf{Prec.} & \textbf{Recall} & $F_1$ & $F_{0.5}$',rows,
        'Ranks follow selection order. The displayed label has the greatest group '+r'$F_1$'+
        ' for that predicate; it is selected only for reporting. Scores are percentages.'+
        (' All / known gives all assigned failures and those with a known status for the displayed label.' if rr else ' Assigned counts newly assigned failing executions.'))


def pb_full_tables(records,limit=None,appendix=False):
    chosen=records[:limit] if limit else records
    blocks=[]
    for start in range(0,len(chosen),5):
        batch=chosen[start:start+5];rows=[]
        for r in batch:
            for i,label in enumerate(PB_LABELS):
                s=r['scores'][label]
                pred=(rf"\multirow[t]{{5}}{{0.38\textwidth}}{{\textbf{{{r['id']}}}\newline {predicate_tex(r)}}}" if i==0 else '')
                count=(rf"\multirow[t]{{5}}{{*}}{{{r['assigned_failures']}}}" if i==0 else '')
                rows.append(pred+' & '+count+f" & {PB_CODES[label]} & {s['TP']} & "+
                    ' & '.join(pct(s[k]) for k in ('precision','recall','f1','f0_5'))+r' \\')
            if r!=batch[-1]:rows.append(r'\midrule')
        method='ISOLATION' if records[0]['id'].startswith('B-I') else 'PRED'
        suffix='appendix' if appendix else 'full'
        blocks.append(table(f'PBFT {method}: all labels for ranks {batch[0]["rank"]}--{batch[-1]["rank"]}.',
            f'tab:{records[0]["id"][:3].lower()}-{suffix}-{start}',r'p{0.38\textwidth} rr r rrrr',
            r'\textbf{Predicate} & \textbf{Assigned} & \textbf{Label} & \textbf{TP} & \textbf{Prec.} & \textbf{Recall} & $F_1$ & $F_{0.5}$',rows,
            'OC: Operation Corruption; SB: Split Brain; TV: Timeout after View Change; AV: Agreement Violation in Later View; UF: Unclassified Failure. Labels overlap. UF has zero support and is not scored. Scores are percentages. '+
            r'$L$ and $R$ identify the earlier and later event; $\perp$ means disjoint sender sets.',stretch=1.3))
    return '\n'.join(blocks)


def rr_full_tables(records,labels,codes):
    blocks=[]
    block_count=math.ceil(len(records)/5)
    width,extra=divmod(len(records),block_count)
    starts=[]
    offset=0
    for i in range(block_count):
        size=width+(i<extra)
        starts.append((offset,size));offset+=size
    for start,size in starts:
        method='ISOLATION' if records[0]['id'].startswith('R-I') else 'PRED'
        # Split the old batches but retain their first labels for existing references.
        for offset in range(0,size,2):
            batch=records[start+offset:start+min(offset+2,size)]
            table_label=f'tab:{records[0]["id"][:3].lower()}-full-{start}'
            if offset:table_label+=f'-part-{offset//2+1}'
            ranks=' and '.join(str(r['rank']) for r in batch)
            caption=f'RedisRaft {method}: per-label scores for predicate'+('s ' if len(batch)>1 else ' ')+ranks+'.'
            columns=r'@{}>{\raggedright\arraybackslash}X'+r'@{\hspace{10pt}}'.join(['rrrrr']*len(batch))+r'@{}'
            rows=[r'\textbf{Label} & '+' & '.join(
                rf"\multicolumn{{5}}{{c}}{{\textbf{{Predicate {r['rank']}}}}}" for r in batch)+r' \\',
                ' '.join(rf'\cmidrule(lr){{{2+5*i}-{6+5*i}}}' for i in range(len(batch)))]
            headers=[r'\shortstack{\textbf{Prec.}\\(\%)}',r'\shortstack{\textbf{Recall}\\(\%)}',
                     r'\shortstack{$F_1$\\(\%)}',r'\shortstack{$F_{0.5}$\\(\%)}',
                     r'\shortstack{\textbf{Unknown}\\\textbf{cases}}']
            rows+=[' & '+' & '.join(headers*len(batch))+r' \\',r'\midrule']
            display_labels=[label for label in labels if any(
                pct(r['scores'][label][key])!='0.00'
                for r in batch for key in ('precision','recall','f1','f0_5'))]
            for index,label in enumerate(display_labels):
                cells=[]
                for r in batch:
                    s=r['scores'][label]
                    cells.extend(pct(s[k]) for k in ('precision','recall','f1','f0_5'))
                    cells.append(str(s['unknown_selected']))
                rows.append(codes[label]+' '+tex(RR_NAMES[label])+' & '+' & '.join(cells)+r' \\')
                if index<len(display_labels)-1:
                    rows.append(r'\addlinespace[1pt]')
            placement=r'\begin{table*}[!tbp]'
            stretch=r'\renewcommand{\arraystretch}{1.05}'
            blocks.append('\n'.join([placement,r'\centering',r'\small',
                r'\setlength{\tabcolsep}{2pt}',stretch,
                r'\caption{'+caption+'}',r'\label{'+table_label+'}',
                r'\begin{tabularx}{\textwidth}{'+columns+'}',r'\toprule',*rows,
                r'\bottomrule',r'\end{tabularx}',r'\end{table*}']))
    return '\n'.join(blocks)


def native_table(records,label,caption):
    rows=[]
    for r in records:
        allf=str(r['all_failure_hits']) if 'all_failure_hits' in r else '--'
        rows.append(f"{r['id']} & {r['assigned_failures']} & {allf} & {r['successful_true']} & {r['remaining_false_failures']} & {r['successful_false']} & {r['increase']:.9f} & {r['importance']:.9f}"+r' \\')
    return table(caption,label,'lrrrrrrr',
        r'\textbf{ID} & \textbf{Assigned} & \textbf{All F} & \textbf{S} & \textbf{FF} & \textbf{SF} & \textbf{Increase} & \textbf{Importance}',rows,
        'All F and S are matches across the full failing and successful corpus. FF and SF are observed-false counts at selection. Successful cases are never removed. Scores are evaluated at each selection step. '+
        ('All F is omitted here because this table uses the saved selection summaries.' if any('all_failure_hits' not in r for r in records) else ''))


def pb_comparison(variants):
    rows=[]
    for label in PB_LABELS[:-1]:
        for method in ['B-I','B-P']:
            r=best_group(variants[method],label);s=r['scores'][label]
            rows.append(f"{PB_CODES[label]} & {s['support']} & {r['id']} & {s['TP']}/{r['assigned_failures']} & "+
                        ' & '.join(pct(s[k]) for k in ('precision','recall','f1','f0_5'))+r' \\')
        if label!=PB_LABELS[-2]:rows.append(r'\midrule')
    return table('PBFT: best selected group for each label, chosen independently by greatest $F_1$.',
        'tab:pbft-best-label','lrlrrrrr',
        r'\textbf{Label} & \textbf{Support} & \textbf{Group} & \textbf{TP / assigned} & \textbf{Prec.} & \textbf{Recall} & $F_1$ & $F_{0.5}$',rows,
        'B-I denotes ISOLATION and B-P denotes PRED. This is a per-label comparison, not a new aggregate score. The same group can be best for several labels. Scores are percentages.')


def rr_comparison(variants,labels,codes):
    rows=[]
    for label in labels:
        cells=[]
        for method in ['R-I','R-P']:
            r=best_group(variants[method],label);s=r['scores'][label]
            cells.append(f"{r['id']} & {pct(s['f1'])}")
        rows.append(codes[label]+' '+tex(RR_NAMES[label])+f" & {variants['R-I'][0]['scores'][label]['support']} & "+' & '.join(cells)+r' \\')
    return table('RedisRaft: best selected-group $F_1$ for each recorded diagnosis.',
        'tab:redisraft-best-label',r'p{0.43\textwidth} r l r l r',
        r'\textbf{Label} & \textbf{Support} & \textbf{ISOLATION} & $F_1$ & \textbf{PRED} & $F_1$',rows,
        'Groups are chosen independently for each label using the unrounded score. These are descriptive comparisons on the analysed corpus. Full precision, recall and F-scores are given in the per-label tables; no average over labels is computed.')


def build_results(v):
    pb_labels=table('Recorded PBFT outcomes and evaluation-label support.', 'tab:pbft-bugs','lr',
        r'\textbf{Outcome or label} & \textbf{Executions}',[
        r'No recorded failure & 2,380 \\',r'Recorded failure & 420 \\',r'\midrule',
        *[tex(l)+f' & {PB_SUPPORT[l]}'+r' \\' for l in PB_LABELS]],
        'Labels describe recorded effects and may overlap. Their counts do not sum to the number of failing executions.')
    return r'''\section{Results}
\label{sec:results}
This section answers RQ1 and RQ2 using the completed PBFT and RedisRaft analyses. We first examine what was needed to apply ISOLATION to each protocol, then compare its selected failure groups with those produced by PRED. The comparison uses the latest PBFT message equality and outcome labels, together with the completed RedisRaft analysis containing network, restoration, read, and decode events. All results describe the executions used for predicate selection; they do not measure performance on an unseen workload.

\subsection{RQ1: Applying ISOLATION to Different Protocols}
\label{sec:results-rq1}

\subsubsection{PBFT}
The PBFT adapter exposes five network message types and the local \texttt{ReplicaCommit} event. It reconstructs each replica's history from the send and fault records, removing dropped or omitted messages and retaining the delivered body of a mutated message. Message equality distinguishes complete bodies, including view-change proofs, while excluding the outer sender identifier. These definitions determine which senders can be counted together and which message pairs are available to predicates.

The resulting grammar contains 28,792 base predicates and 115,168 variants after applying the four observer tolerances. It uses sender thresholds from one to four and up to three field comparisons, with the configured event-type restrictions. Evaluation of 2,800 executions, including 420 failures, selects 19 predicates and assigns every failure to a group. The predicates refer directly to recorded PBFT fields such as views, sequence numbers, operands, and sender sets. Their generation therefore demonstrates that the message-based representation can be applied beyond XRPL, although the adapter still requires protocol-specific parsing and equality rules.

\subsubsection{RedisRaft}
\label{sec:redisraft-results}
RedisRaft requires an additional distinction between network messages and local events. Equal network bodies can accumulate distinct senders, whereas repeated local events retain their own occurrence identities. Histories are separated by node and boot identifier so that a predicate cannot compare events across a restart. The final event view includes restoration, read, and decode observations alongside the four Raft network-message types.

With at most one field comparison, the completed analysis evaluates 6,708 predicate variants on 24,968 executions, including 2,618 failures. It selects five predicates and assigns all failures. The selected predicates combine local events with other local events or network messages, showing that the representation can describe recorded behaviour that does not appear in message traffic alone. This result establishes that such events can be incorporated; it does not by itself measure the benefit of adding them.

\paragraph{Answer to RQ1.}
Both case studies use the same Increase and Importance formulas and the same iterative removal of assigned failures. The work needed to apply ISOLATION lies in interpreting traces, defining message identity and comparable fields, choosing sender and observer ranges, and handling process lifetimes. PBFT retains its historical event evaluator, while RedisRaft uses explicit sender-set snapshots, so the two implementations are not identical at every stage. The evidence supports reuse of the predicate model and statistical method through protocol-specific adapters, rather than adaptation without changes.

\subsection{RQ2: Distinguishing Recorded Failure Categories}
\label{sec:results-rq2}
The evaluation asks whether the selected groups concentrate executions with the same recorded failure label. Labels do not take part in predicate selection, and an execution may carry several labels. A predicate is reported with the failures newly assigned to it after earlier groups have been removed. This distinction matters because a later predicate may also match many executions already assigned elsewhere, as well as successful executions.

For label $b$ and assigned group $G$, precision is the fraction of known-label group members carrying $b$, and recall is the fraction of all recorded positives for $b$ assigned to $G$. We report these per-label values with $F_1$ and $F_{0.5}$. PBFT labels are evaluated on all 420 failures. RedisRaft retains overlapping diagnoses: a recorded positive remains positive, while absence of a label is treated as a negative only when the label record has status \texttt{confirmed} or \texttt{supported}. Otherwise its status is unknown and it is excluded from that label's denominator. These statuses describe the labeller's evidence rules, not independent confirmation of a cause. The successful RedisRaft records have status \texttt{not\_applicable}; they affect ranking but are not members of any assigned failure group.

The main-label tables show the first five selected predicates in selection order, with the label giving the greatest $F_1$ for each group. This label is chosen afterwards for display and need not be the most frequent label in the group. The full tables retain the other labels. When comparing the methods for one label, we also report its best selected group, again chosen by $F_1$. No average across labels is used.

\subsubsection{PBFT: Selected Predicates and Their Interpretation}
The current labels are Operation Corruption (OC), Split Brain (SB), Timeout after View Change (TV), and Agreement Violation in Later View (AV). Unclassified Failure (UF) is the fallback and has no members in this corpus. Table~\ref{tab:pbft-bugs} gives their support. Operation Corruption uses the first original proposal for a client and timestamp as the request reference, while Split Brain compares commits by distinct nonfaulty replicas at the same sequence number. The view-related labels record timeout or agreement outcomes in the presence of view activity; they do not attribute those outcomes to the injected fault type.
''' + pb_labels + r'''
Table~\ref{tab:pbft-isolation} shows the first five ISOLATION predicates. In the predicate notation, $L$ refers to the earlier message or event and $R$ to the later one in the same replica's history. The sender threshold applies to the left body. The observer condition applies to the number of replicas satisfying the whole pair. The symbol $\perp$ denotes disjoint sender sets.
''' + summary_table(v['B-I'],'tab:pbft-isolation','PBFT ISOLATION: first five selected predicates and their best-scoring label.') + r'''
\paragraph{B-I1: Older commit traffic after a newer proposal.}
The first predicate observes a PrePrepare followed by a Commit with a lower view and sequence number. The proposal's sender set is a subset of the commit sender set, and the pattern holds at at least three replicas. In the implementation, these message fields identify the view and sequence to which the proposal and commit traffic refer. Their order therefore points to older commit traffic being observed after a newer proposal. All 150 assigned failures carry TV, giving 100.00\% group precision and 40.98\% recall. Delayed traffic can also produce this order without a protocol error: the predicate matches three successful executions. It is a clue about traffic around stalled executions, not proof of a missing quorum.

\paragraph{B-I2: Different operand values at the same view and sequence.}
The second predicate compares a PrePrepare with a later local ReplicaCommit at the same view and sequence. It requires the proposal's first addition operand to differ from the committed operation's second operand. This cross-position comparison is useful in the recorded workload, whose original operations use equal operands, but is not a general validity check for addition. Of the 59 assigned failures, 44 carry OC and 42 carry SB. These give $F_1$ values of 84.62\% and 80.00\%, respectively. The same group captures both effects, so these scores show coverage rather than separation between OC and SB. The local commit record provides stronger evidence of execution than a received proposal alone, but the predicate does not compare authenticated client requests or independently establish the cause of the changed value.

\paragraph{B-I3: A lower-view NewView observed after a higher-view ViewChange.}
The third predicate requires a ViewChange with a higher requested view than the later NewView, with disjoint sender sets, at at least three replicas. It assigns 62 further TV failures. The view numbers describe overlapping recovery traffic, while the sender-set condition distinguishes who supplied the two bodies. This is consistent with delayed messages from different recovery attempts. Observing the NewView does not show that the replica accepted it or moved back to an older view. The predicate matches five successful executions as well as 79 failures across the full corpus, of which only 62 remain when it is selected.

\paragraph{B-I4: Repeated proposals for a sequence number.}
The fourth predicate finds two PrePrepare occurrences with the same sequence number at every replica. It assigns 47 failures, including 46 with TV. Because it does not require different operands, timestamps, or views, it can match retransmission or a proposal repeated during recovery. It should therefore not be described as evidence of conflicting proposals. Its diagnostic value here comes from its association with the remaining failures; the full predicate also matches 18 successful executions.

\paragraph{B-I5: View-change traffic observed in decreasing view order.}
The fifth predicate finds a higher-view ViewChange followed by a lower-view ViewChange with the same last-sequence value and the same sender set, at at least three replicas. It assigns 15 failures, all carrying TV. The last-sequence comparison shows that the two bodies refer to the same recorded sequence position, while the view comparison identifies their reversed observation order. As with B-I3, this can reflect delayed or repeated traffic rather than an invalid state transition. Its TV precision is 100.00\%, but its recall is only 4.10\%, and it also matches six successful executions.

Tables~\ref{tab:b-i-full-0} and~\ref{tab:b-i-full-5} report all labels for the first ten ISOLATION predicates. Small later groups can have high precision while covering very little of a label. Appendix~\ref{app:pbft-results} provides all 19 selected predicates, per-label scores, selection-time scores, and full-corpus match counts.
''' + pb_full_tables(v['B-I'],10) + r'''
\subsubsection{PBFT: Comparison with PRED}
PRED uses source-level Boolean outcomes from the same executions and the same statistical selector. The comparison uses site-observed context: when a source location is not reached, its outcomes are unobserved. Seven predicates are selected, assigning all 420 failures. Table~\ref{tab:pbft-baseline} shows the first five, and Tables~\ref{tab:b-p-full-0} and~\ref{tab:b-p-full-5} report all labels for all seven. There are no eighth, ninth, or tenth selected PRED predicates to report.
''' + summary_table(v['B-P'],'tab:pbft-baseline','PBFT PRED: first five selected predicates and their best-scoring label.') + r'''
The leading PRED predicate is the false branch outcome at \texttt{DefaultReplica.java:621}. Its group contains 285 TV failures among 292 assigned executions, giving 97.60\% precision and 77.87\% recall. The next two branch outcomes, at lines 319 and 292, assign 27 and 44 failures and also score best for TV. The line-173 predicate assigns 32 failures, including 16 OC and 16 SB cases. The fifth predicate, the false loop outcome at line 648, assigns two failures, one carrying AV. These source locations identify checks for a developer to inspect; the recorded outcome alone does not establish the mechanism behind a failure. We retain the instrumented location and Boolean outcome rather than infer a source condition from an unmatched version of the Java implementation.
''' + pb_full_tables(v['B-P']) + pb_comparison(v) + r'''
Table~\ref{tab:pbft-best-label} shows that ISOLATION's best group has higher $F_1$ for OC and SB, while PRED has higher $F_1$ for TV. For OC, ISOLATION covers 44 of 45 cases at 74.58\% precision, whereas PRED's sixth group covers 20 at 100.00\% precision. This is a trade-off between coverage and group purity. Both methods use one group as their best match for both OC and SB, so neither result demonstrates separation of these overlapping effects.

For AV, ISOLATION's twelfth group contains two of the eight cases and no other assigned failures, giving 100.00\% precision, 25.00\% recall, and $F_1=40.00\%$. PRED's best group contains one AV case among two failures, giving $F_1=20.00\%$. B-I12 observes a local commit followed by a proposal with a different first operand at the same sequence number, at at least two replicas. This is a useful sequence-position clue, but the result rests on two assigned executions. Applied independently to the full corpus, B-I12 matches 12 failures and six successes. Likewise, PRED's sixth predicate matches 2,013 successful executions despite its pure residual OC group. Group precision must therefore not be read as the accuracy of a standalone failure detector.

\input{sections/redisraft-result}

\paragraph{Answer to RQ2.}
ISOLATION produces useful groups for some recorded failure categories, but the results do not show complete separation of bugs or general superiority over PRED. In PBFT, its strongest content-related group covers most OC and SB cases together, while PRED groups the broad timeout outcome more completely. In RedisRaft, ISOLATION covers RequestVote-decode cases more completely and produces a purer empty-log group, whereas PRED is more precise for RequestVote decoding and gives a much more focused log-write group. These differences depend on the label and on which failures remain at selection. The predicates provide evidence to inspect, but identifying independent causes requires more than agreement with labels on the same recorded executions.
'''


def build_rr_results(v,labels,codes):
    return r'''\subsubsection{RedisRaft: Selected Predicates and Their Interpretation}
\label{sec:redisraft-rq2}
The RedisRaft comparison uses all 24,968 retained executions for ranking, including 2,618 recorded failures. Its per-label evaluation retains the recorded overlapping diagnoses, rather than restricting the analysis to executions with one primary diagnosis. The labels describe observed conditions and caller paths, including findings in the harness and crash-reporting code. Table~\ref{tab:redisraft-diagnoses} lists their supports. Unknown labels are handled as described at the start of RQ2, so a group's precision denominator can differ between labels.

ISOLATION assigns all failures to five groups of sizes 2,383, 210, 21, 2, and 2. Table~\ref{tab:redisraft-selected} gives the best-scoring label for each predicate. Appendix~\ref{app:redisraft} gives all per-label scores for those same groups. The display includes every label assigned at least one positive execution by ISOLATION; this rule yields 22 labels and does not change ranking or group membership.
''' + summary_table(v['R-I'],'tab:redisraft-selected','RedisRaft ISOLATION: selected predicates and their best-scoring label.',True) + r'''
\paragraph{R-I1: A restoration index followed by a matching read target.}
The leading predicate observes LogRestore followed by LogRead, with the earlier applied index equal to the later requested index. It requires a match at one node and assigns 2,383 failures. All 2,055 recorded RequestVote-decode cases belong to this group. For that label, 2,369 assigned cases have known status, giving 86.75\% precision, 100.00\% recall, and $F_1=92.90\%$. The remaining 14 group members have unknown status for this label.

This coverage does not make the pattern specific to RequestVote processing. The group contains positives for 20 of the 22 labels, including 1,011 restore-decode cases and all 150 restore-membership cases. These counts overlap. The predicate neither requires a failed read nor identifies the caller that requested it. Inspection of saved witnesses found that diagnostic callbacks can read log entries after an earlier decode failure, which provides one explanation for the pattern's broad association with failures. The predicate also matches 26 successful executions, and the available order does not establish the cause of the earlier failure.

\paragraph{R-I2: A decode followed by restoration at a matching index.}
The second predicate compares the applied index recorded at LogDecode with the current log index at a later LogRestore. It assigns 210 failures, of which 209 carry the empty-log label. This gives 99.52\% precision, 71.33\% recall, and $F_1=83.10\%$ over all 293 recorded positives for that label. The other 84 empty-log cases were already assigned to R-I1.

The inspected observations include zero-valued indices around restoration of an empty log, making this a useful clue about the recorded empty-log condition. However, the predicate tests equality, rather than explicitly requiring an empty log, and the two events need not belong to the same operation. Its Importance is higher than R-I1's because scores are recomputed after each group is removed; selection order is not a sort of scores computed once on the original dataset.

\paragraph{R-I3--R-I5: Small remaining groups.}
R-I3 compares a LogRead index with a larger target at a later LogDecode. Its 21 failures include 16 restore-decode cases, four harness message-ID cases, and one peer-connection case. The message-ID label gives the greatest $F_1$ because its total support is much smaller, even though it is not the most frequent label in the group. The predicate also matches 130 successful executions. Since the events can come from different calls, the comparison does not establish that the requested entry was beyond the log when the later read occurred.

R-I4 compares an AppendEntries response index with a later applied index and requires the earlier response body to have two distinct senders. Both assigned failures carry the harness message-ID label, giving 100.00\% group precision but covering only two of its seven cases. R-I5 compares a restored entry count with the size of a later AppendEntries batch and assigns the final two failures. These predicates also match 169 and 2,547 successful executions, respectively. Their small residual groups offer much weaker evidence of a specific failure condition than their assignment counts alone might suggest.
''' + r'''
\subsubsection{RedisRaft: Comparison with PRED}
PRED uses the site-observed policy on the same executions and selects 21 groups, assigning all 2,618 failures. Table~\ref{tab:redisraft-baseline} shows its first seven predicates. Appendix~\ref{app:redisraft} gives full scores for all 21 groups using the same 22-label display set as ISOLATION, together with their source locations and selection-time scores.
''' + summary_table(v['R-P'],'tab:redisraft-baseline','RedisRaft PRED: first seven selected predicates and their best-scoring label.',True,limit=7) + r'''
The first PRED predicate is the true branch outcome at \texttt{log.c:235}. The saved instrumented source shows that this condition checks for an incomplete payload read, an incomplete delimiter read, or an invalid CR/LF delimiter. Its group contains 1,591 RequestVote-decode positives among 1,601 cases with known status; four further assigned cases have unknown status. Precision is 99.38\%, recall is 77.42\%, and $F_1=87.04\%$. Compared with R-I1, this is a more precise decoding clue but leaves more of the label's failures in other groups. It identifies the failed check, without establishing why the data could not be decoded.

R-P2 records the false outcome of the harness polling-loop condition at \texttt{test\_network\_wrapper.c:407}. It assigns 471 failures, including 240 empty-log cases. Its 81.91\% empty-log recall exceeds R-I2's, but its precision is 50.96\% because many other recorded failures enter the same group. The next three predicates check encoded entry headers, lengths, and payload delimiters. They identify parts of decoding that deserve inspection, but their assigned groups still contain several labels.

Later source predicates can distinguish conditions that the broad ISOLATION group combines. R-P13 contains 13 of the 14 AppendEntries log-write positives in a group of 15 failures, giving 86.67\% precision, 92.86\% recall, and $F_1=89.66\%$. ISOLATION assigns all 14 to R-I1, where the corresponding $F_1$ is only 1.36\%. This is a substantial difference in distinction for that recorded label, even though both methods assign every failing execution.
The complete per-label comparison, including each label's best selected group, is provided in Appendix~\ref{app:redisraft}. Several rare labels have only one or two positives, so even a high score can depend on very few cases. All scores use the same saved groups and label rules for both methods; no label is used to choose a predicate during isolation.
'''


def pb_appendix(v):
    return r'''\section{Complete PBFT Predicate Results}
\label{app:pbft-results}
The following tables contain every selected PBFT predicate from the final analysis: 19 ISOLATION predicates and seven PRED predicates. The label supports are OC 45, SB 46, TV 366, AV 8, and UF 0. All 420 failures remain in evaluation, including executions with overlapping labels. The per-label tables give precision, recall, $F_1$, and $F_{0.5}$ for each assigned group. A dash for UF denotes zero support rather than an unreported positive result.

The native-score tables distinguish newly assigned failures from all full-corpus matches. Increase and Importance are recorded at the step where the predicate is selected, after earlier failures have been removed. High group precision therefore does not imply that the predicate is a precise standalone detector.
''' + native_table(v['B-I'],'tab:pbft-native-isolation','Complete PBFT ISOLATION selection and match counts.') + \
        pb_full_tables(v['B-I'],appendix=True) + \
        native_table(v['B-P'],'tab:pbft-native-pred','Complete PBFT PRED selection and match counts.') + \
        pb_full_tables(v['B-P'],appendix=True)


def rr_appendix(v,labels,codes,old):
    # Retain the existing reported-bug mapping and its references. Replace only
    # the obsolete single-primary evaluation and its validation narrative.
    prefix=re.split(r'\\subsection\{(?:Diagnoses Used for Grouping Evaluation|Recorded Diagnoses Used for Per-Label Evaluation)\}',old,maxsplit=1)[0].rstrip()+'\n'
    assert r'\label{app:redisraft}' in prefix
    rows=[codes[l]+' & '+tex(RR_NAMES[l])+f" & {v['R-I'][0]['scores'][l]['support']}"+r' \\' for l in labels]
    result=prefix+r'''
\subsection{Recorded Diagnoses Used for Per-Label Evaluation}
The per-label results retain all recorded diagnosis positives, including overlapping findings and secondary diagnostic paths. They do not restrict evaluation to executions with one primary diagnosis. The 22 labels in Table~\ref{tab:redisraft-diagnoses} each have at least one positive member in an ISOLATION group, and the same label set is used for PRED. The counts are supports, not disjoint categories or counts of independently confirmed defects.

For each label, absence is treated as negative only for a label record with status \texttt{confirmed}, \texttt{supported}, or \texttt{not\_applicable}. A positive finding is retained even when the rest of the evidence is incomplete. Other absent labels remain unknown. This is the existing per-diagnosis scoring rule: it does not turn missing evidence into a negative or establish the correctness of the diagnosis. The full Results tables show unknown assigned counts as superscripts alongside precision.
''' + table('RedisRaft diagnosis labels and full-corpus positive support. Counts overlap.',
            'tab:redisraft-diagnoses',r'l p{0.65\textwidth} r',
            r'\textbf{Code} & \textbf{Recorded diagnosis} & \textbf{Support}',rows,
            'These supports include recorded positives outside the former single-primary subset. Names refer to observed conditions or caller paths, including the harness and crash reporter.')
    result+=r'\subsection{Complete Predicate Catalogue and Native Scores}'+'\n'
    for method in ('R-I','R-P'):
        for start in range(0,len(v[method]),7):
            batch=v[method][start:start+7]
            rows=[rf"\textbf{{{r['id']}}} & {predicate_tex(r)} & {r['assigned_failures']}"+r' \\' for r in batch]
            result+=table(f'RedisRaft {"ISOLATION" if method=="R-I" else "PRED"} predicate catalogue, ranks {batch[0]["rank"]}--{batch[-1]["rank"]}.',
                f'tab:{method.lower()}-catalog-{start}',r'l p{0.72\textwidth} r',
                r'\textbf{ID} & \textbf{Predicate} & \textbf{Assigned failures}',rows,
                'PRED locations use the saved instrumentation manifest, including source column and Boolean outcome. ISOLATION comparisons use earlier ($L$) and later ($R$) fields at the same node.')
        result+=native_table(v[method],f'tab:{method.lower()}-native',f'RedisRaft {"ISOLATION" if method=="R-I" else "PRED"}: native selection-time scores.')
    result+=r'\subsection{Complete Per-Label Scores}'+'\n'
    result+=rr_full_tables(v['R-I'],labels,codes)+rr_full_tables(v['R-P'],labels,codes)
    result+=rr_comparison(v,labels,codes)
    result+=r'''
\subsection{Validation and Reproducibility}
The reported tables are generated from the saved selections, memberships, and diagnosis records. Regeneration checks that both methods use the same cohort and labels, that their groups are disjoint and assign all 2,618 failures, and that every per-label confusion count and score agrees with the saved per-diagnosis analysis. The native Increase and Importance values are also checked from their recorded selection-time counts.

The earlier audit checked the selected ranking maxima against the saved observations, replayed a sample of raw cases, and checked the instrumented source used to interpret PRED predicates. These checks establish consistency between the recordings and reported results. They do not establish independent underlying causes, absence of unrecorded failures, or performance on a new workload. Source-level and local-event predicates can also describe diagnostic activity following another failure.
'''
    return result


def validate_tex(outputs,thesis):
    for name,text in outputs.items():
        stack=[]
        for action,env in re.findall(r'\\(begin|end)\{([^}]+)\}',text):
            if action=='begin':stack.append(env)
            else:assert stack and stack.pop()==env,(name,env)
        assert not stack,(name,stack)
        balance=0
        for i,c in enumerate(text):
            if c in '{}' and (i==0 or text[i-1]!='\\'):
                balance+=1 if c=='{' else -1
                assert balance>=0,name
        assert balance==0,(name,balance)
        assert 'B-cubed' not in text and 'bcubed' not in text
        if name in ('results.tex','redisraft-result.tex'):
            assert not re.search(r'RQ[34]|ablation|LLM',text,re.I),name
    alltexts={p.name:p.read_text(encoding='utf-8') for p in (thesis/'sections').glob('*.tex')}
    alltexts.update(outputs)
    labels=[l for t in alltexts.values() for l in re.findall(r'\\label\{([^}]+)\}',t)]
    assert len(labels)==len(set(labels)), 'Duplicate LaTeX label'
    for name,text in outputs.items():
        for ref in re.findall(r'\\ref\{([^}]+)\}',text):
            assert ref in labels,(name,ref)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--thesis-dir',type=Path,default=Path(r'C:\thesis draft'))
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    v=pbft_records()
    rr,labels=redisraft_records();v.update(rr)
    for name,records in v.items():check_native(records,420 if name.startswith('B') else 2618)
    codes={label:f'D{i:02}' for i,label in enumerate(labels,1)}
    sections=args.thesis_dir/'sections'
    old_rr=(sections/'redisraft_appendix.tex').read_text(encoding='utf-8')
    appendix=(sections/'appendix.tex').read_text(encoding='utf-8')
    if r'\input{sections/pbft_results_appendix}' not in appendix:
        assert r'\input{sections/redisraft_appendix}' in appendix
        appendix=appendix.replace(r'\input{sections/redisraft_appendix}',
            '\\input{sections/pbft_results_appendix}\n\\input{sections/redisraft_appendix}')
    header=('% Generated by scripts/build_thesis_results.py from completed analyses.\n'
            '% PBFT source: RESEARCH.md, final combined September 28 tables.\n'
            f'% RedisRaft diagnosis labels SHA256: {sha(ISO/"run/labels.jsonl")}\n'
            f'% RedisRaft ISOLATION scores SHA256: {sha(ISO/"analysis/selected-scores.csv")}\n'
            f'% RedisRaft PRED scores SHA256: {sha(PRED/"analysis/selected-scores.csv")}\n')
    outputs={
        'results.tex':header+build_results(v),
        'redisraft-result.tex':header+build_rr_results(v,labels,codes),
        'pbft_results_appendix.tex':header+pb_appendix(v),
        'redisraft_appendix.tex':rr_appendix(v,labels,codes,old_rr),
        'appendix.tex':appendix,
    }
    validate_tex(outputs,args.thesis_dir)
    for name,records in v.items():
        print(name,len(records),'groups;',sum(r['assigned_failures'] for r in records),'assigned failures')
    print('Verified 572 RedisRaft per-label rows against frozen labels, group memberships, and saved scores.')
    print('Verified all recorded PBFT per-label scores and all 52 native selection-time score pairs.')
    print('LaTeX environments, braces, references, and RQ1/RQ2 scope checks passed.')
    if args.write:
        for name,text in outputs.items():
            (sections/name).write_text(text.rstrip()+'\n',encoding='utf-8',newline='\n')
            print('Wrote',sections/name)
    else:
        print('Validation only; no thesis files written. Add --write to save.')


if __name__=='__main__':
    main()
