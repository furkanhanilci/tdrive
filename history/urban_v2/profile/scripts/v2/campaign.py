import sys,random,json,os
from pathlib import Path
import numpy as np
from calibrate import world
from experiments import carla_extended_campaign as c
out=Path('outputs/v2')/sys.argv[1]
out.mkdir(exist_ok=True)
cl,w=world()
if os.environ.get('RELOAD'):
    cl.load_world(os.environ['RELOAD'])
    cl,w=world()
shadow_dir=None
rgb=os.getenv('V2_RGB')
if rgb:
    assert rgb in ('observe','fused','only','fused6','only6','tracks') and not os.getenv('SHADOW_DIR')
    settings=w.get_settings()
    settings.no_rendering_mode=False
    w.apply_settings(settings)
if os.getenv('SHADOW_DIR'):
    assert sys.argv[3:]==['1','v2','clear'] and os.getenv('ROUTES')=='1'
    shadow_dir=Path(os.environ['SHADOW_DIR'])
    settings=w.get_settings()
    settings.no_rendering_mode=False
    w.apply_settings(settings)
routes=c._select_clean_routes(w,8)
if os.getenv('ROUTES'):
    keys=list(map(int,os.environ['ROUTES'].split(',')))
    routes=sorted([r for r in routes if r[0] in keys],key=lambda r:keys.index(r[0]))
    assert len(routes)==len(keys)
print('routes',[r[0] for r in routes])
for scenario in sys.argv[5:]:
 for idx,start,end in routes[:int(sys.argv[3])]:
    for arm in sys.argv[4].split(','):
        seed=42+idx
        random.seed(seed);np.random.seed(seed)
        rid=f'{scenario}_{idx}_{arm}'
        path=out/(rid+'.json')
        if path.exists():continue
        bridge=c.TaudriveBridgeClient('127.0.0.1',int(os.getenv('BRIDGE_PORT','19520')) if arm=='v2' else 19521)
        ping=bridge.call(dict(op='ping'))
        assert ping['m05_loaded'] and ping['m11_loaded'],ping
        assert (ping["engine"]=="TAUDRIVE_V2_SPLIT") == (arm=="v2")
        if arm=="v2" and os.getenv("TAUDRIVE_PREVIEW")=="calibrated":
            assert ping.get("profile")==("Tactical" if os.getenv("TAUDRIVE_TACTICAL")=="1" else "Calibrated")
        if rgb=="tracks" and not ping.get("rgb_trace"):
            raise RuntimeError("tracks requires an RGB evidence bridge")
        ep,rows=c.run_episode(w,bridge,run_id=rid,town=w.get_map().name,route_id=str(idx),scenario=scenario,weather_name=os.getenv('WEATHER','Clear'),agent_name='C8_tauDRIVE_Full',spawn_tf=start,dest_loc=end,steps=int(sys.argv[2]),v2_inputs=True,rgb_config=(out/rid,rgb) if rgb else None,shadow_dir=shadow_dir,launch_first=os.getenv("FIRST")=="1",extra_setup='lead_brake' if scenario in ('lead_resume','acc_sample') else 'cut_in' if scenario=='merge' else 'occluded_ped' if scenario in ('van_only','pie_short','pie_median','pie_long','late_cross') else scenario if scenario in ('lead_brake','cut_in','visible_ped','occluded_ped') else None,low_grip=scenario=='low_grip')
        bridge.close()
        path.write_text(json.dumps([ep,rows],allow_nan=False))
        print(rid,len(rows),ep.get('route_completion_pct'),ep.get('collisions'),ep.get('m17_ok'))

if shadow_dir:
    (shadow_dir/"done").touch()
    settings.no_rendering_mode=True
    w.apply_settings(settings)

if rgb:
    settings.no_rendering_mode=True
    w.apply_settings(settings)
