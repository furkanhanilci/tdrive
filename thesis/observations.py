"""Slots of the correction layer, from the driver's own evidence only."""
import numpy as np

from correction import PARTS
from intent_json import SCHEMA, parse

COMMENT = sum(len(v) for v in SCHEMA.values())
AT = np.arange(5., 41., 5.)
REACH = 40.
PATH_SCALE = np.array([40., 5., 1.])


def text_block(command, comment):
    """The spoken command and the language model's reading of the scene."""
    said = parse(comment)
    return np.r_[np.asarray(command, float), [float(said[k] == v) for k, values in SCHEMA.items() for v in values]]


def lane_block(road, seen, tracks, lamp):
    offset = np.interp(AT, *np.asarray(road, float).T)/5. if seen else np.zeros(len(AT))
    lead, pace, person, near = REACH, 0., REACH, 0
    for t in tracks:
        if not 0 < t['x'] < REACH:
            continue
        side = abs(t['y']-(np.interp(t['x'], *np.asarray(road, float).T) if seen else 0.))
        near += 1
        if t.get('kind') == 'pedestrian' and side < 4.:
            person = min(person, t['x'])
        elif side < 1.75 and t['x'] < lead:
            lead, pace = t['x'], t['vx']
    lamp = REACH if lamp is None else min(REACH, max(0., lamp))
    return np.r_[offset, float(seen), lead/REACH, pace/15., person/REACH, min(near, 10)/10., lamp/REACH]


def build(path, speed, accel, yaw_rate, navigation, visual, command, comment, road, seen, tracks, lamp):
    """The turn class of the target is a word. It enters with the command, not with the numbers."""
    p = np.asarray(path, float)/PATH_SCALE
    parts = dict(path=p.ravel(), motion=np.r_[speed/15., accel/5., yaw_rate],
                 target=np.r_[navigation['forward_m']/40., navigation['right_m']/20.], visual=np.asarray(visual, float),
                 text=text_block(command, comment), lane=lane_block(road, seen, tracks, lamp))
    for k, v in parts.items():
        if len(v) != PARTS[k] or not np.isfinite(v).all():
            raise ValueError(('slot', k, len(v)))
    return np.concatenate([parts[k] for k in PARTS]).astype(np.float32)
