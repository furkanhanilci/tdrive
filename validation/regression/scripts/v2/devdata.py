from outputs.v1_1_optimized.devdata import *
D=ROOT/'outputs/v2'
def scenes():
    for r in logs:
        lg=r['log']
        if lg in blocked:continue
        data=Path(cfg['dataset_root'],'navsim_logs','mini',lg+'.pkl').read_bytes()
        if sha(data)!=r['sha256']:raise ValueError(lg)
        fs=pickle.loads(data)[:4]
        images=[]
        for f in fs:
            hs=[]
            for key in ('CAM_F0','CAM_L0','CAM_R0'):
                p=Path(cfg['sensor_blobs_root'],'mini',f['cams'][key]['data_path']).resolve()
                if lg not in p.parts:raise ValueError(p)
                hs.append(sha(p.read_bytes()))
            if len(set(hs))!=3:raise ValueError(lg)
            images.append(hs)
        ts=[f['timestamp'] for f in fs]
        if any(abs(y-x-500000)>5000 for x,y in zip(ts,ts[1:])):raise ValueError(ts)
        yield lg,fs,dict(role=r['split'],log=lg,token=fs[3]['token'],images=images,ts=ts)
