"""Independent V4 benchmark. No agent imports or direct control path.
A trusted evaluator adapter owns all simulator/truth I/O and emits one JSON
record per evaluated frame. Never pass the evaluator request to an agent.
"""
import argparse
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import signal
import statistics
import re
import subprocess
import time
from collections import Counter

from generate_scenarios import FAMILIES, SCALES, bind, document, encode

ROOT = Path("reports/pre_antigravity")
LOCK = "f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663"
ARMS = ("baseline", "no_m26", "no_bev", "no_gru", "no_m24", "no_m35",
        "no_m24_m35", "no_m03", "no_m06")


def require(test, reason):
    if not test:
        raise ValueError(reason)


def lines(path):
    with path.open() as src:
        for line in src:
            yield json.loads(line)


def manifest():
    data = Path("scenarios_manifest.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == LOCK and
            (ROOT/"scenarios_manifest.sha256").read_text().split()[0] == LOCK, "hash")
    require(encode(bind(document(), ROOT/"roads.csv")) == data, "regeneration")
    cases = json.loads(data)["scenarios"]
    for key in ("id","seed","route_sha256"):
        require(len({s[key] for s in cases}) == 1920, "duplicates "+key)
    for s in cases:
        low, high, count = SCALES[s["scale"]]
        positions = [e["at_m"] for e in s["events"]]
        require(0 < min(positions) and max(positions) < s["length_m"] and
                sorted(set(positions)) == positions and len(positions)==count, "events")
        require(low <= s["length_m"] <= high and s["target_kmh"] in (40,50) and
                s["length_m"] <= s["target_kmh"]/3.6*s["steps"]*.05, "budget")
        require(abs(s["trigger_gap_m"]-s["relative_mps"]*s["closing_ttc_s"]) <= .00051
                and s["spawn_gap_m"] >= 22, "initial geometry")
    return cases


def evidence(cases, files):
    known = {s["id"]:s for s in cases}
    found = {}
    for file in files:
        for row in lines(file):
            key = row["id"]
            require(key not in found and row["route_sha256"]==known[key]["route_sha256"],
                    "duplicate or rebound result")
            if row["status"] == "sensors_only":
                frames = row["frames"]
                require(len(frames)==5 and all(len(v)==8 and all(map(math.isfinite,v))
                        and v[1]>0 and v[1]%16==0 and min(v[2:])>=1 for v in frames)
                        and all(b[0]-a[0]==1 for a,b in zip(frames,frames[1:])), "bad rig")
            if row["status"] == "ego_only":
                require(row["town"]==known[key]["town"] and min(row["half_extents"])>0
                        and row["frame"]>0 and any(row["xyz"]) and
                        math.dist(row["xyz"],row["requested"])<=1.
                        and math.isclose(row["error_m"],math.dist(row["xyz"],row["requested"]),abs_tol=.0001),
                        "wrong spawn")
            found[key] = row["status"]
    return found


