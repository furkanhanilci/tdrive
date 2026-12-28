from world_setup import *
import sys,json
def describe(w,dist):
    m=w.get_map()
    out=[]
    for i,t in enumerate(m.get_spawn_points()):
        wp=m.get_waypoint(t.location)
        f=t.get_forward_vector()
        pts=[wp]
        for _ in range(dist//5):
            nxt=pts[-1].next(5.)
            if not nxt:break
            pts.append(nxt[0])
        if len(pts)<dist//5+1:continue
        cross=max(abs((p.transform.location.x-t.location.x)*f.y-(p.transform.location.y-t.location.y)*f.x) for p in pts)
        slope=max(abs(p.transform.rotation.pitch) for p in pts)
        j=sum(p.is_junction for p in pts)
        out.append((round(cross+slope+.1*j,3),i,round(cross,3),round(slope,3),j,round(t.location.x,1),round(t.location.y,1),round(t.rotation.yaw,1)))
    return sorted(out)
if __name__=='__main__':
    w=prepare(connect(),sys.argv[1],101,False)
    for d in (100,150,200):
        info=describe(w,d)
        print(d,info[:10])
        open(os.environ['BASE']+'/records/'+sys.argv[1]+str(d)+'.json','w').write(json.dumps(info))
