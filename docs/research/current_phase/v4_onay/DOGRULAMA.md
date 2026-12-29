# V4-Astra tasarım denetimi

[Şema ve atlas](V4-Astra.pdf) · [Mimari sözleşme](SOZLESME.md) · [Veri](baglantilar.csv)

29 Aralık 2026. Doküman denetimi 39 numaralı işlevi, 68 düğümü, 210 yönlü bağımlılığı, 36 pilot dosyasının SHA-256 özetini ve 13 PDF sayfasını doğruladı. HTML verisi ile CSV giriş ve çıkışları tutarlı. Geri bildirimler çıkarıldığında döngü kalmıyor. Betikteki yol kontrolleri çizilen grafiğe aittir. Simülatördeki kodun yetkiyi uyguladığını, sürelere uyduğunu veya güvenli çalıştığını kanıtlamaz.

İlk şema kontrolünde M09 havuzundan M12’ye ham yol okumak için tanımlanan bağlantının M11’i atlayabilen bir veri yolu oluşturduğu görüldü. Bu bağlantı kaldırıldı. M11 seçili yolu ve kimliğini birlikte aktarır. İkinci sınamada üç üreticiden ve öğretmenlerden M11’siz olağan komut doğrulamasına ulaşan bağlantı bulunmadı. Geçmiş pilot kodu değişmedi.

## Tekrar üretme

Bu dizinde Python 3.9 veya üzeri ve pdftotext ile çalıştırılır. Birinci blok salt okuma yapar. İkinci blok geçmiş kayıtları ve tablo sayılarını tekrar hesaplar. Son blok Node.js ile belgenin görünüm durumlarını taklit edilmiş DOM üzerinde sınar. Ayrıca açık ve koyu temalarda şema ile atlasın örnek görüntüleri incelendi.

```sh
python3 - <<'PY'
from pathlib import Path
from collections import Counter
import json, csv, re, hashlib, subprocess
h=Path('atlas.html').read_text()
nodes=json.JSONDecoder().raw_decode(h.split('const nodes=')[1])[0]
assert set(k for k in nodes if re.fullmatch('M[0-9]{2}',k))=={f'M{i:02d}' for i in range(39)}
assert len(nodes)==68
def children(n):return [x for x,t in nodes[n]['out']]
def parents(n):return [x for x,t in nodes[n]['in']]
def reachable(start,ban=()):
 seen=set();active=[start]
 while active:
    k=active.pop()
    if k not in seen and k not in ban:
        seen.add(k);active.extend(children(k))
 return seen
assert parents('M12')==['M11']
assert set(parents('M09'))=={'M07','M08','GEO','M31','M30'}
assert parents('M15')==['M22'] and parents('M22')[0]=='RTR'
assert set(parents('RTR'))=={'CHECK','BRK'}
assert set(parents('CAR'))=={'M15'}
assert all('M15' not in reachable(k) for k in nodes if nodes[k]['group']=='08' or k=='M17')
assert all('M11' in reachable(k,['M15']) and 'CHECK' not in reachable(k,['M11','CAR']) for k in ('M07','M08','GEO','GTRS','M26','M35'))
assert all('M15' in reachable(k) for k in nodes if nodes[k]['group']!='08' and k!='M17')
assert 'M15' in reachable('BRK',['M13','M14','M28','M11'])
assert 'M15' not in reachable('BRK',['M22']) and 'M15' not in reachable('M11',['M22'])
for k,n in nodes.items():
 for d,t in n['out']:assert [k,t] in nodes[d]['in']
assert not any(k in reachable('GT') for k in ('M11','M15','M00','BEV','M26'))
assert all(n['in'] or k in ('NAV','SPEC','HW') for k,n in nodes.items())
assert all(n['out'] or k=='M38' for k,n in nodes.items())
import graphlib
assert len(list(graphlib.TopologicalSorter({k:[x for x,t in n['in'] if t!='geri'] for k,n in nodes.items()}).static_order()))==len(nodes)
for k in ('M26','SAM','MID','BEV','M30','M32','M33','M34','M35','M05','PAIR','DET','SSD'):
 assert 'M11' in reachable(k,['M15','CAR','M13','CHECK'])
rows=list(csv.DictReader(open('baglantilar.csv')))
for r in rows:
 n=nodes[r['no']]
 for f,io in [('giriş','in'),('çıkış','out')]:
    assert r[f]==' '.join(('↺' if t=='geri' else '') + k for k,t in n[io])
assert len(rows)==len(nodes)
pdf=subprocess.check_output(['pdftotext','-layout','V4-Astra.pdf','-']).decode()
assert pdf.count(chr(12))==13
assert all(re.search(r'\b'+k+r'\b',pdf) for k in nodes)
r=list(csv.DictReader(open('pilot_izleri.csv')))
assert sum(int(x['frames'])for x in r)==14974
for x in r:assert hashlib.sha256((Path('../../../..')/x['record']).read_bytes()).hexdigest()==x['sha256']
print('39 numbered functions,',len(nodes),'nodes,',sum(len(n['out']) for n in nodes.values()),'directed links,',len(r),'pilot digests, 13 pages OK')
print('Design graph only. No CARLA runtime assertion.')
PY
```

