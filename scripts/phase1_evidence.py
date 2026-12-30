"""Validate the locked rig sweep and keep survey, smoke and benchmark counts separate."""
import collections
import csv
import hashlib
import json
import os
import statistics
from pathlib import Path

from run_benchmark_suite import LOCK,require


def read(path):
    with path.open() as f:
        return [json.loads(line) for line in f]


def rig(folder, cases):
    rows=read(folder/'rig.jsonl')
    require(len(rows)==len(cases)==480 and {r['id'] for r in rows}==set(cases),'survey membership')
    groups=collections.defaultdict(collections.Counter)
    for r in rows:
        case=cases[r['id']]
        require(r['town']==case['town'] and r['scale']==case['scale'] and r['scope']=='rig_only','assignment')
        g=groups[r['town']]
        g['routes']+=1
        g[r['status']]+=1
        if r['status']=='invalid':
            continue
        require(len(r['frames'])==5,'short stream')
        prev=None
        for item in r['frames']:
            require(len(item['hashes'])==len(item['std'])==len(item['runs'])==6 and
                    min(item['std'])>=1,'bad view')
            if prev:
                require(item['frame']==prev['frame']+1,'timing')
                for i,h in enumerate(item['hashes']):
                    same=h==prev['hashes'][i]
                    g['repeated_rgb']+=int(same)
                    require(item['runs'][i]==(prev['runs'][i]+1 if same else 1),'repeat accounting')
            prev=item
            g['frames']+=1
            g['images']+=6
            g['radar_empty']+=int(item['radar']==0)
    with (folder/'sensors.csv').open('w') as f:
        keys='routes sensors_only repeat_review invalid frames images repeated_rgb radar_empty'.split()
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['map']+keys)
        for k,g in sorted(groups.items()):
            w.writerow([k]+[g[i] for i in keys])
    return dict(maps=len(groups),**sum(groups.values(),collections.Counter()))


def main():
    folder=Path(os.environ['R'])/'phase1'
    raw=Path('scenarios_manifest.json').read_bytes()
    require(hashlib.sha256(raw).hexdigest()==LOCK,'manifest')
    cases={s['id']:s for s in json.loads(raw)['scenarios'] if s['closed']}
    result=dict(manifest_sha256=LOCK,rig=rig(folder,cases),closed_complete=0,dynamic_complete=0,
                verified_runner=False,go=False,phase=1,
                steps={k:sum(s['steps'] for s in cases.values() if s['scale']==k)
                       for k in ['small','medium','large','marathon']})
    print(json.dumps(result))
    (folder/'checkpoint.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()


def response_times(heads):
    vlm=[r for r in heads if r.get('module')=='M03']
    require(all(r['n']==1 and len(r['ms'])==4 and len(set(r['ms']))==1 for r in vlm),'M03 grouped percentiles')
    return [r['ms'][0] for r in vlm]


def summarize_probe(out):
    import numpy as np
    def stats(array):
        return np.percentile(array,[50,95,99,100]).tolist() if array else None
    result=dict(scope='prefix_only',trial=out.name)
    release=json.loads((out/'release.json').read_bytes())
    result.update(release=release)
    monitor=read(out/'nvml.jsonl')
    result['nvml_mib']=np.max([r['mib'] for r in monitor],axis=0).tolist() if monitor else None
    records=read(out/'ticks.jsonl')
    result['received']=len(records)
    if records:
        require(len({r['writer']['token'] for r in records})==len(records),'repeated authorization')
        for i,r in enumerate(records):
            f=r['input']['frame']
            if r.get('interface')=='Ackermann':
                import struct
                q=r['decision']['vcu']
                sig=hashlib.sha256(struct.pack('<5d',*(q[k] for k in
                    ['speed','acceleration','steer','jerk','steer_speed']))).hexdigest()
                a=q['acceleration']
                expected=[max(0.,a)/3.5,q['steer']/.55,max(0.,-a)/6.5]
                g,s,b=r['readback']
                require(r['reference']==r['decision']['reference']+'-'+sig
                        and 0<=g<=1 and abs(s)<=1 and 0<=b<=1 and g*b==0
                        and np.allclose(r['writer']['cmd'],expected,rtol=0,atol=1e-9),'VCU payload')
            else:
                require(np.allclose(r['writer']['cmd'],r['readback'],rtol=0,atol=1e-5),'raw brake')
            require(r['writer']['seq']==i and r['writer']['accepted'] and r['manifest']==LOCK and
                    r['decision']['frame']==f and r['next_frame']==f+1 and
                    (not i or records[i-1]['next_frame']==f) ,'M15')
            require(r['input']['capture_ns']<=r['decision']['gate_start']<=r['m22_auth_ts']
                    <=r['m15_write_ts']<=r['apply_ts']<=r['wall_ns'],'clock')
        times=[r['fast_ms'] for r in records]
        result.update(fast_ms=stats(times),over25=sum(t>25 for t in times),
                      ax_min=min(r['ax'] for r in records),ax_max=max(r['ax'] for r in records),
                      peak_abs_jerk=max(abs(r['jerk']) for r in records),
                      contacts=records[-1]['contacts'],torch_mib={
                          k:v['peak'] for k,v in records[-1]['packets'].items() if 'peak' in v})
        if len(records)>1:
            result['warm_rtf']=.05*(len(records)-1)*1e9/(records[-1]['wall_ns']-records[0]['wall_ns'])
        heads=[json.loads(line) for line in ((out/'heads.log').read_text().splitlines() if (out/'heads.log').exists() else []) if line.startswith('{')]
        result['copy01_ms']=stats([(r['copy_end_ns']-r['copy_start_ns'])/1e6 for r in heads if r.get('direction')=='0->1'])
        for pinned in [True,False]:
            result['echo10_'+('pinned' if pinned else 'direct')+'_ms']=stats([
                (r['copy_end_ns']-r['copy_start_ns'])/1e6 for r in heads
                if r.get('direction')=='1->0' and r['pinned']==pinned])
        result['capture_apply_ms']=stats([(r['apply_ts']-r['input']['capture_ns'])/1e6 for r in records])
        result['speed_peak_kmh']=max((r['decision']['speed']*3.6 for r in records if 'speed' in r['decision']),default=None)
        result['picks']=dict(collections.Counter('BRK' if r['decision']['emergency'] else
                (r['decision']['attempts'][-1]['source'] if 'attempts' in r['decision'] else r['input']['arm']) for r in records))
        result['M03_ms']=stats(response_times(heads))
        result['ttft_ms']=stats([r['ttft_ms'][0] for r in heads if 'ttft_ms' in r])
    return result
