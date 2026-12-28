"""Stationary development photographs only. Never accepted as driving runs."""
from stimulus import *
from sensors import *
from pathlib import Path
import json
def take(w,idx,sc):
    items=[]
    try:
        start,path=road(w,idx,178)
        ego=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),start)
        items.append(ego)
        traffic=Traffic(w,items,sc,path,idx)
        sensors=Sensors(w,ego,items)
        for loc in ([0,14,28,42,56,70,84,98,112,126] if sc=='clear' else [36,48,60,68,76,82]):
            t=path[loc//2]
            ego.set_transform(carla.Transform(t.location+carla.Location(z=.20),t.rotation))
            for _ in range(12):f=w.tick()
            imgs,radar,mask=sensors.read(f)
            stem=str(out/(str(idx)+'_'+sc+'_'+str(loc)))
            for suffix,im in zip(['','_left','_right','_ins'],[*imgs[:3],mask]):
                assert cv2.imwrite(stem+suffix+'.png',im)
            ids=mask[:,:,0].astype(int)*256+mask[:,:,1]
            truth={a.type_id:[a.id,int((ids==a.id%65536).sum()),a.get_location().distance(ego.get_location())] for a in traffic.actors}
            with open(stem+'.json','w') as fp:json.dump(dict(frame=f,pose=position(ego),actors=truth,radar=np.frombuffer(radar,dtype='f').tolist(),ref=[(a.location.x,a.location.y) for a in path[loc//2:loc//2+15]],lights=[str(a.state) for a in w.get_actors().filter('traffic.traffic_light') if a.get_location().distance(ego.get_location())<60]),fp)
            print(stem,truth,flush=True)
    finally:discard(w,items)
if __name__=='__main__':
    out=Path('.local/photos')
    out.mkdir(exist_ok=True)
    w=prepare(connect(),'Town04',105,False)
    for idx,sc in [(18,'occluded_ped'),(18,'visible_ped'),(107,'van_only'),(101,'clear'),(15,'clear'),(18,'clear')]:take(w,idx,sc)
