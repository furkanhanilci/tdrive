# cython: language_level=3
"""Cython implementation of the route surrogate only, never used as camera inference."""
from libc.math cimport hypot,sin,cos,atan2,sqrt,fmin,fmax,round as rnd
from libcpp.vector cimport vector

def roll(pts,double v,double target,double offset,times):
    cdef vector[double] xs,ys,arc
    cdef double t=0,s=0,x=0,y=0,yaw=0,h,total,ld,lx,ly,a,dx,dy,frac,k,dv,mid,u,ramp
    cdef int i,j,n,q=0
    if len(pts)<2:pts=[(0.,0.),(25.,0.)]
    for i in range(len(pts)):
        xs.push_back(pts[i][0])
        ys.push_back(pts[i][1])
        arc.push_back(0. if not i else arc[i-1]+hypot(xs[i]-xs[i-1],ys[i]-ys[i-1]))
    total=fmax(arc.back(),.001)
    result=[]
    for val in times:
        u=val
        n=max(1,<int>rnd((u-t)/.05))
        h=(u-t)/n
        for j in range(n):
            t+=h
            ld=fmin(total,s+fmax(4.5,fmin(11,3.5+.75*v)))
            while q+2<arc.size() and arc[q+1]<ld:q+=1
            while q>0 and arc[q]>=ld:q-=1
            frac=fmin(1,fmax(0,(ld-arc[q])/fmax(1e-6,arc[q+1]-arc[q])))
            dx=xs[q+1]-xs[q]
            dy=ys[q+1]-ys[q]
            a=atan2(dy,dx)
            ramp=fmin(1,t/1.5)*offset
            lx=xs[q]+frac*dx-ramp*sin(a)-x
            ly=ys[q]+frac*dy+ramp*cos(a)-y
            k=fmax(-.24,fmin(.24,2*(-lx*sin(yaw)+ly*cos(yaw))/fmax(4,lx*lx+ly*ly)))
            dv=fmin(target,sqrt(3.2/fmax(1e-3,abs(k))))-v
            v=fmax(0,v+fmax(-3.5*h,fmin(2.4*h,dv)))
            mid=yaw+.5*v*k*h
            x+=v*cos(mid)*h
            y+=v*sin(mid)*h
            yaw=atan2(sin(yaw+v*k*h),cos(yaw+v*k*h))
            s=fmin(total,s+v*h)
        result.append((x,y,yaw))
    return tuple(result)

def clearance(a,b):
    """Exact SAT and vertex-edge metric for two non-degenerate rectangles."""
    cdef double x[2][4]
    cdef double y[2][4]
    cdef double nx,ny,dx,dy,la,lb,ha,hb,t,px,py,sq,value
    cdef double best=1e300
    cdef int i,j,k,u,z
    cdef bint separated=False
    if len(a)!=4 or len(b)!=4:raise ValueError("rectangle")
    for i in range(4):
        x[0][i],y[0][i]=a[i]
        x[1][i],y[1][i]=b[i]
    for k in range(2):
        for i in range(4):
            j=(i+1)%4
            nx=y[k][i]-y[k][j]
            ny=x[k][j]-x[k][i]
            la=lb=1e300
            ha=hb=-1e300
            for u in range(4):
                value=x[0][u]*nx+y[0][u]*ny
                la=fmin(la,value)
                ha=fmax(ha,value)
                value=x[1][u]*nx+y[1][u]*ny
                lb=fmin(lb,value)
                hb=fmax(hb,value)
            if ha<lb or hb<la:
                separated=True
                break
        if separated:break
    if not separated:return 0.
    for k in range(2):
        z=1-k
        for i in range(4):
            j=(i+1)%4
            dx=x[k][j]-x[k][i]
            dy=y[k][j]-y[k][i]
            sq=dx*dx+dy*dy
            if sq<=0:raise ValueError("zero length")
            for u in range(4):
                px=x[z][u]-x[k][i]
                py=y[z][u]-y[k][i]
                t=fmin(1,fmax(0,(px*dx+py*dy)/sq))
                best=fmin(best,hypot(px-t*dx,py-t*dy))
    return best
