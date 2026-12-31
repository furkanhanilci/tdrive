"""RT-DETR runs on every keyframe. Its traffic lights must reach the lamp tracker of both loops."""
import json

import numpy as np
import pytest

from heads import LampTracker, observe
from mapfree import F
from test_safety_continuity import lane_image, straight_plan, tick

ROAD = np.c_[np.arange(-2., 34.), np.zeros(36)]
COLOUR = dict(red=(30, 30, 240), yellow=(30, 230, 240), green=(90, 230, 40))


def scene(label, z=60., right=0., im=None):
    """One lit head, 4.9 m high, seen z metres ahead."""
    im = np.full((540, 960, 4), 140, np.uint8) if im is None else im
    row, col = int(270-4.9*F/(z-.8)), int(480+right*F/(z-.8))
    im[row-9:row+10, col-4:col+5, :3] = 90
    im[row-2:row+3, col-2:col+3, :3] = COLOUR[label]
    return im, [col-4., row-9., col+4., row+9., .6]


def patch():
    """A small yellow patch the colour detector takes for a lamp."""
    im = lane_image()
    im[223:226, 479:482, :3] = (90, 240, 240)
    return im


@pytest.mark.parametrize('label', ['red', 'yellow', 'green'])
def test_a_detected_head_gives_state_and_range(label):
    im, box = scene(label)
    got = observe(im, ROAD, [box])
    assert got['seen'] and got['label'] == label and got['z'] == pytest.approx(60., abs=2.)


def test_the_head_over_the_own_lane_wins_and_weak_boxes_only_mark_presence():
    im, near = scene('red')
    im, side = scene('green', right=6., im=im)
    assert observe(im, ROAD, [side, near])['label'] == 'red'
    near[4] = .22
    assert observe(im, ROAD, [near]) == dict(seen=True, label='unknown', z=None)
    assert observe(im, ROAD, []) == dict(seen=False, label='unknown', z=None)


def test_a_colour_patch_alone_no_longer_stops_the_car():
    phantom, real = LampTracker(), LampTracker()
    phantom.confirm(dict(seen=False, label='unknown', z=None), 0., 13.9)
    real.confirm(dict(seen=True, label='unknown', z=None), 0., 13.9)
    out = [(phantom.step(patch(), ROAD, 13.9)[0], real.step(patch(), ROAD, 13.9)[0]) for _ in range(4)]
    assert out[-1][0] is None and out[-1][1] > 30.


def test_without_any_perception_yet_the_colour_detector_still_counts():
    lamp = LampTracker()
    assert [lamp.step(patch(), ROAD, 13.9)[0] for _ in range(4)][-1] > 30.


def test_losing_the_box_never_releases_a_held_red():
    lamp = LampTracker()
    lamp.confirm(dict(seen=True, label='red', z=60.), 10., 5.)
    assert lamp.distance == pytest.approx(26.)                      # 60 - 24 - 10 m driven since the picture
    for _ in range(3):
        lamp.confirm(dict(seen=False, label='unknown', z=None), 0., 5.)
    assert lamp.distance == pytest.approx(26.)
    lamp.confirm(dict(seen=True, label='green', z=50.), 0., 5.)
    assert lamp.distance is None


@pytest.fixture
def follow():
    from trajectory_tracker import Follow
    return Follow()


def with_lamp(folder, lamp, image=None):
    m = json.loads((folder/'input.json').read_text())
    m['plan']['lamp'] = lamp
    (folder/'input.json').write_text(json.dumps(m))
    if image is not None:
        image.tofile(folder/'front.bgra')
    return folder


def test_the_follower_brakes_for_a_red_only_the_detector_saw(follow, tmp_path):
    red = dict(seen=True, label='red', z=30.)
    d = follow.decide(with_lamp(tick(tmp_path/'a', 10, 10., straight_plan(10, 10.)), red))
    assert d['emergency'] and d['brake_reason'] == 'threat'


def test_the_follower_uses_each_keyframe_once_and_ignores_the_patch(follow, tmp_path):
    none = dict(seen=False, label='unknown', z=None)
    for i in range(6):
        d = follow.decide(with_lamp(tick(tmp_path/str(i), 10+i, 13.8, straight_plan(10, 13.8)), none, patch()))
        assert not d['emergency'] and follow.lamp.distance is None
    f = type(follow)()
    red = dict(seen=True, label='red', z=70.)
    seen = []
    for i in range(4):
        f.decide(with_lamp(tick(tmp_path/f'r{i}', 10+i, 5., straight_plan(10, 5.)), red))
        seen.append(f.lamp.distance)
    assert np.diff(seen) == pytest.approx(-.25)                     # counts down, not re-latched every tick


def test_the_plan_packet_carries_the_lamp(tmp_path):
    from async_pipeline import collect
    lamp = dict(seen=True, label='red', z=40.)
    (tmp_path/'decision.json').write_text(json.dumps(dict(frame=5)))
    (tmp_path/'forecast.json').write_text(json.dumps(dict(frame=5, tracks=[], lamp=lamp)))
    (tmp_path/'cpu.done').write_text(json.dumps(dict(frame=5)))
    plan, _ = collect((tmp_path, [tmp_path/'cpu.done'], dict(frame=5, hist=np.zeros((1, 7)))), 6, None, None, lambda *a: None)
    assert plan['lamp'] == lamp


def test_the_resident_detector_reports_lamps_from_both_views():
    import torch
    from PIL import Image
    import astra_bench

    class Model(torch.nn.Module):
        config = type('C', (), dict(id2label={0: 'person', 9: 'traffic light'}))

        def forward(self, pixel_values):
            assert len(pixel_values) == 2
            return None

    class Proc:
        def __call__(self, images, return_tensors):
            assert [im.size for im in images] == [(960, 540), (320, 180)]
            return type('B', (dict,), dict(to=lambda s, *a: s))(pixel_values=torch.zeros(2, 3, 8, 8))

        def post_process_object_detection(self, out, target_sizes, threshold):
            assert target_sizes == [(540, 960), (180, 320)] and threshold == .2
            row = lambda k: dict(boxes=torch.tensor([[10., 20., 15., 34.]]), scores=torch.tensor([.5]), labels=torch.tensor([k]))
            return [row(0), row(9)]
    out = astra_bench.build('rtdetr', [Image.new('RGB', (960, 540))]*6, torch.bfloat16, resident=dict(rtdetr=(Model(), Proc())))
    assert out.lamps(np.zeros((540, 960, 4), np.uint8)) == [[330., 140., 335., 154., .5]]
