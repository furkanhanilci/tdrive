"""MKZ calibration, neutral torque release grid. No direct gear selection."""
from shift import test,prepare,connect
from pathlib import Path
import os
w=prepare(connect(),'Town04',87,False)
for k,drive in enumerate([.64,.84,1.]):
    key='spool'+str(k)
    if not (Path(os.environ['BASE'])/'records/bench'/(key+'.json.gz')).exists():
        test(w,key,[(drive,d,0.,.22) for d in range(6,14)])
