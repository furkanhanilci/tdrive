# 05 | Bağımsız bulguların eski kanıtlarla karşılaştırılması

**Yalnız A kaydı kilitlendikten sonra aç.** [Başlangıç](README.md). Mevcut ölçümler tarihsel iddiadır. Başka terminalin yeniden hesaplaması yeni bir canlı koşu değildir. Her satır için ham veriden tekrar hesaplanabilen, yalnız özette görülen ve ulaşılamayan kayıtları ayır. `$F` ve `$D` yolları 01 belgesinde tanımlanır. Eksik kayıt için aynı adlı farklı çalışmayı kullanma.

## Geçmiş ölçümlerin okuma kılavuzu · da20f29

Karne anlık görüntüsünü üreten tam kol `82d54c4ba4c4a7f35df7ca58f07b92228c455e0e`. Sonraki `fbfb880` sürümünde dört adımlık full, no_m26, rb1 ve rb2 kesitleri ile CPU tekrarı var. `1d9d88f` zamanlama tekilleştirmesinden sonra belgelenmiştir. Bu üç revizyonu tek bir koşu gibi birleştirme. Sayıların kaynağı `reports/pre_antigravity/ready/` altında `verified.json`, `full-100-82d54c4ba4c4.csv`, `probes.csv` ve `actors5.jsonl`. Hesaplanan oranlar ekran görüntülerinden alınmaz.

| Ölçüm | Son gözlem | Sınır ve yorum |
|---|---|---|
| Kamera geçmişi ve sürüş | 31 hazırlık gözlemi, 100/100 adım, 100 ayrı token, 0 M15 reddi, 0 bildirilen temas | general-medium-52, 5 s, dinamik uyaran yok |
| Hareket | 10,485 m XY, ortalama 7,65 ve tepe 21,66 km/sa, 4/100 kare >20 | 1, 20, 40, 60, 80, 100. adımlarda ≈0 / ≈0 / 5,89 / 10,35 / 12,01 / 21,66. `moving20` kodu ≥20 kullanır. |
| Hızın örneklendiği an | `speed_peak_kmh` 21,18, `measured_kmh` 21,66 | İlki karar alanı, ikincisi fizik adımı sonrası. İstenen hız ile ölçülen hızı eşitleme. |
| Hızlı hat | P50 10,65 / P95 14,64 / P99 15,92 / maks 16,57 ms | >25 ms sıfır. M11 + ön kontrolün ayrı P95'i 15,48 ms. İki yüzdeliği toplama. |
| Süre | Sıcak 0,534, soğuk 0,143 RTF, duvar 34,89 s | Önceki 0,030'a göre yaklaşık 18×. Plan sıklığı değişti. Başlangıç ve kuyruk boşaltma farkını göster. |
| Yaş | Plan P50 1.400 / P95 2.050 / maks 2.150 ms | M03 P95 809,51 ms. 100 takip kararı içinde beş farklı plan. |
| Kaynak | NVML v2 GPU 0/1 tepe 17.225,63 / 16.733,44 MiB, kapanış 0 / −32 MiB | OOM = 0. Negatif farkı sıfırlama. Eski harici süreçleri sahiplenme. |
| İşçi içi tepe | Flow 11.632,35 / 11.722, ortak başlıklar 4.225,62 / 4.278 ve 139,40 / 160, vision 8.549,52 / 10.496 MiB | Sıra allocated / reserved. Bağımsız tepe zamanları toplamı NVML tepesine eşit olmak zorunda değil. |
| Yüklü aktarım | 0→1 P95 3,61 ms, 1→0 sabitlenmiş yankı 2,04, doğrudan yankı 7,70 ms | Yankı ölçümü gerçek sürüş komutunun zorunlu veri yolu sayılmaz. |
| Testler | `current_tests.log` 116 + `current_bench.log` 13 + `current_legacy.log` 351 ve 59 alt test | 480 test ve 59 alt sonuç, toplam 539 geçiş. Eski günlükte 189 uyarı var. Yeni commit için güncel kanıt gerekir. |

### Fizik, fren ve bağımsız aktörler

