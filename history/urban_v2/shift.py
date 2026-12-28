"""Automatic clutch identification on the MKZ rig. No gear overrides or external impulses."""
import carla,os,json,gzip,math
from bench import rig
from world_setup import prepare,connect,np
from dynamic import Actuator
def test(w,kind,plans):
    actors=[]
    try:
        sp=w.get_map().get_spawn_points()
        for k in [18,20,19,107,109,290,86,88]:
            actors.append(w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),sp[k]))
        q=rig(w,actors[0],actors)
        for j in range(12):w.tick()
        records=[[] for _ in plans]
        for j in range(148):
            for a,rows,(th,change,cruise,switch) in zip(actors,records,plans):
                f=a.get_transform().get_forward_vector()
                def project(z):return z.x*f.x+z.y*f.y
                v=project(a.get_velocity())
                ax=project(a.get_acceleration())
                g=a.get_control().gear
                if g==0:
                    if v<.25 and not any(x[1]>0 for x in rows):p=th if j<change else cruise
                    else:p=switch
                elif g==1:
                    p=float(np.interp(v,[0,1,2.4,3.8,5,5.4],[.61,.64,cruise,cruise,.635,.58]))
                elif g==2:p=.65
                else:p=.71 if v<13.5 else .48
                rows.append([j,g,v,ax,p])
                a.apply_control(carla.VehicleControl(throttle=p))
            w.tick()
        assert all(q)
        for x,r in zip(plans,records):
            z=np.array(r)
            jerk=abs(np.diff(z[:,3]))*20
            print(x,'speed,peak0/1/2,jerk95,reject',np.round([z[-1,2],max(z[:34,3]),max(z[34:76,3]),max(z[76:,3]),np.percentile(jerk,95),sum((z[:,3]>3.5)|(z[:,3]<-6.5))],2))
        with gzip.open(os.environ['BASE']+'/records/bench/'+kind+'.json.gz','wt') as f:json.dump([plans,records],f)
    finally:
        for a in reversed(actors):
            if hasattr(a,'stop'):a.stop()
            a.destroy()
        w.tick()
if __name__=='__main__':
    w=prepare(connect(),'Town04',87,False)
    test(w,'shift',[(.46,17,.65,p) for p in [0.,.15,.25,.35,.45,.55,.65,.75]])
    test(w,'launch',[(p,50,.65,.35) for p in [.24,.28,.32,.38,.46,.55,.65,.8]])
    test(w,'match',[(.6,t,.645,.18) for t in [6,7,8,9,10,11,12,13]])

