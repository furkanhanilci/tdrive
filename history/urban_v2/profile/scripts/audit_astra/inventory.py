import os, re, hashlib, csv, collections
from pathlib import Path
def files():
 for root in ['.','../TAUDRIVE_Entegrasyon']:
  for d,ds,fs in os.walk(root):
   def ok(n): return not re.search(r'audit_|_audit|neon|carbon|opus|astra|optimization_proposals|reviewer_sota|^(.git|.venv|__pycache__|.pytest_cache|.ruff_cache)$',n,re.I)
   ds[:]=sorted(filter(ok,ds))
   for n in sorted(filter(ok,fs)):
    p=Path(d,n)
    if not p.is_symlink(): yield p
if __name__=='__main__':
 c=collections.Counter()
 with open(Path(__file__).with_name('inventory.csv'),'x') as f:
  w=csv.writer(f);w.writerow(['path','bytes','lines','sha256'])
  for p in files():
   size=p.stat().st_size; c[p.parts[0]]+=1
   if p.suffix.lower() in '.png .pdf .pt .ckpt .npz .jpg .bin .npy .pkl .zip .so .pth'.split() or size>200000000: w.writerow([p,size,None,None]);continue
   b=p.read_bytes();w.writerow([p,size,b.count(b'\n')+int(bool(b) and not b.endswith(b'\n')),hashlib.sha256(b).hexdigest()])
 print(c)
