"""Read-only reproduction of previously reported defects. These rows never count toward the main trial."""
from metrics import *
from hashlib import sha256
old=BASE.parent/'tdrive/outputs/v2'
def audit(group):
    episodes=[]
    for g in group:
        for f in sorted((old/g).glob('*_v2.json')):
            ep,r=json.loads(f.read_text())
            episodes.append((g,f.stem,r))
    tag=group[0]
    rows=[]
    summary=[]
    for g,name,r in episodes:
        for x,y in zip(r,r[1:]):
            j=(y['ax_mps2']-x['ax_mps2'])/.05
            rows.append(dict(suite=g,id=name,n=x['frame'],a=x['ax_mps2'],next_a=y['ax_mps2'],j=j,
                throttle=x['throttle'],brake=x['brake'],sender=x['command_origin'],why=x['m14_reason'],
                gear=x['gear'],next_gear=y['gear'],v=x['speed_mps'],near_shift=any(u['gear']!=x['gear'] for u in r[max(0,x['frame']-2):x['frame']+4])))
    for key,select in [('total',lambda x:True),('m15',lambda x:x['sender']=='m15'),('emergency',lambda x:x['sender']!='m15'),
            ('near_shift',lambda x:x['near_shift']),('no_shift',lambda x:not x['near_shift']),
            ('initial_constraint',lambda x:x['why']=='initial_constraint'),('launch',lambda x:x['v']<.5)]:
        test=[x for x in rows if select(x)]
        if test:
            vals=np.abs([x['j'] for x in test])
            summary.append(dict(group=tag,key=key,n=len(test),v_peak=max(x['v'] for x in test)*3.6,jerk95=np.percentile(vals,95),
                jerk_peak=max(vals),extreme=int(sum(vals>100)),extreme_pct=100*np.mean(vals>100),
                outside=sum(not -6.5<=x['a']<=3.5 for x in test)))
    table('02_'+tag+'_transition.csv',summary)
    table('02_'+tag+'_critical.csv',[x for x in rows if abs(x['j'])>100 or x['why']=='initial_constraint' or ('lead_resume' in x['id'] and 405<=x['n']<=421)])
    return summary
if __name__=='__main__':
    audit(['extra_rgb','traced_rgb','filtered_rgb'])
    audit(['speed25'])
    reports=[]
    for name,path,glob,key in [('M03-Qwen',old/'plan_data','*/*.vqa','ms'),('M08-ReCogDrive',old/'dit_live','predictions.jsonl','head_ms')]:
        allrows=[]
        for f in sorted(path.glob(glob)):
            for line in f.read_text().splitlines():
                rec=json.loads(line)
                allrows.append(dict(rec,asset=str(f.relative_to(old))))
        for kind in ('all','van'):
            sel=[x for x in allrows if kind=='all' or 'van_only' in x['asset']]
            if not sel:continue
            reports.append(dict(name=name,set=kind,n=len(sel),open=sum(x.get('visibility')=='OPEN' for x in sel),
                commands=sum(x['authority'] for x in sel),**{dest+str(p):np.percentile([x[k] for x in sel],p)
                   for dest,k in [('latency',key),('age','age_ms')] for p in (50,95,99)}))
    table('01_frozen_models.csv',reports)
    print(reports)

