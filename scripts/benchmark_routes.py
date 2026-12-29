"""Evaluator-only OpenDRIVE and spawn checks. Never imported by an agent."""
import csv,hashlib,json,math,os,random,sys
from pathlib import Path


def pick_route(m,starts,s,trace=None,points=None):
    import carla
    rng=random.Random(s['seed'])
    best=None
    for attempt in range(24):
        p=rng.choice(starts)
        if p.is_junction or p.lane_width<2.35:
            continue
        origin=p
        step=5
        keys=set()
        ids=[]
        coords=[]
        dist=curve=grade=turns=0.
        conditions=[]
        spawn=None
        target=s['events'][0]['at_m']
        for _ in range(2*math.ceil(s['length_m']/step)):
            xyz=p.transform.location
            key=(p.road_id,p.lane_id,int(p.s/5))
            if points is not None:coords.append((xyz.x,xyz.y))
            keys.add(key)
            ids.append(key)
            if spawn is None and dist>=s['spawn_gap_m']:
                spawn=round(origin.transform.location.distance(xyz),2)
            nexts=sorted(p.next(step),key=lambda q:(q.road_id,q.lane_id,q.s))
            if not nexts: break
            q=rng.choice(nexts)
            length=xyz.distance(q.transform.location)
            if not .5<=length<=7.5:break
            yaw=abs((q.transform.rotation.yaw-p.transform.rotation.yaw+180)%360-180)
            if abs(dist-target)<=20:
                adj=[p.get_left_lane(),p.get_right_lane()]
                multi=any(a is not None and a.lane_type==carla.LaneType.Driving and a.lane_id*p.lane_id>0 for a in adj)
                grade=min(grade,100*(q.transform.location.z-xyz.z)/length)
                curve=max(curve,yaw)
                if p.is_junction:conditions.append('junction')
                if multi:conditions.append('multi_lane')
                if yaw>=2:conditions.append('curve')
            turns+=yaw
            dist+=length
            p=q
            if dist>=s['length_m']:break
        failures=[]
        if dist<s['length_m']:failures.append('disconnected')
        if not spawn or spawn<6:failures.append('spawn_clearance')
        if len(keys)/len(ids)<.60:failures.append('repeated_road')
        if s['geometry']!='driving' and s['geometry'] not in conditions:failures.append('event_geometry')
        if s['grade_pct'] and grade>s['grade_pct']+1:failures.append('grade')
        row=dict(id=s['id'],town=s['town'],seed=s['seed'],road=origin.road_id,lane=origin.lane_id,
                 s=round(origin.s,5),attempt=attempt,metres=round(dist,2),spawn_distance=spawn,
                 distinct_pct=round(100*len(keys)/len(ids),2),curve_deg=round(curve,3),
                 min_grade=round(grade,2),turn_deg=round(turns,2),
                 route_sha256=hashlib.sha256(json.dumps(ids).encode()).hexdigest(),
                 status='|'.join(failures) or 'geometry_only')
        if best is None or len(failures)<best[0]:
            best=len(failures),row
        if not failures:
            if points is not None:points.extend(coords)
            if trace is not None:trace.extend(ids)
            break
    if best is None:raise ValueError(s['id'])
    return best[1]


def offline(doc,out):
    import carla
    root=Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps/OpenDrive'
    rows=[]
    from generate_scenarios import TOWNS
    maps={}
    used=set()
    for town in TOWNS:
        data=(root/(town+'.xodr')).read_bytes()
        m=carla.Map(town,data.decode())
        starts=sorted(m.generate_waypoints(15.),key=lambda p:(p.road_id,p.lane_id,p.s))
        maps[town]=(m,starts,hashlib.sha256(data).hexdigest())
    for s in doc['scenarios']:
        k=TOWNS.index(s['town'])
        collisions=0
        for attempt in range(33):
            town=TOWNS[(k//4)*4+(k+attempt)%4]
            m,starts,digest=maps[town]
            spec=dict(s,town=town,seed=s['seed']+attempt*10000000000)
            row=pick_route(m,starts,spec)
            if attempt==0:
                rejection=row['status']
            if row['status']=='geometry_only':
                if row['route_sha256'] in used:
                    collisions+=1
                    row['status']='duplicate'
                    continue
                used.add(row['route_sha256'])
                break
        rows.append(dict(map_sha256=digest,initial=s['town'],original_status=rejection,
                         duplicate_retries=collisions,rebind=attempt,**row))
        if not len(rows)%240:print(len(rows),flush=True)
    with out.open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def live(doc,table,out):
    """Survey selected ego spawns and sensor streams. No stimulus or driving claim."""
    from world_setup import connect,prepare
    from sensors import Sensors,discard
    import numpy as np
    if os.environ['CARLA_PORT']!='28940':raise ValueError('isolation')
    scenarios={s['id']:s for s in doc['scenarios']}
    world=prepare(connect(),'Town04',307,True)
    m=world.get_map()
    chosen=set()
    with table.open() as inp,out.open('x') as log:
        for row in csv.DictReader(inp):
            s=scenarios[row['id']]
            if int(row.get('duplicate_retries',0)):continue  # Preserve the original pilot selection.
            if row['town']!='Town04' or row['status']!='geometry_only' or (s['package'],s['scale']) in chosen:continue
            chosen.add((s['package'],s['scale']))
            items=[]
            record=dict(id=s['id'],route_sha256=row['route_sha256'],package=s['package'],scope='ego_spawn_and_sensors')
            try:
                wp=m.get_waypoint_xodr(int(row['road']),int(row['lane']),float(row['s']))
                if wp is None:raise ValueError('no spawn')
                tf=wp.transform
                tf.location.z+=.6
                bp=world.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
                ego=world.spawn_actor(bp,tf)
                items.append(ego)
                rig=Sensors(world,ego,items)
                for _ in range(12):frame=world.tick()
                data=[]
                for _ in range(5):
                    frame=world.tick()
                    views,radar,_=rig.read(frame)
                    data.append([frame,len(radar),*[float(im[:,:,:3].std()) for im in views]])
                if any(len(r)!=8 or min(r[2:])<1. for r in data):
                    raise ValueError('bad views')
                record.update(status='sensors_only',frames=data)
            except (RuntimeError,ValueError) as exc:
                record.update(status='invalid',error=str(exc))
            finally:
                discard(world,items)
            print(json.dumps(record),file=log,flush=True)

if __name__=='__main__':
    path=Path(sys.argv[1])
    doc=json.loads(path.read_bytes())
    if len(sys.argv)==3:offline(doc,Path(sys.argv[2]))
    else:live(doc,Path(sys.argv[2]),Path(sys.argv[3]))
