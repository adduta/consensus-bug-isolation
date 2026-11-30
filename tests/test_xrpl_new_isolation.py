import csv
import gzip
import json
from pathlib import Path

import pytest

from scripts.xrpl_new_isolation import (analyze_case, choose_cases, main, select_and_score,
                                       compare_results, verify_results, verify_selection_with_sets)
from src.protocols.xrpl_new import POLICY
from src.protocols.xrpl_new_inventory import inventory
from tests.test_xrpl_new import write_actions
from tests.test_xrpl_new_codec import KEY, frame, proposal


def make_inputs(tmp_path):
    roots=[]
    index_rows=[]
    keys=[KEY,bytes.fromhex('03'+'22'*32),bytes.fromhex('02'+'33'*32)]
    for part in ('part-00','part-01'):
        root=tmp_path/part/'bug_isolation'
        root.mkdir(parents=True)
        roots.append(dict(part=part,path=str(root)))
        for i,outcome in enumerate(('violation','ok','invalid')):
            relative=f'{outcome}/xrpld_test/{part}/G0T{i}'
            case=root/relative
            iteration=case/'iteration-1'
            iteration.mkdir(parents=True)
            (case/'network_input.yaml').write_text('number_of_nodes: 3\nunl_partition: []\n')
            (case/'aggregated_spec_check_log.json').write_text(json.dumps(dict(
                total_iterations=1,correct_runs=int(outcome=='ok'),failed_termination=int(outcome!='ok'))))
            (case/'spec_check_log.csv').write_text('iteration,reached_goal_ledger,same_ledger_hashes,same_ledger_indexes,same_goal_ledger_hash\n1,'+
                ('True' if outcome=='ok' else 'False')+',True,True,True\n')
            (case/'error.log').write_text('CORRECT RUN' if outcome=='ok' else 'FAILED RUN')
            (iteration/'node_info-1.csv').write_text('node_id,public_key,private_key,full_info\n'+
                ''.join(f'{n},{key.hex()},SECRET_DO_NOT_COPY,SECRET_DO_NOT_COPY\n' for n,key in enumerate(keys)))
            write_actions(iteration/'action-1.csv',[{},dict(possibly_mutated_packet_data=
                          frame(33,proposal(closeTime=0 if outcome=='violation' else 845417766)))])
            logs=iteration/'validator_logs'
            logs.mkdir()
            for node,key in enumerate(keys):
                (logs/f'x_validator_{node}_log.txt').write_text(
                    f'ValidatorList:DBG Added own master key {key.hex()}\n'
                    'ValidatorList:DBG Loaded 2 entries\n'
                    'ValidatorList:DBG Using quorum of 3 for new set of 3 trusted validators\n')
            index_rows.append(dict(path=relative,run_id=relative,outcome=outcome,scenario='test_configuration',
                              is_violation={'ok':'false','violation':'true','invalid':''}[outcome],
                              violation_type='full_category_name' if outcome=='violation' else '',
                              label_source='test_evidence' if outcome!='invalid' else ''))
    index=Path(roots[0]['path'])/'index.csv'
    with index.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(index_rows[0]))
        writer.writeheader()
        writer.writerows(index_rows)
        writer.writerow(dict(index_rows[0],path='absent/G0T9',run_id='absent'))
    config=dict(protocol='xrpl_new',roots=roots,index=str(index),max_comparisons=1,smoke=True,policy=POLICY,
                missing_identity_policy='matching_values_and_presence_v1')
    return config


def test_inventory_complete_accounting_and_absence(tmp_path):
    config=make_inputs(tmp_path)
    cases,summary=inventory(config['roots'],config['index'])
    assert summary['total']==6 and summary['absent_index_paths']==1
    assert summary['outcomes']==dict(violation=2,ok=2,invalid=2)
    assert summary['dispositions']==dict(candidate_pending_decode_and_policy=4,indexed_invalid=2)
    assert summary['conflicts']==[]
    assert all('interceptor panicked' in c['invalidity_reason'] for c in cases if c['outcome']=='invalid')
    assert 'SECRET_DO_NOT_COPY' not in json.dumps(cases)


