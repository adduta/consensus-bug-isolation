# xrpl_new ordering audit, 2026-10-28

Question: does sorting by interceptor timestamp, or timestamp plus configured
delay, change the recorded histories, and can those keys establish receiver order?

This is a read-only diagnostic. It does not alter the adapter, histories used by
the baseline, predicate catalog/states, selections, category scores or exclusions.

## Available evidence and inference boundary

The supplied `xrpl_data/part-00/bug_isolation/scripts/README.md` says timestamps
come from the interceptor, not the validator. `show_trace.py` computes its
`expected_arrival_iso` column by adding the configured delay to that timestamp.
It does not implement or document the actual forwarding queue.

The researcher confirmed that the interceptor source/version is unavailable and
requested inference from existing data if possible, otherwise abandoning this
ordering investigation. The supplied helper is a display utility, not the
interceptor implementation. The inspected artifacts do not establish a complete
packet-to-receiver-event mapping.

Even exact timestamps and delays alone cannot identify receiver order: for A
observed at 1000 ms with delay 500 and B observed at 1100 with delay 0, independent
timers could forward B first, while a FIFO queue behind A could forward A first.
The same observation and configured-delay rows are compatible with both models.
This example is hypothetical, not a measured reconstruction. Observed differences
between ordering keys quantify sensitivity; they do not select the correct
scheduler model. Timestamp ties use CSV row as a deterministic tie-break, not as
new evidence of delivery order.

## Audit implementation

`scripts/audit_xrpl_new_ordering.py` streams retained `audit-NNNN.jsonl.gz` and
`inputs-NNNN.json` artifacts from the original 978-candidate run. It reads no
private keys and avoids re-decoding approximately 95 GB of action CSV inputs.
Per-case evidence includes source part/path, iteration and destination, source
artifact hashes, row examples and all counters.

Two views are measured separately:

* All positive-copy forwarding rows with valid metadata and ordinary delay.
* Decoded Proposal/Validation rows with an author eligible under the destination
  UNL: the trusted candidate stream used by the adapter for evaluated cases.

Dropped rows and the drop sentinel are not interpreted as deliveries or delays.
Malformed metadata and blocking rows are counted. The one blocked case is
reported in a separate population; its decodable subset is not treated as a
completed analysis history. Seven indexed invalid cases have no candidate audit
and remain recorded separately in audit provenance. Each iteration/destination
is independent.

For each ordering key (`timestamp`, `timestamp + action`), measure:

* Adjacent key decreases in CSV order, and maximum backward step in milliseconds.
* Adjacent equal keys, which remain tied at the timestamp resolution.
* Rows whose positions change under stable sorting by key then CSV row.
* Number of changed destination streams and cases.

Displaced-row counts measure changed positions, not the number of pairwise
inversions, faulty messages, changed predicate states or affected failures.

## Tests and bounded pilot

Three tests passed (0.32 seconds), covering decreasing timestamps, stable ties,
delay-induced reversals, destination/iteration isolation, drops and trust filtering.

```powershell
.venv/Scripts/python.exe -m pytest tests/test_xrpl_new_ordering.py -q --basetemp tmp/xrpl-ordering-tests-20261028
.venv/Scripts/python.exe -u -B scripts/audit_xrpl_new_ordering.py --source results/xrpl-new-full-20261027-fast/run --out results/xrpl-new-ordering-pilot-20261028 --limit 4 --workers 1
```

The four pilot cases were selected at evenly spaced positions in sorted audit-file
size, including smallest and largest. This is a resource/format sample, not a
representative estimate for the cohort. All four are evaluated cases.

| Pilot view | Rows | Key | Cases changed | Streams changed | Adjacent decreases | Displaced rows | Maximum backward ms |
|---|---:|---|---:|---:|---:|---:|---:|
| All forwarded | 511242 | timestamp | 4/4 | 28/28 | 1095 | 64927 | 12630 |
| All forwarded | 511242 | timestamp + delay | 4/4 | 28/28 | 1579 | 67326 | 12630 |
| Trusted candidates | 342700 | timestamp | 3/4 | 19/28 | 781 | 49880 | 3284 |
| Trusted candidates | 342700 | timestamp + delay | 3/4 | 21/28 | 1093 | 51228 | 3284 |

Trusted-candidate adjacent timestamp ties: 20,789. The baseline CSV order is
therefore not generally the same as increasing interceptor timestamps in this
pilot. This does not establish whether timestamps or CSV writes better reflect
interception chronology; asynchronous writes, timestamp capture points and clock
behavior have not been established.

Pilot resources: 6.264 seconds; parent peak 34,463,744 bytes; maximum individual
worker peak 91,865,088 bytes; retained output 97,040 bytes at receipt time;
temporary staging 0 bytes. Full measurement artifacts are in
`results/xrpl-new-ordering-pilot-20261028/`.

## Full audit launched

```powershell
.venv/Scripts/python.exe -u -B scripts/audit_xrpl_new_ordering.py --source results/xrpl-new-full-20261027-fast/run --out results/xrpl-new-ordering-full-20261028/run --workers 4
```

Output is fresh and original results are preserved. The parent `audit.log` and
eventual `exit-code.txt` retain completion status. Full results are pending.
Per-case results are flushed to `run/cases.jsonl`; completion writes `summary.json`
and resources. No alternative ISOLATION evaluation has been launched.

After the audit, report measured disagreement and the limits of reconstructing
receiver order. Without additional evidence distinguishing scheduler/receiver
semantics, stop the ordering investigation as requested; retain CSV order as the
explicit baseline observation policy, not as a claim of actual delivery order.
