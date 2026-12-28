"""Rebuild numeric evidence strictly from completed, untrimmed episodes and the failed-attempt ledger."""
from metrics import *
from itertools import groupby
from statistics import mean
T=BASE/'tables'
R=BASE/'records'
def groups(rows,keys):
    key=lambda x:tuple(x[k] for k in keys.split())
    for index,g in groupby(sorted(rows,key=key),key):
        yield dict(zip(keys.split(),index)),list(g)
def avg(r,key):
    v=[float(x[key]) for x in r if x[key]!=None and x[key]!='']
    return mean(v) if v else None
def pct(r,q):
    return np.percentile(r,q) if len(r) else None
def collect(src):
    out=[]
    for name in src:
        for p in sorted((R/name).glob('*.json.gz')):
            m,r=unpack(p)
            s=score(m,r)
            s['group']=name
            if name!='phase1':
                assert len(m['streams'])==7 and len(r)==m['steps']
                if not all(m['streams']):
                    assert name in ('pilot','tune','validate','v1fast'),m['id']
                    s.update(valid=False,event_status='INVALID_STREAM')
                issued=[x['token'] for x in r if x['source']!='failsafe']
                assert all(issued)
                s.update(red=sum(any(i['color']=='red' for i in x['light']) for x in r),
                         failsafe=len(r)-len(issued),duplicate=len(issued)-len(set(issued)),
                         wrong_frame=sum(n!=x['n'] or x['applied']<x['ts'] or x['camera']>x['frame'] for n,x in enumerate(r)),
                         min_stream=min(m['streams']),streams=m['streams'],server=m['health'].get('pid'),
                         actual_target_frames=sum(x['state'][0]*3.6>=s['target']-1 for x in r),
                         hazard=sum(x['info'].get('emergency',False) for x in r),
                         learned=sum('choice' in x['info'] for x in r),from_prior=sum(x['info'].get('prior',False) for x in r),
                         simultaneous=sum(x['cmd'][0]>0 and x['cmd'][2]>0 for x in r),
                         contact_episodes=int(s['collisions']>0),lane_episodes=int(s['lanes']>0))
            s['raw']=dict(wall=[x['wall'] for x in r],jerk=abs(np.diff([x['state'][1] for x in r]))*20,
                          velocity=[x['state'][0]*3.6 for x in r],elapsed=m['wall_s'])
            if s['arm']=='full' and name.startswith('main'):
                for k in ['m05_ms','m11_ms','controller_ms']:
                    s['raw'][k]=[x['info'][k] for x in r if k in x['info']]
                for k in ['gpu','age','wall_age','ipc']:
                    s['raw'][k]=[x[k] for x in r if x[k] is not None and (k=='ipc' or x['camera']>=0)]
                s['raw']['track_age']=[t['age_ms'] for x in r for t in x['tracks']]
                s['raw']['radar_age']=[t['age_ms'] for x in r for t in x['tracks'] if t['radial'] is not None]
                s['raw']['learned_age']=[x['age'] for x in r if 'choice' in x['info']]
            out.append(s)
    return out
def clean(r):
    return [{k:v for k,v in s.items() if k!='raw'} for s in r]
def stack(rows,k):
    return np.concatenate([s['raw'][k] for s in rows])
def summary(rows,keys):
    out=[]
    for dims,g in groups(rows,keys):
        w=stack(g,'wall')
        j=stack(g,'jerk')
        v=stack(g,'velocity')
        t=sum(x['raw']['elapsed'] for x in g)
        f=sum(x['goal'] for x in g)
        z=dict(**dims,runs=len(g),finish=f,unfinished=len(g)-f,invalid=sum(not x['valid'] for x in g),
               frames=len(w),avg_kmh=avg(g,'avg_kmh'),pooled_kmh=np.mean(v),peak_kmh=max(v),
               ever_near_target=sum(x['peak_kmh']>=x['target']-1 for x in g),
               band40_50_pct=100*np.mean((v>=40)&(v<=50)),at_target_pct=avg(g,'at_target_pct'),
               progress=avg(g,'progress'),sim_s=avg(g,'sim_s'),finish_s=avg([x for x in g if x['goal']],'sim_s'),
               still_pct=100*np.mean(v<.36),restart_s=avg(g,'restart_s'),restart_n=sum(x['restart_s']!=None for x in g),
               contact_runs=sum(bool(x['collisions']) for x in g),contact_frames=sum(x['collisions'] for x in g),
               lane_frames=sum(x['lanes'] for x in g),jerk95=pct(j,95),jerk_peak=max(j),mean_jerk95=avg(g,'jerk95'),
               ay_peak=max(x['ay_peak'] for x in g),ax_min=min(x['ax_min'] for x in g),ax_max=max(x['ax_max'] for x in g),
               out_of_bounds=sum(x['out_of_bounds'] for x in g),initial=sum(x['initial'] for x in g),
               primary_pct=sum(x['n']*x['primary_pct'] for x in g)/len(w),
               ms50=pct(w,50),ms95=pct(w,95),ms99=pct(w,99),max_run95=max(x['ms95'] for x in g),
               late=int(sum(w>50)),rtf=len(w)*.05/t)
        for k in ('stale','red','failsafe','duplicate','wrong_frame','simultaneous','hazard','learned','from_prior'):
            if k in g[0]:z[k]=sum(x[k] for x in g)
        out.append(z)
    return out
def join_key(x):
    return tuple(x[k] for k in ['town','idx','seed','scenario','target'])
