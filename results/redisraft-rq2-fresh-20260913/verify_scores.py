"""Cross-check generated numbered-bug scores against the native runner outputs."""
import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
with (BASE/'analysis/all-scores.csv').open(encoding='utf-8', newline='') as stream:
    rows = list(csv.DictReader(stream))
checked = 0
for day in ('08','10'):
    for method, suffix in [('ISOLATION','isolation'),('PRED-current','pred')]:
        native = json.loads((BASE/f'sep{day}-{suffix}/metrics.json').read_text())
        for row in rows:
            if (row['dataset'],row['method'],row['mode'],row['label_kind']) != (day,method,'assigned_group','paper_bug'):
                continue
            expected = native[int(row['rank'])-1]['per_bug'][row['label']]
            for key in ('TP','FP','FN','TN','support','unknown'):
                assert int(row[key]) == expected[key],(day,method,row['rank'],row['label'],key)
            assert int(row['unknown_selected']) == expected['unknown_in_group']
            for key in ('precision','recall','f1','f0_5'):
                assert (not row[key] and expected[key] is None) or abs(float(row[key])-expected[key]) < 1e-12
            checked += 1
result = dict(native_group_bug_score_rows_verified=checked,all_passed=True,
              checks='TP, FP, FN, TN, support, unknown totals and group counts, precision, recall, F1, F0.5')
(BASE/'analysis/native-score-verification.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