```sh
(
cd ../../../.. || exit 1
python3 - <<'PY'
from pathlib import Path
from collections import Counter
import csv, json, gzip, hashlib, re
out=Path('docs/research/current_phase/v4_onay')
rows=[]
for group in ('pilot1','pilot2','loo1','trial2','trial3'):
 for f in sorted(Path('records',group).glob('*.json.gz')):
    meta,rr=json.load(gzip.open(f))
    infos=[r['info'] for r in rr]
    c=Counter(k for r in infos for k in r.get('times',{}))
    c['ssd+detr']=sum({'ssd','detr'}<=set(r['times']) for r in infos)
    c['dit_action']=sum(r.get('action')=='dit' for r in infos)
    c['age450']=sum(r.get('age')==450 for r in infos)
    c['age_max']=max((r['age'] for r in infos if r.get('age') is not None),default=None)
    c['issued_eq_written']=sum(r.get('issued') is not None and r['issued']==r.get('written') for r in infos)
    c['ratio3']=sum(r.get('ratio')==3 for r in infos)
    rows.append(dict(record=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),frames=len(rr),**{k:c[k] for k in 'ssd detr ssd+detr bev radar mot lane signal M03_0 M03_1 M08 dit_action age450 age_max issued_eq_written ratio3'.split()}))
with (out/'pilot_izleri.csv').open() as f:
 expected=list(csv.DictReader(f))
 assert [{k:str(v) if v is not None else '' for k,v in r.items()} for r in rows]==expected
print(len(rows),{k:sum(r[k] for r in rows) for k in rows[0] if k not in ('record','sha256','age_max')})
print('age',max(r['age_max'] or 0 for r in rows))
for s in ['../tdrive/src','../tdrive/scripts','../tdrive/workers','../urban_v2','src','scripts','../tdrive/backups/v1_1_audited_snapshot']:
 files=[p for p in Path(s).rglob('*.py') if not p.is_symlink() and not set(p.parts)&{'.venv','vendor','envs','site-packages'}]
 print(s,len(files),[str(x) for x in files if re.search(r'(?i)sam2|fastsam|efficienttam|segment_anything|mask_id|\bWoTE\b|world_model',x.read_text(errors='replace'))][:5])
for n in (3,6):
 e=[i for i in json.load(open('../tdrive/outputs/v2/surround.json')) if i['n']==n]
 print(n,len(e),sum(i['inside'] for i in e), sum(i['targets'] for i in e))
for k in ('single','triple','detr','both'):
 a=[r for r in csv.DictReader(open('reports/benchmarks/photo_perception.csv')) if r['method']==k and r['radar']=='True']
 print(k,len(a),[(g,sum(int(r['matched']) for r in a if r['group']==g),sum(r['group']==g for r in a)) for g in ('ped','van')],sum(int(r['extra']) for r in a))

PY
)
```

```sh
node <<'JS'
const fs=require("fs"),vm=require("vm"),assert=require("assert")
const path="./atlas.html",items={},els=k=>items[k]??={}
const ctx={document:{querySelector:els,getElementById:k=>({querySelector:els}),addEventListener:()=>{}},window:{addEventListener:()=>{}},location:{hash:"#BEV"}}
let script=f=>fs.readFileSync(f,"utf8").split('<script>')[1].split('</script>')[0]
vm.runInNewContext(script(path)+';for (let k of Object.keys(nodes)){show(k); if(!q(".chart").innerHTML.includes(nodes[k].name))throw Error(k)}',ctx)
vm.runInNewContext(script('../../../../../work/astra-karar.html'),ctx)
let uniq=new Set()
for(let i=0;i<5;i++){items.select.selectedIndex=i;items.select.onchange();uniq.add(items['#astra-path'].textContent)}
assert.equal(uniq.size,5);console.log('68 detail states and 5 decision states OK (simulated DOM)')
JS
```
