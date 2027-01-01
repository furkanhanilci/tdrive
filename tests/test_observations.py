"""What the trained layer is given. Camera, radar, own motion and the target, never the referee."""
import json

import numpy as np
import pytest

from correction import BLOCKS, size
from observations import COMMENT, build, lane_block, text_block

ROAD = np.c_[np.arange(1., 61.), np.zeros(60)]
ANSWER = json.dumps(dict(event='clear', lead='moving', pedestrian='unknown', signal='green', intent='proceed', risk='low'))


def packet(**k):
    d = dict(path=np.zeros((8, 3)), speed=8., accel=0., yaw_rate=0., navigation=dict(forward_m=40., right_m=-2., maneuver='straight'),
             visual=np.arange(32.), command=np.ones(16), comment=ANSWER, road=ROAD, seen=True, tracks=[], lamp=None)
    d.update(k)
    return d


def test_every_slot_is_filled_and_finite():
    x = build(**packet())
    assert x.shape == (size(),) and np.isfinite(x).all() and (x[BLOCKS['visual']] == np.arange(32.)).all()


def test_the_turn_word_stays_in_the_text_block():
    """An arm without text must not learn the command from another slot."""
    a = build(**packet())
    b = build(**packet(navigation=dict(forward_m=40., right_m=-2., maneuver='left'), command=-np.ones(16)))
    changed = np.flatnonzero(a != b)
    assert len(changed) and set(changed) <= set(range(*BLOCKS['text'].indices(size())))


def test_the_comment_is_one_choice_per_field():
    t = text_block(np.zeros(16), ANSWER)
    assert len(t) == 16+COMMENT and t[16:].sum() == 6
    with pytest.raises(ValueError):
        text_block(np.zeros(16), '{"event":"clear"}')


def test_lane_and_lead_come_from_the_camera_side():
    free, blocked = lane_block(ROAD, True, [], None), lane_block(ROAD, True, [dict(x=15., y=0., vx=2., vy=0., kind='car')], None)
    assert (free[:9] == blocked[:9]).all() and free[9] == 1. and blocked[9] < .4
    beside = lane_block(ROAD, True, [dict(x=15., y=4., vx=2., vy=0., kind='car')], None)
    assert (beside[9:11] == free[9:11]).all()
    unseen = lane_block(ROAD, False, [], None)
    assert unseen[8] == 0. and (unseen[:8] == 0.).all()
