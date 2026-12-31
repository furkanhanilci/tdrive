"""Exact segment projection with an axis-aligned lower bound."""
import math

def route_margin(points):
    segments = []
    for (x, y), (bx, by) in zip(points, points[1:]):
        dx, dy = bx-x, by-y
        length2 = dx*dx + dy*dy
        # Use the rounded reconstructed endpoint, as in the scalar projection.
        ex, ey = x+dx, y+dy
        segments.append((min(x, ex), max(x, ex), min(y, ey), max(y, ey),
                         x, y, dx, dy, length2))

    def margin(px, py):
        best = 1e9
        for left, right, bottom, top, x, y, dx, dy, length2 in segments:
            if left-px > best or px-right > best or bottom-py > best or py-top > best:
                continue
            if length2 < 1e-9:
                d = math.hypot(px-x, py-y)
            else:
                t = ((px-x)*dx + (py-y)*dy)/length2
                t = 0.0 if t < 0 else 1.0 if t > 1 else t
                d = math.hypot(px-(x+t*dx), py-(y+t*dy))
            if d < best:
                best = d
        return 5.5-best
    return margin

def positions(poses, route):
    """Batch projection with minimum progress resolving exact distance ties."""
    import numpy as np
    a,b,offset,length=zip(*route)
    a=np.asarray(a)
    d=np.asarray(b)-a
    dp=np.asarray(poses)[:,None,:2]-a
    t=np.clip((dp*d).sum(2)/(d*d).sum(1),0.,1.)
    z=dp-t[:,:,None]*d
    dist=np.hypot(z[:,:,0],z[:,:,1])
    best=dist.min(1)
    progress=np.where(dist==best[:,None],offset+t*length,np.inf).min(1)
    return tuple(zip(best.tolist(),progress.tolist()))
