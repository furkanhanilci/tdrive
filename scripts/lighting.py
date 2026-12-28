"""Town04 camera signal validation. Stationary only. No call from policy or control."""
from sensors import Sensors,discard
from stimulus import *
from pathlib import Path
import cv2,json
from course import lights
def dataset():
    out=Path('.local/signals')
    out.mkdir(exist_ok=True)
    w=prepare(connect(),'Town04',63,False)
    spawned=[]
    start,path=road(w,308,156)
    d,a,line=lights(w,path)[0]
    print(d,a.id,str(a.get_location()),str(line))
    try:
        car=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),start)
        spawned.append(car)
        sensors=Sensors(w,car,spawned)
        for gap in (70,60,50,40,30,20,10,6):
            t=path[(d-gap)//2]
            car.set_transform(carla.Transform(t.location+carla.Location(z=.2),t.rotation))
            for color in ['Red','Green','Yellow']:
                a.freeze(True)
                a.set_state(getattr(carla.TrafficLightState,color))
                for _ in range(12):f=w.tick()
                im,radar,mask=sensors.read(f)
                print(gap,color,a.get_state(),int((mask[:,:,2]==7).sum()),flush=True)
                stem=str(out/f'{gap}_{color}')
                for name,i in [('',im[0]),('_ins',mask)]:
                    if not cv2.imwrite(stem+name+'.png',i):raise RuntimeError(stem)
    finally:
        a.freeze(False)
        discard(w,spawned)
if __name__=='__main__':dataset()
