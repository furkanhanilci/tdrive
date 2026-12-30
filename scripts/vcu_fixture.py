"""Synthetic speed demand on isolated MKZ. No route IDs, trained model or test data."""
from world_setup import carla,connect,prepare
from sensors import discard
from vcu import request
from m15_bridge import Endpoint, GAINS,mkz_blueprint
import os,sys,time,json,math
from pathlib import Path


def drive(w,gains,out,*,shift=False):
    ego=w.spawn_actor(mkz_blueprint(w),w.get_map().get_spawn_points()[107])
    try:
        for _ in range(35):w.tick()
        end=Endpoint(ego,w,out.stem,gains)
        with out.open('x') as f:
            v=0.
            for n in range(100):
                start=time.monotonic_ns()
                frame=w.get_snapshot().frame
                d=dict(gate_start=start,emergency=not shift and (80<=n<84 or n==91),frame=frame,reference='bench-'+str(n))
                if d['emergency']:d.update(cmd=[0.,0.,.95])
                elif shift:d.update(vcu=request(50/3.6,min(3.5,(n+1)*.2),0.))
                else:d.update(vcu=request(40/3.6,min(2.5,(n+1)*.2),0.))
                r=end.send(n,d,frame)
                vel=ego.get_velocity()
                a=ego.get_acceleration()
                forward=ego.get_transform().get_forward_vector()
                v=vel.x*forward.x+vel.y*forward.y
                print(json.dumps(dict(n=n,v=v,ax=a.x*forward.x+a.y*forward.y,gear=ego.get_control().gear,
                                      decision=d,**r)),file=f,flush=True)
    finally:
        discard(w,[ego])


if __name__=='__main__':
    if os.environ['CARLA_PORT']!='28940':raise ValueError('isolation')
    w=prepare(connect(),'Town04',307,False)
    if sys.argv[1:]==['--upshift']:
        drive(w,GAINS,Path(os.environ['R'])/'ready/upshift.jsonl',shift=True)
        sys.exit(0)
    for spec in sys.argv[1:]:
        name,*params=spec.split(',')
        drive(w,tuple(map(float,params)) or GAINS,Path(os.environ['R'])/'ready'/(name+'.jsonl'))
