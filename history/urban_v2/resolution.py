"""Sensitivity test only. Restore exact step settings after each run."""
from shift import test,prepare,connect
from pathlib import Path
import os
w=prepare(connect(),'Town04',87,False)
orig=w.get_settings()
try:
    for ms in (10,5):
        st=w.get_settings()
        st.max_substep_delta_time=ms/1000
        st.max_substeps=10
        w.apply_settings(st)
        check=w.get_settings()
        assert abs(check.max_substep_delta_time-ms/1000)<1e-7 and abs(check.fixed_delta_seconds-.05)<1e-7
        print(ms,'ms integration step, automatic gearbox, sensor rig on')
        key='substep'+str(ms)
        if not (Path(os.environ['BASE'])/'records'/'bench'/(key+'.json.gz')).exists():
            test(w,key,[(.64,50,.65,t) for t in [0,.10,.18,.22,.25,.35,.45,.55]])
finally:w.apply_settings(orig)
