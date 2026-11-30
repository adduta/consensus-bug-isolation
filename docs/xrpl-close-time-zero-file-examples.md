# Concrete XRPL execution file examples

Inspected 2026-10-24. Source execution:

```text
bug_isolation/close_time_zero/2026_10_15_22h15m_22s/xrpld_3.1.0-local/random-delay-none__partition-none__byzz-sparse_set_rules/no_fitness/G0T2/
```

These are excerpts from the extracted execution, not generated test data. Omitted content is marked explicitly. Private test key material is redacted; original files are unchanged.

## network_input.yaml

Beginning of file; additional genesis/regular workload entries and `unl_partition: []` follow. This records seven nodes and node 3 configured Byzantine.

```yaml
base_port_peer: 60000
base_port_rpc: 63000
base_port_ws: 61000
base_port_ws_admin: 62000
byzz_nodes:
- 3
network_partition: []
number_of_nodes: 7
transactions:
  genesis:
  - amount: 100001000000
    destination_account: Account1
    peer_id: 1
    sender_account: None
  - amount: 100001000000
```

## strategy_input.yaml

Beginning of file; further mutation rules follow. The enabled proposal mutation and first rule are shown exactly.

```yaml
byzz_enabled_mutation_methods:
  TMGetLedger:
  - do_nothing
  TMHaveTransactionSet:
  - do_nothing
  TMLedgerData:
  - do_nothing
  TMProposeSet:
  - do_nothing
  - set_close_time_zero
  TMStatusChange:
  - do_nothing
  TMTransaction:
  - do_nothing
  TMValidation:
  - do_nothing
byzz_max_seq: 10
byzz_min_seq: 5
encoding:
  ByzzEncoding:
    byzz_rules:
    - message_type: TMProposeSet
      mutation_method: set_close_time_zero
      seq: 10
      to_nodes:
      - 0
      - 2
      - 6
```

## aggregated_spec_check_log.json

```json
{
    "total_iterations": 1,
    "correct_runs": 0,
    "timeout_before_startup": 0,
    "errors": 0,
    "failed_termination": 1,
    "failed_agreement": 0,
    "failed_termination_iterations": [
        "1"
    ],
    "failed_agreement_iterations": [],
    "failed_final_agreement": 0
}
```

## spec_check_log.csv

```csv
iteration,reached_goal_ledger,same_ledger_hashes,same_ledger_indexes,same_goal_ledger_hash
1,False,True,True,False
```

## error.log

```text
FAILED RUN, final agreement failed: 0
```

## rocket_stdout.log

The marker below is explanatory text, not file content.

```text
<empty file: 0 bytes>
```

## rocket_stderr.log

Selected harness startup lines.

```text
2026-10-15 22:15:23.277 | INFO     | rocket_controller.interceptor_manager:__init__:35 - Using rippled image: xrpld:3.1.0-local
2026-10-15 22:15:23.359 | INFO     | rocket_controller.iteration_type:add_iteration:392 - Starting iteration 1
2026-10-15 22:15:23.359 | INFO     | rocket_controller.interceptor_manager:start_new:180 - Starting interceptor
```

## iteration-1/action-1.csv

One actual mutated proposal row. Original packet: 189 bytes; mutated packet: 185 bytes. This is an interceptor observation, not proof of receipt.

```csv
timestamp,action,send_amount,from_node_id,to_node_id,message_type,packet_data,possibly_mutated_packet_data
1792102566356,0,1,3,5,TMProposeSet,000000b7002108001220e3ebad29e103603a91a812a052b3702de30509563a01bbd767775574dc44ac581a21026885e770164000358091df1c476207d5a58f17b3192e8ebf98fd19660741e43920a69a9093032a46304402200dcad300e99e7b50dfc57023538c92db5f5657220cee850b86ab808cb1af548302206e82bc91fc7c428a53bd118155ffed36f3adf0e5433ae558f1571e66701e26863220afb804e0465ad9624baceffa7a04ebd909c9c53d9c4d09fb84c4e95fc9634449,000000b3002108001220e3ebad29e103603a91a812a052b3702de30509563a01bbd767775574dc44ac581a21026885e770164000358091df1c476207d5a58f17b3192e8ebf98fd19660741e43920002a463044022072e1123c6cd3c09860585ca5a6a43f8227831cbd35932781700193e7dcc1c10c0220518a454fe463d506222287d835dcffe948e93190a29b2eab9cbd40bc660c64313220afb804e0465ad9624baceffa7a04ebd909c9c53d9c4d09fb84c4e95fc9634449
```

