"""Locked route selection and idempotent short-prefix execution. Never infer a complete route."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import subprocess
import sys
import fcntl
from generation import publish

LOCK='f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663'
ARMS=('full','no_m26','no_bev','no_gru','no_m24','no_m35','no_m24_m35','no_m03','no_m06','rb1','rb2')


def plan():
    data=Path('scenarios_manifest.json').read_bytes()
    if hashlib.sha256(data).hexdigest()!=LOCK:
        raise ValueError('manifest drift')
    rows=[r for r in json.loads(data)['scenarios'] if r['closed']]
    rng=random.Random(307)
    order=[]
    strata={}
    for row in sorted(rows,key=lambda r:r['id']):
        strata.setdefault((row['package'],row['split'],row['scale']),[]).append(row)
    for group in strata.values():
        rng.shuffle(group)
    while any(strata.values()):
        keys=[k for k,g in strata.items() if g]
        rng.shuffle(keys)
        order.extend(strata[k].pop() for k in keys)
    result={}
    for key,n in [('A',84),('B',42)]:
        result[key]=[x['id'] for x in order[:n]]
    return dict(seed=307,lock=LOCK,arms=list(ARMS),subsets=result,
                steps={x['id']:x['steps'] for x in order[:84]},status='design_only')


def tier(schedule,rtf):
    for key in ('A','B'):
        if .25<=rtf and sum(schedule['steps'][i] for i in schedule['subsets'][key])*.05*len(ARMS)<=21600*rtf:
            return key
    return 'NO_GO'


def run(args):
    schedule=plan()
    if args.register:
        publish(Path('v2_6h_core_ids.json'),schedule)
        return
    if schedule!=json.loads(Path('v2_6h_core_ids.json').read_bytes()):
        raise ValueError('schedule drift')
    if args.world is None or args.out is None or not 1<=args.ticks<=100:
        raise ValueError('smoke only')
    out=args.out.resolve()
    if out==Path.cwd() or Path.cwd() in out.parents:
        raise ValueError('use external results')
    out.mkdir(parents=True,exist_ok=True)
    with (out/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
        if subprocess.check_output(['git','status','--porcelain']):
            raise ValueError('uncommitted inputs')
        case='general-medium-52'
        for arm in args.arms:
            pipeline=args.pipeline and not arm.startswith('rb')
            key=dict(pipeline=pipeline,arm=arm,ticks=args.ticks,commit=rev,manifest=LOCK,case=case)
            target=out/(arm+'-'+str(args.ticks)+'-'+rev[:12])
            if (target/'complete.json').exists():
                proof=json.loads((target/'complete.json').read_bytes())
                if key!=proof['key'] or hashlib.sha256((target/'ticks.jsonl').read_bytes()).hexdigest()!=proof['sha256']:
                    raise ValueError('resume mismatch')
                print('verified',target)
                continue
            if target.exists():
                raise RuntimeError('incomplete attempt preserved, check release first and use a fresh results root')
            with target.with_suffix('.log').open('x') as stream:
                subprocess.run([sys.executable,'scripts/continuous_smoke.py',str(args.world),
                                str(target),case,'--ticks',str(args.ticks)],env=dict(os.environ,ASTRA_ARM=arm,ASTRA_ECHO='1',ASTRA_PIPELINE=str(int(pipeline)),ASTRA_REPLAY=str(int(pipeline))),
                               stdout=stream,stderr=subprocess.STDOUT,check=True)
            release=json.loads((target/'release.json').read_bytes())
            if max(release['delta_mib'])>64 or any(release['codes'].values()):
                raise RuntimeError(release)
            raw=(target/'ticks.jsonl').read_bytes()
            rows=[json.loads(line) for line in raw.splitlines()]
            if len(rows)!=args.ticks: raise ValueError('partial')
            with (target/'commands.csv').open('x') as f:
                w=csv.writer(f)
                w.writerow(['id','arm','frame','throttle','steer','brake','speed_mps','ax','jerk','fast_ms'])
                for i,r in enumerate(rows):
                    if r['input']['arm']!=arm or r['writer']['seq']!=i or not r['writer']['accepted']:
                        raise ValueError('authority')
                    w.writerow([case,arm,r['input']['frame'],*r['readback'],r['speed'],r['ax'],r['jerk'],r['fast_ms']])
            publish(target/'complete.json',dict(key=key,sha256=hashlib.sha256(raw).hexdigest(),
                    tier=tier(schedule,json.loads((target/'prefix.json').read_bytes())['rtf'])))
            print('recorded',target,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--pipeline',action='store_true')
    parser.add_argument('--register',action='store_true')
    parser.add_argument('--world',type=int)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--ticks',type=int,default=2)
    parser.add_argument('--arms',nargs='+',choices=ARMS,default=['full','rb1','rb2','no_m26'])
    run(parser.parse_args())
