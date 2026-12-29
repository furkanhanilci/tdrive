import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest
from stream_audit import StreamAudit


def test_changes_and_stalls():
    a = StreamAudit()
    rgb = [np.arange(w*h*4,dtype=np.uint8).reshape(h,w,4)
           for w,h in [(960,540)]+[(384,216)]*5]
    first = a.observe(1,rgb,b'')
    rgb[2][0,0,0] ^= 1
    rgb[1][:,:,3] ^= 1
    second = a.observe(2,rgb,b'')
    assert second['runs']==[2,2,1,2,2,2] and first['runs']==[1]*6
    with pytest.raises(ValueError): a.observe(4,rgb,b'')
    with pytest.raises(ValueError): a.observe(3,rgb,b'bad')
    with pytest.raises(ValueError): a.observe(3,rgb[:5],b'')
    rgb[0].fill(0)
    with pytest.raises(ValueError): a.observe(3,rgb,b'')


def test_wait_for_map_and_physics():
    path=Path(__file__).parents[1]/'scripts/world_setup.py'
    spec=importlib.util.spec_from_file_location('isolated_world_setup',path)
    setup=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,carla=SimpleNamespace()):
        spec.loader.exec_module(setup)
    settings=SimpleNamespace(synchronous_mode=True,no_rendering_mode=False,fixed_delta_seconds=.05,
                             substepping=True,max_substeps=16,max_substep_delta_time=.003125)
    ids=iter(['Town05','Town06','Town06'])
    world=SimpleNamespace(get_map=lambda:SimpleNamespace(name=next(ids)),get_settings=lambda:settings)
    client=SimpleNamespace(get_world=lambda:world)
    assert setup.ready(client,'Town06') is world
    settings.no_rendering_mode=True
    with pytest.raises(TimeoutError): setup.ready(client,'Town06',timeout=0)
