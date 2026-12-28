"""Counterexamples for deadline accounting and command authority. No settings changed."""
from unittest.mock import patch
from tempfile import TemporaryDirectory
from scripts.audit_astra.control import car,e,request
import time
with TemporaryDirectory() as tmp, patch.object(car,'AcadosNMPCBackend',lambda **k:e.AcadosNMPCBackend(code_export_dir=tmp)):
    eng=car.FullArchitectureCarlaEngine()
    print('lambda dimensions', [len(eng.acados_backend._solver.get(k,'lam')) for k in range(11)])
    original=eng._infer_m05
    def slow(*a,**kw):
        time.sleep(.065)
        return original(*a,**kw)
    for wired in [False,True]:
        eng.reset('counterfactual')
        original_solve=car.m14.Controller.solve
        def show(self,ref,*a,**kw):
            print('max_y14',max(abs(s[2]) for s in ref.path.samples))
            return original_solve(self,ref,*a,**kw)
        with patch.object(car.m14.Controller,'solve',show),patch.object(eng,'_infer_m05',slow):
            result=eng.decide(dict(request(1),track_accepted_ref=wired))
            print(wired,result['timings_ms'],result['m22_source'],result['m22_reason'],result['m15_accepted'])
