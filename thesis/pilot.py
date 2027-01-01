"""Single planner pilot. Limits below were written before the first drive.

usage: pilot.py specs FOLDER | pilot.py verdict RESULTS
"""
import json
import sys
from pathlib import Path

KINDS = dict(straight=dict(kind='straight', finish_m=130, traffic=12), left=dict(kind='left', finish_m=110, traffic=12),
             right=dict(kind='right', finish_m=110, traffic=12), junction=dict(kind='junction', finish_m=110, traffic=12, green=True),
             lead=dict(kind='straight', finish_m=80, traffic=8, lead_m=25, brake_at=250),
             dense=dict(kind='straight', finish_m=60, traffic=40))
PASS = dict(finished=9, of=12, valid=.90, contacts=0)      # finished drives, share of plans with a valid candidate


def specs():
    for i, (name, k) in enumerate(KINDS.items()):
        for t in (1, 2):
            yield dict(id=f'pilot-{name}-{t}', town='Town15', seed=100+i, traffic_seed=t, weather='dry', target_kmh=50,
                       ticks=600, **k)


def plans(folder):
    """Share of keyframes with a candidate that may be driven. Emergency frames ask for no plan."""
    good = asked = 0
    for f in Path(folder).glob('[0-9]*.json'):
        d = json.loads(f.read_text()).get('decision', {})
        if not d.get('emergency'):
            asked += 1
            good += bool(d.get('path'))
    return good, asked


def verdict(root):
    from route_judge import judge
    out = {}
    for arm in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        rows = []
        for d in sorted(arm.iterdir()):
            if (d/'referee.jsonl').exists():
                good, asked = plans(d)
                rows.append(dict(judge(d), good=good, asked=asked))
        ok = [r for r in rows if 'error' not in r]
        if not ok:
            continue
        share = sum(r['good'] for r in ok)/max(1, sum(r['asked'] for r in ok))
        done, touch = sum(r['finished'] for r in ok), sum(r['contacts'] for r in ok)
        bends = {k: any(r['success'] for r in ok if k in r['id']) for k in ('left', 'right')}
        out[arm.name] = dict(drives=len(ok), finished=done, success=sum(r['success'] for r in ok), contacts=touch,
                             valid=share, bends=bends, mean_kmh=sum(r['mean_kmh'] for r in ok)/len(ok),
                             passed=bool(len(ok) >= PASS['of'] and done >= PASS['finished'] and share >= PASS['valid']
                                         and touch <= PASS['contacts'] and all(bends.values())), rows=rows)
    return out


if __name__ == '__main__':
    if sys.argv[1] == 'specs':
        for s in specs():
            Path(sys.argv[2], s['id']+'.json').write_text(json.dumps(s))
    else:
        for arm, v in verdict(sys.argv[2]).items():
            print(arm, {k: round(x, 3) if isinstance(x, float) else x for k, x in v.items() if k != 'rows'})
            for r in v['rows']:
                print('   ', r['id'], r.get('error') or ' '.join(f'{k}={r[k]:.2f}' if isinstance(r[k], float) else f'{k}={r[k]}' for k in (
                    'metres', 'finished', 'contacts', 'off_lane', 'mean_kmh', 'top_kmh', 'standing', 'mrc', 'brk', 'good', 'asked')))
