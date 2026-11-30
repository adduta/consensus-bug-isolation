import numpy as np
import pytest

from scripts.ablate_pbft_context import vectors, select, verify_counts
from scripts.xrpl_new_isolation import verify_selection_with_sets
from src.analysis.ablation_pbft import predictor_vectors
from src.protocols.pbft import PBFTProtocol


def test_policy_difference_and_native_equivalence():
    observed=np.array([0,1,2,4],dtype=np.uint8)
    true=np.array([0,1,1,3],dtype=np.uint8)
    any_o,any_t=vectors(observed,true,'any_observer_v1')
    strict_o,strict_t=vectors(observed,true,'threshold_observers_v1')
    native_o,native_t=predictor_vectors(PBFTProtocol(),observed>0,true)
    assert np.array_equal(any_o,native_o) and np.array_equal(any_t,native_t)
    assert np.array_equal(any_t,strict_t)
    assert any_o.reshape(-1,4).tolist()==[[False]*4,[True]*4,[True]*4,[True]*4]
    assert strict_o.reshape(-1,4).tolist()==[[False]*4,[True,False,False,False],[True,True,False,False],[True]*4]
    with pytest.raises(ValueError): vectors(observed,true,'typo')


@pytest.mark.parametrize('policy',['any_observer_v1','threshold_observers_v1'])
def test_count_reference_and_ordinary_sets(policy):
    rng=np.random.default_rng(30)
    cohort=[dict(id=str(i),successful=i>=10,labels=['A'],known_labels=['A']) for i in range(18)]
    names=[f'p{base:02} > {t}' for base in range(12) for t in range(4)]
    for _ in range(4):
        observed=rng.integers(0,5,(18,12),dtype=np.uint8)
        true=np.minimum(observed,rng.integers(0,5,(18,12),dtype=np.uint8))
        result=select(cohort,names,observed,true,policy,PBFTProtocol().filter_aggregation)
        verify_counts(cohort,names,observed,true,policy,result)
        states=[]
        for row,o,t in zip(cohort,observed,true):
            ov,tv=vectors(o,t,policy)
            states.append(dict(id=row['id'],observed=ov.nonzero()[0].tolist(),true=tv.nonzero()[0].tolist()))
        verify_selection_with_sets([dict(id=r['id'],outcome='ok' if r['successful'] else 'violation') for r in cohort],
                                   names,states,result)
        assert result==select(cohort,names,observed,true,policy,PBFTProtocol().filter_aggregation)
