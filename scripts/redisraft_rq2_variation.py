"""Summarize separately evaluated independent runs or mutation-family strata."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import statistics


def summarize(paths, out, unit):
    paths = [Path(p).resolve() for p in paths]
    if len(paths) != len(set(paths)):
        raise ValueError('Repeated evaluation file is not an independent replicate')
    measurements, sources = defaultdict(list), []
    for path in paths:
        raw = path.read_bytes()
        value = json.loads(raw)
        sources.append(dict(path=str(path), sha256=hashlib.sha256(raw).hexdigest()))
        for method, scores in value['methods'].items():
            for metric, result in scores['primary']['bcubed'].items():
                if result is not None:
                    measurements[Path(method).name, metric].append(result)
    rows = [dict(method=method, metric=metric, n=len(values), mean=statistics.mean(values),
                 stdev=statistics.stdev(values) if len(values)>1 else None,
                 minimum=min(values), maximum=max(values))
            for (method,metric),values in sorted(measurements.items())]
    out = Path(out)
    out.mkdir(parents=True, exist_ok=False)
    (out/'variation.json').write_text(json.dumps(dict(unit=unit, sources=sources, rows=rows,
        caveat='Independence is a collection-design assumption; these are descriptive between-unit statistics.'),indent=2)+'\n')
    with (out/'variation.csv').open('w',newline='',encoding='utf-8') as stream:
        writer=csv.DictWriter(stream,fieldnames=['method','metric','n','mean','stdev','minimum','maximum'])
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evaluations',type=Path,nargs='+',required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--unit',choices=('independent-run','mutation-family'),required=True)
    args=p.parse_args()
    summarize(args.evaluations,args.out,args.unit)
