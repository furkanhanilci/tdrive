from __future__ import annotations
import os,sys,random,time,json,gzip,traceback,hashlib
from pathlib import Path
from world_setup import connect,prepare,route
import naked_client as client

ROOT=Path(os.environ['BASE'])
PLAN=[dict(town='Town04',index=i,seed=42+i,scenario=sc,kmh=k,steps=620,arm='naked') for k in (30,40,50) for sc in ('clear','low_grip','lead_brake','lead_resume','cut_in','visible_ped','van_only','occluded_ped') for i in ((1,6,11,16,26,31,36,41) if sc=='clear' else (1,6) if sc=='low_grip' else (1,))]
def run():
    dst=ROOT/'records'/'phase1'
    dst.mkdir(exist_ok=True)
    plan=dst/'plan.json'
    if not plan.exists():plan.write_text(json.dumps(PLAN,indent=1))
    assert PLAN==json.loads(plan.read_text())
    if '--plan' in sys.argv:return
    for job in PLAN:
        k,sc,i=job['kmh'],job['scenario'],job['index']
        rid=f'p1_{k}_{sc}_{i}'
        path=dst/(rid+'.json.gz')
        if path.exists():continue
        errpath=dst/(rid+'.failures.jsonl')
        print('begin',rid,time.strftime('%FT%T'),flush=True)
        try:
            c=connect()
            w=prepare(c,job['town'],job['seed'],reload='--no-reload' not in sys.argv)
            start,end=route(w,i)
            b=client.TaudriveBridgeClient(port=19641)
            try:
                ping=b.call({'op':'ping'})
                assert ping.get('profile')=='Tactical' and ping['m05_loaded'] and ping['m11_loaded'] and ping['rgb_trace'],ping
                ep,rows=client.run_episode(w,b,run_id=rid,town=w.get_map().name,route_id=str(i),scenario=sc,
                        weather_name='Clear',agent_name='C8_tauDRIVE_Full',spawn_tf=start,dest_loc=end,steps=620,v2_inputs=True,
                        rgb_config=(dst/rid,'tracks'),target_kmh=k,
                        extra_setup={'lead_resume':'lead_brake','van_only':'occluded_ped'}.get(sc,sc),low_grip=sc=='low_grip')
            finally:b.close()
            ep.update(job=job,ping=ping,reload='--no-reload' not in sys.argv)
            data=json.dumps([ep,rows],allow_nan=False,separators=(',',':')).encode()
            temp=path.with_suffix('.part')
            temp.write_bytes(gzip.compress(data,compresslevel=3))
            temp.replace(path)
            assert rows and all(ep['rig_counts']) and ep['radar_count'] and ep['m17_ok'],ep.get('status')
            print('end',rid,'peak',round(3.6*max(x['speed_mps'] for x in rows),2),'standing',sum(x['speed_mps']<.1 for x in rows),'wall',round(ep['wall_s'],2),flush=True)
        except BaseException:
            with errpath.open('a') as f:f.write(json.dumps(dict(job=job,at=time.time(),error=traceback.format_exc()))+'\n')
            raise
        if '--one' in sys.argv:break
if __name__=='__main__':run()
