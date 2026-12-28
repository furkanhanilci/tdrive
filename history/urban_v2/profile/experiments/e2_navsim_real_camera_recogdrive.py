"""E2/G03/G04/G05/G07/G08 · REAL ReCogDrive-2B-RL (InternVL-2B + DiT Diffusion Planner B)
evaluated on ALL 62/62 REAL NAVSIM mini camera logs on GPU 0!

Implements B02 online memory-mode feature extraction (zero disk cache) + B03 shared-context
K=6 multi-candidate DDIM diffusion sampling with 6 explicit latents per scene.
Outputs outputs/navsim_real_camera_recogdrive_proposals.json so the official NAVSIM v1.1
(PDMS) and NAVSIM v2.1.2 (EPDMS stage-1) evaluators score:
  - N4_ReCogDrive_2B_RL (real Diffusion Planner B!)
  - TRUE Heterogeneous Dual Pool (A = Qwen-Drive-1.0-4B Flow + B = ReCogDrive-2B-RL Diffusion!)
"""
from __future__ import annotations

import datetime
import json
import math
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import pickle
import sys
import time
import types

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer
from transformers.feature_extraction_utils import BatchFeature

ROOT = Path(__file__).resolve().parents[1]
VENDOR_RECOG = ROOT / "vendor" / "recogdrive"
VLM_DIR = ROOT / "models" / "recogdrive_vlm_2b"
CKPT_PATH = ROOT / "models" / "recogdrive_2b_rl" / "ReCogDrive_Diffusion_Planner_2B_RL.ckpt"
LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
SENSOR_ROOT = Path(_paths["sensor_blobs_root"]) / "mini"
OUT_JSON = ROOT / "outputs" / "navsim_real_camera_recogdrive_proposals.json"

# Stub unused GRPO-training-only navsim/nuplan imports before importing ReCogDriveDiffusionPlanner
class _Stub:
    def __init__(self, *args, **kwargs):
        pass

for mod_name in (
    "navsim",
    "navsim.common",
    "navsim.common.dataclasses",
    "navsim.common.dataloader",
    "navsim.evaluate",
    "navsim.evaluate.pdm_score",
    "navsim.planning",
    "navsim.planning.simulation",
    "navsim.planning.simulation.planner",
    "navsim.planning.simulation.planner.pdm_planner",
    "navsim.planning.simulation.planner.pdm_planner.scoring",
    "navsim.planning.simulation.planner.pdm_planner.scoring.pdm_scorer",
    "navsim.planning.simulation.planner.pdm_planner.simulation",
    "navsim.planning.simulation.planner.pdm_planner.simulation.pdm_simulator",
    "nuplan",
    "nuplan.planning",
    "nuplan.planning.simulation",
    "nuplan.planning.simulation.trajectory",
    "nuplan.planning.simulation.trajectory.trajectory_sampling",
    "decord",
):
    if mod_name not in sys.modules:
        m = types.ModuleType(mod_name)
        for attr in ("Trajectory", "MetricCacheLoader", "pdm_score", "PDMScorer", "PDMScorerConfig", "PDMSimulator", "TrajectorySampling", "VideoReader", "cpu"):
            setattr(m, attr, _Stub)
        sys.modules[mod_name] = m

# Load vendor/recogdrive modules cleanly
sys.path.insert(0, str(VENDOR_RECOG))
# Point navsim.agents to vendor/recogdrive/navsim/agents
sys.modules["navsim"].__path__ = [str(VENDOR_RECOG / "navsim")]

# transformers 5.x compatibility: PretrainedConfig has dataclass defaults; use kw_only=True for subclass
import dataclasses as _dc
_orig_dataclass = _dc.dataclass
def _compat_dataclass(cls=None, /, **kwargs):
    if cls is not None and getattr(cls, "__name__", "") == "ReCogDriveDiffusionPlannerConfig":
        return _orig_dataclass(cls, kw_only=True)
    return _orig_dataclass(cls, **kwargs) if cls is not None else _orig_dataclass(**kwargs)
_dc.dataclass = _compat_dataclass
try:
    from navsim.agents.recogdrive.recogdrive_diffusion_planner import (
        DDIMConfig,
        DDPMConfig,
        FlowConfig,
        GRPOConfig,
        ReCogDriveDiffusionPlanner,
        ReCogDriveDiffusionPlannerConfig,
    )
