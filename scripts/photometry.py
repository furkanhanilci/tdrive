"""Static CARLA development set. Instance mask constrains evaluation only."""
from score import *
from vision import *
from mapfree import Corridor
from semantic import LABELS
from planner import pool
import cv2
def convert(data):
    labels={'person':1,'bicycle':2,'car':3,'bus':6,'truck':8}
    return [[*b,labels[k],s] for k,s,b,*_ in data if k in labels]
def main():
    metrics=[]
    frame_rows=[]
    fd=json.load(open('records/depth.json'))
    for f in sorted(Path('records/photos').glob('*.json')):
        key=f.stem
        data=json.load(open(f))
        meta=json.load(open(Path('.local/photos')/f.name))
        img=cv2.imread('.local/photos/'+key+'.png',-1)
        mask=cv2.imread('.local/photos/'+key+'_ins.png',-1)[:,:,2]
        truth=np.where(mask==15,1,np.where(mask==12,2,0))
        rd=radar_points(np.asarray(meta['radar'],'f').tobytes())
        rtd=fd['.local/photos/'+key+'.png']['pred']
        det=convert(rtd)
        typ='van' if 'van' in key or 'occluded' in key else ('ped' if 'visible' in key else 'clear')
        scene={'van':1,'ped':3,'clear':0}[typ]
        pose=meta['pose']
        p=np.array([to_body(pose,*xy) for xy in meta['ref']])
        lane,ns,fit=Corridor().read(img,pose,p[-1])
        geom=np.interp(12,*p.T)
        act=np.interp(12,*lane.T)
        q0,q1=np.array(data['scores'])
        combined=q1.argmax() if q1.argmax() in [3,4,5] and q1.max()>.55 else q0.argmax()
        row=dict(image=key,group=typ,ped_px=data['pixels']['12'],van_px=data['pixels']['15'],
            expected=LABELS[scene],q0=LABELS[q0.argmax()],q1=LABELS[q1.argmax()],combined=LABELS[combined],confidence=float(max(q0[combined],q1[combined])),
            abs_12m=abs(geom-act),abs_coarse=abs(geom-12*p[-1,1]/p[-1,0]),fits=fit,
            accepted=len(pool(data['pred'],0,lane)))
        frame_rows.append(row)
        for kind,boxes in {'single':data['single'],'triple':data['boxes'],'detr':det,'both':det+data['boxes']}.items():
            for radar in (True,False):
                tr=Tracker()
                tr.step(1,[0.,0.,0.],0.,boxes,rd,radar)
                tracks=tr.predict(1,[0.,0.,0.])
                accepted=[]
                for t in tracks:
                    if t['kind']=='unknown':continue
                    veh=t['kind']=='vehicle'
                    xi,yi=t['x'],t['y']
                    if xi<1.:continue
                    col=int(480+F*2.5*yi/(xi-.8))
                    sel=np.where(truth==(1 if veh else 2))
                    if len(sel[1]) and sel[1].min()-5<=col<=sel[1].max()+5:
                        accepted.append(t)
                match=[t for t in accepted if t['kind']==('vehicle' if typ=='van' else 'pedestrian')]
                err=None
                if match and typ!='clear':
                    # Optical surface vs centre error is reported explicitly.
                    truth_distance=list(meta['actors'].values())[0][-1]
                    err=abs(math.hypot(match[0]['x'],match[0]['y'])-truth_distance)
                metrics.append(dict(image=key,group=typ,method=kind,radar=radar,matched=int(bool(match)),extra=len([x for x in tracks if x['kind']!='unknown'])-len(accepted),error_center=err))
    table(ROOT/'photo_perception.csv',metrics)
    table(ROOT/'photo_semantic.csv',frame_rows)
    for k in ['single','triple','detr','both']:
        for radar in [False,True]:
            a=[r for r in metrics if r['method']==k and r['radar']==radar]
            print(k,radar,*[sum(r['matched'] for r in a if r['group']==u) for u in ['van','ped']],sum(r['extra'] for r in a),
                  round(float(np.mean([r['error_center'] for r in a if r['error_center'] is not None])),3))
    for k in ['q0','q1','combined']:print(k,sum(x[k]==x['expected'] for x in frame_rows))
    print('accepted',sum(x['accepted'] for x in frame_rows),'lane/coarse',np.mean([x['abs_12m'] for x in frame_rows]),np.mean([x['abs_coarse'] for x in frame_rows]))
if __name__=='__main__':main()

def temperature():
    values=[]
    for split,locations in [('calibration',[0,14,28,42,56,36,60,76]),('validation',[70,84,98,112,126,48,68,82])]:
        files=[f for f in sorted(Path('records/photos').glob('*.json')) if int(f.stem.split('_')[-1]) in locations]
        y=np.array([0 if 'clear' in f.name else (3 if 'visible' in f.name else 1) for f in files])
        for t in [.5,.75,1.,1.5,2.]:
            probs=np.array([json.load(open(f))['scores'] for f in files])**(1/t)
            probs/=probs.sum(2,keepdims=True)
            p,u=probs[:,0],probs[:,1]
            a=np.where((u[:,3]>.55)[:,None],u,p)
            values.append(dict(split=split,n=len(y),T=t,correct=int((a.argmax(1)==y).sum()),
                    NLL=-np.log(a[np.arange(len(y)),y]).mean(),brier=((a-np.eye(6)[y])**2).sum(1).mean()))
    table(ROOT/'temperature.csv',values)
if __name__=='__main__':temperature()
