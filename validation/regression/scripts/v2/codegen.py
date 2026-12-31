"""Compile the CasADi dynamic bicycle rollout and verify numerical agreement."""
import os,subprocess,json,casadi as ca,numpy as np
from taudrive.v2.control import lateral_model,ROOT,N
src=ROOT/'outputs/v2'
d=json.loads((src/'calibration.json').read_text())
w=np.asarray(d['wheels'])
L=np.linalg.norm(w[0,:2]-w[2,:2])/100
fn=lateral_model(d['mass'],L)
os.chdir(src/'compiled')
fn.generate('steer.c')
subprocess.run(['gcc','-shared','-fPIC','-O3','steer.c','-lm','-o','steer.so'],check=True)
fast=ca.external('steer','./steer.so')
rng=np.random.default_rng(42)
for _ in range(256):
    args=rng.uniform(-.4,.4,6),rng.uniform(0,14,N),rng.uniform(-.5,.5)
    np.testing.assert_allclose(fn(*args),fast(*args),atol=1e-10,rtol=1e-10)
print('256 dynamics equivalence checks passed')
