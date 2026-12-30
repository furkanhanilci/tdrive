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
