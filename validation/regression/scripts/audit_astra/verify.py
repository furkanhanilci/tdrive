import csv,json,ast,hashlib,subprocess,collections,difflib,os
from pathlib import Path
from PIL import Image
import pandas as pd,numpy as np
d=Path('scripts/audit_astra');out=Path('outputs/figures/audit_astra')
inv=list(csv.DictReader(open(d/'inventory.csv')))
print('inventory',len(inv),sum(int(r['lines'] or 0) for r in inv))
sources=[];issues=[];diff=[];configs=[];art=[];changed=[]
def analyze(p):
 b=p.read_bytes()
 if p.suffix=='.py':
  t=ast.parse(b);compile(t,str(p),'exec')
  for n in ast.walk(t):
   tag=None
   if isinstance(n,ast.ExceptHandler) and isinstance(n.body[0],ast.Pass):tag='except-pass'
   if isinstance(n,ast.Constant) and isinstance(n.value,str) and n.value.startswith(('/home/','/media/')):tag='absolute-path'
   if isinstance(n,ast.FunctionDef) and n.end_lineno-n.lineno>150:tag='long-function'
   if isinstance(n,ast.Call) and ast.unparse(n.func) in ['eval','exec','pickle.load','torch.load']:tag='trust-boundary'
   if isinstance(n,ast.Assert) and isinstance(n.test,ast.Constant):tag='constant-assert'
   if tag:issues.append([p,n.lineno,tag,b.decode().splitlines()[n.lineno-1].strip()[:180]])
  sources.append(b.decode())
 if p.suffix=='.sh':subprocess.run(['bash','-n',str(p)],check=True)
 if p.suffix=='.json':
  data=json.loads(b)
  if p.parts[0]=='configs':configs.append((p,data))
def check(p):
 if p.suffix=='.png':
  with Image.open(p) as img:
   dpi=min(img.info.get('dpi',[0]));size=str(img.size);img.verify()
   art.append([p,size,dpi,'pass' if dpi>=299.9 else 'review'])
 elif p.suffix=='.pdf':
  r=subprocess.run(['pdfinfo',str(p)],capture_output=True,text=True);art.append([p,next((x for x in r.stdout.splitlines() if x.startswith('Pages:')),''),'vector',r.returncode])
 elif p.suffix=='.csv':
  with p.open() as f:rows=list(csv.reader(f))
  art.append([p,len(rows)-1,sum(len(r) for r in rows),sum(len(r)!=len(rows[0]) for r in rows)])
for r in inv:
 p=Path(r['path'])
 if p.suffix in ('.py','.sh','.json'):analyze(p)
 if str(p).startswith(('outputs/figures/','outputs/tables/')):check(p)
 if r['sha256'] and hashlib.sha256(p.read_bytes()).hexdigest()!=r['sha256']:
  changed.append(str(p))
  orig=Path('/tmp/astra-orig-td')/p
  if orig.exists() and hashlib.sha256(orig.read_bytes()).hexdigest()==r['sha256']:
   diff.extend(difflib.unified_diff(orig.read_text().splitlines(True),p.read_text().splitlines(True),fromfile='a/'+str(p),tofile='b/'+str(p)))
  else: print('no original',p)
print('changes',changed)
if diff:(d/'production.patch').write_text(''.join(diff))
for p in out.rglob('*'):
 if p.is_file():check(p)
def write(name,header,data):
 with (d/name).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(data)
write('static.csv',['file','line','flag','source'],issues)
write('artifacts.csv',['file','size_or_rows','dpi_or_cells','status_or_ragged'],art)
print('static',len(sources),collections.Counter(i[2] for i in issues))
def keys(v):
 if isinstance(v,dict):
  for k,x in v.items():yield k;yield from keys(x)
 if isinstance(v,list):
  for x in v:yield from keys(x)
src='\n'.join(sources)
write('config.csv',['file','key','lexical_hits'],[(p,k,src.count(repr(k))+src.count('"'+k+'"')) for p,c in configs for k in sorted(set(keys(c)))])
print('artifacts',len(art),'low DPI',sum(a[-1]=='review' for a in art),'new PNG',len(list(out.rglob('*.png'))))
print('T11=G23',pd.read_csv('outputs/tables/T11_compute_cost.csv').equals(pd.read_csv('outputs/figures/G23.csv')))
z=pd.read_csv(out/'rebuilt/T06_carla.csv');assert z[z.method.str.startswith('C8')].max_lat_accel_mps2.item()==16.269
for area in ('src','workers','tests','experiments','configs','outputs','..'):
 rows=[r for r in inv if r['path'].startswith(area+'/')]
 print(area,len(rows),sum(int(r['lines'] or 0) for r in rows))
