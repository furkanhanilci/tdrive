"""Unprivileged, single-generation, single-producer IPC for the synchronous simulator."""
import json
import math
import os
import time
from pathlib import Path


def publish(path, obj):
    path = Path(path)
    raw = json.dumps(obj,allow_nan=False,separators=(',',':'))
    temp = path.with_name(path.name+'.partial.'+str(os.getpid()))
    with temp.open('x') as stream:
        stream.write(raw)
    try:
        os.link(temp, path)  # exclusive atomic visibility, no overwriting an earlier generation
    finally:
        temp.unlink()


def receive(path, deadline):
    path = Path(path)
    while time.monotonic() < deadline:
        try:
            return json.loads(path.read_bytes())
        except FileNotFoundError:
            time.sleep(.001)
    raise TimeoutError(path.name)


def nav(packet, frame):
    if (set(packet) != {'frame','forward_m','right_m','maneuver'} or
            type(packet['frame']) is not int or packet['frame'] != frame or
            packet['maneuver'] not in ('left','straight','right')):
        raise ValueError('NAV schema or generation')
    x,y = packet['forward_m'],packet['right_m']
    if (not all(type(v) in (int,float) and math.isfinite(v) for v in [x,y])
            or x<=0 or math.hypot(x,y)>120):
        raise ValueError('NAV target')
    idx=('left','straight','right').index(packet['maneuver'])
    return (x,y),idx,tuple(float(j==idx) for j in range(4)),(1,0,2)[idx]


def padded_context(sequences):
    import torch
    if not sequences or any(t.ndim!=2 or t.shape[0]==0 or t.dtype!=sequences[0].dtype
                            or t.device!=sequences[0].device for t in sequences):
        raise ValueError('context shape or precision')
    lengths=[t.shape[0] for t in sequences]
    batch=torch.nn.utils.rnn.pad_sequence(sequences,batch_first=True)
    mask=torch.arange(batch.size(1),device=batch.device)[None,:] < torch.tensor(
        lengths,device=batch.device)[:,None]
    return batch,mask,lengths


def exact_context(batch,mask,index):
    # The upstream head has no attention-mask parameter. Remove only our right padding.
    return batch[index][mask[index]].unsqueeze(0)


def validate_packet(row,frame,capture_ns):
    from astra_policy import Evidence
    Evidence(row['gen_id'],row['source_ms'],row['ttl_ms']).check(frame,frame*50)
    if (type(row['frame']) is not int or row['frame']!=frame or
            row['source_ms']!=frame*50 or row['ttl_ms']!=50 or
            row['capture_ns']!=capture_ns or not capture_ns<=row['ready_ns']<=time.monotonic_ns()):
        raise ValueError('STALE_DROP')
    return row
