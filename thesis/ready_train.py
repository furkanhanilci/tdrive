"""Teaches the released model further on recorded drives. Called by ready_learn.py, which holds the arms and budgets.

The authors' own code prepares every input, so training sees what driving sees. Everything up to the language model is
frozen and computed once. The language add-on weights (LoRA) and the driving heads learn with the authors' loss and rate.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

FOV, ANGLE = 110., 5.       # camera of the model, largest turn of a disturbed copy in degrees


def turned(im, deg):
    """The picture of a car that stands `deg` further to the right. Exact for far things, the camera turns on its place."""
    import cv2
    h, w = im.shape[:2]
    f, a = w/2/math.tan(math.radians(FOV)/2), math.radians(deg)
    k = np.array([[f, 0, w/2], [0, f, h/2], [0, 0, 1.]])
    r = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    return cv2.warpPerspective(im, k@r@np.linalg.inv(k), (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def turned_goals(goals, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return [(c*x+s*y, c*y-s*x) for x, y in goals]


def turned_state(state, deg):
    return dict(state, yaw=state['yaw']+math.radians(deg))


def batches(groups, steps, size, seed, disturbed):
    """(group, index, disturbed copy?) of every example. From the second group on, half of a batch is from the newest."""
    if not all(groups):
        raise ValueError('a round without examples')
    rng, out = np.random.default_rng(seed), []
    old = [(g, i) for g, v in enumerate(groups[:-1] or groups) for i in range(len(v))]
    new = [(len(groups)-1, i) for i in range(len(groups[-1]))]
    for _ in range(steps):
        half = size//2
        take = [new[i] for i in rng.integers(0, len(new), half)]+[old[i] for i in rng.integers(0, len(old), size-half)]
        order = rng.permutation(size)
        out.append([(*take[i], bool(disturbed and n % 2)) for n, i in enumerate(order)])
    return out


class Eyes:
    """Turns a recorded row into the vectors the language model gets while driving."""
    def __init__(self, agent, module):
        from agents.navigation.local_planner import RoadOption
        self.agent, self.goals, self.kept = agent, None, None
        module.USE_UKF = False                 # the goals were recorded in the axes of the car, after the filter
        agent.initialized = True
        far = (np.array([0., 0., 0.]), RoadOption.LANEFOLLOW)
        agent._route_planner = type('Recorded', (), dict(
            convert_gps_to_carla=staticmethod(lambda g: np.zeros(3)),
            run_step=staticmethod(lambda p: [far]+[(np.array([*g, 0.]), RoadOption.LANEFOLLOW) for g in self.goals])))()
        lm = agent.model.language_model
        write = lm.greedy_sample

        def keep(*a, **k):
            ids, embeds = write(*a, **k)
            self.kept = embeds[0].detach().cpu()
            return ids, embeds
        lm.greedy_sample = keep

    def see(self, im, goals, speed):
        """Input vectors and the plan (pace, path) of the model as it is now."""
        import torch
        from simlingo_training.utils.custom_types import DrivingInput
        self.goals = goals
        with torch.no_grad():
            self.agent.tick(dict(rgb_0=(0, im), gps=(0, np.zeros(3)), imu=(0, np.array([math.pi/2])), speed=(0, dict(speed=speed))))
            pace, path, said = self.agent.model(DrivingInput(**self.agent.DrivingInput))
        return self.kept, pace[0].float().cpu().numpy(), path[0].float().cpu().numpy(), said


def rows_of(folder):
    """Recorded rows of one drive with their labels, a second set for the turned copies."""
    import zlib

    from ready_learn import labels
    spec = json.loads((folder/'spec.json').read_text())
    rng = np.random.default_rng(zlib.crc32(folder.name.encode()))
    for r in map(json.loads, (folder/'seen.jsonl').open()):
        deg = float(rng.uniform(2., ANGLE)*rng.choice([-1, 1]))
        y = [labels(turned_state(r['state'], d), spec['line'], spec['junction'], spec['target_kmh'], r['state']['driven']) for d in (0., deg)]
        yield r, deg, y


def load(eyes, folder, disturbed):
    import cv2
    out = []
    for r, deg, y in rows_of(folder):
        im = cv2.imread(str(folder/'seen'/f"{r['n']:04d}.jpg"))
        x = [eyes.see(im, r['goals'], r['speed'])[0]]
        if disturbed:
            x.append(eyes.see(turned(im, deg), turned_goals(r['goals'], deg), r['speed'])[0])
        out.append((x, y))
    return out


def plan(model, x, mask):
    """Both plans of a batch, the way the model makes them while driving."""
    import torch
    q = [model.adaptors.driving.queries[k] for k in model.adaptors.driving.order]
    q = torch.cat(q, 1).expand(len(x), -1, -1)
    at = torch.cat([x, q.to(x.dtype)], 1)
    full = torch.cat([mask, torch.ones(q.shape[:2], dtype=mask.dtype, device=mask.device)], 1)
    place = (full.long().cumsum(1)-1).clamp_min(0)
    # The layers only. Scores for every word of the vocabulary are not needed for a plan and fill the card.
    layers = model.language_model.model.get_base_model().model
    features = layers(inputs_embeds=at, attention_mask=full, position_ids=place, use_cache=False, return_dict=True).last_hidden_state
    return model.adaptors.driving.get_predictions(features[:, -q.shape[1]:])


def stack(items, device):
    """Shorter inputs are filled up in front, so the plan always follows its own sentence."""
    import torch
    long = max(len(i) for i in items)
    x = torch.zeros(len(items), long, items[0].shape[1], dtype=items[0].dtype)
    m = torch.zeros(len(items), long, dtype=torch.long)
    for n, i in enumerate(items):
        x[n, long-len(i):], m[n, long-len(i):] = i, 1
    return x.to(device), m.to(device)


def taught(model):
    return {k: p for k, p in model.named_parameters() if 'lora_' in k or k.startswith('adaptors.driving.')}


def train(arm, seed, turn, out, folders, before=None, agent=None):
    """One round. `folders` hold the drives of every group so far, newest group last, as OUT-relative lists."""
    import torch
    import torch.nn.functional as F
    from ready_learn import ARMS, BATCH, RATE, schedule

    import ready_drive as rd
    out.mkdir(parents=True, exist_ok=True)
    device, disturbed = 'cuda:0', ARMS[arm][0]
    agent = agent or released(rd, out)
    import agent_simlingo
    eyes, model = Eyes(agent, agent_simlingo), agent.model
    groups = [[e for f in g for e in load(eyes, f, disturbed)] for g in folders]
    learn = taught(model)
    if before:
        state = torch.load(before, map_location='cpu')['taught']
        if set(state) != set(learn):
            raise ValueError('weights of another model')
        for k, p in learn.items():
            p.data = state[k].to(p)
    for p in model.parameters():
        p.requires_grad_(False)
    for p in learn.values():
        p.data = p.data.float()
        p.requires_grad_(True)
    steps = schedule(arm, seed)[turn]['steps']
    opt = torch.optim.AdamW(learn.values(), lr=RATE, weight_decay=.1)
    plan_of_steps = batches(groups, steps, BATCH, 1000*seed+turn, disturbed)
    torch.manual_seed(1000*seed+turn)
    model.eval()                                 # no dropout: 600 steps, and driving has none
    log = []
    for n, batch in enumerate(plan_of_steps):
        for g in opt.param_groups:
            g['lr'] = RATE*min(1., (n+1)/20)
        opt.zero_grad(set_to_none=True)
        parts = []
        for some in (batch[:BATCH//2], batch[BATCH//2:]):            # two halves, the same gradient with half the memory
            pick = [(groups[g][i], d) for g, i, d in some]
            x, mask = stack([e[0][d] for e, d in pick], device)
            want = {k: torch.tensor(np.stack([e[1][d][w] for e, d in pick]), dtype=torch.float32, device=device) for w, k in enumerate(('route', 'speed_wps'))}
            with torch.autocast('cuda', dtype=torch.bfloat16):
                y = plan(model, x, mask)
            loss = [F.smooth_l1_loss(y[k].float(), t, reduction='none').sum(-1).mean() for k, t in want.items()]
            (sum(loss)/2).backward()
            parts.append([float(v) for v in loss])
        torch.nn.utils.clip_grad_norm_(learn.values(), 1.)
        opt.step()
        log.append(tuple(np.mean(parts, 0).tolist()))
        if n % 20 == 19:
            print(n+1, 'path', round(float(np.mean([v[0] for v in log[-20:]])), 4), 'pace', round(float(np.mean([v[1] for v in log[-20:]])), 4), flush=True)
    torch.save(dict(taught={k: p.detach().cpu() for k, p in learn.items()}), out/'weights.part')
    (out/'weights.part').replace(out/'weights.pt')               # others wait for this name
    (out/'train.json').write_text(json.dumps(dict(arm=arm, seed=seed, round=turn, steps=steps, examples=[len(g) for g in groups],
                                                  folders=[[str(f) for f in g] for g in folders], log=log)))
    return agent, log


def released(rd, out):
    """The agent with its add-on weights still apart. The driving code adds them in, training needs them separate."""
    import torch
    from peft import PeftModel
    PeftModel.merge_and_unload = lambda self, *a, **k: self       # normally looked up further down, in the LoRA part
    try:
        agent, _ = rd.driver(out)
    finally:
        del PeftModel.merge_and_unload
    agent.model.language_model.model.to(torch.bfloat16)
    agent.hero_actor = None
    return agent


if __name__ == '__main__':
    sys.exit('use ready_learn.py')
