from pathlib import Path
import json,subprocess,hashlib,csv,collections
d=Path(__file__).parent
cfg=json.load(open('configs/environment.json'))
pins=json.load(open('../TAUDRIVE_Entegrasyon/05_Sablonlar/source_pins.json'))
for n,v in pins.items():
 p=Path('vendor',n)
 h=subprocess.run(['git','-C',str(p),'rev-parse','HEAD'],text=True,capture_output=True).stdout.strip()
 print(n,h,h==v['commit'])
print('maps',sorted(i.name for i in (Path(cfg['carla_root'])/'CarlaUE4/Content/Carla/Maps').glob('Town*.umap')))
print('model files',collections.Counter(x['check'] for x in csv.DictReader(open(d/'weights.csv'))))
lock=json.load(open('configs/protocol_lock.json'))
for n in ['protocol','split_manifest']:
 sig=hashlib.sha256(Path('configs',n+'.json').read_bytes()).hexdigest()
 assert sig==lock[n+'_sha256'];print(n,sig)
old=json.load(open('configs/split_manifest.json'))['navsim_mini']['logs']
# Conservative candidate subset. Retain frozen test membership without moving any item.
priority=['test','validation','calibration','train']
groups=collections.defaultdict(list)
for row in old:groups['_'.join(row['log'].split('_')[:2])].append(row)
kept=[];removed=[]
for g,rows in groups.items():
 best=min((r['split'] for r in rows),key=priority.index)
 for r in rows:
  (kept if r['split']==best else removed).append(r)
assert {r['log'] for r in old if r['split']=='test'}=={r['log'] for r in kept if r['split']=='test'}
print('candidate only',collections.Counter(r['split'] for r in kept),'excluded',len(removed))
(d/'split_diagnostic.json').write_text(json.dumps(dict(active=False,kept=kept,excluded=removed),indent=2))
