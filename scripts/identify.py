"""OEM gearbox vs controller-managed shifts on an otherwise unmodified MKZ. Bench only."""
from rig import *
from pathlib import Path
import sys,time
def bench(plan,steps,fn,mode):
    w=prepare(connect(),'Town04',87,False)
    actors=[]
    try:
        ids=[18,20,19,107,109,290,86,88]
        sp=w.get_map().get_spawn_points()
        for k in ids[:len(plan)]:
            actors.append(w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),sp[k]))
        cars=list(actors)
        q=rig(w,cars[0],actors)
        for j in range(12):w.tick()
        rows=[[] for _ in cars]
        for j in range(steps):
            for a,z,p in zip(cars,rows,plan):
                t=a.get_transform()
                f=t.get_forward_vector()
                v=dot(a.get_velocity(),f)
                ax=dot(a.get_acceleration(),f)
                g=a.get_control().gear
                u,gear=fn(j,p,z,v,ax,g,t.rotation.pitch)
                z.append([j,g,v,ax,float(u),gear,t.rotation.pitch,dot(a.get_acceleration(),t.get_right_vector())])
                a.apply_control(carla.VehicleControl(throttle=max(0.,float(u)),brake=max(0.,float(-u)),manual_gear_shift=gear is not None,gear=gear or 0))
            w.tick()
        assert all(q)
        dest=dst/(mode+'.json.gz')
        with gzip.open(dest,'xt') as fp:json.dump([plan,rows],fp,allow_nan=False)
        for p,z in zip(plan,rows):
            a=np.array(z,dtype=float)
            print(p,'vpeak/vend/axmin/axmax/j95/jmax/n',np.round([max(a[:,2]),a[-1,2],min(a[:,3]),max(a[:,3]),np.percentile(abs(np.diff(a[:,3]))*20,95),max(abs(np.diff(a[:,3])))*20,sum((a[:,3]>3.5)|(a[:,3]<-6.5))],3))
    finally:
        for a in reversed(actors):
            if hasattr(a,'stop'):a.stop()
            a.destroy()
        w.tick()

def sweep(j,p,z,v,a,g,theta):
    if p==0:return (.63 if g else (.64 if v<.1 else .22)),None
    stage=1+int(v>5.4)+int(v>10.)
    return min(p,.045*(j+1)),stage
if __name__=='__main__':
    bench([0,.38,.42,.46,.5,.55,.6,.65],175,sweep,'gears')