| Tam kol görünümü | n | ax min / maks m/s² | Mutlak jerk P95 / tepe m/s³ |
|---|---:|---:|---:|
| Ham 50 ms |100|≈0 / 12,522|7,021 / 250,442|
| SG 5 örnek, derece 2 |100|−1,073 / 9,122|14,623 / 54,543|
| Hareketli seyir |63|0,020 / 3,00|5,19 / 6,59|
| BRK = 0,95 |0|ölçülmedi|ölçülmedi|
| Bırakma |0|ölçülmedi|ölçülmedi|
| Vites ±3 |7|≈0 / 12,522|206,194 / 250,442|

Kalan 30 düşük hızlı örnek ayrı muhasebe kalemidir. Ham jerk ölçülen boyuna ivmenin ardışık farkıdır. SG jerk `deriv=1, delta=0.05` ile aynı ivmeden çıkar. Ham ve SG satırları toplam paydaya tekrar eklenmez. 34. adım etrafında üç ham aşım 33–35'tedir. SG tepesindeki aşım da korunur. Bu kesitte 1→2 doğrulanmadı.

Bağımsız sabit kazançlı 100 adımlık tezgâhta tepe 46,21 km/sa. 28/68/88. adımlarda 0→1 / 1→2 / 2→3 tepe ivme 10,26 / 8,40 / 7,33 m/s², jerk P95 139,74 / 126,21 / 79,14 m/s³. İkinci geçişte iki boş vites karesi vardır. `scripts/smoke_evidence.py::windows` ilk iki geçişi ayırır. Üçüncü geçiş için `scripts/verify_prefix.py::bench` olay dökümünü kullan. Bu tezgâhta planlayıcı yoktur.

Ayrı `repeat1.jsonl` tezgâhı sıfır tabanlı 80–83 ve 91 komutlarında 5/5 kesme, gaz 0 ve geri okunan fren 0,949999988 gösterir. BRK jerk P95/tepe 64,24/65,70. Bırakma penceresi 15 örnek, minimum ivme −7,106 m/s² ve jerk P95/tepe 14,42/14,81. İndeks 84 ve 92'de fiziksel fren 1,0. Nominal arayüzün geri dönmesi hidrolik etkinin bittiğini kanıtlamaz.

Aktörlü hakem 5/5 aile. Çarpışma, şerit değişimi, kırmızı geçişi ve yeşil negatif kontrol, ön araç için 43→70 duruş/kalkış, yaya için eş pozda 391→0 piksel. İki ışık satırı tek aile oluşturur. Sekiz haritada 480 sensör taraması ve izole hakem sınaması dinamik rota başarısı sayılmaz.

### Aynı girdide karşı olgu

`probes.csv` beş karede 11 durum, toplam 55 satır. Anahtarlar 7541, 7542, 7563, 7584, 7607. `changed_choice` ile talep edilen hız, ivme ve direksiyon farklarını ayrı karşılaştır. GRU, M35 ve M24+M35 müdahaleleri 5/5 seçimi değiştirdi. En büyük mutlak direksiyon farkları sırasıyla 0,02816 / 0,03878 / 0,03878 rad. Flow kaydırması seçim değişmeden 0,11714 rad verdi. M26, BEV, M03, M06, M24 ve DiT tekil farkı bu sahnede 0,000001 altında kaldı. Eşik altını olumlu katkı, kesin gereksizlik veya fiziksel pedal tepkisi diye yorumlama. Yeterli uyaran, maruziyet paydası ve bağımsız tekrar gerekir.

## Yedi başlangıç sorusu ve bağımsız kapanış kanıtı

**Bu liste denetimin sınırı değildir.** Bölüm A'da tüm dosya ve bağlantıları sıfırdan incele. Sonra Bölüm B'de aşağıdaki geçmiş teşhisleri bağımsız yeniden üret. Yeni kanıt gelene dek her satır AÇIK. Beklenen mekanizmayı gözlemle karıştırma.

