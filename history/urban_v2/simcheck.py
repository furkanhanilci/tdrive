import carla,json
out={}
for p in (28740,28750,28760,28770,28780,28790):
    c=carla.Client('127.0.0.1',p,2)
    c.set_timeout(10.)
    try:
        w=c.get_world()
        s=w.get_settings()
        out[p]=dict(version=c.get_server_version(),map=w.get_map().name,sync=s.synchronous_mode,
                rendering=not s.no_rendering_mode,step=s.fixed_delta_seconds,substep=s.max_substep_delta_time,
                frame=w.get_snapshot().frame)
    except RuntimeError as e:out[p]=dict(error=str(e))
print(json.dumps(out,indent=2))
assert all(x.get('rendering') and x['sync'] and abs(x['step']-.05)<1e-6 for x in out.values())
