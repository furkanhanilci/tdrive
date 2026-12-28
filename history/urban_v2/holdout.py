"""Previously untested route for the learned-group ablation plus a one-line MOT repair test."""
import drive,vision_fix
from drive import job,EVENTS,ROOT,campaign,sys,os
fold=int(sys.argv[1])
assert fold in (0,1)
os.environ['URBAN_SSD']=str(ROOT/'data'/['p1ssd.sock','urban3.sock'][fold])
jobs=[job(k,sc,'full',107,off=('learned',)) for k in (40,50) for i,sc in enumerate(EVENTS) if (i+(k==50))%2==fold]
def run(name,jobs,port):
    for i in range(4):
        try:
            campaign(name+str(fold),jobs,port)
            return
        except RuntimeError as e:
            if i==3 or 'rig_missing_stream' not in str(e):raise
            print('failed stream retained',e)
run('holdout',jobs,19651+fold)
drive.Tracker=vision_fix.Tracker
fix=[job(k,'occluded_ped','full',idx) for k in (40,50) for idx in (18,107) if (idx+(k==50))%2==fold]
run('fix',fix,19649+fold)
