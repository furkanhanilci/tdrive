"""Audit reproducibility, including denials for corrupt but well-formed JSON."""
import csv
import json
from pathlib import Path
import re
import shutil

import pytest

from audit_tick import verify

ARCHIVE = Path("reports/astra/live17")


def test_documented_module_coverage():
    doc = Path("docs/audit/FULL_MODULE_AUDIT.md")
    with open("docs/research/current_phase/v4_onay/baglantilar.csv") as f:
        ids = {row['no'] for row in csv.DictReader(f)}
    rows = [line for line in doc.read_text().splitlines()
            if re.match(r"^\| [A-Z0-9_-]+ · ", line)]
    assert len(ids) == len(rows) == 68
    assert {line.split()[1] for line in rows} == ids
    assert {f'M{i:02}' for i in range(39)} <= ids
    for row in rows:
        assert len(row.split('|')) == 9
    for md in (doc,Path("README.md"),*(Path(folder)/"README.md" for folder in
                                       ("src","scripts","docs","reports"))):
        for link in re.findall(r'\]\(([^)]+)\)',md.read_text()):
            if not link.startswith(('https://','#')):
                assert (md.parent/link.split('#')[0]).exists(), (md,link)


@pytest.mark.parametrize("n",[3,4,7,16,17])
def test_intervention_records(n):
    folder = Path(f"reports/astra/live{n}")
    assert verify(folder,strict=n>=16)['readback']
    if n<16:
        with pytest.raises(ValueError):
            verify(folder)


@pytest.mark.parametrize(("attack","reason"),[
    ("duplicate","duplicate packet"),("stale","STALE_DROP"),("risk","M26 risk"),
    ("future","future evidence"),("stripped","missing semantic output"),
    ("ids","mask continuity"),("clock","M23 clock"),("pool","pool"),
    ("receipt","M11 receipt")])
def test_reject_corrupt_evidence(tmp_path,attack,reason):
    run=tmp_path/"copy"
    shutil.copytree(ARCHIVE,run)
    if attack in ('pool','receipt'):
        file=run/"audit.json"
        row=json.loads(file.read_text())
        if attack=='pool':
            row['active']['candidates'].pop()
        else:
            row['active']['attempts'][-1]['receipt']='0'*64
        file.write_text(json.dumps(row))
    else:
        file=run/("heads.log" if attack=='stripped' else "vision.log")
        lines=file.read_text().splitlines()
        for i,line in enumerate(lines):
            if not line.startswith('{'):
                continue
            row=json.loads(line)
            if attack=='stripped' and 'scores' in row:
                del row['semantic_json']
            elif attack=='ids' and 'tracks' in row:
                row['mask_history'][-1]['continued'].append("missing")
            elif 'world' in row:
                if attack=='duplicate':
                    lines.insert(i,line)
                if attack=='stale':
                    row['gen_id']-=1
                if attack=='clock':
                    row['ttl_ms']=50000
                if attack=='future':
                    row['ready_ns']=10**25
                if attack=='risk':
                    row['world']['risk'][0][0]=1.1
            else:
                continue
            lines[i]=json.dumps(row)
            break
        file.write_text('\n'.join(lines)+'\n')
    with pytest.raises(ValueError, match=reason):
        verify(run)


def test_session_split_keeps_holdouts_and_rejects_content_duplicates():
    from session_split import partition
    def example(vehicle, number, role):
        return dict(log=f'date_veh-{vehicle}_{number}_{number+1}',
                    split=role,sha256=f'{number:064x}')
    rows=[example(i,i,role) for i,role in enumerate(
        ('train','calibration','validation','test'))]
    conflict=example(3,100,'train')
    clean,summary=partition([conflict,*rows])
    assert clean==rows
    assert summary['cross_after']==0 and summary['excluded']==[conflict['log']]
    conflict['sha256']=rows[1]['sha256']
    with pytest.raises(ValueError,match='duplicate'):
        partition([conflict,*rows])


def test_qualification_reconciles_evidence():
    evidence=json.loads(Path('records/qualification.json').read_text())
    for file in evidence['evidence']:
        assert Path(file).is_file()
    manifest=evidence['single_tick']
    assert manifest['readback_matched']==len(set(manifest['matching']))
    assert manifest['total_attempts']==len(set(manifest['matching']+manifest['failed']))
    assert not set(manifest['matching']).intersection(manifest['failed'])
    for tag in ('live18','live19'):
        assert verify(ARCHIVE.parent/tag)['readback']


def test_counterfactual_command_attribution():
    run=ARCHIVE.parent/'live19'
    control=json.loads((run/'intervention.json').read_text())['writer']['cmd']
    variants=json.loads((run/'audit.json').read_text())
    assert variants['active']['command']==control
    for row in variants.values():
        delta=max(abs(x-y) for x,y in zip(row['command'],control,strict=True))
        assert delta==pytest.approx(row['max_abs'])
        assert len(row['attempts'][-1]['residual']['removed_delta'])==8
    assert variants['no_forecast']['max_abs']>.01
    assert variants['no_bev']['max_abs']==0
    assert variants['no_forecast']['attempts'][-1]['source']=='flow'
    assert variants['active']['attempts'][-1]['source']=='geo'


def test_reported_force_metrics_from_source():
    from release_metrics import metrics
    import numpy as np
    lines=list(csv.reader((ARCHIVE.parent/'physics.csv').read_text().splitlines()))[1:]
    for name in ('E_occluded_ped_slew','E_lead_resume_slew'):
        samples=np.genfromtxt(ARCHIVE.parent/(name+'.csv'),names=True,delimiter=',')
        assert (np.diff(samples['frame'])==1).all()
        assert (samples['gas']*samples['brake']==0).all()
        expected=([198,199,200,201,202,211,212,213,214] if 'occluded' in name else [331])
        assert list(samples['n'][samples['brk']==1])==expected
        assert (samples['brake'][samples['brk']==1]==.95).all()
        rows=[['' if v is None else str(v) for v in row] for row in metrics(samples)]
        assert rows==[row[1:] for row in lines if row[0]==name]
