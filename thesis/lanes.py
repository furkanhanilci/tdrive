"""Lane use of a finished drive, read from the map by the referee. No driver sees any of this.

usage: lanes.py FOLDER...      (each FOLDER holds drives)
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

from route_judge import HALF_LANE, Progress


def kind(here, yaw, side):
    """Name of the place of the car: route, beside (same direction), junction, oncoming or off.

    yaw is the heading of the route in degrees, side the distance to it. The nearest lane of the map may be the opposite one.
    """
    if here is not None and str(here.lane_type) == 'Shoulder' and abs(side) <= HALF_LANE:
        return 'route'                 # some routes begin on a lane the map calls a shoulder
    if here is None or str(here.lane_type) != 'Driving':
        return 'off'
    if here.is_junction:
        return 'junction'
    if abs((here.transform.rotation.yaw-yaw+180) % 360-180) > 90:
        return 'oncoming'
    return 'beside' if abs(side) > HALF_LANE else 'route'


def under(x, y, exact, nearest):
    """Lane the point lies in. Inside junctions the map sometimes answers nothing or a shoulder well within a driving lane."""
    here = exact(x, y)
    if here is not None and str(here.lane_type) == 'Driving':
        return here
    lane = nearest(x, y)
    at = None if lane is None else lane.transform.location
    return lane if at is not None and math.hypot(at.x-x, at.y-y) < lane.lane_width/2 else here


def share(rows, metres):
    """Part of the route driven outside the allowed lanes, and part driven in the lane beside. rows are (station, name)."""
    out = dict(wrong=0., beside=0.)
    for (a, _), (b, name) in zip(rows, rows[1:]):
        k = 'wrong' if name in ('off', 'oncoming') else name
        if k in out:
            out[k] += max(0., b-a)/max(metres, 1e-9)
    return out


def read(folder, maps={}):
    import carla
    spec = json.loads((folder/'spec.json').read_text())
    if spec['town'] not in maps:
        path = next((Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps').rglob(spec['town']+'.xodr'))
        maps[spec['town']] = carla.Map(spec['town'], path.read_text())
    m, p = maps[spec['town']], Progress(spec['line'])
    way = [m.get_waypoint(carla.Location(x, y, 0.)) for x, y in spec['line']]
    spot = np.array([(q.transform.location.x, q.transform.location.y) for q in way])
    rows = []
    for x in (folder/'referee.jsonl').open():
        r = json.loads(x)
        s, side = p.step(r['x'], r['y'])
        i = max(0, min(int((p.at <= s).sum())-1, len(p.line)-2))
        (ax, ay), (bx, by) = p.line[i], p.line[i+1]
        near = way[int(((spot-(r['x'], r['y']))**2).sum(1).argmin())]
        z = near.transform.location.z
        here = under(r['x'], r['y'], lambda x, y: m.get_waypoint(carla.Location(x, y, z), project_to_road=False, lane_type=carla.LaneType.Any),
                     lambda x, y: m.get_waypoint(carla.Location(x, y, z)))
        rows.append((s, kind(here, math.degrees(math.atan2(by-ay, bx-ax)), side)))
    return share(rows, rows[-1][0]-rows[0][0])


if __name__ == '__main__':
    for f in sys.argv[1:]:
        for d in sorted(Path(f).iterdir()):
            if (d/'referee.jsonl').exists():
                print(json.dumps(dict(id=d.name, **{k: round(v, 4) for k, v in read(d).items()})))
