"""Reproducible list of source locations to review. Not a formal data flow proof."""
import ast,csv,re
from pathlib import Path

def findings(path):
    text=path.read_text()
    for i,l in enumerate(text.splitlines(),1):
        if re.search(r'\b(stub|mock|placeholder|no.op|fallback|todo|fixme)\b',l,re.I):
            yield i,'marker',l.strip()[:120]
    for node in ast.walk(ast.parse(text)):
        if isinstance(node,ast.ExceptHandler):
            yield node.lineno,('raises' if any(isinstance(n,ast.Raise) for n in ast.walk(node)) else 'review exception'),ast.unparse(node)[:135]
        if isinstance(node,ast.Return) and isinstance(node.value,ast.Constant):
            yield node.lineno,'constant return',ast.unparse(node)
        if isinstance(node,ast.Call):
            name=ast.unparse(node.func).split('.')[-1]
            if name in ('apply_control','apply_batch_sync','get_actors','get_map','get_traffic_light_state','get_waypoint','get_transform','get_location'):
                yield node.lineno,'CARLA boundary',name
            if name in ('clamp','clip','sat','nan_to_num','float16','bfloat16'):
                yield node.lineno,'numeric review',ast.unparse(node)[:125]
            if name in ('getenv','get') and node.args and isinstance(node.args[0],ast.Constant) and str(node.args[0].value).startswith('ASTRA_'):
                yield node.lineno,'configuration',ast.unparse(node)
        if isinstance(node,ast.Pass):yield node.lineno,'pass','pass'

if __name__=='__main__':
    with Path('reports/astra/source_audit.csv').open('w') as f:
        w=csv.writer(f,lineterminator="\n")
        w.writerow(['path','line','kind','detail'])
        for file in sorted([*Path('src').glob('*.py'),*Path('scripts').glob('*.py')]):
            for row in findings(file):w.writerow([file,*row])