finally:
    _dc.dataclass = _orig_dataclass
from navsim.agents.recogdrive.utils.conversation import get_conv_template
from navsim.agents.recogdrive.utils.internvl_preprocess import load_image

IMG_CONTEXT_TOKEN = "<IMG_CONTEXT>"
IMG_START_TOKEN = "<img>"
IMG_END_TOKEN = "</img>"

SYSTEM_MESSAGE = """
You are a vehicle trajectory prediction model for autonomous driving. Your task is to predict the ego vehicle's 4-second trajectory based on the following inputs: multi-view images from 8 cameras, ego vehicle states (position), and discrete navigation commands. The input provides a 2-second history, and your output should ensure a safe trajectory for the next 4 seconds. Your predictions must adhere to the following metrics:
1. **No at-fault Collisions (NC)**: Avoid collisions with other objects/vehicles.
2. **Drivable Area Compliance (DAC)**: Stay within the drivable area.
3. **Time to Collision (TTC)**: Maintain a safe distance from other vehicles.
4. **Ego Progress (EP)**: Ensure the ego vehicle moves forward without being stuck.
5. **Comfort (C)**: Avoid sharp turns and sudden decelerations.
6. **Driving Direction Compliance (DDC)**: Align with the intended driving direction.
For evaluation, use the **PDM Score**, which combines these metrics: **PDM Score** = NC * DAC * (5*TTC + 5*EP + 2*C + 0*DDC) / 12.
Your predictions will be evaluated through a non-reactive 4-second simulation with an LQR controller and background actors following their recorded trajectories. The better your predictions, the higher your score.
"""


def _fmt(n: float) -> str:
    return f"{n:+.2f}" if abs(round(n, 2)) > 1e-2 else "0.0"


def _extract_ego_inputs(frames: list[dict], frame_idx: int):
    """Build exact ReCogDrive 4-frame causal history_trajectory [4,3] and status_feature [8]."""
    cur = frames[frame_idx]
    cur_pose = np.asarray(cur["ego2global_translation"], dtype=np.float64)
    qw, qx, qy, qz = [float(v) for v in cur["ego2global_rotation"]]
    cur_yaw = math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))
    c_y, s_y = math.cos(-cur_yaw), math.sin(-cur_yaw)

    hist = np.zeros((4, 3), dtype=np.float32)
    for k, back in enumerate((3, 2, 1, 0)):
        f = frames[max(0, frame_idx - back)]
        p = np.asarray(f["ego2global_translation"], dtype=np.float64)
        dx, dy = p[0] - cur_pose[0], p[1] - cur_pose[1]
        hist[k, 0] = c_y * dx - s_y * dy
        hist[k, 1] = s_y * dx + c_y * dy
        fw, fx, fy, fz = [float(v) for v in f["ego2global_rotation"]]
        fyaw = math.atan2(2.0 * (fw * fz + fx * fy), 1.0 - 2.0 * (fy * fy + fz * fz))
        hist[k, 2] = math.atan2(math.sin(fyaw - cur_yaw), math.cos(fyaw - cur_yaw))

    cmd = np.asarray(cur.get("driving_command", [0.0, 1.0, 0.0, 0.0]), dtype=np.float32).reshape(-1)
    if cmd.size < 4:
        cmd = np.pad(cmd, (0, 4 - cmd.size))
    cmd = cmd[:4]
    dyn = np.asarray(cur["ego_dynamic_state"], dtype=np.float32).reshape(-1)  # vx, vy, ax, ay
    status = np.concatenate([cmd, dyn[:2], dyn[2:4]]).astype(np.float32)  # [8]
    return hist, cmd, status


from taudrive.contracts.env_config import resolve_cuda_device


