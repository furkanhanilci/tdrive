"""Local simulation bridge smoke test using a stored event."""
import socket,time,hashlib,json,numpy as np
from pathlib import Path
import cv2
im=np.load(next(Path("outputs/v2/rgbfinal/lead_brake_1_v2").glob("*.npz")))['rgb']
digest=hashlib.sha256(cv2.cvtColor(im,cv2.COLOR_RGB2BGRA).tobytes()).hexdigest()
preview=cv2.resize(im,(4,3),interpolation=cv2.INTER_AREA).tolist()
with socket.create_connection(('127.0.0.1',19526),timeout=8) as s:
    stream=s.makefile('rb')
    def call(**kw):
        s.sendall(json.dumps(kw).encode()+b'\n')
        return json.loads(stream.readline())
    assert call(op='ping')['rgb_trace']
    call(op='reset',episode_id='rgb_test')
    for i in range(12):
        visual=dict(image_hash=digest,preview=preview,now=i+100,image=i+97) if i>=3 else None
        actors=[dict(id='visual_front',kind='vehicle',x=16.,y=0.,vx=0.,vy=0.,age_ms=150,visible=True,score=.75,std_m=1.1)] if i>=5 else []
        r=call(op='decide',sim_ns=(i+1)*50000000,mode='C8_tauDRIVE_Full',ego=dict(x=0.,y=0.,yaw_rad=0.,speed_mps=0.,vy_mps=0.,steer_rad=0.),waypoints=[[2*j,0.,4.8] for j in range(16)],actors=actors,visual_source=visual)
        if visual:
            assert r['v2']['image_hash']==digest and r['v2']['visual_tracks']==len(actors)
        else:assert r['throttle']==0
    print(call(op='trace_summary').get('m17_ok'))
