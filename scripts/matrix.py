"""One owner for CARLA ticks, immutable episodes, preregistered routes before evaluation."""
from run import *
from course import courses
import fcntl
ARMS=('full','classic','core','v1')
OFF='vlm epistemic dit selector branch risk bev lane signal context lateral tactical adapt smooth radar mot detr'.split()
def quartet(town,idx,k,sc):
    return [job(k,sc,arm,idx,town) for arm in ARMS]
def pilot():
    for idx,k,sc in [(308,50,'signal'),(107,50,'occluded_ped'),(107,50,'lead_resume'),(18,40,'low_grip'),(0,40,'clear')]:
        yield job(k,sc,'full',idx)
def cases(town):
    if town=='Town04':
        # Both speeds and the same route for all four cells of the 2x2.
        return [(i,k,sc) for k in [50,40] for i,sc in [
            (107,'occluded_ped'),(308,'signal'),(0,'clear'),(107,'clear'),(107,'visible_ped'),(107,'van_only'),
            (18,'cut_in'),(107,'lead_resume'),(18,'low_grip'),(107,'parked'),(107,'queue'),(107,'lead_brake')]]
    file=Path('records',town+'_courses.json')
    if not file.is_file():
        prepare(connect(),town,73,False)
        courses()
    r=json.loads(file.read_text())
    # Select from geometry only. Tie-break by index, never by results.
    def pick(fn):return min(r,key=lambda a:(*fn(a),a['idx']))['idx']
    bend=pick(lambda a:(a['maxk']>.045,abs(a['angle']-50),a['maxk']))
    crossing=pick(lambda a:(not any(55<x<123 for x in a['lights']),a['maxk'],abs(a['angle']-20)))
    moving=pick(lambda a:(bool(a['lights']),a['maxk'],a['grade']))
    return [(bend,40,'clear'),(crossing,50,'signal'),(moving,50,'occluded_ped'),(moving,40,'cut_in')]
def jobs(stage):
    if stage=='pilot':return list(pilot())
    if stage=='loo':
        return [job(50,'signal' if k=='signal' else 'clear' if k in ('lane','lateral') else 'occluded_ped',
                    'full',308 if k=='signal' else 0 if k in ('lane','lateral') else 107,off=[k]) for k in OFF]
    if stage not in ('Town04','Town03','Town05','Town10HD_Opt'):raise ValueError(stage)
    return [j for i,k,sc in cases(stage) for j in quartet(stage,i,k,sc)]
def batch(group,stages):
    dest=Path('records',group)
    dest.mkdir(exist_ok=True)
    for stage in stages:
        file=dest/(stage+'.json')
        plan=jobs(stage)
        data=dict(revision=os.environ['REQUIRED_DRIVE'],schedule=plan,steps=620,dt=.05)
        if not file.is_file():file.write_text(json.dumps(data,indent=2))
        if json.loads(file.read_text())!=data:raise RuntimeError('changed inputs')
        for j in plan:
            key=rid(j)
            out=dest/(key+'.json.gz')
            if out.exists():
                with gzip.open(out) as f:m,rows=json.load(f)
                if m.get('controller')!=data['revision'] and not m.get('error'):raise RuntimeError('mixed profiles')
                print('kept',key,m.get('error',''))
                continue
            campaign(group,[j])
            with gzip.open(out) as f:m,rows=json.load(f)
            if 'error' in m:
                if any(s in m['error'] for s in ['timeout','time-out','stream_gap','cleanup','stream_timeout']):
                    print('reset after interruption',key)
                    prepare(connect(),j['town'],j['seed'],True)
                    campaign(group+'_retry',[j])
                elif 'stale controller' in m['error'] or 'Connection' in m['error']:raise RuntimeError(m['error'])
if __name__=='__main__':
    with open('.local/tick.lock','w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        batch(sys.argv[1],sys.argv[2:])
