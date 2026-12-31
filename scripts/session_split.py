"""Protect NAVSIM holdouts even across disjoint time ranges of the same drive."""
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re


def partition(rows):
    priority = ('test','validation','calibration','train')
    groups = defaultdict(set)
    names, hashes = set(), set()
    def session(row):
        match = re.fullmatch(r'(.+_veh-\d+)_(\d+)_(\d+)',row['log'])
        if not match or int(match[2]) >= int(match[3]):
            raise ValueError('drive identifier')
        return match[1]
    for row in rows:
        if row['log'] in names or row['sha256'] in hashes:
            raise ValueError('duplicate log or content')
        if not re.fullmatch('[a-f0-9]{64}',row['sha256']) or row['split'] not in priority:
            raise ValueError('split manifest')
        hashes.add(row['sha256'])
        names.add(row['log'])
        groups[session(row)].add(row['split'])
    if set(r['split'] for r in rows)!=set(priority):
        raise ValueError('incomplete manifest')
    chosen = {s:min(roles,key=priority.index) for s,roles in groups.items()}
    filtered = [r for r in rows if chosen[session(r)]==r['split']]
    if set(r['split'] for r in filtered)!=set(priority):
        raise ValueError('empty group after purging')
    audit = dict(protocol='session_v1',sessions=len(groups),
                 original=Counter(r['split'] for r in rows),
                 retained=Counter(r['split'] for r in filtered),
                 cross_before=Counter('+'.join(sorted(v)) for v in groups.values() if len(v)>1),
                 cross_after=sum(len({r['split'] for r in filtered if session(r)==g})>1 for g in groups),
                 excluded=[r['log'] for r in rows if r not in filtered],
                 fingerprint=hashlib.sha256(json.dumps(filtered,sort_keys=True).encode()).hexdigest())
    return filtered, audit


if __name__=='__main__':
    doc=json.loads(Path('.local/runtime/configs/split_manifest.json').read_text())
    _,result=partition(doc['navsim_mini']['logs'])
    print(json.dumps(result,indent=2))