| Kimlik | Gözlem ve bağımsız sınama | Kapanış için gereken |
|---|---|---|
| A01 · R-01/05/07 | 100 adımda hedef 50 km/sa, ölçülen tepe 21,66 km/sa. 20 km/sa üstü 4 kare, 50 ve üzeri 0. | 250–300 adımda hedef, M11 yolu, M14-B isteği, M15 ve gerçek hız. Ön kayıtlı seyir hatası, süre, en uzun kesintisiz kesit, dönüş, şerit, fren, ret ve temas. |
| A02 · R-07 | İki dönüş karesinde `brake=1,0`. Yazarın gönderdiği arayüz ile bir sonraki tick'in gerçek pedallarını ayır. | Birinci ve ikinci kesmede aynı karede 0,95, bırakmada istemsiz 1,0 yok, takip eden 20 örneğin tamamında hız, ivme, jerk ve aşım. Kesme gecikirse ret. |
| A03 · R-02–06/10 | Beş seçimin beşi Flow. Boş sahnede M26, BEV, M03, M06, M24, DiT tekil etkisi eşik altında. | Dinamik araç, kırmızı ışık ve örtülü yaya ile eş karede tekil müdahale. Değişen girdi, maske, logit, ilk seçim, son seçim, istenen ve gerçekleşen eylem, olumsuz örnek ve maruziyet n. Kaynak kotası yasak. |
| A04 · R-04/05/08 | Birleşik plan P95 2.050 ms. Görüntü zamanı, hesap bitişi, teslim ve kullanım arasında biriken yaşı ayır. | Sistem-1 Flow/DiT için P95 hedef bandı 300–500 ms veya altı. 300 ve 500 ms üstü oranları ayrı. Sistem-2 M03 yaşını, TTFT ve tam çıkarımı ayrıca ver. Kaynak başına STALE_DROP sayısı, paydası ve bağımsız saat kanıtı. |
| A05 · R-07/11 | `Reference.command` içinde rb1 özel PID'dir. | Gerçek harita destekli CARLA BehaviorAgent bağlantısı, ayrıcalık etiketi, RB-2 ile aynı VCU, aynı acil kesme ve olay hakemi. Harita erişimi öteki kollara taşmayacak. |
| A06 · R-08/12 | Kısa kesit kilidi tamamlanmış çıktıyı yeniden tanıyor. | Küçük, orta, büyük ve maraton katmanlarında gerçek devam/kesinti kanıtı, dünya ve bellek sıfırlama, çift sayım yok, tepe ve MiB/dk eğimi, temiz kapanış. |
| A07 · R-11/12 | 42 × 11 için 65,44 saat sıcak karşılaştırma tahmini. | Önce aynı 462 sürüşte sensör, üretici ve kurulum sürelerini iyileştir. 6–8 saat verimlilik hedefi. PPI++/CRN/GST otomatik tasarruf sağlamaz. Kapsamı süreye göre kesme. |

**Sonraki teknik ihbarlar · yalnız B bölümünde değerlendir.** İlk yedi başlık alt sınırdır. N-01 için kayıtlı 7607. kareye sabit engel eklenince 2,3–3,7 m aralığında takip istisnasını ve M15 öncesi komut kaybını incele. N-02 için teslim sınırı 24 adım ile kullanım sınırı 48 adımın altını ayrı sına. N-03 için hem scripts/run_antigravity.py içindeki tek rota ve 100 adım sınırını hem scripts/continuous_smoke.py içindeki ilk olay filtresini ve aktör kurulumunu izle. Bunları D-005/007/010/013 ile ilişkilendir. Sayıları bağımsız kusurlar gibi toplama. 01 dosyasındaki salt okunur ortamla depo kökünden `CUDA_VISIBLE_DEVICES='' "$PY" scripts/review_evidence.py` arşiv varsa yazıcısız CPU tekrarıdır. Süre hesabı için reports/pre_antigravity/KARSILASTIRMA_SURESI.md içindeki yöntemleri de ayrı sınayabilirsin.

Bir sorunun kapatılması diğerini otomatik kapatmaz. Örneğin yeni planlar daha sık geldiyse M11 seçim payları farklı bir payda kazanır. Hız yükselince maske yaşı ve fren mesafesi değişir. A01, A03 ve A04 sonuçları aynı kaynak nesilleriyle birlikte okunur. Fizik, kaynak veya güvenlikte gerileme varsa hız kazanımını terfi sayma.

## Bölüm B · Ham kayıttan yeniden hesaplama

Bu aşama Bölüm A sonrasında başlar. Aşağıdaki salt-okunur örnekler mevcut arşivi sorgular. Ölçümlerin hangi eski commit'e ait olduğunu koru. Eksik ham dosyada durmuş komut için yaklaşık sayı uydurma. Kod değişikliğinden sonraki canlı doğrulama ayrı, izinli bir işlem olmalıdır.

### B1. Hareket ve yazar zinciri

