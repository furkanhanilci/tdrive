"""Instrument the genuine M14 pipeline on generated validation inputs, no CARLA process."""
import json, csv, os, time, tempfile, collections
from pathlib import Path
from unittest.mock import patch
import numpy as np
from workers import taudrive_carla_server as car
from experiments import e8_control_benchmark as e
from taudrive.control import nmpc as m
from matplotlib import pyplot as plt
OUT = Path("outputs/figures/audit_astra")
def request(i, v=7.5, d=None, faults=None):
    x=i*v*.05
    return dict(mode="C8_tauDRIVE_Full",sim_ns=i*50_000_000,deadline_ms=50.,
                ego=dict(x=x,y=0.,yaw_rad=0.,speed_mps=v,yaw_rate_rps=0.,accel_mps2=0.),
                waypoints=[[x+j*2.,0.,8.] for j in range(1,16)],
                actors=[] if d is None else [dict(id="lead",kind="vehicle",x=x+d,y=0.,vx=0.,vy=0.,visible=True,age_ms=0.)],
                faults=faults or {})
def save(name,rows):
    with (OUT / f'control_{name}.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def bench(tmp):
    out=[]
    solve=m.Controller.solve
    hard=m._hard
    ac=e.AcadosNMPCBackend(code_export_dir=tmp+"/bench")
    for name,be in [('acados',ac),('kinematic',e.kinematic_mpc_backend)]:
        for case in ("C01_straight_10mps","C02_scurve","C03_stop_and_go","C04_hard_brake","C19_low_grip_scurve"):
            plant=m.Parameters(cf=31500.,cr=33750.) if case.startswith('C19') else m.Parameters()
            rows=[]
            def logged(self,ref,state,limits,warm):
                hits=[]; exceptions=[]
                def checked(s,u,p,l):
                    ok=hard(s,u,p,l)
                    if not ok:
                        ds=m._derivative(s,u,p)
                        hits.append(dict(ay=ds[4]+s.vx*ds[2],accel=s.acceleration,steer=s.steering,v=s.vx))
                    return ok
                def backend(p):
                    try:return be(p)
                    except Exception as ex:
                        exceptions.append(str(ex));raise
                self.backend=backend
                with patch.object(m,'_hard',checked):
                    r=solve(self,ref,state,limits,warm)
                rows.append(dict(controller=name,case=case,i=len(rows),status=r.status,reason=r.reason,
                                 bad=hits[-1] if hits else '',error=exceptions,seed=r.warm_used if hasattr(r,'warm_used') else None))
                return r
            with patch.object(m.Controller,'solve',logged):
                res=e.run_closed_loop(case,name,be,sim_steps=45,plant_params=plant)
            print(case,name,res['solve_rate'],collections.Counter(x['reason'] for x in rows),next((x['error'] for x in rows if x['error']),None),flush=True)
            out+=rows
    save('solves',out)
def soak(tmp):
    with patch.object(car,'AcadosNMPCBackend',lambda **k:e.AcadosNMPCBackend(code_export_dir=tmp+"/car")):
        eng=car.FullArchitectureCarlaEngine()
    eng.reset("soak")
    rows=[]
    original=m.Controller.solve
    supervision=car.m13.check_reference
    detail={}
    def inspect_ref(*a,**kw):
        r=supervision(*a,**kw)
        detail.update(true_m13=r.accepted,raw_source=r.source,raw_failure=r.failure,max_abs_y13=max((abs(s[2]) for s in r.path.samples[:11]),default=0.) if r.path else None)
        return r
    def inspect_solve(self,ref,*a,**kw):
        r=original(self,ref,*a,**kw)
        detail.update(raw_status=r.status,raw_reason=r.reason,max_abs_y14=max(abs(s[2]) for s in ref.path.samples))
        return r
    with patch.object(m.Controller,'solve',inspect_solve),patch.object(car.m13,'check_reference',inspect_ref):
        for i in range(1,401):
            v=7.5;d=None;f={}
            if 251<=i<=300:v=0.;d=5.
            if 301<=i<=350:v=0.
            if 351<=i<=375:f={'drop_cameras':['front','front_left','front_right'],'solver_delay_ms':85}
            if i>=376:f={'solver_delay_ms':300}
            req=request(i,v,d,f)
            req['ego']['x']=0.
            if d is not None:req['actors'][0]['x']=d
            req['waypoints']=[[j*2.,0.,8.] for j in range(1,16)]
            t=time.perf_counter_ns()
            resp=eng.decide(req)
            wall=(time.perf_counter_ns()-t)/1e6
            rss=int(Path('/proc/self/statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')/2**20
            rows.append(dict(i=i,v=v,d=d,**detail,**resp['timings_ms'],wall=wall,rss_mib=rss,
                **{k:resp[k] for k in ['m06_status','m13_source','m22_source','m22_reason','m15_accepted','brake','throttle','steer']}))
    save("soak",rows)
    clean=rows[:250]
    metrics={}
    for k in ['m00_m01','m23','m06','plan','m14_acados','total','wall']:
        arr=np.array([r[k] for r in clean]); metrics[k]=np.round(np.percentile(arr,[50,95,99,100]),4).tolist()
    print(metrics,'miss',sum(r['wall']>50 for r in clean),'rss',rows[0]['rss_mib'],rows[-1]['rss_mib'])
    for i in (0,250,300,350,375): print(rows[i])
    print(eng.trace_summary())
    fig,ax=plt.subplots(1,2,figsize=(10,3.8),layout='constrained')
    for k,c in zip(['wall','plan','m14_acados','m06'],['#0072B2','#E69F00','#009E73','#CC79A7']):
        ax[0].step(sorted(r[k] for r in clean),np.arange(1,251)/250,label=k,color=c)
    ax[0].axvline(50,color='k',ls='--',lw=1,label='50 ms')
    ax[0].legend(fontsize=8);ax[0].set(xlabel='Duration (ms)',ylabel='Empirical CDF',title='C8 · synthetic straight road (n=250)')
    ax[1].plot([r['i'] for r in rows],[r['rss_mib'] for r in rows],color='#0072B2')
    ax[1].set(xlabel='Decision index',ylabel='Process RSS (MiB)',title='One episode · trace retained')
    fig.savefig(OUT/'control_soak.png',dpi=300)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        bench(tmp)
        soak(tmp)
