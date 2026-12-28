import ast
from pathlib import Path
from hashlib import sha256
def ode(base):
    code=ast.parse((base/'src/taudrive/v2/control.py').read_text())
    return [ast.dump(n) for n in code.body if isinstance(n,ast.FunctionDef) and n.name=='lateral_model']
a,b=Path('../frozen'),Path()
assert ode(a)==ode(b) and len(ode(b))==1
for p in ['outputs/v2/compiled/steer.so','outputs/v2/calibration.json']:
    assert sha256((a/p).read_bytes()).digest()==sha256((b/p).read_bytes()).digest()
