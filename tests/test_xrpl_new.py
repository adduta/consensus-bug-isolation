import csv
import operator

import numpy as np
import pytest
from xrpl.core.addresscodec import encode_node_public_key

from src.models.predicates import Assertion, Predicate
from src.protocols.xrpl_new import (POLICY, Occurrence, Proposal, Validation, XRPLNewProtocol,
    aggregate_observers, evaluate_history, identity_map, read_history, topology)
from tests.test_xrpl_new_codec import KEY, frame, proposal


def occurrence(author, value=1, row=2, **kwargs):
    return Occurrence(Proposal(close_time=value, previous_ledger=b'l'*32, propose_seq=1,
                      transaction_hash=b't'*32, peers={author}, **kwargs), dict(csv_row=row))


def test_hand_worked_author_snapshots_relay_and_three_states():
    eq = Assertion('close_time', 'close_time', operator.eq)
    ne = Assertion('close_time', 'close_time', operator.ne)
    predicates = [Predicate(Proposal, Proposal, n, [a]) for n, a in [(1,eq),(2,eq),(3,eq),(2,ne)]]
    history = [occurrence(0,row=2), occurrence(0,row=3), occurrence(1,row=4), occurrence(0,row=5)]
    observed, true, witness = evaluate_history(history, predicates)
    assert observed.tolist() == [True, True, False, True]
    assert true.tolist() == [True, True, False, False]
    assert witness[1]['right']['csv_row'] == 5  # author 1 counts only after row 4
    assert [r['csv_row'] for r in witness[1]['left_author_rows']] == [2,4]
    assert [o.message.peers for o in history] == [{0},{0},{1},{0}]


def test_missing_fields_only_hide_dependent_predicates():
    p = Predicate(Proposal, Proposal, 1, [Assertion('close_time','close_time',operator.ne)])
    generic = Predicate(Proposal, Proposal, 1, [])
    history = [occurrence(0, None), occurrence(1, None)]
    observed, true, _ = evaluate_history(history, [p,generic])
    assert observed.tolist() == [False,True]
    assert true.tolist() == [False,True]


def test_approved_missing_identity_pattern_combines_distinct_authors():
    dependent = Predicate(Proposal,Proposal,2,[Assertion('close_time','close_time',operator.eq)])
    generic = Predicate(Proposal,Proposal,2,[])
    history = [occurrence(0,None,row=2),occurrence(1,None,row=3),occurrence(2,None,row=4)]
    observed,true,witness = evaluate_history(history,[dependent,generic])
    assert observed.tolist() == [False,True] and true.tolist() == [False,True]
    assert [r['csv_row'] for r in witness[1]['left_author_rows']] == [2,3]
    # Different presence patterns do not collapse into the same content identity.
    history[1].message.close_time = 1
    assert not evaluate_history(history,[generic])[0][0]


def test_vector_evaluator_matches_reference_for_full_grammar():
    history = [occurrence(0), occurrence(1,row=3), occurrence(2,2,row=4), occurrence(0,None,row=5)]
    history += [Occurrence(Validation(b'x'*32, 3, b'l'*32, 4, 2, {2}),dict(csv_row=6)),
                occurrence(3,2,row=7), occurrence(1,row=8)]
    predicates = XRPLNewProtocol().catalog(3)
    optimized, reference = (evaluate_history(history,predicates,optimized=b) for b in (True,False))
    assert np.array_equal(optimized[0],reference[0])
    assert np.array_equal(optimized[1],reference[1])
    assert optimized[2] == reference[2]
    assert len(predicates) == 3136 and all('consensus_hash' not in str(p) for p in predicates)


@pytest.mark.parametrize('seed', range(5))
def test_signature_memoization_matches_both_reference_evaluators(seed):
    import random
    from src.protocols.xrpl_new import evaluate_history_arrays_v1
    rng = random.Random(seed)
    bodies = []
    for _ in range(12):
        if rng.randrange(2):
            bodies.append(Proposal(rng.choice([None,0,1,2]), rng.choice([None,b'a',b'b']),
                                   rng.randrange(3), rng.choice([None,b'c',b'd'])))
        else:
            bodies.append(Validation(rng.choice([None,b'c',b'd']),rng.randrange(2),
                                     rng.choice([None,b'a',b'b']),rng.randrange(3),
                                     rng.choice([None,0,1,2])))
    import copy
    history = []
    for row in range(2,62):
        message = copy.copy(rng.choice(bodies))
        message.peers = {rng.randrange(7)}
        history.append(Occurrence(message,dict(csv_row=row)))
    predicates = XRPLNewProtocol().catalog(3)
    fast = evaluate_history(history,predicates)
    for reference in (evaluate_history_arrays_v1(history,predicates),
                      evaluate_history(history,predicates,optimized=False)):
        assert np.array_equal(fast[0],reference[0])
        assert np.array_equal(fast[1],reference[1])
        assert fast[2] == reference[2]


