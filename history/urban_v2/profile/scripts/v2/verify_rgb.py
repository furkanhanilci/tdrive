"""Join stored event frames to the sensor and controller digests without actor labels."""
import json,hashlib
from pathlib import Path
import cv2,numpy as np
import sys
d=Path('outputs/v2')/(sys.argv[1] if len(sys.argv)>1 else 'traced_rgb')
result={}
for f in sorted(d.glob('*_v2.json')):
    episode,rows=json.loads(f.read_text())
    by_frame={}
    count=0
    active=0
    for x in rows:
        rgb=x['rgb']
        if not rgb['fresh']:
            assert x['throttle']==0
            continue
        assert x['observation_frame']>=rgb['frame']
        meta=rgb['sensor']
        v=x['v2']
        if 'image_hash' not in v:
            assert x['command_origin']!='m15'
            continue
        assert (v['image_hash'],v['capture_frame'])==(meta['image_hash'],rgb['frame'])
        assert len(rgb['injected'])==v['visual_tracks'] and len({a['id'] for a in rgb['injected']})==v['visual_tracks']
        for a in rgb['injected']:
            assert (a['id']=='visual_front' or a['id'].startswith('rgb_')) and 0<=a['age_ms']<=300
        active+=v['visual_tracks']
        count+=1
        by_frame[rgb['frame']]=meta
    matched=0
    events=list(f.with_suffix('').glob('*.npz'))
    for file in events:
        with np.load(file,allow_pickle=False) as data:
            key=int(data['frame'])
            if key not in by_frame:continue
            raw=cv2.cvtColor(data['rgb'],cv2.COLOR_RGB2BGRA)
            assert hashlib.sha256(raw.tobytes()).hexdigest()==by_frame[key]['image_hash']
            preview=cv2.resize(raw[:,:,:3],(4,3),interpolation=cv2.INTER_AREA)[:,:,::-1]
            np.testing.assert_array_equal(preview,by_frame[key]['preview'])
            matched+=1
    assert episode['m17_ok'] and count and matched
    result[f.stem]=dict(frames=len(rows),linked=count,with_track=active,events=len(events),matched=matched)
print(result)
if result:
    (d/'verified.json').write_text(json.dumps(result,indent=2))
