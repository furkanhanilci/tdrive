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
from vcu import request
from m15_bridge import Endpoint,mkz_blueprint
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
        a=w.spawn_actor(mkz_blueprint(w) if name=="vehicle.lincoln.mkz_2020" else lib.find(name),t,attach_to=attach)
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
        def excite(actor,key,targets):
            e=Endpoint(actor,w,key)
            speeds=[]
            for i,(speed,steer) in enumerate(targets):
                frame=w.get_snapshot().frame
                d=dict(frame=frame,emergency=speed is None,gate_start=time.monotonic_ns(),reference=key+str(i))
                if speed is None:d.update(cmd=[0.,0.,.95])
                else:d.update(vcu=request(speed,2.5,steer))
                e.send(i,d,frame)
                speeds.append([a.get_velocity().length() for a in (actor,fixture)])
            return speeds
        speeds=excite(lead,'lead',[(2.,0.)]*36+[(None,0.)]*15+[(3.,0.)]*49)
        save('resume',lead_resume(*zip(*speeds),trigger=36),speeds)
        discard(w,actors)
        actors=[]
        fixture=add(car,start)
        lead=add(car,pose(8))
        lead.set_simulate_physics(False)
        add('sensor.other.collision',carla.Transform(),fixture).listen(
            lambda e:contacts.append((e.frame,e.other_actor.id)))
        tick(28)
        excite(fixture,'hit',[(6.,0.)]*70)
        time.sleep(.1)
        save('collision',any(item[1]==lead.id for item in contacts),contacts)
        discard(w,actors)
        actors=[]
        road=w.get_map()
        wp=next(p for p in road.generate_waypoints(20.) if not p.is_junction and p.lane_width>3
                and p.get_left_lane() is not None and p.get_left_lane().lane_type==carla.LaneType.Driving
                and p.lane_id*p.get_left_lane().lane_id>0 and p.left_lane_marking.type!=carla.LaneMarkingType.NONE
                and abs(p.transform.rotation.pitch)<1 and len(p.next(20))==1 and not p.next(20)[0].is_junction)
        init=wp.transform
        init.location.z+=.45
        fixture=add(car,init)
        add('sensor.other.lane_invasion',carla.Transform(),fixture).listen(
            lambda e:lanes.append(e.frame))
        tick(28)
        excite(fixture,'lane',[(5.,-.38)]*80)
        time.sleep(.15)
        last=road.get_waypoint(fixture.get_location())
        save('lane',bool(lanes),[wp.road_id,wp.lane_id,last.road_id,last.lane_id,lanes])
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
        target_id=None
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
                unique,count=np.unique(data[data[:,:,2]==12][:,:2],axis=0,return_counts=True)
                print('instance channels',ped.id,unique[:8],count[:8],flush=True)
                # Instance colours may encode a mesh ID, not the Python actor ID.
                # Only one pedestrian is spawned. Bind its unique colour in the
                # matched unobstructed exposure. Reject ambiguous identity.
                pedestrian=data[:,:,2]==12
                if not present and pedestrian.any():raise ValueError('negative control')
                if present and not block:
                    keys=np.unique(ids[pedestrian])
                    if len(keys)!=1:raise ValueError('instance ambiguity')
                    target_id=int(keys[0])
                masks[block,present]=(str(cam.get_transform()),pedestrian & (ids==target_id))
        save('visibility',visibility(masks),[int(x.sum()) for _,x in masks.values()])
    finally:
        discard(w,actors)


if __name__=='__main__':
    if os.environ['CARLA_PORT']!='28940':raise ValueError('isolated server only')
    with Path(sys.argv[1]).open('x') as out:
        def save(kind,result,raw):
            print(json.dumps(dict(kind=kind,result=result,raw=raw)),file=out,flush=True)
        check(prepare(connect(),'Town04',307,False),save)
