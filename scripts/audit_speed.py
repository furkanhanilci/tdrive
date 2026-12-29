"""Fixed percepts and Flow/DiT, intervention on current ego state only. No actuator."""
import os, json, csv, hashlib, tempfile, contextlib, io
from pathlib import Path
import numpy as np
import torch
import policy_replay as p
import future_world as fw
from mask_link import corridor_support
from intent_json import combine, parse
from run_benchmark_suite import ROOT, ARMS, LOCK, require

def run(root):
    require(os.environ['CUDA_VISIBLE_DEVICES']=='','CPU only')
    raw=root.parent/'queue_start'
    info=json.loads((ROOT/'startup.json').read_text())
    require(info['manifest']==LOCK,'manifest')
    for f,h in info['files'].items():
        require(hashlib.sha256((raw/f).read_bytes()).hexdigest()==h,'input')
    out=root/'phase0'
    data=np.load(out/'bev.npz')
    model=fw.Response('cpu')
    original=p.Selector
    semantic=p.semantic_risk
    validate=fw.validate_response
    def intervention(scores,horizons,blind,tracks,text):
        state,risk=semantic(scores,horizons,blind,tracks,text)
        raw=sum(scores[i] for i in (1,3,4))
        h=float(np.asarray(horizons)[:,2:].sum(1).mean())
        if arm=='no_m03':
            if blind or any(t['kind']=='pedestrian' and 0<t['x']<22 and abs(t['y'])<5.5 for t in tracks):
                return 'GEOMETRY_ONLY',1.
            return 'M05_ONLY',h
        if arm=='no_m06':return 'UNVERIFIED',(raw+h+combine(scores,parse(text)))/3
        if arm=='no_m05' and state!='CONFLICT':return 'M03_ONLY',(raw+combine(scores,parse(text)))/2
        return state,risk

    def reforecast(row,frame,pools,tracks):
        require(frame==info['frame'],'frame')
        new=dict(risk=model.prepare(pools,tracks,speed)().tolist(),fingerprint=fw.fingerprint(frame,pools,tracks))
        bev=corridor_support(data['support'],data['instances'],np.concatenate([pools[k] for k in ('flow','dit','geo')]))
        if not speed and arm=='baseline':
            require(np.allclose(row['bev'],bev) and np.allclose(new['risk'],row['risk']),'reconstruction mismatch')
        row['bev'][:]=bev
        return validate(new,frame,pools,tracks)

    class Trace(original):
        def select(self,packets,generation,now_ms,v,tracks,feedback,valid,guardian,world=None,diagnose=False,legacy=False,bev=None):
            head=self.net.logit_head
            if arm=='no_m26':world={k:np.zeros_like(y) for k,y in world.items()}
            if arm=='no_bev':bev=None
            if arm=='no_gru':
                self.net.gru.register_forward_hook(lambda m,x,y:tuple(torch.zeros_like(t) for t in y))
            if arm in ('no_m24','no_m24_m35'):head.audit_remove='manager'
            if arm in ('no_m35','no_m24_m35'):
                head.adapter.router.register_forward_hook(lambda m,x,y:torch.zeros_like(y))
            head.register_forward_hook(lambda m,x,y:logits.append(y.detach().flatten().tolist()))
            result=super().select(packets,generation,now_ms,v,tracks,feedback,valid,guardian,world,diagnose,legacy,bev)
            trace.update(events=result[1],world_veto=self.world_veto)
            return result
    with tempfile.TemporaryDirectory(dir=out) as d, (out/'speed.jsonl').open('w') as log, (out/'speed.csv').open('w') as f:
        for age in (10,20,30):
            name=f'scene_occluded_ped_{age}.npz'
            (Path(d)/name).symlink_to(raw/name)
        name='scene_occluded_ped_0.npz'
        os.environ['ASTRA_INPUT_DIR']=d
        obs=dict(np.load(raw/name))
        p.Selector=Trace
        p.semantic_risk=intervention
        fw.validate_response=reforecast
        writer=None
        for kph in (0,5,10,20,30,40):
            obs['hist'][-1,3:5]=[kph/3.6,0]
            speed=float(np.linalg.norm(obs['hist'][-1,3:5]))
            np.savez(Path(d)/name,**obs)
            for arm in (*ARMS,'no_m05','repeat'):
                stream=io.StringIO()
                logits=[]
                trace=dict(kph=kph,arm=arm,logits=logits)
                try:
                    with contextlib.redirect_stdout(stream):p.exercise(ROOT/'queue',live=True)
                    val=json.loads(stream.getvalue())
                except RuntimeError as e:
                    if 'M11 abstained' not in str(e):raise
                    val={'abstain':str(e)}
                trace.update(val)
                print(json.dumps(trace,allow_nan=False),file=log,flush=True)
                if arm=='baseline':base=trace
                def picks(t):
                    return ','.join(e['source']+str(e['index']) for e in t['events'])
                row=dict(kph=kph,arm=arm,order=picks(trace),approved='cmd' in val,risk=val.get('risk'),emergency=val.get('emergency'),
                         throttle=None,steer=None,brake=None,max_abs=None,path_delta_m=None,logit_delta=None)
                if 'cmd' in val and 'cmd' in base:
                    delta=np.subtract(val['cmd'],base['cmd'])
                    row.update(zip(('throttle','steer','brake'),delta))
                    row.update(max_abs=max(abs(delta)),path_delta_m=np.max(abs(np.subtract(val['path'],base['path'])[:,:2])),
                               logit_delta=np.max(abs(np.subtract(logits[0],base['logits'][0]))))
                    if not kph and arm=='baseline':
                        require(np.allclose(val['cmd'],json.loads((ROOT/'queue/attempt.jsonl').read_text())['cmd'],rtol=0,atol=1e-8),'base mismatch')
                if writer is None:
                    writer=csv.DictWriter(f,fieldnames=row,lineterminator='\n')
                    writer.writeheader()
                writer.writerow(row)
                f.flush()

if __name__=='__main__':run(Path(os.environ['R']))
