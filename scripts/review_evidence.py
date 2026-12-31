"""Offline forensic checks. Use archived inputs only. No simulator or command writer."""
import copy
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from async_pipeline import collect
from longitudinal import Longitudinal
from trajectory_tracker import Follow


def delivery_probe(folder, frame, age):
    # Same generation, simulated delivery at the two boundary ticks.
    (folder / 'decision.json').write_text(json.dumps({'frame': frame}))
    (folder / 'forecast.json').write_text('{"tracks":[]}')
    observed = []
    try:
        collect((folder, [], {'frame': frame, 'hist': np.zeros((1, 3))}),
                frame + age, folder, folder, lambda *args: observed.append(args[-1]['delivery']['age_ticks']))
    except RuntimeError as exc:
        if exc.args != (('STALE_DROP delivery', age),):
            raise
        return 'STALE_DROP'
    if observed != [age]:
        raise ValueError('missing delivery evidence')
    return 'accepted'


def obstacle_probe(folder, frame):
    ref = json.loads((folder / f'{frame}.json').read_bytes())
    path = folder / 'replay' / str(frame) / 'scene_occluded_ped_0.npz'
    with np.load(path, allow_pickle=False) as im, TemporaryDirectory() as tmp:
        work = Path(tmp)
        im['arr_0'].tofile(work / 'front.bgra')
        im['radar'].tofile(work / 'radar.f32')
        h = im['hist'][-1]
        state = dict(hist=h.tolist(), frame=frame,
                     **{k: float(im[k]) for k in ('a', 'vy', 'r')})
        if ref['forecast']['tracks'] or ref['decision']['frame'] != frame:
            raise ValueError('expected original empty scene')
        case = dict(ref['input'], state=state, gate_ns=1,
                    plan=dict(decision=ref['decision'], origin=h[:3].tolist(), tracks=[]))

        def probe(gap):
            msg = copy.deepcopy(case)
            if gap is not None:
                # control.hazards computes gap = x - 2.46 for an in-lane object.
                msg['plan']['tracks'].append(
                    dict(x=gap+2.46, y=0., vx=0., vy=0., kind='vehicle'))
            (work / 'input.json').write_text(json.dumps(msg))
            try:
                result = Follow().decide(work)
            except ValueError as err:
                if str(err) != 'predicted overlap':
                    raise
                return 'predicted overlap'
            if result['emergency']:
                if result['cmd'][2] != .95 or result['cmd'][0] != 0:
                    raise ValueError('wrong BRK')
                return 'BRK'
            return 'VCU'

        return dict(frame=frame, speed_kmh=float(np.linalg.norm(h[3:5])*3.6),
                    control=probe(None), gaps_m={f'{i/10:.1f}': probe(i/10) for i in range(20, 42)})


def solver_probe():
    # Straight constant-speed knots, measured acceleration zero. The BRK
    # boundary used here is specific to a stationary lead and this source revision.
    results = {}
    for kmh in range(1, 51):
        v = kmh / 3.6
        path = np.column_stack((v * np.arange(1, 9) * .5, np.zeros((8, 2))))
        cutoff = max(.8, .25*v+v*v/11+.65)
        try:
            Longitudinal().track(path, v, 0., cutoff+.001, 0.)
        except ValueError as exc:
            if str(exc) != 'predicted overlap':
                raise
            results[kmh] = 'predicted overlap'
    return list(results)


def timing(rows):
    # Intervals partition the archived ticks except first startup and last tail.
    samples = []
    for row, nxt in zip(rows[1:], rows[2:]):
        if row['next_frame'] != nxt['input']['frame']:
            raise ValueError('sensor timestamp belongs to another frame')
        times = [row['tick_start'], row['decision']['gate_start'], row['apply_ts'],
                 row['tick_end'], nxt['input']['capture_ns'], row['wall_ns'], row['wall_ns']+row['archive_ns'],
                 nxt['tick_start']]
        samples.append(np.diff(times)/1e6)
    ms = np.asarray(samples)
    if ms.size == 0 or not np.isfinite(ms).all() or np.any(ms < 0):
        raise ValueError('invalid monotonic intervals')
    names = ('pre_gate', 'gate_to_apply', 'tick_readback', 'rig_barrier', 'post_read', 'archive', 'other')
    result = {}
    for key, x in zip((*names, 'total'), [*ms.T, ms.sum(axis=1)]):
        result[key] = dict(mean_ms=float(x.mean()), p95_ms=float(np.percentile(x, 95)),
                           share_pct=100*float(x.sum()/ms.sum()))
    return dict(n=len(ms), intervals=result)


