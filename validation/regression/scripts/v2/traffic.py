"""Derive development stimuli from public PIE annotation and ASta trajectory files."""
from pathlib import Path
from zipfile import ZipFile
import numpy as np
import hashlib,json
from xml.etree import ElementTree as ET
from collections import Counter

base=Path('outputs/v2/traffic')
for index,filenames in [('acc',['acc.csv']),('pie',['annotations.zip','annotations_attributes.zip'])]:
    entries=json.loads((base/f'{index}_tree.json').read_text())['tree']
    for name in filenames:
        src='OpenACC Code/ASta_test.csv' if name=='acc.csv' else 'annotations/'+name
        entry=next(x for x in entries if x['path']==src)
        raw=(base/name).read_bytes()
        assert hashlib.sha1(('blob %d\0'%len(raw)).encode()+raw).hexdigest()==entry['sha']
d=np.loadtxt(base/'acc.csv',delimiter=',',skiprows=1)
assert np.allclose(np.diff(d[:,0]),.1) and np.isfinite(d).all()
# Preserve the original sampling and avoid scaling freeway motion into a low speed test.
v=d[:,1]
idx=max((i for i in range(len(v)-340) if max(v[i:i+340])<=4.8),key=lambda i:np.ptp(v[i:i+340]))
clip=v[idx:idx+340]
acc=dict(start=float(d[idx,0]),dt=.1,lead=clip.tolist(),speed_range=[float(clip.min()),float(clip.max())])
obs=Counter()
times=[]
with ZipFile(base/'annotations_attributes.zip') as z:
    for n in z.namelist():
        if not n.endswith('.xml'):continue
        for p in ET.fromstring(z.read(n)):
            delay=int(p.attrib['crossing_point'])-int(p.attrib['critical_point'])
            if p.attrib['crossing']=='1' and delay>0:times.append(delay)
with ZipFile(base/'annotations.zip') as z:
    names=sorted(n for n in z.namelist() if n.endswith('_annt.xml'))[:3]
    for n in names:
        with z.open(n) as f:
            for _,node in ET.iterparse(f):
                if node.tag=='track':
                    if node.attrib['label']=='pedestrian':
                        for box in node:
                            if box.get('outside')=='0':
                                obs[box.findtext("./attribute[@name='occlusion']")]+=1
                    node.clear()
pie=dict(count=len(times),delay_frames=np.percentile(times,[10,50,90]).tolist(),sample=names,boxes=dict(obs))
print(acc['speed_range'],acc['start'],pie)
(base/'stimuli.json').write_text(json.dumps(dict(pie=pie,acc=acc),indent=2))
