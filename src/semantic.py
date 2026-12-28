import math,json,base64,socket,cv2
from vision import to_body
LABELS=['OPEN','OCCLUDED','WAITING','CROSSING','CUT_IN','SIGNAL']
def request(images,frame,history,direction,tasks,plan):
    pose,state=history[-1]
    relative=[]
    for step in [30,20,10,0]:
        p=history[max(0,len(history)-1-step)][0]
        x,y=to_body(pose,*p[:2])
        relative.append([x,-y,math.atan2(math.sin(pose[2]-p[2]),math.cos(pose[2]-p[2]))])
    status=[float(i==direction) for i in range(4)]+[state[0],-state[3],state[1],-state[2]]
    views=[base64.b64encode(cv2.imencode('.jpg',im,[cv2.IMWRITE_JPEG_QUALITY,96])[1]).decode() for im in images[:3 if plan else 1]]
    return dict(views=views,history=relative,status=status,tasks=tasks,plan=plan,frame=frame)
def infer(x):
    with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as s:
        s.connect('.local/brain.sock')
        s.sendall(json.dumps(x,allow_nan=False).encode()+b'\n')
        with s.makefile('rb') as f:out=json.loads(f.readline())
    if x and out['frame']!=x['frame']:raise ValueError('model frame mismatch')
    return out
