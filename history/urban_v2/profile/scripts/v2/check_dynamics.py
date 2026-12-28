"""Replay the deployed RK2 kernel on held-out steering sequences at measured vx."""
import json
from pathlib import Path
import numpy as np
import casadi as ca

root = Path("outputs/v2")
model = ca.external("steer", str(root/"compiled/steer.so"))
results = json.loads((root/"vehicle.json").read_text())
runs = {}
for path in sorted((root/"identification").glob("check_*.json")):
    rows = np.array(json.loads(path.read_text())[1])
    errors = []
    for i in range(140, 220, 5):
        row = rows[i]
        x = np.r_[row[9:12], row[2:4], row[4:6].mean()]
        for j in range(i, i+20):
            v = max(0., rows[j,1])
            target = rows[j,6]*np.interp(v,[2,5,8,11],results["gain"])
            x = np.array(model(x,np.full(24,v),target))[:,0]
        truth = rows[i+20]
        errors.append([*(x[3:5]-truth[2:4]), np.linalg.norm(x[:2]-truth[9:11])])
    runs[path.stem] = np.sqrt(np.mean(np.square(errors),axis=0)).tolist()
assert len(runs)==12
for name in ["garage","kinematic","implicit","pacejka","compiled"]:
    vals = [runs[k] if name=="compiled" else results["runs"][k][name][-1] for k in runs]
    print(name,np.mean(vals,axis=0).round(5))
(root/"compiled_check.json").write_text(json.dumps(runs, indent=2))
