import pytest
from outputs.v1_1_optimized.recovery import Recovery,ceiling

def observe(r,t,**kw):
    args=dict(measured_ns=t,now_ns=t,status='SUPPORTED',coverage=True,red=False,m13=True,max_age_ns=50)
    return r.step(**{**args,**kw})

@pytest.mark.parametrize('fault',[dict(red=True),dict(coverage=False),dict(m13=False),dict(measured_ns=7),
    dict(now_ns=100),dict(measured_ns=10),dict(status='CONTRADICTED'),dict(status='STALE'),dict(status='UNKNOWN')])
def test_hold_requires_eight_fresh_observations(fault):
    r=Recovery()
    assert [observe(r,t)[1] for t in range(8)]==['HOLD']*7+['RELEASE']
    status,mode=observe(r,8,**fault)
    assert status!='SUPPORTED' and mode=='HOLD' and not r.evidence
    assert [observe(r,t)[1] for t in range(101,109)]==['HOLD']*7+['RELEASE']

def test_repeated_frame_cannot_clear():
    r=Recovery()
    for _ in range(50):assert observe(r,1)==('UNKNOWN','HOLD')
    assert ceiling(12,.25)==ceiling(12,-.25)==4
    assert ceiling(0,0)==0
    with pytest.raises(ValueError):ceiling(8,float('nan'))
