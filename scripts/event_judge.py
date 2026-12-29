"""Evaluator-only geometry and stimulus tests. Never imported by the policy."""
import itertools
import math
import numpy as np


def footprint(x,y,heading,half_length,half_width):
    """Metres, CARLA XY, heading radians. Coordinates of the OBB centre, not the origin."""
    if not np.isfinite([x,y,heading,half_length,half_width]).all() or min(half_length,half_width)<=0:
        raise ValueError('invalid box')
    c,s=math.cos(heading),math.sin(heading)
    corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[half_length,half_width]
    return corners@np.array([[c,s],[-s,c]])+[x,y]


def area(p):
    x,y=p.T
    return abs(np.dot(x,np.roll(y,1))-np.dot(y,np.roll(x,1)))*.5


def intersection(a,b):
    """Convex clipping for positive orientation footprints."""
    points=list(a)
    for p,q in zip(b,np.roll(b,-1,axis=0)):
        if not points:
            return 0.
        normal=np.array([p[1]-q[1],q[0]-p[0]])
        old=points
        points=[]
        prev=old[-1]
        u=(prev-p)@normal
        for cur in old:
            v=(cur-p)@normal
            if (u>=0)!=(v>=0):
                points.append(prev+(cur-prev)*(u/(u-v)))
            if v>=0:
                points.append(cur)
            u,prev=v,cur
    return area(np.asarray(points)) if len(points)>=3 else 0.


def initial_overlaps(boxes):
    """Input id -> (footprint, min_z, max_z). Ignore bridges on distinct levels."""
    for poly,z0,z1 in boxes.values():
        if not np.isfinite([z0,z1]).all() or z0>=z1 or area(poly)<=0:
            raise ValueError('invalid height or footprint')
    return [(i,j) for (i,(p,l,h)),(j,(q,r,t)) in itertools.combinations(boxes.items(),2)
            if min(h,t)>max(l,r) and intersection(p,q)>1e-8]


def cut_in(corridor, actors, signed_lateral):
    """Reference corridor fixed at trigger, independent of subsequent ego avoidance."""
    if len(actors)!=len(signed_lateral) or len(actors)<2 or not np.isfinite(signed_lateral).all():
        raise ValueError('cut-in history')
    overlap=[intersection(corridor,b) for b in actors]
    iou=[n/(area(corridor)+area(b)-n) for b,n in zip(actors,overlap)]
    crossed=next((i for i in range(1,len(iou)) if iou[i]>0 and iou[i-1]==0 and
                  abs(signed_lateral[i])<abs(signed_lateral[i-1])),None)
    return dict(valid=crossed is not None,first=crossed,peak_iou=max(iou))


def visibility(captures):
    """Each key (occluder,pedestrian) maps to (pose+calibration digest, boolean target mask)."""
    if set(captures)!=set(itertools.product([False,True],repeat=2)):
        raise ValueError('incomplete factorial')
    if len({k for k,m in captures.values()})!=1:
        raise ValueError('unmatched poses')
    masks={k:v[1] for k,v in captures.items()}
    if len({m.shape for m in masks.values()})!=1 or any(m.ndim!=2 or m.dtype!=bool for m in masks.values()):
        raise ValueError('instance mask format')
    if any(masks[v,False].any() for v in (False,True)):
        raise ValueError('target in negative control')
    visible=int(masks[True,True].sum())
    ref=int(masks[False,True].sum())
    if not ref:
        return dict(valid=False,reason='zero_unobstructed_pixels',ratio=None)
    return dict(valid=visible<=ref,visible=visible,unobstructed=ref,ratio=visible/ref)


def bumper_crossing(before,after,line_a,line_b,forward,red):
    """Signed longitudinal crossing at the finite stop line, not the actor's pivot."""
    a,b,d=np.asarray(line_a),np.asarray(line_b),np.asarray(forward)
    t=b-a
    normal=np.array([t[1],-t[0]])
    if not np.isfinite([before,after,a,b,d]).all() or normal@d==0:
        raise ValueError('line frame')
    normal=normal*np.sign(normal@d)/np.linalg.norm(normal)
    u,v=(np.asarray(before)-a)@normal,(np.asarray(after)-a)@normal
    if not u<0<=v:
        return False
    hit=np.asarray(before)+u/(u-v)*np.subtract(after,before)
    return bool(red and 0<=(hit-a)@t<=t@t)


def lead_resume(lead_speeds,ego_speeds,trigger):
    """A valid lead stimulus does not require that the follower came to rest."""
    if len(lead_speeds)!=len(ego_speeds) or not 0<=trigger<len(lead_speeds):
        raise ValueError('unaligned speeds')
    stop=next((i for i in range(trigger,len(lead_speeds)) if lead_speeds[i]<.1),None)
    go=next((i for i in range(stop+1,len(lead_speeds)) if lead_speeds[i]>.5),None) if stop is not None else None
    return dict(valid=go is not None,stop=stop,resume=go,
                ego_stopped=any(v<.1 for v in ego_speeds[stop:go]) if go is not None else None)
