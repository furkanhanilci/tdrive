"""Causal four-frame M05 feature interface. Body y is right, NAVSIM y is left."""
import numpy as np
import os
import hashlib
import copy
from pathlib import Path

def encode(history):
    if len(history)!=4 or not np.all(np.diff([h[0] for h in history])==10):
        raise ValueError('history alignment')
    grids=[]
    egos=[]
    for frame,dyn,cmd,tracks in history:
        grid=np.zeros((14,8,2),np.float32)
        for obj in tracks:
            i=int(np.floor((obj['x']+15)/4))
            j=int(np.floor((-obj['y']+12)/3))
            if 0<=i<14 and 0<=j<8:
                w=2 if obj['kind']=='pedestrian' or obj.get('label')==2 else 1
                grid[i,j,0]=min(3.,grid[i,j,0]+w*(1 if obj.get("mask_run",True) else obj.get("conf",1)))
                grid[i,j,1]=max(grid[i,j,1],min(2.,np.hypot(obj['vx'],obj['vy'])/10))
        e=np.zeros(64,np.float32)
        b=np.asarray([*dyn,*cmd,np.hypot(*dyn[:2]),len(tracks)/30],np.float32)
        e[:10]=b
        e[16:26]=b**2
        e[32:42]=np.tanh(b/5.)
        e[48:52]=[grid[4:10,3:5,0].sum(),grid[3:9,5:7,0].sum(),
                  grid[3:9,1:3,0].sum(),grid[4:10,2:6,1].max()]
        grids.append(grid.ravel())
        egos.append(e)
    return np.concatenate(grids),np.concatenate(egos)

class FrameCache:
    """Episode-local exact reuse. Never propagate masks into a different generation."""
    def __init__(self):
        self.items={}
        self.hits=0
        self.misses=0

    def infer(self,frame,image,detector,auxiliary,segment):
        if image.dtype!=np.uint8 or image.ndim!=3 or image.shape[2]!=4:
            raise ValueError("expected BGRA")
        sig=(image.shape,hashlib.sha256(np.ascontiguousarray(image)).digest())
        if frame in self.items:
            original,boxes,masks=self.items[frame]
            if original!=sig:raise ValueError("capture collision")
            self.hits+=1
        else:
            boxes=detector(image)+auxiliary(image)
            boxes.sort(key=lambda b:-b[5])
            masks=segment(image,[[2.5*x for x in b[:4]] for b in boxes[:6]])
            self.items[frame]=(sig,boxes,masks)
            self.misses+=1
            while len(self.items)>31:del self.items[min(self.items)]
        return copy.deepcopy(boxes),masks.copy()


def measured_lane(cache):
    """Lane centre of the current picture in world axes, or None if the camera did not measure one."""
    import json
    from generation import nav
    from mapfree import Corridor,follow_borders
    from vision import to_world
    folder=Path(os.environ['ASTRA_INPUT_DIR'])
    meta=json.loads((folder/'input.json').read_bytes())
    with np.load(folder/'scene_occluded_ped_0.npz') as now:
        pose=tuple(now['hist'][-1][:3])
        cache.corridor=getattr(cache,'corridor',None) or Corridor()
        image=now['arr_0']
        road,_,ok=cache.corridor.read(image,pose,nav(meta['navigation'],int(now['frame']))[0])
    return [to_world(pose,x,y) for x,y in follow_borders(image,road)] if ok else None


def from_capture(detector,auxiliary,segment,*,navigation=False,cache=None):
    from mask_link import evidence
    links=[]
    from vision import Tracker,radar_points,to_body
    tracker=Tracker(association_frames=10)
    history=[]
    if cache is None:cache=FrameCache()
    lane=measured_lane(cache) if navigation else None
    for age in (30,20,10,0):
        with np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/f'scene_occluded_ped_{age}.npz') as snap:
            frame=int(snap['frame'])
            raw=snap['radar'].tobytes()
            h=snap['hist'][-1]
            # Associate at each capture pose before projecting to the latest body frame.
            c,s=np.cos(h[2]),np.sin(h[2])
            dyn=(h[3:7].reshape(2,2)@np.array([[c,s],[s,-c]])).ravel()
            boxes,masks=cache.infer(frame,snap['arr_0'],detector,auxiliary,segment)
            pose=tuple(h[:3])
            tracker.step(frame,pose,np.hypot(*dyn[:2]),boxes,radar_points(raw),
                         road=None if lane is None else np.array([to_body(pose,*p) for p in lane]))
            cmd=snap["command"] if navigation else [0.,1.,0.,0.]
            history.append((frame,dyn,cmd,tracker.predict(frame,pose)))
            links.append((frame,history[-1][-1],masks))
    matches=evidence(links)
    for (_,_,_,tracks),e in zip(history,matches):
        for t in tracks:t['mask_run']=t['id'] in e['continued']
    return encode(history),history[-1][-1],matches