## iteration-1/node_info-1.csv

First node row, with the private key, mnemonic and validation seed redacted.

```csv
node_id,private_key,public_key,full_info
0,<redacted>,n9Ka4KqXpM4XYNHCtMQrQz1fFET1mWmiJ9qjRYmrPdt54xLG99cr,"ValidatorNode(peer=SocketAddress(host=localhost, port=50915), ws_public=SocketAddress(host=localhost, port=50913), ws_private=SocketAddress(host=localhost, port=50914), rpc=SocketAddress(host=localhost, port=50912), validator_key_data=ValidatorKeyData(status=success, validation_key=<redacted>, validation_private_key=<redacted>, validation_public_key=n9Ka4KqXpM4XYNHCtMQrQz1fFET1mWmiJ9qjRYmrPdt54xLG99cr, validation_seed=<redacted>))"
```

## iteration-1/result-1.csv

First data row; further rows follow.

```csv
node_id,ledger_seq,goal_ledger_seq,time_to_validation,close_time,ledger_hash,ledger_index
5,2,15,26.996223,-1,753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9,2
```

## iteration-1/transaction-1.csv

First data row; further rows follow.

```csv
node_id,sender_account_alias,receiver_account_alias,amount,tx_hash,sequence,validated
0,None,Account1,100001000000,A9F9EDDDE1DEB52224EBA3BB8C41EBA9A6467872086821B08D00919310840219,1,True
```

## iteration-1/subscribe_event_log.csv

First ledgerClosed event. The message field is JSON embedded inside CSV, with doubled quote escaping.

```csv
timestamp,node_id,message
1792102562586,5,"{""fee_base"": 10, ""fee_ref"": 10, ""ledger_hash"": ""753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9"", ""ledger_index"": 2, ""ledger_time"": 845417740, ""network_id"": 0, ""reserve_base"": 10000000, ""reserve_inc"": 2000000, ""txn_count"": 0, ""type"": ""ledgerClosed"", ""validated_ledgers"": ""1-2""}"
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_0_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:29.024794251 UTC LedgerConsensus:NFO Consensus engine started (cookie: 8155248183351312509)
2026-Oct-15 22:15:52.202370367 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_1_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:30.012840269 UTC LedgerConsensus:NFO Consensus engine started (cookie: 2456759078355565174)
2026-Oct-15 22:15:52.219483206 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_2_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:31.025226114 UTC LedgerConsensus:NFO Consensus engine started (cookie: 6351199133132998086)
2026-Oct-15 22:15:52.161665675 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_3_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:32.118526850 UTC LedgerConsensus:NFO Consensus engine started (cookie: 2361025885415231976)
2026-Oct-15 22:15:52.327809938 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_4_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:33.263432616 UTC LedgerConsensus:NFO Consensus engine started (cookie: 1208748947413149703)
2026-Oct-15 22:15:52.499534477 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_5_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:34.459033795 UTC LedgerConsensus:NFO Consensus engine started (cookie: 9880023024224375417)
2026-Oct-15 22:15:52.578974810 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## iteration-1/validator_logs/lli21_2026_10_15_22h15m_22s_xrpld_3.1.0-local_random-delay-none__partition-none__byzz-sparse_set_rules_no_fitness_G0T2_validator_6_log.txt

Selected startup and first built-ledger lines.

```text
2026-Oct-15 22:15:35.696658389 UTC LedgerConsensus:NFO Consensus engine started (cookie: 7985471502207991724)
2026-Oct-15 22:15:51.864918864 UTC LedgerConsensus:DBG Built ledger #2: 753DB67393E2AA417291150A518C76D8AB39EAA8500A7C5230C626E66BE8D6F9
```

## Reading this example

The index records `scenario=close_time_zero`, `outcome=violation`, `violation_type=close_time_zero`, and `label_source=isolated_configuration`. The specification reports failed termination, not a failed hash/index consistency check. Proposal mutation configuration, observed changed packet bytes, local ledger observations and the recorded verdict are separate evidence sources. No PRED annotation is introduced or implied.
