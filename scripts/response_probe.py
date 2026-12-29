"""Same simulated generation join. Producer processes publish independently."""
import json,time,os
from pathlib import Path
import numpy as np
from astra_policy import geometry,semantic_risk,Evidence
from mapfree import Corridor,occupancy
from future_world import fingerprint

def collect(obs,model,measure,log):
    frame=int(obs['frame'])
    by={}
    deadline=time.monotonic()+150
    for k in ('flow','dit','scores','tracks','horizons'):
        path=Path(os.environ['ASTRA_BARRIER'])/(k+'.json')
        while not path.exists():
            if time.monotonic()>deadline:raise TimeoutError(k)
            time.sleep(.01)
        row=json.loads(path.read_text())
        Evidence(row['gen_id'],row['source_ms'],row['ttl_ms']).check(frame,frame*50)
        by[k]=row[k]
    tracks=by['tracks']
    speed=float(np.linalg.norm(obs['hist'][-1,3:5]))
    occ=occupancy(obs['radar'].tobytes(),tracks)
    road,_,_=Corridor().read(obs['arr_0'],(0.,0.,0.),(50.,0.))
    _,risk=semantic_risk(by['scores'],by['horizons'],occ['shadow']>0,tracks)
    pools=dict(flow=by['flow'],dit=by['dit'],geo=geometry(speed,road,risk))
    forward=model.prepare(pools,tracks,speed)
    forecast=measure('M26',forward)
    log(frame=frame,world=dict(risk=forecast.tolist(),actors=len(tracks),fingerprint=fingerprint(frame,pools,tracks)))
