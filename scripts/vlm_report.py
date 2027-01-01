"""Judge of the language models. Labels come from recorded motion, `event` and `risk` have none and are not scored.

usage: vlm_report.py SCENES DRIVEN_RESULTS ANSWERS_FOLDER REPORT.json
"""
import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from scene_labels import label

FIELDS = ('lead', 'pedestrian', 'signal', 'stop')


def macro_f1(truth, said):
    score = []
    for k in sorted(set(truth)):
        hit = sum(t == s == k for t, s in zip(truth, said))
        score.append(2*hit/(truth.count(k)+said.count(k)))
    return float(np.mean(score))


def missed(truth, answer):
    """Would proceed in front of a parked car, a person in the lane or a red light. None if there is none."""
    if truth['lead'] != 'parked' and truth['pedestrian'] != 'crossing' and truth['signal'] != 'red':
        return None
    return answer['intent'] in ('proceed', 'pass')


def said(answer, field):
    return answer['intent'] == 'stop' if field == 'stop' else answer[field]


def table(truth, models, group, repeats=2000, seed=307):
    """Scores on the scenes every model answered. Intervals draw whole drives."""
    keys = [k for k in sorted(truth) if all(k in a for a in models.values())]
    usual = {f: Counter(truth[k][f] for k in keys).most_common(1)[0][0] for f in FIELDS}
    fixed = dict(usual, intent='stop' if usual['stop'] else 'proceed')
    models = dict(models, constant={k: fixed for k in keys})
    drives = {}
    for k in keys:
        drives.setdefault(group[k], []).append(k)
    names, rng = sorted(drives), np.random.default_rng(seed)
    draws = [[k for i in rng.integers(len(names), size=len(names)) for k in drives[names[i]]] for _ in range(repeats)]
    rows = []
    for name, a in models.items():
        row = dict(model=name, n=len(keys))
        for f in FIELDS:
            one = lambda ks: macro_f1([truth[k][f] for k in ks], [said(a[k], f) for k in ks])
            row[f] = dict(f1=one(keys), ci=[float(q) for q in np.percentile([one(d) for d in draws], [2.5, 97.5])],
                          accuracy=float(np.mean([truth[k][f] == said(a[k], f) for k in keys])))
        m = [x for k in keys if (x := missed(truth[k], a[k])) is not None]
        row['missed'] = dict(rate=float(np.mean(m)) if m else None, n=len(m))
        rows.append(row)
    return rows


def main(scenes, driven, answers, report):
    truth, group = {}, {}
    for p in Path(scenes).glob('*/*/*/meta.json'):
        k, meta = '-'.join(p.parent.parts[-3:]), json.loads(p.read_text())
        with np.load(p.parent/'truth.npz') as z:
            truth[k] = label(z['ego'], z['actors'], z['tags'], z['lane'], meta['light'])
        group[k] = k.rsplit('-', 1)[0]
    models, cost = {}, {}
    ours = {}
    for p in Path(driven).glob('Town*.json'):
        d = json.loads(p.read_text())
        if 'semantic_json' in d.get('scores', {}):
            ours[p.stem] = json.loads(d['scores']['semantic_json'])
    if ours:
        models['internvl2b (driving)'] = ours
    for p in sorted(Path(answers).glob('*.jsonl')):
        rows = [json.loads(line) for line in p.open()]
        models[p.stem] = {r['scene']: r['answer'] for r in rows}
        cost[p.stem] = dict(answers=len(rows), ms_median=float(np.median([r['ms'] for r in rows if not r['first']])),
                            peak_mib=max(r['peak_mib'] for r in rows))
    rows = table(truth, models, group)
    doc = dict(scenes=rows[0]['n'], drives=len({group[k] for k in truth}),
               labels={f: dict(Counter(str(t[f]) for t in truth.values())) for f in FIELDS}, table=rows, cost=cost)
    Path(report).write_text(json.dumps(doc, indent=1))
    return doc


if __name__ == '__main__':
    doc = main(*sys.argv[1:5])
    print(doc['scenes'], 'scenes', doc['labels'])
    for r in doc['table']:
        print(f"{r['model']:22}", *[f"{f} {r[f]['f1']:.2f} [{r[f]['ci'][0]:.2f} {r[f]['ci'][1]:.2f}]" for f in FIELDS],
              'missed', r['missed'], doc['cost'].get(r['model'], ''))
