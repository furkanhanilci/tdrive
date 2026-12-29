"""Frozen frame contract test, simulation timestamps only. Never operates the vehicle."""
import json,sys,time
from pathlib import Path
import numpy as np
from astra_policy import Evidence,Selector,geometry,semantic_risk
from mapfree import occupancy,Corridor

def extract(folder,field):
    for path in sorted(folder.glob('*.log')):
        for line in path.read_text().splitlines():
            if line.startswith('{'):
                row=json.loads(line)
                if field in row:return row
    raise ValueError('missing '+field)

def exercise(folder):
    obs=np.load('.local/scene_occluded_ped_0.npz')
    frame=int(obs['frame'])
    by={k:extract(folder,k) for k in ('flow','dit','scores','tracks','horizons')}
    if any(int(row['frame'])!=frame for row in by.values() if 'frame' in row):raise ValueError('misaligned')
    speed=float(np.linalg.norm(obs['hist'][-1,3:5]))
    tracks=by['tracks']['tracks']
    occ=occupancy(obs['radar'].tobytes(),tracks)
    road,support,detected=Corridor().read(obs['arr_0'],(0.,0.,0.),(50.,0.))
    state,risk=semantic_risk(by['scores']['scores'],by['horizons']['horizons'],occ['shadow']>0,tracks)
    stamp=Evidence(frame,frame*50,50)
    packets={k:(stamp,by[k][k]) for k in ('flow','dit')}
    packets['geo']=(stamp,geometry(speed,road,risk))
    def screen(p):
        return np.min(np.diff(np.r_[0,p[:,0]]))>=-.05 and max(abs(p[:4,1]-np.interp(p[:4,0],*road.T)))<1.
    def guard(before,after):
        return screen(after) and max(abs(before[:,1]-after[:,1]))<.4
    agent=Selector()
    t=time.monotonic_ns()
    path,events=agent.select(packets,frame,frame*50,speed,tracks,[0.,0.],screen,guard)
    print(json.dumps(dict(scope='replay_geometry_only',frame=frame,v=speed,tracks=len(tracks),occ=occ,
                          lane=bool(detected),state=state,risk=risk,attempts=events,
                          elapsed_ms=(time.monotonic_ns()-t)/1e6,path=path.tolist() if path is not None else None)))
if __name__=='__main__':exercise(Path(sys.argv[1]))
