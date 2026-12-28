from metrics import *
from hashlib import sha256
d=BASE/'records/phase1'
files=list(sorted(d.glob('*.json.gz')))
assert len(files)==48
totals=Counter()
for p in files:
    ep,rows=json.load(gzip.open(p))
    assert all(ep['rig_counts']) and ep['radar_count'] and ep['m17_ok'] and len(rows)<=620
    for r in rows:
        x=r['v2']
        totals.update(dict(frames=1,kalman=bool(r['rgb'].get('injected')),claims=r['m06_status']!='UNKNOWN',m05=bool(r['m05_class']),
            multiple=x.get('valid',0)>1,chosen=x.get('selected',0)!=0,corrected=r['m13_source']=='corrected',candidate=r['m14_reason']=='candidate',
            issued=r['command_origin']=='m15',tactical=x.get('qp') in ('feasible','blocked'),rejected=r['m14_reason']=='initial_constraint',
            stalls=r['speed_mps']<.1,stale=not r['rgb']['fresh'],late=r['wall_ms']>50))
facts=[
('M00/01','aktif','RGB zaman ve biçim denetimi','stale'),
('M02/M23','kısmi','Ön RGB tek nesne ve dünya konumu filtresi, gerçek çok kameralı BEV yok','kalman'),
('M03','pasif','VLM komut tüketicisi yok',None),
('M04/M06','kırık','Boş taslaklar, UNKNOWN dışındaki kare','claims'),
('M05','kısmi','Donuk sınıflandırma M11 girişinde, yardımcı başlıklar çalışmıyor','m05'),
('M07/M08','pasif','Akış ve difüzyon çıkarımı yok, geometrik ikame',None),
('M09/M10','kısmi','Kanonik havuz ve puan var, M11 farklı maske kullanıyor','multiple'),
('M11','kısmi','PPO seçimi, 0 dışı indeks. UNKNOWN kuralı seçimi ezebiliyor','chosen'),
('M12','kısmi','Düzeltilmiş referans seçiliyor','corrected'),
('M13','aktif','Kabul ve bağımsız fren denetimi','frames'),
('M14','aktif','Ayrık hız ve yön, aday kabulü','candidate'),
('M22/M15','aktif','Yetkilendirilip istemciye geçirilen komut, geç kalırsa ayrıca istemci freni','issued'),
('M17','aktif','İz bütünlüğü, karar yetkisi yok','frames'),
('Radar','pasif','Paketler var, kontrole bağlanmamış',None),
('multi.py','kırık','Tek iz kullanılıyor, eski sınıf başına bastırma çatışıyor',None),
('Adaptif','pasif','Komut sonrasında kestirim',None),
('GTRS','pasif','Çevrimdışı uzman seçimi',None),
('Taktik QP','kısmi','Deneme durumları feasible veya blocked','tactical')]
table('02_inventory.csv',[dict(module=k,state=s,evidence=note,counter=f,frames=totals[f] if f else 0,N=totals['frames']) for k,s,note,f in facts])
print(totals)
(d/'counts.json').write_text(json.dumps(totals,indent=2))
keyfiles=files+[d/'counts.json',d/'plan.json',BASE/'tables/phase1.csv',BASE/'tables/02_inventory.csv',BASE/'naked_client.py',BASE/'phase1.py',BASE/'bin/strip_phase1.py']
manifest=''.join(f'{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(BASE)}\n' for p in keyfiles)
f=BASE/'records/phase1.sha256'
if f.exists():assert f.read_text()==manifest
else:f.write_text(manifest)

