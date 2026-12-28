"""Assemble the evidence ledger using the run-specific, isolated file list."""
from pathlib import Path
import csv,re,subprocess,hashlib
from collections import Counter
s=Path('scripts/audit_astra')
f=Path('outputs/figures/audit_astra')
t=Path('tests/audit_astra')
dest=Path('audit_reports')
def read(name):return (s/name).read_text()
def passed(name):return set(re.findall('^PASSED (.*)$',read(name),re.M))
before=passed('original.log')
after=passed('complete.log')
assert len(before)==174 and before<=after and len(after)==243
def cmd(*args):
 r=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
 return r.stdout
delta=['$ git status --short',cmd('git','status','--short').strip(),'$ git diff --stat',cmd('git','diff','--stat').splitlines()[0]]
original=Path('/tmp/astra-orig-td')
inv=list(csv.DictReader(open(s/'inventory.csv')))
stat=[]
for entry in inv:
 p=Path(entry['path'])
 if not entry['sha256']:continue
 if hashlib.sha256(p.read_bytes()).hexdigest()==entry['sha256']:continue
 old=original/p
 assert hashlib.sha256(old.read_bytes()).hexdigest()==entry['sha256']
 a,b,_=cmd('git','diff','--no-index','--numstat',str(old),str(p)).split('\t',2)
 stat.append((str(p),int(a),int(b)))
 delta.append(cmd('git','diff','--no-index','--stat',str(old),str(p)).strip())
assert len(stat)==42
delta.append(f'{len(stat)} files changed, {sum(a for _,a,b in stat)} insertions, {sum(b for _,a,b in stat)} deletions')
(s/'status.log').write_text('\n'.join(delta)+'\n')
print(delta[:4],delta[-1])
sections=[]
for name in ['system','rl','control','atlas','continuation']:
 x=read(name+'.md')
 if name=='system':x=x.replace('S/production.patch','S/before_resume.patch').replace('scripts/audit_astra/production.patch','scripts/audit_astra/before_resume.patch')
 if name=='control':x=x.replace('### 1.4','**Sürüm uyarısı.** CTL01 ara ölçümdür. Kabul zorlaması daha sonra SYS05 ile kaldırıldı. S/runtime.log:3 güncel 50/50 ret ve 50/50 toparlanmayı gösteriyor. CTL02 ve CTL03 için istemci tarafı riski sürüyor.\n\n### 1.4')
 if name=='atlas':x=x.replace('route_completed koşulu RC≥60','route_completed güncel koşulu RC≥100, genel başarı eşiği RC≥60').replace('N8 87.8227','N8 ilk aşama 87.8227')
 if name=='continuation':x=x.replace('S/production.patch:468','S/before_resume.patch:468')
 sections.append(x)
sections.append("""### 13.2 · Ek notasyon doğrulaması

**X17 [REFACTOR] LOW · Proje özeli.** experiments/e14_real_data_iteration.py:274–275 önceki açıklama 2 kat, çalışan ifade 1+1,5=2,5 kattı. Yorum formülle eşlendi. Katsayı ve örnek seçimi değişmedi. S/production.patch:689–697 ve S/complete.log. U/test_resume.py son üç vaka E14 ortak kayıt reddini ve M06 yaş sınırını doğrudan çalıştırır.
""")
body='\n\n'.join(sections)
ids={}
for line in body.splitlines():
 i=re.search(r'\b(SYS\d\d|CTL\d\d|[DRU]\d\d-\d|A\d\d|X\d\d)\b',line[:32])
 tag=re.search(r'\[([A-Z]+)\]',line[:55])
 if i and tag and i[1] not in ids:ids[i[1]]=tag[1]
