"""CARLA evaluator. No control permission, labels or actors sent to a driver."""
import csv
import hashlib
import json
import os
import sys
from pathlib import Path
from sensors import Sensors, discard
from stream_audit import StreamAudit
from world_setup import connect, prepare

LOCK = 'f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663'


def survey(out):
    raw = Path('scenarios_manifest.json').read_bytes()
    roads = Path('reports/pre_antigravity/roads.csv')
    doc = json.loads(raw)
    if (os.environ['CARLA_PORT'] != '28940' or hashlib.sha256(raw).hexdigest() != LOCK or
            hashlib.sha256(roads.read_bytes()).hexdigest() != doc['routes_sha256']):
        raise ValueError('survey isolation')
    specs = {s['id']:s for s in doc['scenarios'] if s['closed']}
    rows = [r for r in csv.DictReader(roads.read_text().splitlines()) if r['id'] in specs]
    if len(rows) != 480 or {r['id'] for r in rows} != set(specs):
        raise ValueError('subset drift')
    client = connect()
    folder = Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps/OpenDrive'
    with out.open('x') as stream:
        for town in sorted({r['town'] for r in rows}, key=lambda t:(t!='Town04', t)):
            print(town, flush=True)
            world = prepare(client, town, 307, False)
            m = world.get_map()
            digest = hashlib.sha256((folder/(town+'.xodr')).read_bytes()).hexdigest()
            bp = world.get_blueprint_library().find('vehicle.lincoln.mkz_2020')
            for row in rows:
                if row['town'] != town:
                    continue
                spec = specs[row['id']]
                if spec['map_sha256'] != digest or row['route_sha256'] != spec['route_sha256']:
                    raise ValueError('route drift')
                items, frames = [], []
                record = dict(id=row['id'], town=town, frames=frames, scope='rig_only', scale=spec['scale'])
                try:
                    wp = m.get_waypoint_xodr(int(row['road']),int(row['lane']),float(row['s']))
                    if wp is None or wp.is_junction:
                        raise ValueError('spawn geometry')
                    pose = wp.transform
                    pose.location.z += .6
                    ego = world.spawn_actor(bp,pose)
                    items.append(ego)
                    audit = StreamAudit()
                    rig = Sensors(world,ego,items)
                    for _ in range(12):
                        world.tick()
                    for _ in range(5):
                        frame = world.tick()
                        views, radar, _ = rig.read(frame)
                        frames.append(audit.observe(frame,views,radar))
                    # A static scene can repeat pixels. Flag rather than infer motion.
                    record['status'] = 'repeat_review' if max(audit.runs)==5 else 'sensors_only'
                except (ValueError,RuntimeError) as exc:
                    record.update(status='invalid',error=str(exc))
                finally:
                    print(json.dumps(record,allow_nan=False),file=stream,flush=True)
                    os.fsync(stream.fileno())
                    discard(world,items)


if __name__=='__main__':
    survey(Path(sys.argv[1]))