def budget(plan):
    # Cost model only. Never dispatch a route or read the frozen scenario payload.
    if plan['status'] != 'design_only' or len(set(plan['arms'])) != 11:
        raise ValueError('unexpected design')
    result = {}
    for tier, ids in plan['subsets'].items():
        if not ids or len(set(ids)) != len(ids):
            raise ValueError('invalid subset')
        ticks = sum(plan['steps'][case] for case in ids)
        sim = ticks * .05 / 3600
        total = sim * len(plan['arms'])
        result[tier] = dict(routes=len(ids), ticks_per_arm=ticks, sim_hours=total,
                            assumed_rtf=.534, hours_by_arm_count={n: sim*n/.534 for n in (1,3,9,11)},
                            hours_by_rtf={r: total/r for r in (.534,.65,.75,1.,1.25,1.5,2.)},
                            rtf_needed={hours:total/hours for hours in (6,8)})
    return result


def review():
    handoff = json.loads(Path('reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json').read_bytes())
    folder = Path(handoff['local_root']) / handoff['cases'][0]
    raw = (folder/'ticks.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest() != handoff['measurements']['full100']['sha256']:
        raise ValueError('unexpected archive')
    rows = [json.loads(line) for line in raw.splitlines()]
    frames = list(dict.fromkeys(r['decision']['plan_frame'] for r in rows))
    records = {i: json.loads((folder/f'{i}.json').read_bytes()) for i in frames}
    warm = [r for r in rows if r['decision']['plan_frame'] != frames[0]]
    wall = [(r['apply_ts'] - records[r['decision']['plan_frame']]['input']['capture_ns']) / 1e6
            for r in warm]
    with TemporaryDirectory() as tmp:
        boundary = {age: delivery_probe(Path(tmp), 100, age) for age in (24, 25)}
    speed = np.array([r['speed'] for r in rows])*3.6
    design = json.loads(Path('v2_6h_core_ids.json').read_bytes())
    if design['lock'] != handoff['manifest_sha256']:
        raise ValueError('schedule points to a different manifest')
    return dict(scope='archived_telemetry_and_cpu_injections_only', frames=frames,
                source_sha256=hashlib.sha256(raw).hexdigest(),
                timing=timing(rows), projected_budget=budget(design),
                samples=len(rows), targets_kmh=sorted({r['input']['target_kmh'] for r in rows}),
                actual_kmh_mean=speed.mean(), actual_kmh_max=speed.max(),
                above_20=int((speed > 20).sum()), at_least_50=int((speed >= 50).sum()),
                request_kmh_max=max(r['decision']['vcu']['speed'] for r in rows)*3.6,
                distance_m=sum(r['step_m'] for r in rows),
                fast_p95_ms=np.percentile([r['fast_ms'] for r in rows], 95),
                delivery_ticks=[r['delivery']['age_ticks'] for r in records.values()],
                usage_sim_p95_ms=np.percentile([r['decision']['age_ms'] for r in rows], 95),
                warm_usage_n=len(warm), warm_usage_wall_p95_ms=np.percentile(wall, 95),
                delivery_boundary=boundary, stationary_lead=obstacle_probe(folder, 7607),
                isolated_qp_overlap_kmh=solver_probe())


if __name__ == '__main__':
    if os.environ.get('CUDA_VISIBLE_DEVICES') != '':
        raise SystemExit('Set CUDA_VISIBLE_DEVICES to the empty string')
    print(json.dumps(review(), indent=2, allow_nan=False))
