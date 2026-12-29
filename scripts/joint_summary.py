"""Build tables using the synchronized measurement pass only, not initial sizing."""
import csv,json,sys
from pathlib import Path
from collections import defaultdict
import numpy as np

def summarize(path):
    if not json.loads((path/'finished.json').read_text())['released']:raise RuntimeError('cleanup')
    series=[json.loads(line) for line in (path/'monitor.jsonl').read_text().splitlines()]
    simultaneous=[s for s in series if s['run'] and len(s['workers'])==5]
    if not simultaneous:raise RuntimeError('no concurrent sample')
    peaks=defaultdict(int)
    for sample in series:
        for gpu,name,size in sample['workers']:peaks[gpu,name]=max(peaks[gpu,name],size)
    with (path/'gpu.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow(['index','max_used_mib','min_free_mib','gpu_util_p50','gpu_util_max','simultaneous_samples','worker_max_mib'])
        for k in (0,1):
            vals=np.asarray([s['gpu'][k] for s in series])
            busy=[s['gpu'][k][3] for s in simultaneous]
            w.writerow([k,max(vals[:,1]),min(vals[:,2]),np.median(busy),max(busy),len(busy),
                        json.dumps({name:v for (gpu,name),v in peaks.items() if gpu==k})])
    with (path/'timing.csv').open('w') as f:
        w=csv.writer(f)
        w.writerow('module,gpu,n,p50_ms,p95_ms,p99_ms,max_ms,torch_process_peak_allocated_mib,torch_process_peak_reserved_mib'.split(','))
        result={}
        keyframe=None
        for name in ('vision','heads','flow'):
            for line in (path/(name+'.log')).read_text().splitlines():
                if not line.startswith('{'):continue
                row=json.loads(line)
                if 'keyframe_ms' in row:keyframe=row['keyframe_ms']
                if 'module' in row:result[row['module']]=row
        if keyframe is not None:
            for name,ms in zip(('dino','sam2'),keyframe):
                result.pop(name)
                w.writerow([name+'_keyframe',1,1,ms,ms,ms,ms,None,None])
        for tag,row in result.items():
            w.writerow([tag,0 if tag in ('context','M03','M07') else 1,row['n'],*np.round(row['ms'],3),
                        round(row['allocated_peak_mib'],2),row['reserved_peak_mib']])
if __name__=='__main__':summarize(Path(sys.argv[1]))