def coverage(cases, path):
    ego = evidence(cases, sorted(ROOT.glob("ego*.jsonl")))
    rig = evidence(cases, [ROOT/"sensors.jsonl"])
    with path.open("x") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["package","scale","definitions","closed_subset","ego_pass","ego_invalid",
                    "rig_pass","rig_invalid","dynamic_validated","offline_pairs","closed_pairs"])
        for pack in FAMILIES:
            for scale in SCALES:
                items = [s for s in cases if s["package"]==pack and s["scale"]==scale]
                n = 64 if pack in ("compound","general") else 32
                closed = sum(s["closed"] for s in items)
                require(len(items)==n and closed==n//4, "unbalanced")
                a,b = [Counter(d.get(s["id"]) for s in items) for d in (ego,rig)]
                w.writerow([pack,scale,n,closed,a["ego_only"],a["invalid"],
                            b["sensors_only"],b["invalid"],0,0,0])
    print("PRE-RUN ONLY", LOCK, len(cases), sum(s["closed"] for s in cases),
          "ego",dict(Counter(ego.values())), "rig",dict(Counter(rig.values())))


def pair(base, other):
    require(len(base)==len(other)>0,"incomplete matched replay")
    diffs = []
    for x,y in zip(base,other):
        require((x["frame"],x["input_sha256"]) == (y["frame"],y["input_sha256"]),
                "unmatched replay")
        diffs.append(max(abs(a-b) for a,b in zip(x["u"],y["u"])))
    return dict(n=len(diffs), mean_abs=statistics.mean(diffs), max_abs=max(diffs),
                rate_1e6=sum(d>1e-6 for d in diffs)/len(diffs),
                rate_001=sum(d>.01 for d in diffs)/len(diffs))


def validate(rows,case,arm,mode):
    require(0<len(rows)<=case["steps"],"frame budget")
    for i,r in enumerate(rows):
        require(r["id"]==case["id"] and r["arm"]==arm and r["manifest"]==LOCK
                and r["route_sha256"]==case["route_sha256"] and r["seed"]==case["seed"]
                and r["mode"]==mode, "mislabelled run")
        require(type(r["frame"]) is int and (not i or r["frame"]>rows[i-1]["frame"])
                and re.fullmatch("[0-9a-f]{64}",r["input_sha256"]), "frame")
        require(len(r["u"])==3 and all(math.isfinite(x) for x in r["u"]), "command")
        gas,steer,brake = r["u"]
        require(0<=gas<=1 and abs(steer)<=1 and 0<=brake<=1 and gas*brake==0, "pedals")
        require(r["dtype"] in ("bf16","fp16") and r["vlm_count"]==int(arm!="no_m03")
                and r["quantized"] is False and r["external_writes"]==0 and not r["oom"]
                and r["stale_accepted"]==0 and r["writes"]==int(mode=="closed"),"invariants")
        require(all(math.isfinite(r[k]) and r[k]>=0 for k in
                    ("fast_ms","middle_ms","slow_ms","age_ms","gpu0_mib","gpu1_mib","rss_mib")),
                "timing or memory")
        require(max(r["gpu0_mib"],r["gpu1_mib"])<=24564 and r["transfer_wait_ms"]==0,
                "GPU occupancy or blocking copy")
        if r["retained_encoder"]:
            require(r["encoder_mib"]>0 and r["encoder_ms"]>0 and r["encoder_gpu"] in (0,1)
                    and r["encoder_mib"]<=r["gpu%d_mib"%r["encoder_gpu"]],"hidden encoder")
        if mode=="closed":
            require((not i or r["frame"]==rows[i-1]["frame"]+1)
                    and len(r["readback"])==3 and all(abs(x-y)<=1e-5 for x,y in zip(r["readback"],r["u"]))
                    and r["rig_ok"] is True and r["dt_s"]==.05
                    and all(math.isfinite(r[k]) for k in
                            ("v","ax","ay","progress","collisions","red","lane")),"delivery")
    if mode=="closed":
        require(len(rows)>=2 and (len(rows)==case["steps"] or
                rows[-1]["terminal"] in ("completed","collision","interrupted")), "truncated")
        require(rows[-1]["event_validation"]=="valid" and rows[-1]["split_checked"] is True,
                "unverified events or split")
    return rows


def memory():
    raw=subprocess.check_output(["nvidia-smi","--query-gpu=memory.used",
                            "--format=csv,noheader,nounits"],text=True)
    vals=list(map(int,raw.split()))
    require(len(vals)==2,"GPU topology")
    return vals


def invoke(command,request,out,deadline,worktree):
    from residency import exclusive,environment,inventory
    with exclusive():
        before=memory()
        with out.open("xb") as f, out.with_suffix(".stderr").open("xb") as errors:
            proc=subprocess.Popen(command, stdin=subprocess.PIPE,stdout=f,stderr=errors,
                                  start_new_session=True,cwd=worktree,
                                  env=dict(environment("0,1"),PYTHONPATH=os.pathsep.join(
                                      [str(worktree/"src"),str(worktree/"scripts")])) )
            try:
                proc.communicate(encode(request),timeout=deadline)
            finally:
                try:
                    os.killpg(proc.pid,signal.SIGTERM)
                    time.sleep(1)
                    os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
                for _ in range(60):
                    after=memory()
                    if not inventory() and all(a<=b+64 for a,b in zip(after,before)):
                        break
                    time.sleep(.5)
                else:
                    raise RuntimeError("worker or VRAM not released")
                out.with_suffix(".memory.json").write_bytes(encode(dict(
                    initial_mib=before,final_mib=after,returncode=proc.returncode)))
            require(proc.returncode==0,"adapter exit "+str(proc.returncode))
    return list(lines(out))


def check_stage(spec,mode,stage,cases,results):
    if spec["level"]==0:
        return
    require(results is not None, "Plan 2 evidence required")
    def complete(folder,arm,phase,focus,candidate):
        expected={s["id"] for s in cases if (phase=="offline" or s["closed"])
                  and (not focus or (s["closed"] and s["scale"]=="small"))}
        profile=json.loads((folder/"profile.json").read_bytes())
        require(profile["arm"]==arm and
                ((candidate and profile==spec) or
                 (not candidate and profile["level"]==0 and profile["commit"]==BASE)),
                "unmatched experiment")
        seen=set()
        for row in lines(folder/"runs.jsonl"):
            require(row["manifest"]==LOCK and row["mode"]==phase and row["arm"]==arm,
                    "wrong stage evidence")
            if row["status"]=="timeout":
                continue
            key=row["id"]
            require(key in expected and key not in seen and row["status"]=="recorded"
                    and row["fast_p95_ms"]<=25, "failure or duplicate")
            require(hashlib.sha256((folder/(key+".jsonl")).read_bytes()).hexdigest()
                    ==row["raw_sha256"],"raw evidence changed")
            seen.add(key)
        require(seen==expected,"incomplete prerequisite")
    for base_arm in ARMS:
        for phase in ("offline","closed"):
            complete(results/"v2_pre_antigravity_frozen"/base_arm/phase,base_arm,phase,False,False)
    for phase in ("offline","closed"):
        if phase==mode and stage=="focus":
            break
        complete(results/"v2b_astra_live_alternatives"/spec["branch"]/spec["arm"]/"focus"/phase,
                 spec["arm"],phase,True,True)


def run(args,cases):
    spec=json.loads(args.profile.read_bytes())
    arm=spec["arm"]
    require(arm in ARMS and spec["dtype"] in ("fp16","bf16") and
            spec["quantized"] is False and len(spec["vlms"])==int(arm!="no_m03")
            and len(spec["segmenters"])<=1,"profile")
    require(spec["level"] in (0,1,2), "experiment scope")
    worktree=Path(spec["worktree"]).resolve()
    def git(*args):
        return subprocess.check_output(["git","-C",str(worktree),*args], text=True).strip()
    tag="v4-astra-baseline-frozen"
    from generate_scenarios import BASE
    require(git("rev-parse",tag+"^{}")==BASE and git("status","--porcelain")=="", "dirty or moved reference")
    require(git("rev-parse","HEAD")==spec["commit"],"revision")
    if spec["level"]:
        require(spec["branch"].startswith("exp/") and git("branch","--show-current")==spec["branch"],
                "branch isolation")
        chain=git("rev-list","--reverse","--parents",BASE+"..HEAD").splitlines()
        parent=BASE
        for entry in chain:
            parts=entry.split()
            require(parts[1:]==[parent],"candidate branch must be linear from frozen base")
            parent=parts[0]
        require(parent!=BASE and parent==spec["commit"],"empty candidate")
        for ref in git("for-each-ref","--format=%(refname:short)","refs/heads/exp/").splitlines():
            if ref!=spec["branch"]:
                require(git("merge-base",ref,"HEAD")==BASE,"chained candidate")
    else:
        require(spec["commit"]==BASE,"baseline drift")
    for checkout in (worktree,Path.cwd().resolve()):
        require(checkout!=args.out.resolve() and checkout not in args.out.resolve().parents,
                "use an external results directory")
    require(not spec["encoder_bridge"] or spec["level"]==2,"bridge")
    cmd=spec["argv"]
    require(isinstance(cmd,list) and cmd and all(isinstance(z,str) for z in cmd),"argv")
    if args.mode=="offline" and arm!="baseline":
        require(args.reference is not None,"baseline archive required")
    check_stage(spec,args.mode,args.stage,cases,args.results)
    args.out.mkdir(parents=True)
    (args.out/"profile.json").write_bytes(encode(spec))
    with (args.out/"runs.jsonl").open("x") as log:
        for case in cases:
            if args.mode=="closed" and not case["closed"]:
                continue
            if args.stage=="focus" and (case["scale"]!="small" or not case["closed"]):
                continue
            for attempt in range(2):
                record=dict(id=case["id"],arm=arm,mode=args.mode,attempt=attempt,manifest=LOCK)
                raw=args.out/(case["id"]+"."+str(attempt)+".jsonl")
                try:
                    req=dict(record,scenario=case,profile=spec,write_enabled=args.mode=="closed")
                    rows=validate(invoke(cmd,req,raw,args.timeout,worktree),case,arm,args.mode)
                    require(all(z["dtype"]==spec["dtype"] and z["commit"]==spec["commit"] and
                                z["vlms"]==spec["vlms"] and z["segmenters"]==spec["segmenters"]
                                for z in rows),"profile drift")
                    record.update(n=len(rows),status="recorded",fast_p95_ms=sorted(
                        x["fast_ms"] for x in rows)[math.ceil(.95*len(rows))-1])
                    if record["fast_p95_ms"]>25:
                        raise ValueError("fast P95 exceeded")
                    if args.mode=="closed" and (rows[-1]["terminal"]=="interrupted" or
                        any(z["collisions"] or z["red"] or z["lane"] or not -6.5<=z["ax"]<=3.5 or
                            z["jerk_violation"] or z["safety_violation"] for z in rows)):
                        raise ValueError("closed safety or integrity")
                    if args.mode=="offline" and arm!="baseline":
                        base=validate(list(lines(args.reference/(case["id"]+".jsonl"))),
                                      case,"baseline","offline")
                        record.update(pair(base,rows))
                    record["raw_sha256"]=hashlib.sha256(raw.read_bytes()).hexdigest()
                    raw.rename(args.out/(case["id"]+".jsonl"))
                    break
                except subprocess.TimeoutExpired:
                    record.update(status="timeout")
                    if attempt:break
                    print(json.dumps(record),file=log,flush=True)
                except Exception as e:
                    record.update(status="blocked",error=str(e))
                    print(json.dumps(record),file=log,flush=True)
                    raise
            print(json.dumps(record),file=log,flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("mode",choices=("coverage","offline","closed"))
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--stage",choices=("focus","all"),default="focus")
    parser.add_argument("--profile",type=Path)
    parser.add_argument("--reference",type=Path)
    parser.add_argument("--results",type=Path)
    parser.add_argument("--timeout",type=int,default=3600)
    args=parser.parse_args()
    cases=manifest()
    if args.mode=="coverage":
        coverage(cases,args.out)
    else:
        if not args.profile:parser.error("an evaluator profile is required")
        run(args,cases)
