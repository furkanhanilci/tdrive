"""Offline image through real workers. Not a driving score."""
import socket,os,cv2,json,numpy as np
from pathlib import Path
from semantic import infer
from time import perf_counter
def call(f,data,inputs=()):
    f.write(json.dumps(data).encode()+b'\n')
    for buf in inputs:f.write(buf)
    f.flush()
    return json.loads(f.readline())
def check():
    print('brain',infer({}))
    addr=os.environ.get('DRIVE_SOCKET','.local/drive2.sock')
    p=Path('.local/photos/18_occluded_ped_68')
    if p.with_suffix('.json').is_file():
        image=cv2.imread(str(p)+'.png',-1)
        radar=np.array(json.load(open(str(p)+'.json'))['radar'],'f').tobytes()
    else:
        image=np.zeros((540,960,4),np.uint8)
        radar=b''
    for arm in ['classic','core','full','v1']:
        with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
            s.connect(addr)
            with s.makefile('rwb') as f:
                assert call(f,dict(arm=arm,kmh=50,off=[],goals=[[50,0],[100,0],[150,0]]))['ok']
                t=perf_counter()
                res=call(f,dict(frame=912,radar_bytes=len(radar),state=[8.,0.,0.,0.,0.,3,0.]),
                         [image.tobytes(),bytes(5*384*216*4),radar])
                assert res['accepted'] and res['seq']==0 and res['token'],res
                print(arm,res['core_ms'],res['cmd'],res['ep'],res['action'],1000*(perf_counter()-t))
                if arm=='full':assert res['scores'] and 'M08' in res['times']
if __name__=='__main__':check()