def pairs(base,others,label):
    a={join_key(x):x for x in base if x['arm']=='full' and not x['off']}
    assert len(a)==sum(x['arm']=='full' and not x['off'] for x in base)
    out=[]
    for x in others:
        if x['arm']=='full' and not x['off']:continue
        y=a[join_key(x)]
        row=dict(set=label,minus=x['off'] or x['arm'],on=y['id'],other=x['id'],target=x['target'],idx=x['idx'],
                 scenario=x['scenario'],valid=bool(y['valid'] and x['valid']),on_finish=int(y['goal']),other_finish=int(x['goal']))
        for k in ['progress','avg_kmh','still_pct','jerk95','jerk_peak','sim_s','restart_s','contact_episodes','collisions','lanes',
                  'out_of_bounds','initial','primary_pct','ms95','late','rtf']:
            row['delta_'+k]=float(y[k])-float(x[k]) if x[k]!=None and y[k]!=None else None
        out.append(row)
    return out
def contrast(rows):
    out=[]
    for dim,g in groups(rows,'set minus'):
        z=dict(**dim,pairs=len(g),valid=sum(x['valid'] for x in g),
               finish_on=sum(x['on_finish'] for x in g),finish_off=sum(x['other_finish'] for x in g))
        for k in g[0]:
            if k.startswith('delta_'):z[k]=avg(g,k)
        z.update(better_jerk=sum(x['delta_jerk95']<0 for x in g),worse_jerk=sum(x['delta_jerk95']>0 for x in g),
                 contact_diff_total=sum(x['delta_contact_episodes'] for x in g),
                 late_diff_total=sum(x['delta_late'] for x in g))
        out.append(z)
    return out
def replay():
    rows=[r for p in sorted(T.glob('04_replay?.csv'))+sorted(T.glob('04_vision?.csv')) for r in csv.DictReader(p.open())]
    out=[]
    for dims,g in groups(rows,'off'):
        a=[r for r in g if r['accepted']=='True' and r['matched']=='True']
        changed=sum(r['changed']=='True' for r in a)
        out.append(dict(**dims,samples=len(g),matched=len(a),excluded=len(g)-len(a),changed=changed,
            pct=100*changed/len(a) if a else None,above_001=sum(float(r['difference'])>.01 for r in a),
            pct_above_001=100*sum(float(r['difference'])>.01 for r in a)/len(a) if a else None,
            intent=sum(r['intent_changed']=='True' for r in a),max_abs=max(float(r['difference']) for r in a)))
    return out
def failures():
    attempts=[]
    for p in sorted(R.glob('*/*.failed.*.gz')):
        error,frames=json.load(gzip.open(p))
        attempts.append(dict(path=p.relative_to(BASE),frames=len(frames),failure=error.strip().splitlines()[-1]))
    for p in (R/'phase1/invalid01').glob('*.json.gz'):
        m,r=unpack(p)
        attempts.append(dict(path=p.relative_to(BASE),frames=len(r),failure='right rear missing'))
    table('06_attempts.csv',attempts)
def main():
    first=collect(['phase1'])
    table('02_breakdown.csv',summary(first,'target scenario'))
    table('02_targets.csv',summary(first,'target'))
    main=collect(['main0','main1'])
    ext=collect(['Town03','Town05','Town10HD_Opt'])
    loo=collect(['loo0','loo1'])
    extra=collect(['restart','contact','factors'])
    other=collect(['holdout0','holdout1'])
    fix=collect(['fix0','fix1'])
    table('04_holdout.csv',clean(other+fix))
    full=[x for x in main if x['arm']=='full']
    costs=[]
    for key in ('gpu','m05_ms','m11_ms','controller_ms','ipc','wall','age','wall_age','track_age','radar_age','learned_age'):
        q=stack(full,key)
        costs.append(dict(metric=key,n=len(q),ms50=pct(q,50),ms95=pct(q,95),ms99=pct(q,99),maximum=max(q)))
    table('01_timing.csv',costs)
    table('03_episodes.csv',clean(main+ext))
    table('03_main.csv',summary(main+ext,'town scenario target arm'))
    table('03_target.csv',summary(main+ext,'town target arm'))
    table('03_total.csv',summary(main+ext,'town arm'))
    table('03_extra.csv',clean(extra))
    table('04_ablation.csv',clean(loo))
    table('04_influence.csv',replay())
    diffs=pairs(main,main,'Town04')+pairs(main,loo,'loo')
    for dim,g in groups(ext,'town'):diffs+=pairs(g,g,dim['town'])
    for dim,g in groups(extra,'group'):
        diffs+=pairs(main if dim['group']=='factors' else g,g,dim['group'])
    diffs+=pairs(main,other,'route107')
    diffs+=pairs(main,[dict(x,off='mot_fix') for x in fix],'fix')
    diffs+=pairs(main,other+[x for x in loo if x['off']=='learned'],'both_routes')
    table('04_pairs.csv',diffs)
    table('04_effect.csv',contrast(diffs))
    table('06_violations.csv',clean([x for x in first+main+ext+loo+extra+other+fix if not x['valid'] or not x['goal'] or x['collisions'] or
           x['lanes'] or x['out_of_bounds'] or x['late'] or x['ms95']>25 or x['initial']]))
    failures()
    table('06_integrity.csv',summary(main+ext+loo+extra+other+fix,'group arm'))
    table('06_development.csv',clean(collect(['pilot','tune','validate','v1fast'])))
    print('Totals',len(first),len(main),len(ext),len(loo),len(extra))
    print('Full Town04',summary(full,'arm'))
if __name__=='__main__':main()