```bash
"$PY" - "$F/ticks.jsonl" <<'PY'
import sys, json, numpy as np
rows=[json.loads(x) for x in open(sys.argv[1])]
assert len(rows)==100
assert len({x['writer']['token'] for x in rows})==len(rows)
for n,r in enumerate(rows):
    assert r['writer']['accepted'] and r['writer']['seq']==n
    assert r['input']['frame']==r['decision']['frame']==r['next_frame']-1
    assert r['input']['frame']==rows[0]['input']['frame']+n
    assert r['m22_auth_ts'] <= r['m15_write_ts'] <= r['apply_ts']
    assert r['readback'][0]*r['readback'][2]==0
v=np.array([x['speed']*3.6 for x in rows])
print('n, mean, peak, above20, metres',len(v),v.mean(),v.max(),(v>20).sum(),sum(x['step_m'] for x in rows))
print('fast_ms',np.percentile([x['fast_ms'] for x in rows],[50,95,99,100]))
for r in rows[-5:]:
    print(r['input']['frame'], r['input'].get('target_kmh'), r['decision'].get('vcu',{}).get('speed'),r['speed'])
PY
```

Son satırlarda hedef km/sa, VCU hedefi ve ölçülen hız m/s. Eksik hedef None kalır. VCU hızının üst hedefe doğru kırpılması ile planlayıcının düşük hız üretmesini ayır. Ham kalkıştan önceki hazırlık karelerini sayma. 250–300 adım için mevcut `--ticks` sınırını sadece komutla aşamazsın. Bu talebi yürütücü doğrulanana dek açık bırak.

### B2. Acil fren ve bırakma

```bash
"$PY" - "$D/repeat1.jsonl" <<'PY'
import sys,json
rr=[json.loads(x) for x in open(sys.argv[1])]
for r in rr:
    if r['decision']['emergency'] or r['n'] in (84,92):
        print(r['n'],r['interface'],r['readback'],r['ax'],r['gear'])
PY
"$PY" scripts/verify_prefix.py "$F" "$D"/finalcheck/*/ "$D"/{repeat1,upshift}.jsonl
```

Acilde geri okuma 0,95'e 1e−5 tolerans içinde mi? Kesme ile dönüşte `reference`, hız isteği, ivme sınırı, önceki direksiyon ve fizik freni arasındaki sırayı izle. Bırakma örneği 20'den kısaysa eksik kısmı belirt. Sıfır bekleme ve iki farklı tetik ispatı olmadan düzeltmeyi kapatma.

### B3. Kaynak çeşitliliği ve nedensel katkı

```bash
"$PY" - "$E/probes.csv" "$E/actors5.jsonl" <<'PY'
import csv,sys,json
rows=list(csv.DictReader(open(sys.argv[1])))
assert len(rows)==len({(r['frame'],r['intervention']) for r in rows})==55
for name in sorted({r['intervention'] for r in rows}):
    a=[r for r in rows if r['intervention']==name]
    print(name,len(a),sum(int(r['changed_choice']) for r in a),
          [max(abs(float(r[k])) for r in a) for k in ('delta_v_req_mps','delta_a_req_mps2','delta_steer_rad')])
for line in open(sys.argv[2]):
    r=json.loads(line)
    print(r['kind'],r['result'])
PY
grep -nE 'fingerprint|m26|support|delta_|decision|writer|policy' scripts/replay_keyframes.py
```

Eş karede müdahalesiz tekrar referansla uyuşmadan diğer kolları yorumlama. Örtüde aynı poz ve aynı hedef piksel kimliği sabit olmalı. Duran araç ve gerçek kesme için koridora giriş ve göreli hızları bağımsız işaretle. Dinamik uyaran yoksa bu örnekte `etki=0` görüldüğünü yaz, genel etki hakkında hüküm verme. M06 çatışma paydası yalnız geçerli iddialar, eylem farkı paydası eşlenebilen kararlar olmalıdır. Farkları rad, m/s² ve normalize pedal olarak ayrı göster.

### B4. Planın üretimi, teslimi ve kullanımı

```bash
"$PY" - "$F" <<'PY'
import json,sys,numpy as np
from pathlib import Path
f=Path(sys.argv[1])
rows=[json.loads(x) for x in (f/'ticks.jsonl').read_text().splitlines()]
ids=sorted({r['decision']['plan_frame'] for r in rows})
for k in ids:
    p=json.loads((f/f'{k}.json').read_text())
    print(k,p['delivery']['age_ticks'],{m:(p[m]['ready_ns']-p['input']['capture_ns'])/1e6
           for m in ('flow','dit','scores') if m in p})
a=[50*(r['input']['frame']-r['decision']['plan_frame']) for r in rows]
assert a==[r['decision']['age_ms'] for r in rows]
print(len(ids),np.percentile(a,[50,95,100]))
PY
```

