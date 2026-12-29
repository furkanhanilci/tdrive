"""Independent checks. Test-only packets never enter benchmark measurements."""
import json
import tempfile
import unittest
from pathlib import Path

from benchmark_audit import proposals
from run_benchmark_suite import ROOT, LOCK, check_stage, evidence, lines, manifest, pair, validate


class Benchmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=manifest()
        cls.s=cls.cases[0]

    def test_fixed_subset(self):
        self.assertEqual(480,sum(x["closed"] for x in self.cases))
        self.assertEqual(120,sum(x["closed"] and x["scale"]=="small" for x in self.cases))

    def test_rejected_pre_tick_poses(self):
        with self.assertRaises((ValueError,KeyError)):
            evidence(self.cases,[ROOT/"discarded/ego1.jsonl"])

    def test_real_pose(self):
        checks=evidence(self.cases,[ROOT/"ego_checked.jsonl"])
        self.assertEqual(len(checks),1920)
        self.assertEqual(set(checks.values()),{"ego_only"})

    def test_rig(self):
        self.assertEqual(len(evidence(self.cases,[ROOT/"sensors.jsonl"])),52)

    def test_no_duplicate_result(self):
        with self.assertRaises(ValueError):
            evidence(self.cases,[ROOT/"sensors.jsonl"]*2)

    def test_future_stages_locked(self):
        for stage in ("all","focus"):
            for level in (1,2):
                with self.assertRaises(ValueError):
                    check_stage(dict(level=level),"closed",stage,self.cases,None)

    def test_reference_required(self):
        with tempfile.TemporaryDirectory() as d,self.assertRaises(FileNotFoundError):
            check_stage(dict(level=2),"offline","focus",self.cases,Path(d))

    def test_proposal_ids(self):
        names=[p[0] for p in proposals()]
        self.assertEqual(len(names),51)
        self.assertEqual(len(names),len(set(names)))

    def packet(self):
        return dict(id=self.s["id"],arm="baseline",mode="offline",manifest=LOCK,
                    seed=self.s["seed"],frame=1,route_sha256=self.s["route_sha256"],
                    input_sha256="a"*64,u=[.5,.01,0],dtype="bf16",vlm_count=1,
                    quantized=False,writes=0,external_writes=0,oom=False,stale_accepted=0,
                    fast_ms=10,middle_ms=20,slow_ms=600,age_ms=0,gpu0_mib=17000,
                    gpu1_mib=18000,rss_mib=1024,transfer_wait_ms=0,retained_encoder=False)

    def test_fail_closed(self):
        x=self.packet()
        validate([x],self.s,"baseline","offline")
        for k,v in dict(seed=1,manifest="",input_sha256="x"*64,frame=1.1,vlm_count=2,
                        dtype="int8",quantized=True,external_writes=1,writes=1,
                        stale_accepted=1,oom=True,fast_ms=float("nan"),gpu0_mib=24565,
                        transfer_wait_ms=.01,u=[.1,0,.3]).items():
            with self.subTest(field=k),self.assertRaises(ValueError):
                validate([{**x,k:v}],self.s,"baseline","offline")

    def test_hidden_cost_rejected(self):
        x=dict(self.packet(),retained_encoder=True,encoder_gpu=1,encoder_mib=0,encoder_ms=0)
        with self.assertRaises(ValueError):
            validate([x],self.s,"baseline","offline")

    def test_unpaired_input(self):
        x=self.packet()
        with self.assertRaises(ValueError):
            pair([x],[dict(x,input_sha256="b"*64)])

    def test_real_gru_delta(self):
        rows={r["arm"]:r for r in lines(ROOT/"queue_cf.jsonl")}
        x=self.packet()
        result=pair([dict(x,u=rows["baseline"]["cmd"])],[dict(x,u=rows["no_gru"]["cmd"])])
        self.assertEqual(result["rate_001"],1)
        self.assertEqual(result["max_abs"],rows["no_gru"]["max_abs"])

    def test_closed_receipt(self):
        x=dict(self.packet(),mode="closed",writes=1,rig_ok=True,dt_s=.05,
               readback=[.5,.01,0],v=2,ax=0,ay=0,progress=1,collisions=0,red=0,lane=0)
        y=dict(x,frame=2,terminal="completed",event_validation="valid",split_checked=True)
        validate([x,y],self.s,"baseline","closed")
        for patch in [dict(frame=3),dict(event_validation="unknown"),dict(split_checked=False),
                      dict(rig_ok=False),dict(readback=[0,0,1]),dict(dt_s=.1)]:
            with self.subTest(patch=patch),self.assertRaises(ValueError):
                validate([x,{**y,**patch}],self.s,"baseline","closed")


if __name__=="__main__":
    unittest.main(verbosity=2)
