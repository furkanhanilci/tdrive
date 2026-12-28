from calibrate import world
from experiments import carla_extended_campaign as c
import numpy as np
cl,w=world()
if not w.get_map().name.endswith("Town04"):
    cl.load_world("Town04")
    cl,w=world()
m=w.get_map()
p=m.get_spawn_points()[26].location
a=m.get_waypoint(p)
chain=[a]
for _ in range(16):
    a=a.next(6.)[0]
    chain.append(a)
print([(x.road_id,x.lane_id,int(x.transform.rotation.yaw)) for x in chain])
print(np.round(c._route_waypoints(m,p,a.transform.location),1))