İlk üç değer kaynak işçilerinin hazır olma gecikmesidir. Son dağılım kullanım yaşını gösterir. İkisi farklı saat alanındadır. Ayrı kaynak zamanları üretim sırasında kaydedilmemişse sayısal ayrıştırma eksik kalır. STALE_DROP sayısı yalnız başarıyla yazılan satırlardan çıkarılamaz. Üretilen, teslim edilen, reddedilen ve kullanılamadan kapanan nesilleri kaydet.

### B5. Referansların adaleti

```bash
grep -nE 'Reference|rb1|rb2|BehaviorAgent|plan_request|apply_control|apply_ackermann_control' scripts/{experiment_arms,continuous_policy,m15_bridge,run_antigravity}.py
```

RB-1 adının geçmesi bağlantı kanıtı olamaz. Rota sağlayan API'yi, gerçek karar çağrısını, ayrıcalık kaydını, kontrol çıktısından SI isteğine dönüşümü, M22 imzasını ve fiziksel M15 geri okumasını satır satır göster. RB-2'de öğrenilmiş sıralama bulunmamalı. İki referansın müdahale olayı, kamera, hava, seyir hedefi, zaman bütçesi ve fizik ayarı V4 ile aynı olmalıdır. Gerekli üretici farkı dışında çalışma zamanındaki eşzamanlı/asenkron ayrımı raporla.

### B6. Dayanıklılık, kesinti ve kanıt kökeni

```bash
(cd "$D" && sha256sum -c "$OLDPWD/reports/pre_antigravity/ready/artifacts.sha256")
"$PY" - "$F" <<'PY'
import sys,json,hashlib
from pathlib import Path
f=Path(sys.argv[1])
p=json.loads((f/'complete.json').read_bytes())
assert p['sha256']==hashlib.sha256((f/'ticks.jsonl').read_bytes()).hexdigest()
print(p['key'],p['tier'])
print((f/'release.json').read_text())
PY
```

Küçük, orta, büyük ve maraton için bağımsız rota kimliği + başlangıç zamanı + bitiş + kapsanan mesafe + kalan duvar süresi + tekrar sayısı + master seed kaydı iste. Eski tam kayıt üzerine kısmi veri yazma. SIGTERM sonrası eksik kayıt, bekleyen IPC ve sıfırlanmamış izleyici durumunun sonraki rotaya etkisini yalnız izinli geçici kopyada sına. Sabit bellek tabanını ve sonunda çalışan süreçleri PID ile eşleştir.

### B7. Bütçe ve istatistik bağımsız hesabı

```bash
"$PY" - <<'PY'
import json
p=json.load(open('v2_6h_core_ids.json'))
for tier,ids in p['subsets'].items():
    sim=sum(p['steps'][i] for i in ids)*.05
    print(tier,len(ids),len(p['arms']),sim*len(p['arms'])/.534/3600)
PY
```

Bu yaklaşık sıcak projeksiyona hazırlık, harita yükü ve hata payı eklenir. Pilot 8–12 izinli rotada eşli vekil ve gerçek karşıtlık için kovaryans, korelasyon, sabit katsayı ve belirsizlik göster. Vekil varyansı sıfırsa katsayıyı bölme. Birincil hipotezi, örnekleme olasılıklarını, çoklu sınamayı ve ara bakış zamanlarını sonuçtan önce sabitle. Tahmin başarısızsa 6–8 saat yerine ölçülen bütçeyi bildir. Erken durdurulan düşük ilerlemeli koşuyu paydadan çıkarma.

## Karşılaştırma ölçütü

A ve B raporları arasında her yeni bulgu için eşleşme anahtarını `rol / düğüm / ilk hatalı satır / gözlenebilir sonuç` olarak kur. Aynı belirti farklı kök nedenlerden gelebilir. Önceki teşhisle uyuşmazsan her iki açıklamanın öngördüğü farklı gözlemi yaz. Bir sonucun yalnız arşivde bulunması yeni sürümde kapandığını göstermez. Aynı kayıt üzerinde bağımsız hesapla elde ettiğin değer çok az farklıysa birim, örnek sayısı, yuvarlama ve yüzdelik tanımını kontrol et.
