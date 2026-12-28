import json,csv,hashlib
from pathlib import Path
with open(Path(__file__).with_suffix('.csv'),'w') as f:
 w=csv.writer(f);w.writerow(['file','bytes','check'])
 for model,desc in json.load(open('models/weights_manifest.json'))['models'].items():
  for name,info in desc['files'].items():
   p=Path('models',model,name)
   if not p.is_file() or p.stat().st_size!=info['size_bytes']:ok='missing_or_size_mismatch'
   elif 'sha256' in info:
    h=hashlib.sha256()
    with p.open('rb') as r:
     for chunk in iter(lambda:r.read(4*1024*1024),b''):h.update(chunk)
    ok='hash_ok' if h.hexdigest()==info['sha256'] else 'hash_mismatch'
   else:ok='size_ok'
   w.writerow([p,info['size_bytes'],ok]);f.flush()
