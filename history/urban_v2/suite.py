"""Predeclared split by matched set. No outcome-dependent selection or budget changes."""
from drive import *
def main_jobs(fold):
    rows=[]
    for route_index,idx in enumerate([18,107]):
        for z,sc in enumerate(EVENTS):
            for k in [40,50]:
                if ((k==50)+z+route_index)%2!=fold:continue
                shift=(route_index+z+fold)%4
                for arm in ARMS[shift:]+ARMS[:shift]:
                    rows.append(job(k,sc,arm,idx))
    return rows
def loo(fold):
    out=[]
    # Modules disabled within each subsystem. Each counterfactual also has a matched full observation.
    for k in [40,50]:
        for z,sc in enumerate(EVENTS):
            if ((k==50)+z)%2!=fold:continue
            for off in ['learned','radar','adapt','mot','context','tactical','lateral']:
                out.append(job(k,sc,'full',18,off=(off,)))
    return out
def other(fold,town,idx):
    return [job(k,'clear',arm,idx,town=town,length=96) for k in (40,50) if int(k==50)==fold for arm in ARMS]
if __name__=='__main__':
    name=sys.argv[1]
    fold=int(sys.argv[2])
    assert fold in (0,1)
    assert int(os.environ['CARLA_PORT'])==28740+10*fold
    os.environ['OLD_PORT']=str(19647+fold)
    os.environ['URBAN_SSD']=str(ROOT/'data'/('urban.sock' if fold else 'urban2.sock'))
    cases=main_jobs(fold) if name=='main' else loo(fold) if name=='loo' else other(fold,name,int(sys.argv[3]))
    for trial in range(5):
        try:
            campaign(name+str(fold),cases,19644+fold)
            break
        except RuntimeError as e:
            if 'rig_missing_stream' not in str(e) or trial==4:raise
            print('INVALID SENSOR STREAM, recorded, same conditions',e)

