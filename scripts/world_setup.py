from __future__ import annotations
import os,math,random
import carla
import numpy as np

def connect():
    port=int(os.environ["CARLA_PORT"])
    if port not in (28940,28840):raise ValueError(port)
    c=carla.Client("127.0.0.1",port,4)
    c.set_timeout(40.)
    if c.get_server_version()!="0.9.15":raise RuntimeError(c.get_server_version())
    return c

def sync(w):
    s=w.get_settings()
    s.synchronous_mode=True
    s.fixed_delta_seconds=.05
    s.no_rendering_mode=False
    s.substepping=True
    s.max_substep_delta_time=.003125
    s.max_substeps=16
    w.apply_settings(s)
    return w

def prepare(c,town,seed,reload=True):
    random.seed(seed)
    np.random.seed(seed)
    w=sync(c.get_world())
    if w.get_map().name.split("/")[-1]!=town:
        w=c.load_world(town,False)
    elif reload:w=c.reload_world(False)
    s=w.get_settings()
    assert w.get_map().name.split("/")[-1]==town
    assert s.synchronous_mode and not s.no_rendering_mode and abs(s.fixed_delta_seconds-.05)<1e-6
    assert s.substepping and s.max_substeps*s.max_substep_delta_time>=.049999
    w.set_pedestrians_seed(seed)
    w.set_weather(carla.WeatherParameters.ClearNoon)
    w.reset_all_traffic_lights()
    w.tick()
    return w

def route(w,index,steps=16):
    m=w.get_map()
    spawn=m.get_spawn_points()[index]
    p=m.get_waypoint(spawn.location)
    for _ in range(steps):p=p.next(6.)[0]
    return spawn,p.transform.location
