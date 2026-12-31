"""One-step estimator, with bounded innovation and excitation gates."""
import math

class Observer:
    def __init__(self,rate):
        if not 0<rate<=1:raise ValueError('rate')
        self.rate=rate
        self.gain=0.
        self.yaw_bias=0.
        self.last=None

    @staticmethod
    def nominal(speed):
        knots=[(2,1.135),(5,1.073),(8,1.042),(11,1.013)]
        for (a,x),(b,y) in zip(knots,knots[1:]):
            if speed<=b:return x+(y-x)*max(0,speed-a)/(b-a)
        return knots[-1][1]

    def update(self,v,r,d,u):
        if not all(map(math.isfinite,(v,r,d,u))) or abs(u)>1:
            self.last=None
            raise ValueError('invalid telemetry')
        if self.last:
            old,pred,yaw=self.last
            if abs(old)>.025 and abs(d-pred)<.03:
                residual=(d-pred)/old
                self.gain+=self.rate*(max(-.08,min(.08,residual))-self.gain)
            self.yaw_bias+=self.rate*(max(-.04,min(.04,r-yaw))-self.yaw_bias)
        raw=self.nominal(v)*u
        yaw=r+.25*(v*math.tan(d)/2.86-r)
        self.last=u,raw,yaw
        return dict(raw=raw,adapted=raw+u*self.gain,yaw_raw=yaw,yaw_est=yaw+self.yaw_bias)
