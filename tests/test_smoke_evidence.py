import numpy as np
import pytest
from smoke_evidence import windows


def test_mutually_exclusive_events():
    a=np.arange(40)*.05
    w=windows(a,np.ones(40),np.ones(40),[1]*4+[0]*2+[2]*34,[.95]*4+[0]*36)
    assert sum(w[k]['n'] for k in ('cruising','release','shift','brk','other'))==40
    assert w['sg5']['peak']==pytest.approx(1)
    assert w['release']['n']==20 and w['shift']['n']==0


def test_no_imputed_windows():
    w=windows([0],[0],[.5],[0],[0])
    assert w['sg5']['peak'] is None and w['cruising']['n']==0
    with pytest.raises(ValueError):
        windows([np.nan],[0],[0],[0],[0])


def test_launch_and_neutral_overlap():
    w=windows(np.arange(30),np.ones(30),np.ones(30),[0]*6+[1]*9+[0,0]+[2]*13,[0]*30)
    assert w['shift']['n']==14 and w['shifts']==[[7,1],[18,2]]
    assert w['cruising']['n']==16 and w['shift']['ax_max']==20


def test_one_latency_observation_per_m03_call():
    from phase1_evidence import response_times
    rows=[dict(module='M03',n=1,ms=[v]*4) for v in [100,200,300]]
    assert response_times(rows)==[100,200,300]
    rows[1]['n']=2
    with pytest.raises(ValueError):response_times(rows)
