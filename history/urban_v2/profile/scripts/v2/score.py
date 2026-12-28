from devdata import *
import os,time,math,lzma,numpy as np
from experiments import e2_score_navsim_hetero_dual as m
out=D/'scores'/m.SUITE
out.mkdir(parents=True,exist_ok=True)
os.environ.update(MPLCONFIGDIR='/tmp/astra_mpl',NAVSIM_EXP_ROOT=str(out))
m._init_worker()
cases=list(scenes())
if os.getenv("REVERSE"): cases.reverse()
for planner in (['ddim2','ddim5','planner-rl'] if os.getenv('TAIL_FIRST') else ['planner-rl','ddim5','ddim2']):
 for lg,fs,meta in cases:
    token=meta['token']
    selected=[seed for seed in [42,43,44] if int(sha(f'{planner}-{seed}-{token}'.encode()),16)%int(os.getenv('TOTAL','1'))==int(os.getenv('INDEX','0'))]
    if not selected:continue
    if all((out/f"{planner}_{seed}_{token}.json").exists() for seed in selected): continue
    cache,=(m.CACHE/lg).glob(f'*/{token}/metric_cache.pkl')
    with lzma.open(cache,'rb') as f:mc=pickle.load(f)
    for seed in selected:
        name=f'{planner}_{seed}_{token}.json'
        path=D/'pool'/name
        if not path.exists() and os.getenv('WAIT_POOL'):
            for _ in range(240):
                if path.exists():break
                time.sleep(2)
        if not path.exists():continue
        saved=out/name
        data=json.loads(path.read_text())
        assert all(data[k]==v for k,v in meta.items()) and data['seed']==seed and data['planner']==planner
        if saved.exists():
            assert json.loads(saved.read_text())['digest']==sha(path.read_bytes())
            continue
        traj=np.array(data['pred'])
        assert traj.shape==(6,8,3) and np.isfinite(traj).all()
        metrics=[m._eval_pose(mc,x) for x in traj]
        speed=math.hypot(*fs[3]['ego_dynamic_state'][:2])
        tmp=saved.with_suffix('.'+str(os.getpid())+'.tmp')
        with tmp.open('x') as f:json.dump(dict(meta,speed=speed,digest=sha(path.read_bytes()),scores=metrics,sep=m._pairwise_sep(traj),modes=m._unique_count(traj)),f,allow_nan=False)
        if not saved.exists():tmp.rename(saved)
        else:
            if tmp.read_bytes()!=saved.read_bytes():raise ValueError('score mismatch')
            tmp.unlink()
        print(name,flush=True)
