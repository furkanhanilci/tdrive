"""Verify real preflight evidence and enumerate pending experiments without altering refs."""
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
from collections import Counter

from generate_scenarios import BASE
from run_benchmark_suite import ARMS, ROOT, LOCK, evidence, lines, manifest, require
from summarize_load import summarize

TAG = "v4-astra-baseline-frozen"


def proposals():
    ids = {
        1:"yolo-world yoloe efficienttam fastsam det-join tacodepth stereo ocsort streampetr sparsedrive",
        2:"internvl-history gemma4-e2b gemma4-e4b gemma3-4b paligemma2 qwen25-vl qwen3-vl llava-onevision qdrive-vqa grounding",
        3:"flow-cache feasibleflow ddim2/ddim5/dpm-solver diffusiondrive diffusiondrive-v2 hydra-coplanner feature-scale",
        4:"session-knn wote/auto-jepa quantile drama-ssm transformer option-stop scene-cal",
        5:"residual cbf stop-nmpc shift tracking receipt",
        6:"ring pose timing placement-p1/placement-p2/placement-p3",
    }
    count=Counter()
    doc=Path("docs/audit/ALTERNATIVE_MODELS_PLAN.md").read_text()
    for line in doc.splitlines():
        if re.match(r"^### [1-6] ",line):
            layer=int(line[4])
        parts=line.split("|")
        if len(parts)!=11 or not re.match(r"^ L[12] ",parts[4]):
            continue
        names=ids[layer].split()[count[layer]]
        count[layer]+=1
        for name in names.split("/"):
            yield (f"exp/l{layer}-{name}",layer,parts[1].strip(),int(parts[4][2]))
    require(all(len(v.split())==count[k] for k,v in ids.items()),"candidate count")
    for slug in ("vision-retained","context-bridge"):
        yield ("exp/m08-"+slug,3,"M03 → M08 "+slug,2)


def audit(out):
    require(subprocess.check_output(["git","rev-parse",TAG+"^{}"],text=True).strip()==BASE,"tag drift")
    require(subprocess.run(["git","diff","--quiet",BASE,"--","src","configs","tests"]).returncode==0,
            "baseline drift")
    cases=manifest()
    ego=evidence(cases,sorted(ROOT.glob("ego*.jsonl")))
    rig=evidence(cases,[ROOT/"sensors.jsonl"])
    checks=[]
    for i in range(1,7):
        path=ROOT/("load%d"%i)
        data=summarize(path)
        require(data==json.loads(path.with_suffix(".summary.json").read_bytes()),"timing drift")
        require(data["control"]["n"]==data["intersect"],"non-overlap")
        monitor=list(lines(path.with_suffix(".monitor.jsonl")))
        require(all(x[1]=="carla" for x in monitor[0]["workers"]),"prior worker")
        require(all(c["bus"]==["3x16"] for c in data["cards"]),"PCIe link")
        checks.append(data)
    pilot=list(lines(ROOT/"queue_cf.jsonl"))
    capture=json.loads((ROOT/"startup.json").read_text())
    require([r["arm"] for r in pilot]==list(ARMS),"missing intervention")
    require(all(r["manifest"]==LOCK and r["frame"]==capture["frame"] and
                r["id"]==capture["id"] and r["writes"]==0 for r in pilot),"unmatched pilot")
    for r in pilot:
        delta=max(abs(a-b) for a,b in zip(pilot[0]["cmd"],r["cmd"]))
        require(delta==r["max_abs"] and r["gt_001"]==(delta>.01) and
                r["gt_1e6"]==(delta>1e-6),"replay delta")
    pose=list(lines(ROOT/"ego_checked.jsonl"))
    profiles=list(proposals())
    require(len(set(p[0] for p in profiles))==len(profiles),"branch collision")
    # This snapshot describes only measurements in the preflight evidence directory.
    # A later driving run must publish its own signed-off record outside this tree.
    summary=dict(version="v2_pre_antigravity_frozen",manifest_sha256=LOCK,baseline=BASE,
                 cases=len(cases),closed_subset=sum(s["closed"] for s in cases),
                 focus=sum(s["closed"] and s["scale"]=="small" for s in cases),
                 post_tick_pose=Counter(ego.values()),rig=Counter(rig.values()),
                 pose_error_max_m=max(r["error_m"] for r in pose),
                 probe_overlap=sum(s["intersect"] for s in checks),
                 simultaneous_sensor_frames=sum(s["frames"] for s in checks),
                 startup_interventions=len(pilot)-1,delta_gt_001=sum(r["gt_001"] for r in pilot),
                 candidate_branches_planned=len(profiles),
                 driver_qualification=json.loads(Path("records/qualification.json").read_text())["gates"],
                 valid_dynamic_events=0,completed_closed_cases=0,full_offline_pairs=0,
                 benchmark_freeze=False,release_v2b=False)
    out.mkdir()
    (out/"status.json").write_text(json.dumps(summary,indent=2)+"\n")
    write_map(out/"branch_map.csv")
    print(json.dumps(summary))


def write_map(path):
    cards={}
    for line in Path("docs/audit/ALTERNATIVE_MODELS_PLAN.md").read_text().splitlines():
        parts=line.split("|")
        if len(parts)==11 and re.match("^ L[12] ",parts[4]):
            cards[parts[1].strip()]=parts[9].strip()
    require(len(cards)==44 and Counter(cards.values())=={"P0":18,"P1":13,"P2":13},"card mapping")
    rows=list(proposals())
    require(len(set(p[0] for p in rows))==51,"plan51")
    fixes=[
        (1,"side-mot","RT-DETR side/rear to MOT","P0"),
        (1,"sam-memory","SAM 2.1 temporal memory","P0"),
        (1,"depth-extrinsics","DEP side/rear metric scale","P1"),
        (2,"conflict-rest","M06 at rest","P0"),
        (2,"semantic-saturation","M05 conflict masking","P0"),
        (4,"family-collapse","M11 source collapse","P0"),
        (4,"ood","M33 OOD","P1"),
        (4,"recovery","M34 recovery","P1"),
        (4,"pareto","M37 offline optimisation","P2"),
        (4,"gtrs","GTRS teacher","P2"),
    ]
    fields="planned_branch origin_tag origin_commit runner_base_tag runner_base_commit layer module source level priority stage status gpu0_peak_mib gpu1_peak_mib gpu0_allocated_mib gpu1_allocated_mib gpu0_reserved_mib gpu1_reserved_mib p95_ms delta_ms primary delta_primary ci95 holm residue0_mib residue1_mib rtf wall_s raw_path reason".split()
    with path.open("x") as f:
        writer=csv.DictWriter(f,fields,lineterminator="\n")
        writer.writeheader()
        for i,(name,layer,label,level) in enumerate(rows+[
            ("exp/self-fix-"+slug,layer,label,2) for layer,slug,label,_ in fixes]):
            priority=cards.get(label,"P0") if i<51 else fixes[i-51][3]
            writer.writerow(dict(planned_branch=name,origin_tag=TAG,origin_commit=BASE,
                runner_base_tag="v4-astra-continuous-base",layer=layer,module=label,
                source="Plan51" if i<51 else "Self-Fix",level="L"+str(level),priority=priority,
                stage="N/A",status="Kapsam Dışı (YL Tezi / Gelecek Q1 Makale)",reason="Dış kıyas ve sinerji kapsamı ertelendi"))


if __name__=="__main__":
    audit(Path(sys.argv[1]))