def main() -> int:
    device = torch.device(resolve_cuda_device())
    print(f"[ReCogDrive-2B-RL] Loading InternVL-2B backbone from {VLM_DIR} on {device}...", flush=True)
    # transformers 5.x compat for InternVLChatModel remote code
    from transformers.modeling_utils import PreTrainedModel
    if not hasattr(PreTrainedModel, "all_tied_weights_keys"):
        PreTrainedModel.all_tied_weights_keys = {}
    vlm = AutoModel.from_pretrained(
        str(VLM_DIR),
        dtype=torch.bfloat16,
        low_cpu_mem_usage=True,
        trust_remote_code=True,
        use_flash_attn=False,
    ).to(device).eval()
    tokenizer = AutoTokenizer.from_pretrained(str(VLM_DIR), trust_remote_code=True, use_fast=False)
    vlm.system_message = SYSTEM_MESSAGE
    vlm.img_context_token_id = tokenizer.convert_tokens_to_ids(IMG_CONTEXT_TOKEN)
    num_image_token = 256

    print(f"[ReCogDrive-2B-RL] Loading Diffusion Planner DiT from {CKPT_PATH}...", flush=True)
    dit_cfg = ReCogDriveDiffusionPlannerConfig(
        diffusion_model_cfg={
            "num_heads": 8, "head_dim": 48, "num_layers": 16, "output_dim": 512,
            "dropout": 0.0, "attention_bias": True, "norm_eps": 1e-5, "interleave_attention": True,
        },
        input_embedding_dim=384,
        hidden_size=1024,
        action_dim=3,
        action_horizon=8,
        add_pos_embed=True,
        max_seq_len=8,
        ego_status_encoder_type="mlp",
        sampling_method="ddim",
        num_inference_steps=5,
        model_dtype="float16",
        grpo=False,
        vlm_size="small",
        tune_projector=True,
        tune_diffusion_model=True,
        flow_cfg=FlowConfig(),
        ddpm_cfg=DDPMConfig(),
        ddim_cfg=DDIMConfig(),
        grpo_cfg=GRPOConfig(),
    )
    action_head = ReCogDriveDiffusionPlanner(dit_cfg).to(device).eval()
    ckpt = torch.load(str(CKPT_PATH), map_location="cpu", weights_only=False)
    sd = ckpt["state_dict"] if "state_dict" in ckpt else ckpt
    model_dict = action_head.state_dict()
    filtered = {}
    for k, v in sd.items():
        k2 = k[len("agent.action_head."):] if k.startswith("agent.action_head.") else k
        if k2 in model_dict and v.shape == model_dict[k2].shape:
            filtered[k2] = v
    missing, unexpected = action_head.load_state_dict(filtered, strict=False)
    print(f"[ReCogDrive-2B-RL] Loaded {len(filtered)}/{len(model_dict)} DiT tensors (missing={len(missing)}, unexpected={len(unexpected)})", flush=True)
    head_dtype = next(action_head.parameters()).dtype

    # Match exact 62 NAVSIM mini tokens from N0 / Qwen-Drive
    n0_v1 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    tok_by_log = {r["log"]: r["token"] for r in n0_v1["rows"] if r.get("status") == "ok"}
    cam_logs = sorted(p.name for p in SENSOR_ROOT.iterdir() if p.is_dir() and p.name in tok_by_log)
    print(f"[ReCogDrive-2B-RL] Running online B02+B03 inference on {len(cam_logs)} real NAVSIM logs (K=6 latents/scene)...", flush=True)

    nav_cmds = ["turn left", "go straight", "turn right"]
    scenes_out = {}

    for idx_log, lg in enumerate(cam_logs):
        tok = tok_by_log[lg]
        with (LOGS_DIR / f"{lg}.pkl").open("rb") as fh:
            frames = pickle.load(fh)
        fidx = next((i for i, f in enumerate(frames) if f.get("token") == tok), None)
        if fidx is None:
            continue
        img_path = SENSOR_ROOT / frames[fidx]["cams"]["CAM_F0"]["data_path"]
        if not img_path.exists():
            continue

        t0 = time.perf_counter()
        hist_np, cmd_np, status_np = _extract_ego_inputs(frames, fidx)
        pixel_values = load_image(str(img_path), max_num=12).to(device=device, dtype=torch.bfloat16)
        num_patches = int(pixel_values.shape[0])

        cmd_idx = int(np.argmax(cmd_np[:3])) if float(cmd_np[:3].sum()) > 0 else 1
        cmd_str = nav_cmds[cmd_idx]
        hist_str = " ".join(
            f"   - t-{3 - j}: ({_fmt(float(hist_np[j, 0]))}, {_fmt(float(hist_np[j, 1]))}, {_fmt(float(hist_np[j, 2]))})"
            for j in range(4)
        )
        question = (
            "<image>\nAs an autonomous driving system, predict the vehicle's trajectory based on:\n"
            "1. Visual perception from front camera view\n"
            f"2. Historical motion context (last 4 timesteps):{hist_str}\n"
            f"3. Active navigation command: [{cmd_str.upper()}]"
            "\nOutput requirements:\n- Predict 8 future trajectory points\n"
            "- Each point format: (x:float, y:float, heading:float)\n"
            "- Use [PT, ...] to encapsulate the trajectory\n"
            "- Maintain numerical precision to 2 decimal places"
        )
        template = get_conv_template("internvl2_5")
        template.system_message = SYSTEM_MESSAGE
        template.append_message(template.roles[0], question)
        template.append_message(template.roles[1], None)
        query = template.get_prompt()
        image_tokens = IMG_START_TOKEN + IMG_CONTEXT_TOKEN * num_image_token * num_patches + IMG_END_TOKEN
        query = query.replace("<image>", image_tokens, 1)

        tokenizer.padding_side = "left"
        model_inputs = tokenizer([query], return_tensors="pt", padding="max_length", max_length=2800)
        input_ids = model_inputs["input_ids"].to(device)
        attention_mask = model_inputs["attention_mask"].to(device)
        position_ids = attention_mask.long().cumsum(-1) - 1
        position_ids.masked_fill_(attention_mask == 0, 1)
        image_flags = torch.ones((num_patches,), dtype=torch.long, device=device)

        with torch.no_grad():
            vlm_out = vlm(
                pixel_values=pixel_values,
                input_ids=input_ids,
                attention_mask=attention_mask,
                position_ids=position_ids,
                image_flags=image_flags,
                output_hidden_states=True,
                return_dict=True,
            )
            last_h = vlm_out.hidden_states[-1].to(head_dtype)  # [1, L, D]
            t_vlm = time.perf_counter() - t0

            # B03: Generate K=6 multi-modal diffusion trajectories from 6 distinct explicit latents
            K = 6
            last_h_k = last_h.expand(K, -1, -1).contiguous()
            hist_t = torch.from_numpy(hist_np.reshape(1, -1)).to(device=device, dtype=head_dtype).expand(K, -1).contiguous()
            stat_t = torch.from_numpy(status_np.reshape(1, -1)).to(device=device, dtype=head_dtype).expand(K, -1).contiguous()
            state_t = torch.cat([stat_t, hist_t], dim=1)
            action_inputs = BatchFeature({"state": state_t, "his_traj": hist_t, "status_feature": stat_t})

            gen = torch.Generator(device=device).manual_seed(42 + idx_log)
            init_latents = torch.randn((K, 8, 3), generator=gen, device=device, dtype=head_dtype)
            init_latents[0].zero_()
            # Sample 0 deterministic DDIM (eta=0) from zero-centered standard latent; samples 1..5 diverse latents
            preds = action_head.get_action(last_h_k, action_inputs, init_actions=init_latents, deterministic=True)
            trajs_8 = preds["pred_traj"].float().cpu().numpy()  # (6, 8, 3)

        lat_total = time.perf_counter() - t0
        scenes_out[tok] = {
            "log": lg,
            "token": tok,
            "vlm_latency_s": round(t_vlm, 3),
            "total_latency_s": round(lat_total, 3),
            "trajectories_8x3": np.round(trajs_8, 5).tolist(),
        }
        print(
            f"  [{idx_log+1:2d}/{len(cam_logs)}] {lg} | vlm={t_vlm:.2f}s tot={lat_total:.2f}s | "
            f"ep0=({trajs_8[0,-1,0]:.1f},{trajs_8[0,-1,1]:.1f}) sep={float(np.std(trajs_8[:,-1,:2])):.2f}m",
            flush=True,
        )

    payload = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model": "ReCogDrive-2B-RL (InternVL-2B + DiT-small DDIM)",
        "camera_source": str(SENSOR_ROOT),
        "n_scenes": len(scenes_out),
        "scenes": scenes_out,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"NAVSIM_REAL_CAM_RECOGDRIVE_SAVED n={len(scenes_out)} -> {OUT_JSON}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
