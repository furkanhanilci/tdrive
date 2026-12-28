"""Route design and scoring only. Never sends road, light metadata or truth to the policy."""
from world_setup import connect,math,np
import json,sys
def lights(w,path,lookup=None):
    road=np.array([[p.location.x,p.location.y] for p in path])
    out=[]
    for a,stops in (lookup if lookup is not None else stop_points(w)):
        for wp in stops:
            t=wp.transform
            v=t.get_forward_vector()
            y=t.location
            nearest=np.linalg.norm(road-[y.x,y.y],axis=1)
            i=int(nearest.argmin())
            u=path[i].get_forward_vector()
            if nearest[i]<1.9 and u.x*v.x+u.y*v.y>.9:out.append((i*2,a,t))
    return sorted(out,key=lambda r:r[0])
def stop_points(w):return [(a,a.get_stop_waypoints()) for a in w.get_actors().filter("traffic.traffic_light")]
def courses():
    w=connect().get_world()
    m=w.get_map()
    lookup=stop_points(w)
    records=[]
    for i,t in enumerate(m.get_spawn_points()):
        wp=m.get_waypoint(t.location)
        path=[]
        for _ in range(81):
            path.append(wp.transform)
            links=wp.next(2.)
            if not links:break
            wp=links[0]
        if len(path)<81:continue
        s=lights(w,path,lookup)
        turns=np.unwrap(np.radians([p.rotation.yaw for p in path]))
        dh=np.diff(turns)
        grade=np.max(np.abs([(p.rotation.pitch+180)%360-180 for p in path]))
        angle=math.degrees(np.ptp(turns))
        max_k=max(abs(dh))*.5
        records.append(dict(idx=i,angle=angle,maxk=max_k,grade=grade,lights=[t[0] for t in s]))
    print(len(records),m.name)
    with open('records/'+m.name.split('/')[-1]+'_courses.json','w') as f:json.dump(records,f)
if __name__=='__main__':courses()
