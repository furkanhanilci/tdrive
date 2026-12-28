"""Town04 parallel launch profiles. Free-roll tests, no interaction with the bridge."""
from calibrate import world
import carla,math,json
import os
from pathlib import Path
gear=os.getenv('FIRST')=='1'
c,w=world()
m=w.get_map()
assert m.name.endswith('Town04')
spots=[]
for tf in m.get_spawn_points():
    if abs(tf.rotation.pitch)>.3 or any(tf.location.distance(p.location)<18 for p in spots):continue
    if m.get_waypoint(tf.location).is_junction:continue
    spots.append(tf)
    if len(spots)==24:break
assert len(spots)==24
bp=w.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
rows=[]
for shift in (0,7,14,21):
    cars=[]
    try:
        for tf in spots:cars.append(w.spawn_actor(bp,tf))
        for t in range(115):
            for i,car in enumerate(cars):
                profile=(i+shift)%24
                cap=.14+.02*(profile%12)
                rate=[.028,.012][profile//12]
                v=car.get_velocity()
                a=car.get_acceleration()
                sp=math.hypot(v.x,v.y)
                if t>20:rows.append([shift,i,profile,t,sp,math.hypot(a.x,a.y)])
                car.apply_control(carla.VehicleControl(manual_gear_shift=gear,gear=int(gear),brake=.5 if t<20 else 0.,throttle=min(cap,max(0,t-19)*rate)))
            w.tick()
    finally:
        for car in cars:car.destroy()
        w.tick()
Path('outputs/v2/launch_first.json' if gear else 'outputs/v2/launch_eval.json').write_text(json.dumps(rows))
for p in range(24):
    peaks=[max(r[5] for r in rows if r[2]==p and r[0]==s) for s in (0,7,14,21)]
    print(p,[round(a,2) for a in peaks],round(min(r[4] for r in rows if r[2]==p and r[3]==114),2))
