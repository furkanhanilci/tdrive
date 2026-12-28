from identify import *
from actuator import Servo
from dynamics import sat
def closed(j,p,z,v,a,g,pitch):
    speed=50/3.6 if j<160 else 0.
    want=sat(1.35*(speed-v),-4,3.05)
    u=servos[p].step(v,a,g,want,pitch,j>=168 and j<189 and p==5,False,p!=1,p!=2)
    return u, [3,3,3,2,4,3,None,2 if v<7 else 3][p]
servos=[Servo() for _ in range(8)]
bench(list(range(8)),245,closed,sys.argv[1])
