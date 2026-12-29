"""Read-only signal ablations of the frozen queue capture. No writer and no model substitution."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import sys

import numpy as np
import torch

from run_benchmark_suite import ROOT, ARMS, LOCK, require
import policy_replay
from intent_json import parse, combine


def replay(folder, arm):
    require(os.environ["CUDA_VISIBLE_DEVICES"]=="" and arm in ARMS,"isolation")
    meta=json.loads((ROOT/"startup.json").read_text())
    require(meta["manifest"]==LOCK,"manifest")
    for name,digest in meta["files"].items():
        f=Path(os.environ["ASTRA_INPUT_DIR"])/name
        require(hashlib.sha256(f.read_bytes()).hexdigest()==digest,"snapshot")
    original=policy_replay.Selector
    semantic=policy_replay.semantic_risk
    stats={}

    def intervention(scores,horizons,blind,tracks,text):
        if arm not in ("no_m03","no_m06"):
            return semantic(scores,horizons,blind,tracks,text)
        h=float(np.asarray(horizons)[:,2:].sum(1).mean())
        if arm=="no_m03":
            # Keep M05 and the conflict evidence from independently sensed geometry.
            if blind or any(t["kind"]=="pedestrian" and 0<t["x"]<22 and
                            abs(t["y"])<5.5 for t in tracks):
                return "GEOMETRY_ONLY",1.
            return "M05_ONLY",h
        raw=float(sum(scores[i] for i in (1,3,4)))
        return "UNVERIFIED",(h+raw+combine(scores,parse(text)))/3

    class AuditSelector(original):
        def select(self,packets,generation,now_ms,v,tracks,feedback,valid,guardian,
                   world=None,diagnose=False,legacy=False,bev=None):
            # M26's validator in exercise() must bind the resulting trajectories
            # to the original world output before reaching this point.
            if arm=="no_m26":
                world={k:np.zeros_like(y) for k,y in world.items()}
            if arm=="no_bev":
                bev=None
            if arm=="no_gru":
                def erase(module,inputs,output):
                    stats["gru_output_interventions"]=stats.get("gru_output_interventions",0)+1
                    return tuple(torch.zeros_like(x) for x in output)
                self.net.gru.register_forward_hook(erase)
            head=self.net.logit_head
            if arm in ("no_m24","no_m24_m35"):
                head.audit_remove="manager"
            if arm in ("no_m35","no_m24_m35"):
                # A constant router contribution has no between-source preference.
                head.adapter.router.register_forward_hook(lambda m,x,y:torch.zeros_like(y))
            return super().select(packets,generation,now_ms,v,tracks,feedback,valid,guardian,
                                  world,diagnose,legacy,bev)
    stream=io.StringIO()
    try:
        policy_replay.Selector=AuditSelector
        policy_replay.semantic_risk=intervention
        with contextlib.redirect_stdout(stream):
            policy_replay.exercise(folder,live=True)
    finally:
        policy_replay.Selector=original
        policy_replay.semantic_risk=semantic
    val=json.loads(stream.getvalue())
    require(val["frame"]==meta["frame"] and val["v"]==0., "wrong capture")
    base=json.loads((folder/"attempt.jsonl").read_text())
    delta=float(np.abs(np.subtract(val["cmd"],base["cmd"])).max())
    if arm=="baseline":
        require(delta<1e-8,"baseline replay mismatch")
    if arm=="no_gru":
        require(stats.get("gru_output_interventions",0)>0,"hook not consumed")
    pick=val["attempts"][-1]
    print(json.dumps(dict(scope="single_frame_signal_intervention",id=meta["id"],arm=arm,
        manifest=LOCK,frame=val["frame"],writes=0,state=val["state"],risk=val["risk"],
        choice=[pick["source"],pick["index"]],cmd=val["cmd"],max_abs=delta,
        gt_1e6=delta>1e-6,gt_001=delta>.01,**stats),allow_nan=False))


if __name__=="__main__":
    replay(ROOT/"queue",sys.argv[1])
