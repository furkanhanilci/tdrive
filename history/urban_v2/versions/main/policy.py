"""Optional frozen CARLA research policy. No independent write interface."""
from typing import Any
from collections import deque
from pathlib import Path
import math,time,json
import torch
import numpy as np
from torch.nn import functional as F
from workers.auto_e2e_bridge import build_upstream_horizon_head
from taudrive.policy.ppo_cvar import HybridPPOConfig, HybridRiskPolicy
torch.set_num_threads(1)
ROOT=Path(__file__).resolve().parent/'profile'
class Learned:
    def __init__(self):
        self.v2=True
        self.m05_loaded = False
        ckpt_m05 = ROOT / "outputs/checkpoints/m05_autoe2e_navsim.pt"
        if ckpt_m05.exists():
            blob = torch.load(ckpt_m05, map_location="cpu", weights_only=False)
            self.m05_head, _ = build_upstream_horizon_head()
            self.m05_head.load_state_dict(blob["head_state"])
            self.m05_head.eval()
            self.m05_cls = torch.nn.Linear(int(blob["out_dim"]), len(blob["class_names"]))
            self.m05_cls.load_state_dict(blob["cls_head_state"])
            self.m05_cls.eval()
            self.m05_vh_mean = blob["vh_mean"].float()
            self.m05_vh_std = blob["vh_std"].float()
            self.m05_eg_mean = blob["eg_mean"].float()
            self.m05_eg_std = blob["eg_std"].float()
            self.m05_platt_a = float(blob["platt_coef"])
            self.m05_platt_b = float(blob["platt_intercept"])
            self.m05_classes = list(blob["class_names"])
            self.m05_loaded = True
            print("[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!", flush=True)

        # 2. Load real NAVSIM-trained M11 HybridRiskPolicy (CVaR-PPO + GRU)
        self.m11_loaded = False
        ckpt_m11 = ROOT / "outputs/checkpoints/m11_cvar_ppo_navsim.pt"
        if ckpt_m11.exists():
            blob11 = torch.load(ckpt_m11, map_location="cpu", weights_only=False)
            cfg11 = HybridPPOConfig(**blob11["cfg"])
            self.m11_policy = HybridRiskPolicy(cfg11)
            self.m11_policy.load_state_dict(blob11["best_state_dict"])
            self.m11_policy.eval()
            self.m11_loaded = True
            print("[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!", flush=True)
        assert self.m05_loaded and self.m11_loaded
        # ReCogDrive proposals distilled as two-second speed profile shapes, not fresh image inference.
        a=np.vstack([json.loads(p.read_text())['pred'] for p in sorted((ROOT.parent/'data/priors').glob('*.json'))])
        vel=np.linalg.norm(np.diff(a[:,:5,:2],axis=1),axis=-1)*2
        self.dv=np.median(np.diff(vel,axis=1),axis=1)*2
        self.dv=self.dv[np.isfinite(self.dv)&(abs(self.dv)<3.5)]
        self.reset()

    def reset(self):
        self.m05_bev_hist=deque(maxlen=4)
        self.m05_ego_hist=deque(maxlen=4)
        self.h=None
    def _infer_m05(self, propagated_actors: list[dict], ego_v: float, ego_accel: float) -> dict[str, Any]:
        """Run REAL NAVSIM-trained M05 AutoE2E HorizonReasoningHead + Platt calibration."""
        grid = np.zeros((14, 8, 2), dtype=np.float32)
        for a in propagated_actors:
            if not a["visible"]:
                continue
            ix = int(math.floor((a["x"] + 15.0) / 4.0))
            iy = int(math.floor((a["y"] + 12.0) / 3.0))
            if 0 <= ix < 14 and 0 <= iy < 8:
                wt = 2.0 if a["kind"] == "pedestrian" else 1.0
                grid[ix, iy, 0] = min(3.0, grid[ix, iy, 0] + wt)
                v_mag = math.hypot(a["vx"], a["vy"])
                grid[ix, iy, 1] = max(grid[ix, iy, 1], min(20.0, v_mag) / 10.0)
        bev_vec = grid.reshape(-1)

        base_e = np.array([ego_v, 0.0, ego_accel, 0.0, 0.0, 1.0, 0.0, 0.0, ego_v, float(len(propagated_actors)) / 30.0], dtype=np.float32)
        e64 = np.zeros(64, dtype=np.float32)
        e64[: len(base_e)] = base_e
        e64[16 : 16 + len(base_e)] = base_e ** 2
        e64[32 : 32 + len(base_e)] = np.tanh(base_e / 5.0)
        e64[48] = float(grid[4:10, 3:5, 0].sum())
        e64[49] = float(grid[3:9, 5:7, 0].sum())
        e64[50] = float(grid[3:9, 1:3, 0].sum())
        e64[51] = float(grid[4:10, 2:6, 1].max())

        self.m05_bev_hist.append(bev_vec)
        self.m05_ego_hist.append(e64)
        while len(self.m05_bev_hist) < 4:
            self.m05_bev_hist.appendleft(bev_vec)
            self.m05_ego_hist.appendleft(e64)

        if not self.m05_loaded:
            return {"pred_class_0s": "CLEAR_FLOWING", "cal_conf": 0.5, "hazard_prob_0_4s": 0.0}

        vh = torch.from_numpy(np.concatenate(list(self.m05_bev_hist))).unsqueeze(0)
        eg = torch.from_numpy(np.concatenate(list(self.m05_ego_hist))).unsqueeze(0)
        vh = (vh - self.m05_vh_mean) / self.m05_vh_std
        eg = (eg - self.m05_eg_mean) / self.m05_eg_std
        with torch.inference_mode():
            if self.v2:
                # Only the decoder tokens are needed. All other heads are read-only.
                tokens = self.m05_head._context_tokens(vh, eg, None, None)
                queries = self.m05_head.horizon_queries.unsqueeze(0).expand(vh.shape[0], -1, -1)
                logits = self.m05_cls(self.m05_head.decoder(queries, tokens))
            else:
                out = self.m05_head(vh, eg)
                logits = self.m05_cls(out.horizon_tokens)  # [1, 5, 6]
            probs = F.softmax(logits, dim=-1)[0].numpy()  # [5, 6]
        cls0 = int(probs[0].argmax())
        raw_p = float(np.clip(probs[0, cls0], 1e-6, 1.0 - 1e-6))
        logit_p = math.log(raw_p / (1.0 - raw_p))
        cal_p = 1.0 / (1.0 + math.exp(-(self.m05_platt_a * logit_p + self.m05_platt_b)))
        # Probability of LEAD_CLOSE (2) or VRU_HAZARD (5) across 0..2 s horizons
        haz_prob = float(np.max(probs[:3, 2] + probs[:3, 5]))
        return {
            "pred_class_0s": self.m05_classes[cls0],
            "cal_conf": round(cal_p, 4),
            "hazard_prob_0_4s": round(haz_prob, 4),
        }

    @torch.inference_mode()
    def propose(self,actors,v,a,goal,base,gap,off):
        t=time.monotonic_ns()
        scene=[dict(p,visible=True) for p in actors]
        info=self._infer_m05(scene,v,a) if 'm05' not in off else None
        mid=time.monotonic_ns()
        prob=info['hazard_prob_0_4s'] if info else 0.
        candidates=[base,base*.85,base*.64,0.,-1.5,-3.5]
        if 'prior' not in off:
            candidates+=np.percentile(self.dv,[10,35,65,90]).tolist()
        x=torch.zeros(1,len(candidates),10)
        mask=torch.zeros(1,len(candidates),dtype=torch.bool)
        ped=any(p['kind']=='pedestrian' for p in actors)
        for i,ax in enumerate(candidates):
            speed=max(0,v+ax)
            x[0,i]=torch.tensor([speed/15,0.,min(1,max(0,(gap-2*speed)/25)),float(ped),max(0,1-speed/max(1,goal)),
                         .8,v/15,len(actors)/10,speed/max(1,goal),float(gap<18)])
            mask[0,i]= i==0 or (-6.5<=ax<=3.5 and abs(ax-base)<=1.5 and abs(speed-goal)<=abs(v-goal)+.4)
        claims=torch.tensor([[[float(ped),max(0,1-gap/30),float(ped),v/15,prob,float(not actors)],
                                [0.,0.,len(actors)/10,info['cal_conf'] if info else 0.,0.,.5]]])
        out=self.m11_policy.act(x,mask,claims,torch.zeros((1,2)),self.h,torch.tensor([self.h is None]),deterministic=True)
        self.h=out['next_hidden'].detach()
        idx=int(out['j'].item())
        dv=float(out['action'][0,0].item()) if 'residual' not in off else 0.
        result=.5*(base+candidates[idx])+.12*dv
        if actors and prob>.5 and gap<30:result-=.5*prob
        return result,dict(m05=info,m05_ms=(mid-t)/1e6,m11_ms=(time.monotonic_ns()-mid)/1e6,
                           choice=idx,prior=idx>=6,delta=result-base,dv=dv)
