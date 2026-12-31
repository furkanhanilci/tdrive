from __future__ import annotations
import json
import math
from pathlib import Path
import sys
import time

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer
from transformers.feature_extraction_utils import BatchFeature

ROOT = Path(__file__).resolve().parents[1] / ".local" / "runtime"
VENDOR_RECOG = ROOT / "vendor" / "recogdrive"
VLM_DIR = ROOT / "models" / "recogdrive_vlm_2b"
CKPT_PATH = ROOT / "models" / "recogdrive_2b_rl" / "ReCogDrive_Diffusion_Planner_2B_RL.ckpt"
# Load only the upstream inference components. No synthetic imports or scorer.
import ast
import importlib.util
sys.path.insert(0,str(VENDOR_RECOG))

def inference_module(suffix):
    name='navsim.agents.recogdrive.'+suffix
    path=VENDOR_RECOG/(name.replace('.','/')+'.py')
    tree=ast.parse(path.read_text())
    tree.body=[n for n in tree.body if not (isinstance(n,ast.ImportFrom) and
        (n.module or '').split('.')[0] in {'navsim','nuplan','decord'})]
    for n in tree.body:
        if isinstance(n,ast.ClassDef) and n.name=='ReCogDriveDiffusionPlannerConfig':
            n.decorator_list=[ast.parse('dataclass(kw_only=True)',mode='eval').body]
    mod=importlib.util.module_from_spec(importlib.util.spec_from_file_location(name,path))
    sys.modules[name]=mod
    exec(compile(ast.fix_missing_locations(tree),str(path),'exec',flags=__import__('__future__').annotations.compiler_flag),mod.__dict__)
    return mod

dit=inference_module('recogdrive_diffusion_planner')
DDIMConfig,DDPMConfig,FlowConfig=dit.DDIMConfig,dit.DDPMConfig,dit.FlowConfig
ReCogDriveDiffusionPlanner=dit.ReCogDriveDiffusionPlanner
ReCogDriveDiffusionPlannerConfig=dit.ReCogDriveDiffusionPlannerConfig
build_transform=inference_module('utils.internvl_preprocess').build_transform
from navsim.agents.recogdrive.utils.conversation import get_conv_template

IMG_CONTEXT_TOKEN = "<IMG_CONTEXT>"
IMG_START_TOKEN = "<img>"
IMG_END_TOKEN = "</img>"

SYSTEM_MESSAGE = """
You are a vehicle trajectory prediction model for autonomous driving. Your task is to predict the ego vehicle's 4-second trajectory based on the following inputs: multi-view images from 3 cameras, ego vehicle states (position), and discrete navigation commands. The input provides a 1.5-second history, and your output should ensure a safe trajectory for the next 4 seconds. Your predictions must adhere to the following metrics:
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


def load(dit_device='cuda:0'):
    device = torch.device('cuda:0')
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

    if dit_device is None:return vlm,tokenizer,None,None
    device=torch.device(dit_device)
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
        grpo_cfg=None,
    )
    action_head = ReCogDriveDiffusionPlanner(dit_cfg).eval()
    ckpt = torch.load(str(CKPT_PATH), map_location="cpu", weights_only=False)
    sd = ckpt["state_dict"] if "state_dict" in ckpt else ckpt
    model_dict = action_head.state_dict()
    filtered = {}
    for k, v in sd.items():
        k2 = k[len("agent.action_head."):] if k.startswith("agent.action_head.") else k
        if k2 in model_dict:
            if k2 in filtered or v.shape!=model_dict[k2].shape:
                raise ValueError(("ambiguous or malformed DiT tensor",k2))
            filtered[k2] = v
    missing, unexpected = action_head.load_state_dict(filtered, strict=True)
    print(f"[ReCogDrive-2B-RL] Loaded {len(filtered)}/{len(model_dict)} DiT tensors (missing={len(missing)}, unexpected={len(unexpected)})", flush=True)
    head_dtype = torch.bfloat16

    if missing or unexpected:raise ValueError(missing)
    action_head.to("cpu",head_dtype)
    dit_cfg.num_inference_steps=2
    action_head._init_ddim_sampler(dit_cfg.ddim_cfg)
    # Preserve the original non-neural DDIM time coefficients. Casting alpha
    # near one to BF16 gives 0/0 in the scheduler, even when eta is zero.
    action_head.eta.to(head_dtype)
    if not torch.all(action_head.ddim_alphas<1.):raise ValueError('singular DDIM schedule')
    action_head.to(device).eval()
    nav_cmds = ["turn left", "go straight", "turn right"]
    return vlm,tokenizer,action_head,head_dtype

def prompt(cmd_idx,hist_np,num_patches):
        nav_cmds=["turn left","go straight","turn right"]
        num_image_token=256
        cmd_str = nav_cmds[cmd_idx]
        hist_str = " ".join(
            f"   - t-{3 - j}: ({_fmt(float(hist_np[j, 0]))}, {_fmt(float(hist_np[j, 1]))}, {_fmt(float(hist_np[j, 2]))})"
            for j in range(4)
        )
        question = (
            "<image>\nAs an autonomous driving system, predict the vehicle's trajectory based on:\n"
            "1. Visual perception from front, front left and front right cameras in this order\n"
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
        return query
