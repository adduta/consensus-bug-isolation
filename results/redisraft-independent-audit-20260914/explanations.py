"""Score selected conditions on the full known population, not removed groups."""
import collections
import json
import numpy as np
from audit import BASE, TWO, OUT, load, read, sha

def main():
    audit = read(OUT/'audit.json')
    results = {}
    for day in ('08','10'):
        for method,path in [('PRED-site',BASE/f'sep{day}-pred'),('ISOLATION-1',BASE/f'sep{day}-isolation')]:
            catalog,names,success,t,o,rows = load(path)
            labels = {}
            for name,row in rows.items():
                if row['failure_detected'] and row['review_status'] in ('confirmed','supported'):
                    values = {f['label'] for f in row['root_cause_findings'] if f['role']=='primary' and f['confidence'] in ('confirmed','supported')}
                    if len(values)==1: labels[name]=next(iter(values))
            complete = np.array([n in labels for n in names])
            known = complete | success
            selected = audit['runs'][f'{day}-{method}']['selections']
            key = f'{day}-{method}'
            results[key] = []
            for choice in selected[:3]:
                truth = t[:,catalog.index(choice['predicate'])]
                families = collections.Counter(labels[n] for i,n in enumerate(names) if truth[i] and n in labels)
                scores = []
                for family,tp in families.most_common(4):
                    support = sum(x==family for x in labels.values())
                    true_known = int((truth & known).sum())
                    true_complete = int((truth & complete).sum())
                    scores.append(dict(family=family,support=support,tp=tp,
                        all_known_precision=tp/true_known,
                        all_known_f1=2*tp/(true_known+support),
                        failing_only_f1=2*tp/(true_complete+support)))
                results[key].append(dict(**choice,primary_family_scores=scores,
                    complete_failures_true=int((truth&complete).sum()),
                    excluded_failures_true=int((truth&~success&~complete).sum())))
            print(key,json.dumps(results[key][0]),flush=True)
    source = {}
    for day in ('08','10'):
        meta = read(BASE/f'sep{day}-isolation/metadata.json')
        source[day] = {}
        for name,expected in meta['source_sha256'].items():
            actual = sha((BASE/f'sep{day}-isolation/source')/name)
            assert actual==expected
            source[day][name] = dict(snapshot_sha256=actual,current_matches=sha(BASE.parents[1]/name)==expected)
    (OUT/'explanations.json').write_text(json.dumps(dict(selected_conditions=results,source=source),indent=2)+'\n')

if __name__=='__main__': main()
