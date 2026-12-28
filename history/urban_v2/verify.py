"""Fail on an incomplete evidence set. A successful verification does not certify driving."""
from decisions import *
from collections import Counter
import json
def require(z,description):
    if not z:raise RuntimeError(description)
def n(k):return int(float(k))
def main():
    wanted={'phase1':48,'main0':64,'main1':64,'Town05':8,'Town03':8,'Town10HD_Opt':8,'loo0':56,'loo1':56,
      'restart':8,'factors':6,'contact':11,'holdout0':8,'holdout1':8,'fix0':2,'fix1':2}
    for group,count in wanted.items():
        p=BASE/'records'/group
        jobs=json.loads((p/'plan.json').read_text())
        files=list(p.glob('*.json.gz'))
        require(len(jobs)==len(files)==count,group)
        if group!='phase1':
            ids={'_'.join(map(str,[j[k] for k in ('town','index','seed','length','k','sc','arm')]+j['off']))+'.json.gz' for j in jobs}
            require(ids=={p.name for p in files},'plan id '+group)
    rows=load('03_episodes')
    require(len(rows)==152,'main')
    a=Counter((x['town'],x['idx'],x['seed'],x['scenario'],x['target'],x['arm']) for x in rows)
    require(len(a)==152 and all(a[(*x[:-1],arm)]==1 for x in a for arm in ('classic','core','full','v1')),'unpaired')
    require(all(n(x['n'])<=620 and n(x['min_stream'])>0 and n(x['simultaneous'])==0 for x in rows),'streams/steps/pedal')
    require(len(load('04_ablation'))==112,'ablation')
    for tag in ('loo','both_routes'):
        r=[x for x in load('04_effect') if x['set']==tag]
        require(len(r)==(7 if tag=='loo' else 1) and all(n(x['pairs'])==(16 if tag=='loo' else 32) for x in r),'pairs '+tag)
    require(len(load('02_calibration'))==21 and all(n(r['test_n'])>0 for r in load('02_calibration')),'calibration')
    require(len(load('04_holdout'))==20 and len(load('03_extra'))==25,'supplement')
    require(len(load('04_influence'))==11,'replays')
    require(len(load('06_attempts'))>=len(list((BASE/'records').glob('*/*.failed.*.gz'))),'omitted failure')
    h=json.loads((BASE/'logs/health.json').read_text())
    require(h['all_responding'] and not h['promoted'],'health')
    sim=json.loads((BASE/'logs/simcheck.json').read_text())
    require(len(sim)==6 and all(x['rendering'] and x['sync'] and abs(x['step']-.05)<1e-6 for x in sim.values()),'CARLA')
    arms=[r for r in load('03_total') if r['arm']=='full']
    z=next(x for x in arms if x['town']=='Town04')
    require(n(z['initial'])==len(load('06_force')),'force mismatch')
    gate=dict(scope='CARLA only',complete_records=sum(wanted.values()),groups=wanted,release=False,all_workers_responded=True,
      primary_campaign=dict(duration_pass=all(float(x['max_run95'])<=25 and not n(x['late']) for x in arms),
        single_writer_observed=all(not any(n(x[k]) for k in ('duplicate','failsafe','simultaneous','wrong_frame')) for x in arms),
        bounds_pass=all(n(x['out_of_bounds'])==0 for x in arms),all_routes_finished=all(n(x['finish'])==n(x['runs']) for x in arms),
        contact_runs=sum(n(x['contact_runs']) for x in arms),lane_frames=sum(n(x['lane_frames']) for x in arms)),
      blockers=['physical envelope','insufficient target speed exposure','full module net benefit not demonstrated','adapted V1.1 comparator','privileged signals'])
    (BASE/'records/qualification.json').write_text(json.dumps(gate,indent=2))
    print(json.dumps(gate,indent=2))
if __name__=='__main__':main()