print(len(ids),Counter(ids.values()))
assert len(ids)==70,ids
done=set('SYS01 SYS02 SYS04 SYS05 SYS07 SYS09 SYS10 SYS12 SYS14 SYS17 SYS18 D32-1 D32-2 D32-3 R42-1 R42-2 R42-3 R42-5 U63-1 U63-2 CTL04 X02 X03 X08 X17'.split())
alias=set('CTL01 CTL02 CTL03 A62 A65 A66'.split())
lines=['# τDRIVE V1.1 · Astra teknik denetimi','## A · Sayısal karne ve kapsam',
'''**[VETO] Terfi reddedildi.** Kentsel 23/24 özel başarıya karşılık tamamlama 0/24. C13'te 107 ret karesinde istemci fren uyguladı. M13 zorlaması giderildi, uçtan uca yetki ve saat kapsamı açık. Eski eğitim ve test kümelerinin üç kayıt kökeni ortak. Bu bulguların dayanakları X08, X10, SYS05 ve D32-1.

**[TEST]** Başlangıçta 769 dosya ve sayım yapılabilen 314.821 satır envantere alındı. Bunlar tek tek uzman incelemesi sayısı değildir. Harici sembolik bağlantı hedefleri ana sayıya dahil edilmedi. İlk görüntüden 117 Python kaynağı AST ve derleme kontrolünden geçti. 299 artefakt kaydı, 46 yeni PNG ve 50 CSV çiftinde 22.264 konum denetlendi. 174 özgün test kimliği son başarılı listede var. Yeni 69 vaka, toplam 243 geçti, 59 alt test ayrıca geçti. 108 uyarı var. Ekler ve S/verified.log, S/complete.log, S/manifest.log bu sayıların kaynağıdır.

**[ARBITRATE]** 70 kayıt içinde CTL01→SYS05, CTL02→SYS06, CTL03→X10, A62→SYS18, A65→D32-4 ve A66→U63-3 aynı olaya farklı aşamadan kanıttır. Bu altı kart aşağıdaki toplamda ikinci kez sayılmadı. 64 birincil kayıt içinde 25 doğrudan düzeltme veya düzenleme kartı var. Bu sayı 25 bağımsız hata ya da 25 dosya anlamına gelmez. Bir kartın tamamlanması tarihî skorları onarmaz. Test sınıfı ölçüm olarak sayıldı. Ekip 10 devirleri bu defterdeki tanılardır, 24 reçete kendi raporunda sayılır.''',
'|Sınıf|Birincil|Uygulandı|Ölçüm|Devir|Açık veya yargı|Kartlar|','|---|---:|---:|---:|---:|---:|---|']
for tag in 'FIX TEST METRIC INFRA REFACTOR OPT METHOD SAFETY REVIEW ARBITRATE VETO ARCH'.split():
 rows=[i for i,k in ids.items() if k==tag and i not in alias]
 n=len(rows);a=len(done.intersection(rows));b=n if tag=='TEST' else 0;c=n if tag in ['OPT','METHOD','SAFETY'] else 0
 lines.append(f'|[{tag}]|{n}|{a}|{b}|{c}|{n-a-b-c}|{", ".join(rows)}|')
lines[3:]=["\n".join(lines[3:])]
print(Counter(ids[i] for i in done))
lines.extend([read('map.md'),'## C · Uzman incelemeleri',body,'''## D · Açık doğrulama sınırları

- [GATE] Yetki kapsamı açık. M15 reddi, yerel fren, gerçek uygulama ve zaman aşımı aynı çevrim kimliğinde doğrulanmadan kapalı çevrim onayı verilemez. M22 yanlış kabul göstergesinin tek başına sıfır olması yetersiz.
- [VETO] Tarihî C13 aktör kimliği, her 20 Hz karardaki eski jerk ve checkpoint seçiminin kökeni mevcut kayıtlarla geri getirilemiyor. Tarihî veriyi değiştirmek yerine yeni deney serisi gerekli. C13 ve C19 özgün RGB film şeritleri eksik.
- [METHOD] Kilitli ayrım değiştirilmedi. S/split_diagnostic.json etkin olmayan, yedi klibi dışlayan inceleme seçeneğidir. Test gruplarını korur. Yeni geliştirme protokolü ve bağımsız doğrulama olmadan eski checkpoint'lerle üstünlük savunulamaz.
- [REVIEW] 42 alt rolün kayıtları kapsam işaretidir. Her kaynak satırının elle incelendiği, her rol için ayrı sistematik literatür taraması, her PNG üzerinde her nokta, tüm harici vendor kodları, her modül anahtarı, 258 bölümlük yeni GPU koşumu, resmî 220 rota ve tüm T/G setinin sıfırdan tek komutla üretildiği iddia edilmiyor. Yeni canlı koşumlar önceki Astra oturumundandır. Bu devamda kayıtları yeniden işledim.
- [INFRA] Kök Git deposu değil. Aşağıda gerçek hata ve doğrulanmış ilk kopyaya karşı dosya bazlı git diff --no-index --stat yer alıyor. İkili dosyalar ve özeti olmayan girdiler için değişmezlik ispatı yok. Kaynak farkı önceki oturumu da içerir. S/before_resume.patch ile son fark arasındaki kaynak değişikliği yalnız E14 yorumudur. Doğrudan satır farkı ve mevcut test dosyaları ekte denetlenebilir.
'''])
def block(title,content,kind='text'):
 lines.append('### '+title+'\n\n````'+kind+'\n'+content.strip()+'\n````')
block('Dosya durumu ve değişiklik istatistiği',read('status.log'))
block('Başlangıç envanteri',read('inventory.csv'),'csv')
block('Astra araç, test ve görsel listesi','\n'.join(str(p) for root in (s,t,f) for p in sorted(root.rglob('*')) if p.is_file() and '__pycache__' not in p.parts))
for file in ['complete.log','boundary.log','resume.log','frames.log','runtime.log','control_profile.log','perturb.log','rl_validated.txt','manifest.log','verified.log','static.csv','artifacts.csv','lint_after.txt']:
 block('scripts/audit_astra/'+file,read(file))
for file in ['atlas_stats','atlas_carla','atlas_nav','atlas_calibration','boundary','paired_1.1','paired_2.1.2']:
 block(str(f/(file+'.csv')),(f/(file+'.csv')).read_text(),'csv')
for p in sorted(t.glob('test*.py')):block(str(p),p.read_text(),'python')
block('Uygulanan kaynak farkı',read('production.patch'),'diff')
(dest/'astra_full_audit_report.md').write_text('\n\n'.join(lines)+'\n')
