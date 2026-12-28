"""Function-level wall time for synthetic engine requests; nested calls are inclusive."""
from contextlib import ExitStack
from collections import defaultdict
from time import perf_counter_ns
from unittest.mock import patch
from tempfile import TemporaryDirectory
import json
import numpy as np
from scripts.audit_astra.control import request,save,car,e

def measure(fn,name):
    def wrapper(*args,**kwargs):
        start=perf_counter_ns()
        try:return fn(*args,**kwargs)
        finally:totals[name]+=(perf_counter_ns()-start)/1e6
    return wrapper
with TemporaryDirectory() as tmp, ExitStack() as stack:
    stack.enter_context(patch.object(car,'AcadosNMPCBackend',lambda **kw:e.AcadosNMPCBackend(code_export_dir=tmp)))
    eng=car.FullArchitectureCarlaEngine()
    eng.reset('profile')
    for mod,key in [(car.m00,'read_batch'),(car.m01,'align'),(car.m02,'forward_test'),(car.m23,'propagate'),(eng,'_infer_m05'),(car.m06,'ground'),(car.m07,'generate_flow'),(car.m08,'generate_diffusion'),(car.m09,'canonicalize'),(car.m10,'score'),(eng.m11_policy,'forward'),(car.m12,'refine'),(car.m13,'check_reference'),(car.m14.Controller,'solve'),(car.m22,'authorize'),(eng.writer,'write_once'),(eng.dlog,'append_event'),(car,'_digest'),(json,'dumps')]:
        stack.enter_context(patch.object(mod,key,measure(getattr(mod,key),key)))
    rows=[]
    for i in range(100):
        totals=defaultdict(float)
        result=eng.decide(request(i+1))
        rows.append(dict(i=i+1,total=result['timings_ms']['total'],**totals))
    save('profile',rows)
    for key in rows[0]:
        print(key,np.percentile([r.get(key,0.) for r in rows],[50,95,99]).round(4))
