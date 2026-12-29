"""Frozen input equivalence and BRK fault injection. Never connected to CARLA."""
import hashlib
import json
import os
import tempfile
from pathlib import Path
import numpy as np
from continuous_policy import Episode
from generation import publish
from policy_replay import extract

root=Path(os.environ['R']).parent/'queue_start'
archive=Path('reports/pre_antigravity')
info=json.loads((archive/'startup.json').read_bytes())
base=json.loads((archive/'queue/attempt.jsonl').read_bytes())
for injected in (False,True):
    agent=Episode()
    with tempfile.TemporaryDirectory() as raw:
        folder=Path(raw)
        for name,digest in info['files'].items():
            assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest
            (folder/name).symlink_to(root/name)
        frame=info['frame']
        publish(folder/'input.json',dict(frame=frame,capture_ns=1,previous_steer=0.,
            navigation=dict(frame=frame,forward_m=50.,right_m=0.,maneuver='straight')))
        for key in (['tracks'] if injected else ['tracks','scores','horizons','dit','flow','world']):
            val=extract(archive/'queue',key)
            val['capture_ns']=1
            if injected:
                val['tracks'][0].update(x=2.5,y=0.,vx=0.)
            publish(folder/(key+'.json'),val)
        agent.decide(folder)
        decision=json.loads((folder/'decision.json').read_text())
        if injected:
            assert decision['cmd']==[0.,0.,.95] and agent.agent.step==0
        else:
            assert decision['reference']==base['reference'] and agent.agent.step==1
            assert np.allclose(decision['cmd'],base['cmd'],atol=1e-8,rtol=0)
        try:
            agent.decide(folder)
        except ValueError as err:
            assert str(err)=='STALE_DROP'
        else:
            raise AssertionError('generation accepted twice')
        print(json.dumps(dict(frame=frame,brk_injection=injected,cmd=decision['cmd'],
                              steps=agent.agent.step,repeated='STALE_DROP')))
