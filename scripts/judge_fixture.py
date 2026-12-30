"""Isolated evaluator stimuli. No ego agent, driving-command writer or policy imports."""
import json
import os
import queue
from pathlib import Path
import sys
import time
import carla
import numpy as np
from sensors import discard
from world_setup import connect,prepare
from event_judge import visibility,bumper_crossing,lead_resume


def check(w,save):
    lib=w.get_blueprint_library()
    actors=[]
    start=w.get_map().get_spawn_points()[107]
    forward=start.get_forward_vector()
    right=start.get_right_vector()
    def pose(x,y=0,z=0):
        return carla.Transform(start.location+forward*x+right*y+carla.Location(z=z),start.rotation)
    def add(name,t,attach=None):
        a=w.spawn_actor(lib.find(name),t,attach_to=attach)
        actors.append(a)
        return a
    def tick(count):
        for _ in range(count):
            f=w.tick()
        return f
    try:
        car='vehicle.lincoln.mkz_2020'
        fixture=add(car,start)
        lead=add(car,pose(12))
        contacts=[]
        lanes=[]
        add('sensor.other.collision',carla.Transform(),fixture).listen(
            lambda e:contacts.append((e.frame,e.other_actor.id)))
        add('sensor.other.lane_invasion',carla.Transform(),fixture).listen(
            lambda e:lanes.append(e.frame))
        tick(28)
        if contacts or lanes:raise ValueError('negative control')
        speeds=[]
        for i in range(22):
            if i in (0,8,14):
                lead.set_target_velocity(forward*({0:2.,8:0.,14:3.}[i]))
            tick(1)
            speeds.append([a.get_velocity().length() for a in (lead,fixture)])
        save('resume',lead_resume(*zip(*speeds),trigger=8),speeds)
        lead.set_target_velocity(forward*(-15.))
        for _ in range(32):
            tick(1)
            if contacts:break
        save('collision',any(item[1]==lead.id for item in contacts),contacts)
        fixture.set_target_velocity(right*7.)
        tick(16)
        time.sleep(.15)
        save('lane',bool(lanes),lanes)
    finally:
        discard(w,actors)
    actors=[]
    try:
        light=next(a for a in w.get_actors().filter('traffic.traffic_light*') if a.get_stop_waypoints())
        wp=light.get_stop_waypoints()[0]
        t=wp.transform
        p=t.location
        f=t.get_forward_vector()
        r=t.get_right_vector()
        point=lambda v:np.array([v.x,v.y])
        ends=[point(p+r*sgn*wp.lane_width*.5) for sgn in (-1.,1.)]
        marker=add(car,carla.Transform(p-f*6+carla.Location(z=.5),t.rotation))
        marker.set_simulate_physics(False)
        box=marker.bounding_box
        old=light.get_state()
        try:
            for label,state in [('green',carla.TrafficLightState.Green),('red',carla.TrafficLightState.Red)]:
                light.set_state(state)
                tips=[]
                for dx in [-.35,.35]:
                    marker.set_transform(carla.Transform(p+f*(dx-box.extent.x-box.location.x)+carla.Location(z=.5),t.rotation))
                    tick(2)
                    tips.append(point(marker.get_transform().transform(
                        carla.Location(x=box.extent.x+box.location.x))))
                hit=bumper_crossing(*tips,*ends,point(f),light.get_state()==carla.TrafficLightState.Red)
                save(label,hit,[v.tolist() for v in tips])
        finally:
            light.set_state(old)
    finally:
        discard(w,actors)
    actors=[]
    try:
        cam=add('sensor.camera.instance_segmentation',pose(0,0,1.3))
        frames=queue.Queue()
        cam.listen(frames.put)
        ped=add('walker.pedestrian.0001',pose(15,0,.9))
        ped.set_simulate_physics(False)
        masks={}
        for block in [False,True]:
            if block:
                van=add('vehicle.mercedes.sprinter',pose(9))
                van.set_simulate_physics(False)
            for present in [False,True]:
                ped.set_transform(pose(15 if present else -12,0,.9))
                f=tick(4)
                im=frames.get(timeout=5.)
                while im.frame<f:im=frames.get(timeout=5.)
                if im.frame!=f:raise ValueError('frame')
                data=np.frombuffer(im.raw_data,np.uint8).reshape(im.height,im.width,4)
                ids=data[:,:,1].astype(int)+256*data[:,:,0].astype(int)
                masks[block,present]=(str(cam.get_transform()),ids==ped.id%65536)
        save('visibility',visibility(masks),[int(x.sum()) for _,x in masks.values()])
    finally:
        discard(w,actors)


if __name__=='__main__':
    if os.environ['CARLA_PORT']!='28940':raise ValueError('isolated server only')
    with Path(sys.argv[1]).open('x') as out:
        def save(kind,result,raw):
            print(json.dumps(dict(kind=kind,result=result,raw=raw)),file=out,flush=True)
        check(prepare(connect(),'Town04',307,False),save)