def test_inventory_missing_and_duplicate_conflicts(tmp_path):
    config=make_inputs(tmp_path)
    root=Path(config['roots'][0]['path'])
    (root/'unindexed/G9T9').mkdir(parents=True)
    with Path(config['index']).open(newline='') as stream:
        rows=list(csv.DictReader(stream))
    rows[3]['run_id']=rows[0]['run_id']
    with Path(config['index']).open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    cases,summary=inventory(config['roots'],config['index'])
    assert summary['total']==7 and len(summary['duplicate_ids'])==1
    extra=next(c for c in cases if c['path']=='unindexed/G9T9')
    assert extra['disposition']=='conflict' and 'network_input.yaml' in extra['missing']


def test_end_to_end_repeat_states_selection_and_metrics(tmp_path):
    config=make_inputs(tmp_path)
    path=tmp_path/'config.json'; path.write_text(json.dumps(config))
    outputs=[tmp_path/'out1',tmp_path/'out2']
    for workers,out in enumerate(outputs,1):
        config['workers']=workers
        path.write_text(json.dumps(config))
        main(['run','--config',str(path),'--out',str(out)])
        assert verify_results(out)['saved_states_reproduce_selection_and_metrics']
    for name in ('catalog.json','selection.json','metrics.json','analysis-cohort.json'):
        assert (outputs[0]/name).read_bytes()==(outputs[1]/name).read_bytes()
    for name in ('states.jsonl.gz','selected-witnesses.jsonl.gz'):
        assert gzip.decompress((outputs[0]/name).read_bytes())==gzip.decompress((outputs[1]/name).read_bytes())
    assert compare_results(*outputs)['identical']
    selected=json.loads((outputs[0]/'selection.json').read_text())
    assert len(selected['groups'])>=1 and selected['unassigned']==[]
    for out in outputs:
        for file in out.rglob('*.json'):
            # Source snapshot tests contain the sentinel, output metadata must not.
            if 'source' not in file.parts:
                assert 'SECRET_DO_NOT_COPY' not in file.read_text()
    with pytest.raises(FileExistsError):
        main(['run','--config',str(path),'--out',str(outputs[0])])


def test_iteration_boundaries_and_baseline_gate(tmp_path):
    with pytest.raises(ValueError,match='Multi-iteration'):
        analyze_case(dict(iterations=['iteration-1','iteration-2']),{},[],7,POLICY,tmp_path,'x')
    with pytest.raises(ValueError,match='three comparisons'):
        choose_cases([],dict(max_comparisons=1))


def test_explicit_trust_filters_author_not_forwarder(tmp_path):
    from src.protocols.xrpl_new import XRPLNewProtocol
    config=make_inputs(tmp_path)
    root=Path(config['roots'][0]['path'])
    case_path=root/'violation/xrpld_test/part-00/G0T0'
    (case_path/'network_input.yaml').write_text('number_of_nodes: 3\nunl_partition: [[0, 1], [0, 1], [1, 2]]\n')
    for log in (case_path/'iteration-1/validator_logs').iterdir():
        log.write_text(log.read_text().replace('Loaded 2 entries','Loaded 1 entries').replace(
            'quorum of 3 for new set of 3','quorum of 2 for new set of 2'))
    cases,summary=inventory(config['roots'],config['index'])
    assert not summary['conflicts']
    case=next(c for c in cases if c['source_part']=='part-00' and c['outcome']=='violation')
    out=tmp_path/'trust-output'; out.mkdir()
    state=analyze_case(case,{r['part']:r['path'] for r in config['roots']},
                       XRPLNewProtocol().catalog(1),3,POLICY,out,'x')
    assert state['observed']==state['true']==[]
    assert state['counts']['trust_filtered_rows']==2  # forwarder 1 trusted, author 0 not trusted by destination 2


def test_labels_do_not_change_rank_and_unobserved_not_false():
    cohort=[dict(id='f1',outcome='violation',violation_type='A'),dict(id='f2',outcome='violation',violation_type='B'),
            dict(id='s',outcome='ok',violation_type='')]
    states=[dict(id='f1',observed=[0,1],true=[0]),dict(id='f2',observed=[0,1],true=[1]),
            dict(id='s',observed=[0],true=[])]
    selected,_=select_and_score(cohort,['a','b'],states)
    assert selected['groups'][0]['assigned']==['f1']
    assert selected['unassigned']==['f2']  # b is unobserved on success
    for c in cohort:
        c['violation_type']='changed'
    assert select_and_score(cohort,['a','b'],states)[0]==selected
    verify_selection_with_sets(cohort,['a','b'],states,selected)
