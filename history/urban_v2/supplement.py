"""Supplementary matched tests after main. Names and inputs distinct from the main experiment."""
import drive,os,sys
from drive import campaign,job,ARMS,ROOT
class LongStop(drive.Traffic):
    def tick(self,step,ego):
        if self.sc!='lead_resume':return super().tick(step,ego)
        t=step*.05
        u=min(1.5,max(0,t-8))
        r=max(0,t-17)
        self.move(48+6*min(t,8)+6*u-2*u*u+min(4,r)**2+8*max(0,r-4),0.,6-4*u+min(8.,2*r))
def tasks(name):
    if name=='restart':
        return [job(k,'lead_resume',a,18) for k in (40,50) for a in (ARMS if k==40 else ARMS[::-1])]
    if name=='contact':
        return [job(50,'occluded_ped','full',107,off=((o,) if o else ())) for o in
                ['','learned','context','mot','radar','adapt','tactical','lateral','m05','prior','residual']]
    if name=='factors':
        return [job(k,'occluded_ped','full',18,off=(o,)) for k in (40,50) for o in ['m05','prior','residual']]
    raise ValueError(name)
if __name__=='__main__':
    name=sys.argv[1]
    fold=int(sys.argv[2])
    assert fold in (0,1,2,3)
    os.environ['OLD_PORT']=str(19647+fold%2)
    os.environ['URBAN_SSD']=str(ROOT/'data'/['urban2.sock','urban.sock','p1ssd.sock','urban3.sock'][fold])
    if name=='restart':drive.Traffic=LongStop
    for attempt in range(4):
        try:
            campaign(name,tasks(name),[19644,19645,19649,19650][fold])
            break
        except RuntimeError as e:
            if 'rig_missing_stream' not in str(e) or attempt==3:raise
            print('stream startup failure retained',e)
