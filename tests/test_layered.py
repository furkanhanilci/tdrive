"""The layer inside the driver."""
import json

import numpy as np
import torch

from correction import Layer, save
from layered import Layered

SAID = dict(visual=[.1]*256, command=[.2]*16,
            semantic_json=json.dumps(dict(event='clear', lead='moving', pedestrian='unknown', signal='green', intent='proceed', risk='low')))
NOW = dict(speed=5., accel=0., yaw_rate=0., navigation=dict(forward_m=40., right_m=0., maneuver='straight'),
           road=np.c_[np.arange(1., 61.), np.zeros(60)], seen=True, tracks=[], lamp=None)
POOL = dict(flow=[np.c_[np.arange(1, 9)*2.5, np.zeros(8), np.zeros(8)].tolist()]*6)


def test_recording_leaves_the_plan_alone(monkeypatch):
    monkeypatch.delenv('THESIS_LAYER', raising=False)
    monkeypatch.setenv('THESIS_RECORD', '1')
    pools, extra = Layered.from_env().correct('flow', POOL, SAID, **NOW)
    assert pools is POOL and len(extra['slots']) == 120 and extra['visual'] == SAID['visual']


def test_trained_weights_change_the_driven_plan(tmp_path, monkeypatch):
    layer = Layer(0)
    with torch.no_grad():
        layer.net[-1].bias[0] = -1.
    save(layer, tmp_path/'stop.pt', {})
    monkeypatch.setenv('THESIS_LAYER', str(tmp_path/'stop.pt'))
    monkeypatch.setenv('THESIS_COMMAND', 'heard')
    pools, extra = Layered.from_env().correct('flow', POOL, SAID, **NOW)
    assert np.abs(np.array(pools['flow'])[:, :, :2]).max() < 1e-4 and extra['correction'][0] == -1.


def test_without_both_switches_there_is_no_layer(monkeypatch):
    monkeypatch.delenv('THESIS_LAYER', raising=False)
    monkeypatch.delenv('THESIS_RECORD', raising=False)
    assert Layered.from_env() is None


def test_the_planner_hears_the_command_only_in_arms_with_language(tmp_path, monkeypatch):
    import pytest
    for arm, command, fine in (('V1', 'common', True), ('V1', 'heard', False), ('V2', 'heard', True), ('V3', 'common', False),
                               ('S0', 'heard', True), ('S0', None, False), ('V1', None, True)):
        save(Layer(0, arm), tmp_path/'w.pt', {})
        monkeypatch.setenv('THESIS_LAYER', str(tmp_path/'w.pt'))
        monkeypatch.delenv('THESIS_COMMAND', raising=False)
        if command:
            monkeypatch.setenv('THESIS_COMMAND', command)
        if fine:
            assert Layered.from_env().layer.arm == arm
        else:
            with pytest.raises(ValueError):
                Layered.from_env()