def write_actions(path, rows):
    columns = ['timestamp','action','send_amount','from_node_id','to_node_id','message_type',
               'packet_data','possibly_mutated_packet_data']
    with path.open('w',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=columns)
        writer.writeheader()
        for row in rows:
            base = dict(zip(columns,[100,0,1,1,2,'TMProposeSet',frame(33,proposal()),'']))
            base.update(row)
            writer.writerow(base)


def test_post_mutation_drop_copies_forwarder_order_and_audit(tmp_path):
    path = tmp_path/'actions.csv'
    write_actions(path,[dict(action=1000,timestamp=200,send_amount=3),
                       dict(timestamp=1,possibly_mutated_packet_data=frame(33,proposal(closeTime=0))),
                       dict(action=4294967295,send_amount=0),
                       dict(possibly_mutated_packet_data='corrupt')])
    history,audit,counts = read_history(path,{KEY:0},{'iteration':'iteration-1'},3)
    assert [o.reference['timestamp'] for o in history[2]] == [200,1]
    assert history[2][0].message.peers == {0}  # decoded author, not forwarder 1
    assert len(history[2]) == 2 and history[2][0].reference['copy_count'] == 3
    assert history[2][1].message.close_time == 0
    assert audit[2]['delay_ms'] is None and audit[2]['status']=='decoded_drop'
    assert audit[3]['status']=='invalid_hex' and audit[3]['blocks_analysis']
    assert counts['dropped_rows']==1 and counts['blocking_errors']==1


def test_dynamic_identities_only_public_columns(tmp_path):
    path=tmp_path/'nodes.csv'
    path.write_text('node_id,public_key,private_key,full_info\n0,'+encode_node_public_key(KEY)+',DO_NOT_COPY,DO_NOT_COPY\n')
    assert identity_map(path,1)=={KEY:0}
    with pytest.raises(ValueError,match='incomplete'):
        identity_map(path,2)


def test_approved_topology_empty_unl_requires_evidence_and_self():
    key2=bytes.fromhex('03'+'22'*32)
    keys={KEY:0,key2:1}
    evidence={f'x_validator_{node}_log.txt':dict(own_key=dict(values=[key.hex()]),
              configured_entries=dict(values=['1']),trusted_set=dict(values=['2','2']))
              for key,node in keys.items()}
    case=dict(network=dict(number_of_nodes=2,unl_partition=[]),trust_evidence={'iteration-1':evidence})
    authors,groups=topology(case,keys,'iteration-1',POLICY)
    assert authors==[{0,1},{0,1}] and groups==[(0,1)]
    case['trust_evidence']['iteration-1']={}
    with pytest.raises(ValueError,match='incomplete_trust'):
        topology(case,keys,'iteration-1',POLICY)


def test_observers_not_authors_and_legacy_equivalence():
    from src.protocols.xrpl import XRPLProtocol
    groups=[(0,1,2,3,4),(2,3,4,5,6)]
    nodes={i:([True],[i in {0,1,2}]) for i in range(7)}
    observed,true=aggregate_observers(nodes,groups,1,7)
    assert observed.tolist()==[True]*5+[False]*2
    assert true.tolist()==list(XRPLProtocol().wrap_observations('p',{0,1,2}).values())+[False]*2
    # A single observer with four authors still contributes one observer.
    observed,true=aggregate_observers({0:([True],[True])},groups,1,7)
    assert true.tolist()==[True]+[False]*6


def test_legacy_xrpl_synthetic_parser_and_oracles_unchanged(tmp_path):
    import json
    from src.protocols.xrpl import XRPLProtocol
    from src.models.messages import Proposal as LegacyProposal, Validation as LegacyValidation
    protocol=XRPLProtocol()
    p=dict(close_time=123,previous_ledger='11'*32,propose_seq=1,transaction_hash='22'*32,
           peer_id='n9KkgT2SFxpQGic7peyokvkXcAmNLFob1AZXeErMFHxJ71q5MGaK')
    v=dict(ConsensusHash='22'*32,Flags=1,LedgerHash='33'*32,LedgerSequence=2,SigningTime=123,
           SigningPubKey='029F5BA6DE5151829B4BDEE7EF08646AE682416C55D13339A9E240717918BB27AE')
    for node in range(7):
        (tmp_path/f'validator_{node}.txt').write_text('Received ProposeSet\n'+json.dumps(p,indent=2)+
            '\nReceived Validation\n'+json.dumps(v,indent=2)+'\nBuilt ledger #2: same\n')
    messages=protocol.parse_log(str(tmp_path/'validator_0.txt'))
    assert [type(m) for m in messages]==[LegacyProposal,LegacyValidation]
    assert [m.peers for m in messages]==[{0},{0}]
    (tmp_path/'results.txt').write_text('reason: all committed')
    assert protocol.is_successful(str(tmp_path)) and protocol.classify_run(str(tmp_path))==set()
    (tmp_path/'results.txt').write_text('reason: timeout')
    assert not protocol.is_successful(str(tmp_path)) and protocol.classify_run(str(tmp_path))=={'Agreement'}
