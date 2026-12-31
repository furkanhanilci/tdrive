# 02 | V4-Astra nasıl karar verir?

[Başlangıç](README.md) · [Kaynak kodu](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/src) · [Yürütme ve kayıt](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/scripts) · [Onaylı düğüm bağlantıları](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/baglantilar.csv)

**Tezin sınadığı iddia.** Harita geometrisi verilmeyen bir sürücü, birden fazla uzmanla seçenek üretebilir ve belirsizlik altında bunların riskini değerlendirebilir. Sistemin değeri her uzmanın ürettiği yeni bilginin son seçim ve araç hareketi üzerindeki etkisine bağlıdır. Aynı işçinin sürekli çağrılması veya aynı telemetri alanının dolması bu etkiyi göstermez.

**Bir kararın iki yönde izlenmesi.** Önce bir ölçümün kamera kimliği, kare, üretim saati ve rota neslini takip et. Sonra M15 geri okumasından aynı seçime doğru geri git. Yeni görüntü gelmeden tekrar kullanılan planda kamera karesiyle kontrol karesinin farklı olması mümkündür. Hangi gözlemin hangi planı ürettiğini saptayamıyorsan eşleşmeyi tahmin etme. Kayıt eksikliğini yaz. Düğüm tablosu inceleme başlangıcıdır. Etkinlik ve ağırlık durumu bu terminalde ayrıca kanıtlanır.

**İzlenecek yol**

```text
senaryo / hakem ── tek kaba NAV ──┐             gerçeklik → yalnız puanlama
6 RGB + radar + ego / GNSS / IMU ─┴→ eşzamanlı kesit
  ├→ algı / izler / BEV / M05 ─┐
  ├→ M03 ve M08 ortak bağlam ──┼→ M04/M06 → Geo ile 6+6+6 → M09
  └→ M07 ──────────────────────┘   M26 ve BEV → M10 / maske
             M24/M35 + GRU → M11 → M12 → M13 veto → aynı bellekle M11
                                      kabul ↓
  güncel kamera / radar / ego → M23 → takip ve zarf → M22 → M15 → tick
  acil tehlike → BRK 0,95 ──────────────────────────→ M22 → M15 → geri okuma
```

Oklar hesap bağımlılıklarını gösterir. Aynı karede bütün ağların yeniden çalıştığı varsayılmaz. Kritik denetim birimi `(koşu, arm, kaynak_frame, takip_frame, seq, reference)`. İlk iki kimlik olmadan iki dünyadaki aynı frame karışabilir. Adayın kimliği aile ve aile içi indekstir. Aktüasyon kimliği teslim makbuzuna kadar izlenir.

### Katman 1 · Ölçüm ve koordinat

- `scripts/world`, `scripts/world_setup.py` ve `scripts/continuous_smoke.py` dünya yaşamını yönetir. Bağlantı 28940, fizik adımı 0,05 s, görüntüleme ekran dışı ve kalite Epic. `prepare_route` XODR ve yol özetini denetler. `Sparse.target` değerlendirme tarafında sekizer indeksle ilerler, 12 m içindeki hedefi atlar, tek bir `{frame,forward_m,right_m,maneuver}` üretir. Sekiz indeks sabit sekiz metre anlamına gelmez. Dönüş kararı atan2 ile ±0,35 rad sınırındadır. Sürücü girdisine yol kimliği, nokta dizisi, sinyal gerçeği veya gelecek uyaran eklenmez. Bu sınır aynı üst süreçte kurulduğundan veri akışını ayrıca denetle.
- `scripts/rig.py` içinden yalnız RIG sabitini ve `scripts/sensors.py` içindeki gerçek kurulumu ayır. Kameralar sırasıyla ön, ön sol, ön sağ, arka, arka sol, arka sağ. (x m, y m, yaw derece) = (0,8 / 0 / 0), (0,27 / −0,55 / −55), (0,27 / 0,55 / 55), (−2 / 0 / 180), (−0,32 / −0,55 / −110), (−0,32 / 0,55 / 110). Yükseklik 1,6 m. Yatay görüş 70°. Ön 960×540 ve diğer beş görüntü 384×216. Depolama H×W×4 uint8 BGRA. Çıkarım öncesi 2,1,0 kanal sırası RGB. Ayrı örnek kimliği kamerası yalnız hakem içindir. Ön radar (2,4 / 0 / 0,8) m, 60°×10°, 65 m, saniyede 12.000 nokta. Hız, azimut, irtifa açısı ve menzil satırı 4 float32.
- `Sensors.read` istenen kareden eskisini boşaltır, ilerideki kareyi hata sayar. Sekiz saniyelik okuma sınırı M15 yetki süresinden ayrıdır. `scripts/inertial.py` konum ve ataletin kare eşleşmesini sağlar. `observe` dünya pozunu simülatör durumundan alır. Saf GNSS/IMU lokalizasyon başarısı iddia edilemez. `hist[16,7]` sırasıyla x,y,yaw,vx,vy,ax,ay. Eski görüntüler 30,20,10,0 adım yaşındadır.
- CARLA gövde ileri +x, sağ +y, yukarı +z. Dünya farkı (dx,dy) ve yaw ψ için ileri = cosψ·dx + sinψ·dy, sağ = cosψ·dy − sinψ·dx. `src/surround.py` içinde f = W/(2 tan 35°), yan = (u−W/2)·derinlik/f, z = 1,6−(v−H/2)·derinlik/f. Menzil ile optik eksen derinliği farkını eğik bakışlarda ayrı ölç. Sağ elli girdide yan ve başlık işaretini sınırda bir defa dönüştür.

### Katman 2 · Gözlemden iz ve doluluk kanıtına

`scripts/continuous_worker.py` içindeki vision işçisi kareyi doğrular. `scripts/astra_bench.py` ile ana kutu, üç ölçekli yardımcı kutu, derinlik ve açık sözlük çıktısı üretir. Yardımcı görünümler (0,0,960,540), (160,90,800,450), (320,180,640,360) kırpılıp 320²'ye taşınır. Kutu köşelerini özgün piksele döndürmeden kamera eşleştirmesi yapılmaz. Altı görüntünün derinliği için 960×540 yeniden örnekleme uygulanır. Açık sözlük ve maske ayrı CUDA akışındadır, anahtar kare birleşiminde `wait_stream` vardır. Ayrı akış bağımsız bir frekans garantisi vermez.

`src/evidence.py` ön kamera ve radar izlerini, `src/vision.py` gövde/dünya hareketini, `src/mask_link.py` maske bağını taşır. Altı görüntünün BEV'e girmesi altı yönün MOT'a bağlandığını kanıtlamaz. `src/surround.py` ön ölçeği radar ile hizalar. Her görüşün geçerli maskesi ve eksenel derinliği ortak desteğe dökülür. `bev.npy` iki 400×400 düzlem taşır. `corridor_support` her adayın sekiz noktasını destekle eşler. Stereo derinlik, hücre örtüşmesi ve piksel görünürlüğü ayrı iddialardır.

`src/mapfree.py` yerel koridor ve gölgeyi, `src/heads.py` ışık izini üretir. `scripts/trajectory_tracker.py` ön görüntü ve güncel radarla takipte yeniden ölçer. Eski merkezler hızla ötelenir, hız vektörleri yalnız döndürülür. Aynı engelin radar ve taşınmış iz olarak iki kez görülme riskini takip et. Kırmızı ışık mesafesi öndeki engelden kısa ise boyuna sınır daralır. Bu kestirim hakemin çizgi geçiş ölçümünden ayrıdır.

### Katman 3 · Semantik iddia ve çatışma

`scripts/astra_intern.py` üç ön görünümü 448² dönüştürür. M03 semantik sorgusu ön görünümden, M08 için görsel bağlam aynı gövdeden çıkar. Görsel yer tutucu sayısı görünüm başına 256 ile denetlenir. `src/intent_json.py` alanları event, lead, pedestrian, signal, intent, risk. Olay vektörünün sırası clear, occlusion, queue, crossing, merge, signal. `src/astra_policy.py::semantic_risk` [6] ve [5,6] girişlerinde sonluluk, negatif olmama ve son eksen toplamı arar. M05'in beş ufku kendine özgü sınıf uzayındadır. İki dizinin boyut benzerliği sınıf anlamı eşitliği sağlamaz.

Hareketsiz araçla çelişen açık iddia veya örtü altında iyimser niyet çatışmaya gidebilir. Doymuş risk ayrı bir girişteki değişimi maskeleyebilir. M06 durum etiketi, aday özelliği, M11 ilk ve nihai seçimi, M12 ve VCU etkisini aynı nesilde karşılaştır. M03 metin üretimi ve TTFT'yi her takip adımında tekrar sayma. Ortak gövde yüzünden semantik kapalı kolun bellek tasarrufu otomatik kabul edilmez.

### Katman 4 · Üretim, olası gelecek ve tek seçim yetkisi

1. `src/generation.py` tek hedefi farklı yön kodlarına çevirir. Sol/düz/sağ indeksleri bağlam için 0/1/2, Flow için 1/0/2. `scripts/astra_flow.py` dört görüntü zamanı ve geçmişi işler, altı örneğin `[:,4:40:5]` dilimini alır, y ve yaw işaretini düzeltir. `scripts/astra_intern.py` bağlamı kart 1'e taşır, geçmiş ve durum ile [6,8,3] gizil örnekleri koşullar. Geo aile girişleri hız, koridor ve risktir.
2. `scripts/continuous_policy.py` ile `scripts/continuous_worker.py` arasında `forecast.json` kare, havuzlar, izler ve hızı taşır. `src/future_world.py` M26'yı `K=32` komşu ve öğrenilmiş fiziksel artık belleğiyle kurar. M26 parametrik bir video üreticisi değildir. FP32 fizik hesabıyla `risk[18,8]` döner. Kare, izler ve üç ailedeki küçük uçlu float64 yol baytlarıyla parmak izi doğrulanır.
3. `src/astra_policy.py::Selector.select` her aileyi sonlu [6,8,3] olarak doğrular. Adım 0,5 s, ufuk 4 s, her düğüm x m, y m, yaw rad. Nesil tohumlu permütasyon uygulanır. Aile kimliği permütasyonla birlikte taşınır. M10 özellikleri [1,18,10], iddia [1,2,6], geri besleme [1,2], geçerlik maskesi [1,18]. Canlı çağrıda geri besleme [0,0] verilir. Beklenen öğrenilmiş kanala etkisini bağımsız araştır.
4. İlk dört düğümün BEV desteği özellik 5'i, M26 riski özellik 2'yi çarpanla değiştirir. Herhangi bir ufukta risk ≥0,5 ise dünya vetosu oluşur. Aile içi indeksle özgün sıraya geri dönülür. `src/options_head.py` M24 durumundan üç seçenek, M35 durum ve seçeneklerden üç güven üretir. Aday-durum çarpımı, seçenek terimi ve aileye göre güven M11 logit başlığına eklenir. Kararı yalnız M11 alır. Güvenin değişmesi tek başına seçim değişikliği değildir.
5. M12 sekiz bileşenli düzeltmeyi tüm ufukta sınar. Ret durumunda ham adayı da denetle. M13 yeniden seçim için veto edebilir. Aynı nesilde GRU durumunu iki kez ilerletemez. Hiçbir aday güvenli bulunmazsa kabul makbuzu uydurulamaz. Kayıtta ilk kaynak, maske, veto, yeniden seçim ve son referans ayrı tutulur.

### Katman 5 · Takip, ortak zarf ve tek yazıcı

`Follow.decide` geçerli planı güncel poztan kalan ufka taşır. `src/vcu.py::project_path` süreyi 4 s ufuktan düşürüp sekiz noktayı yeniden örnekler ve başlığı unwrap eder. İlk dört düğümün koridordan sapması 1 m'ye ulaşırsa yol reddedilir. `src/longitudinal.py` 20×50 ms ivme dizisini, `src/dynamics.py` yanal komutu üretir. `ay=v² tan(δ)/2,86047`. |ay| ≥3,2 m/s² ret, aksi halde boyuna zarf çarpanı √(1−(ay/3,2)²). Gerekiyorsa boyuna çözüm yinelenir. Yaklaşık 2,86 m kullanılan aday denetimiyle farkı kaydet.

`plan_request` bir saniyelik ileri hızdan hedefi, hız yönüne göre tahminin en yüksek veya düşük ivmesini seçer. `request` alanları speed m/s, acceleration m/s², steer rad, jerk m/s³, steer_speed rad/s. Sınırlar 50/3,6 m/s, [−6,5,+3,5] m/s², |δ|≤0,55 rad, 0<jerk≤4 ve 0<steer_speed≤0,65. `scripts/m15_bridge.py::Endpoint.send` beş alanın özetini referansa bağlar. M22 için normalize izdüşüm, VCU için ivme büyüklüğü en az 0,0002 kullanılır. Kazançlar hız için (0,15 / 0 / 0), ivme için (0,012 / 0 / 0,003). Acilde aynı aktörün yeni istemci tanıtıcısıyla ham kesme yapılır. M15 dışında yazım yok. 50 ms gönderim yetkisi ile 25 ms P95 başarı ölçütünü karıştırma. Fizik ilerledikten sonra [gaz,direksiyon,fren] geri okunur. Normalleşmiş direksiyon VCU radyanıyla aynı sayı değildir.

### Katman 6 · Eşzamanlama, değerlendirme ve tekrar

- `scripts/continuous_runtime.py` CPU çekirdeklerini Flow 0–3, ortak başlıklar 4–7, algı 8–11, politika 12–15, takip 16–19 olarak ayırır. `scripts/world` GPU 0, Flow ve M03 GPU 0, M08 ile algı ve M26 GPU 1. Süreç görünürlüğü ile tensörün fiziksel kartını ayrı doğrula. İki kartın her biri 24.564 MiB. Referans kollarında üretici işçileri çıkarılır. Görsel uzmanların tümünün çıktısının bu kollarda tüketildiğini varsayma.
- `scripts/async_pipeline.py` ilk planı bekler. Sonra tek bekleyen nesil vardır. Dosyalar hazırsa teslim alınır, eski planın takibi sürerken yeni kesit çıkarılır. Her kesitte dört NPZ, `input.json` ve işçi bitiş makbuzları izlenir. Teslimde yaş 0–24 adım, takipte 0–47 adım. Plan yaşı = 50×(takip karesi−kaynak karesi) ms. Duvar zamanı için monoton ns kullan. `fast_ms` gönderim ile gate_start farkıdır. Tüm GPU hesaplarını, sonraki tick'i ve geri okumayı kapsamaz.
- `scripts/run_antigravity.py` bugün temiz Git ağacı, dış sonuç dizini, kilit, 1–100 adım ve `general-medium-52` kısa kesiti kullanır. `complete.json` anahtarı pipeline, arm, ticks, commit, manifest, case ve ayrı ticks özetiyle doğrulanır. Eksik deneme kaybolmaz. Tamamlanmış kesiti yeniden tanıma ile yarım rota ortasından güvenli devamı ayır. `scripts/continuous_smoke.py` ilk olayın clear olmasını ister. Referans kolları eşzamanlıdır. `scripts/run_benchmark_suite.py` ayrı kanıt ve aşama kontrolleri içerir.
- `scripts/event_judge.py` ayak izi ve alan kesişimi, işaretli yanal hareket, tamponun çizgiye göre tarafı, ön aracın ve egonun duruşu, aynı pozdaki engelli/engelsiz piksel sayısını işler. `scripts/judge_fixture.py` gerçek aktör denetimini JSONL olarak yazar. Algıdaki güven değeri hakem gerçeği olamaz.
- `scripts/eval_stats.py` her satırda `id,town,section,proxy,pi,y` alır. y ve proxy aynı işaretli eşli farklardır. Ölçülmemiş y JSON null olur. Katılım göstergesi I için `w=I/pi` ve katkı `w·y+beta·proxy·(1−w)`. β değerlendirmeden önce sabitlenir. Çıktılar raw, ht, hajek, adjusted, n_eff, ci_ht, ci_adjusted, mae_proxy ve sign_agreement. Harita içinde kesit blokları yeniden çekilir. Tek bloklu bir harita varsa aralıklar tanımsızdır. Etkin örnek sayısı (Σw)²/Σw² olup bağımsız harita sayısı değildir. Uygulama PPI++ katsayısını otomatik öğrenmiyor ve tek başına GST yürütmüyor.

### Yapılandırma ve yükleme zinciri

`scripts/env` dosyasındaki çalışma tanımında `../tdrive/.venv/bin/python`, `../tdrive/configs/environment.json` içindeki değerlendirme yorumlayıcısı ve CARLA kökü seçilir. `scripts/continuous_runtime.py:80–96` işçilerin ayrı yorumlayıcılarını belirler. `configs/map.json` eski pedal kalibrasyonu içerir. Normal VCU yolunun etkin PID ayarı `scripts/m15_bridge.py::GAINS` içindedir. `src/`, `scripts/`, `configs/`, `tests/` altında takip edilen etkin bir YAML bulunmadı. Hayali YAML yolu verme. CLI, `ASTRA_ARM`, `ASTRA_PIPELINE`, `ASTRA_REPLAY`, `ASTRA_INPUT_DIR` ve süreçte gerçekten okunan değeri eşleştir.

Ağırlık adındaki özel isimler yerine aşağıdaki çözümleyicileri kullan. Dosyaları kopyalama. İncelenen sürümde gerçek yolu, boyutu ve SHA-256 değerini yerelde doğrula, paylaşılacak raporda yalnız modül kodu ve özetini kullan.

| Modül | Çözümleme noktası | Özel kontrol |
|---|---|---|
| DET, DEP, SSD | `scripts/astra_bench.py:8–43` altında `../tdrive/outputs/v2/vision/<tag>` ve `ssd.pth` | Görüntü boyutu, yüklenen anahtar ve kırpma geri ölçeği |
| TXT, SAM | `.local/dino` ve `.local/sam`, `scripts/astra_bench.py::build` | Yerel bağın hedefi, maske dolgu kutuları ve gerçek görüntü sayısı |
| M03 ve M08 | `src/frozen.py:13–16`, `../tdrive/models/` altında VLM_DIR ve CKPT_PATH | Paylaşımlı gövde, tek örnek, eksik başlık, maske ve zaman katsayıları |
| M05 | `scripts/astra_bench.py:113–126`, `../tdrive/outputs/checkpoints/m05_*.pt` | Gerçek dosyayı yükleme satırından seç. Ortalama, standart sapma, iki başlık ve beş ufuk |
| M07 | `scripts/astra_flow.py:34–39`, `../tdrive/models/<model_dir>/planner-rl` | BF16, geçmiş sırası, aile başına altı örnek |
| M11 ve M12 | `src/astra_policy.py:117–131`, `../tdrive/outputs/checkpoints/m11_cvar_ppo_navsim.pt` | CPU FP32, seçici ve artık başlığı |
| M24 ve M35 | `.local/options.pt` ve `reports/astra/options_fit.json` | Özet ve strict yükleme |
| M26 | `.local/m26.npz` ve `reports/astra/world_fit.json` | Özet, bellek ölçeği, aday bağlama |
| M14-A | `.local/steer.so` ve `src/dynamics.py` | Derlenmiş arayüz, fizik birimleri, sembol ve hata dönüşü |

### 68 düğümlü uygulama envanteri ve M01–M35 soy ağacı

Aşağıdaki tekil anahtarlar onay envanterindeki 39 numaralı ve 29 yardımcı düğümü kapsar. Birinci sorumlu satırda, enine denetimler R-09 (matematik), R-10 (nedensellik), R-11 (karşılaştırma) ve R-12 (izlenebilirlik) kapsamındadır. S her fizik adımında, K anahtar karede, B her iki sınırda, D değerlendirme/eğitim/deney yolunda, X bağımsız canlı çağrısı doğrulanmamış anlamına gelir. X için en yakın kod temas noktası verilmiştir. D ve X aktif sürüş iddiası taşımaz.

V = `../tdrive/outputs/v2/vision`, C = `../tdrive/outputs/checkpoints`. Test sütunundaki dosyayı depo kökünde 01 belgesindeki ortamla `CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider DOSYA` ile çağır. Dosya adı ilgili sözleşmeye yönelik test ailesidir. Bir modülün değerlendirmeye etkisini tek başına göstermez.

|Kimlik ve işlev|Katman ve rol|Kaynak|Girdi → çıktı|Eksen/birim|Ağırlık veya ayar|Sınır|Test dosyası|
|---|---|---|---|---|---|---|---|
|BEV · Çevresel BEV|2 · R-02|src/surround.py src/mask_link.py|support,instances[400,400] → [18,8]|0,25 m, merkez 200|6 görüş biti|K|tests/test_astra.py|
|BRK · Bağımsız fren|5 · R-07|scripts/m15_bridge.py|emergency → gaz 0, fren 0,95|normalize|aynı aktör, yeni vekil|S|tests/test_vcu.py|
|CAR · CARLA · MKZ 2020|1 · R-01|scripts/world scripts/world_setup.py|50 ms tick → dünya karesi|PhysX SI|Epic, 28940, RenderOffScreen|S|tests/test_continuous.py|
|CHECK · M13 · çıkış kontrolü|5 · R-07|src/vcu.py|istek → doğrulanmış alanlar|rad,m/s|request|S|tests/test_vcu.py|
|DEP · Metrik derinlik|2 · R-02|scripts/astra_bench.py src/surround.py|6 görünüm, W×H=960×540 → derinlik yüzeyleri|eksenel m|V/depth|K|tests/test_astra.py|
|DET · Ana tespit|2 · R-02|scripts/astra_bench.py|RGB → kutu ve güven, izlere ön görünüm|piksel|V/tag, scripts/astra_bench.py:41,184|K|tests/test_astra.py|
|EGO · Ego telemetrisi|1 · R-01|scripts/inertial.py scripts/continuous_smoke.py|lla,a_mps2,gyro_radps,compass_rad + hist[16,7]|dünya XY m ve yaw rad|31 kare, adım 2|S|tests/test_continuous.py|
|FUS · Radar ve derinlik|2 · R-02|src/surround.py|ön radar eşleşmeleri → derinlik çarpanı|metre, boyutsuz ölçek|yalnız front|K|tests/test_astra.py|
|GEO · Geometrik üretici|4 · R-05|src/astra_policy.py|hız,yol,risk → [6,8,3]|m,rad|geometry, yalnız aday|K|tests/test_astra.py|
|GT · Yalıtılmış hakem|6 · R-11|scripts/event_judge.py scripts/judge_fixture.py|hakem gerçeği → olay|m,piksel|sürücüye aktarılmaz|D|tests/test_continuous.py|
|GTRS · Öğretmen skorları|4 · R-06|src/scoring.py|bağımsız öğretmen seçimi yok|puan|tanı yolu|X|tests/test_astra.py|
|HW · İki GPU ve CPU|6 · R-08|scripts/continuous_runtime.py|PID envanteri → nvml.jsonl|MiB|workers, 50 ms örnekleme|B|tests/test_astra.py|
|JOINT · M14-C · ortak zarf|5 · R-07|scripts/trajectory_tracker.py|ay → kalan zarf ve tekrar çözüm|m/s²|3,2 ve 2,86047 m|S|tests/test_plan_clock.py|
|LAMP · Uzak ışık ve çizgi|2 · R-02|src/heads.py|ön RGB ve yol → mesafe,renk|m|3 oy, 24 m varsayım|B|tests/test_drive.py|
|LAT · M14-A · yanal|5 · R-07|src/dynamics.py|şerit,v,vy,r,delta,ax → steer|rad|.local/steer.so, 23 örnek|S|tests/test_drive.py|
|LON · M14-B · boyuna|5 · R-07|src/longitudinal.py|yol,v,a,gap,lead → pred[20]|m/s²|DAQP, dt=0,05|S|tests/test_plan_clock.py|
|M00 · Girdi ve sağlık|1 · R-01|src/stream_audit.py|6 BGRA + radar → std,hash,runs|BGR ve kare|std≥1, 5 tekrar inceleme|S|tests/test_plan_clock.py|
|M01 · Koordinat dönüşümü|1 · R-09|src/vision.py src/surround.py|u,v,depth → x,y,z ↔ dünya|piksel → m|MOUNTS|B|tests/test_astra.py|
|M02 · Görsel kanıt|2 · R-02|scripts/continuous_worker.py src/evidence.py|RGB → kutular, izler, maskeler|piksel, gövde m|vision rolü|K|tests/test_astra.py|
|M03 · Asenkron VLM|3 · R-04|scripts/astra_intern.py src/frozen.py src/intent_json.py|ön RGB → scores[6], semantic_json, ttft_ms|olasılık, ms|VLM_DIR ve SCHEMA|K|tests/test_astra.py|
|M04 · İddia kaydı|3 · R-04|src/intent_json.py|JSON → 6 tekil alan|kategorik|SCHEMA ile birleşik|K|tests/test_astra.py|
|M05 · Beş ufuklu damıtma|3 · R-05|src/evidence.py scripts/astra_bench.py|896 grid ve 256 ego → [5,6]|sol pozitif, normalize|C/m05_*.pt, head_state ve cls_head_state|K|tests/test_astra.py|
|M06 · Epistemik doğrulama|3 · R-04|src/astra_policy.py scripts/experiment_arms.py|M03,M05,shadow,tracks → state,risk|[0,1]|semantic_risk, no_m06|K|tests/test_astra.py|
|M07 · Flow|4 · R-05|scripts/astra_flow.py|6 görüş × 4 an, hist, NAV → [6,8,3]|sol → sağ, m ve rad|model_dir/planner-rl|K|tests/test_continuous.py|
|M08 · DiT|4 · R-05|scripts/astra_intern.py src/frozen.py|görsel bağlam ve geçmiş → [6,8,3]|y ve yaw terslenir|CKPT_PATH, VLM_DIR|K|tests/test_continuous.py|
|M09 · Birleşik havuz|4 · R-05|src/astra_policy.py|3×6 aday → 18 aday|4 s, 8 düğüm|kare tohumlu sıra|K|tests/test_astra.py|
|M10 · Aday özellikleri|4 · R-06|src/astra_policy.py|18×8×3 → [1,18,10] ve [1,2,6]|normalize|features, legacy=False|K|tests/test_astra.py|
|M11 · GRU · CVaR-PPO|4 · R-06|src/astra_policy.py|özellik,maske,GRU → j,action[8],next_hidden|FP32|C/m11_cvar_ppo_navsim.pt|K|tests/test_astra.py|
|M12 · Sınırlı artık|4 · R-03|src/astra_policy.py|seçim ve 8 artık → [8,3]|yerel m,rad|M11 başlığı, yanal <0,4 m|K|tests/test_astra.py|
|M13 · Guardian · ön kontrol|5 · R-07|scripts/continuous_policy.py scripts/trajectory_tracker.py|yol ve tehlike → veto veya BRK|m,m/s|hazards ve guard|B|tests/test_astra.py|
|M14 · Takip kolları|5 · R-07|scripts/trajectory_tracker.py|seçilmiş yol ve ego → vcu|SI|Follow|S|tests/test_vcu.py|
|M15 · Tek yazıcı|5 · R-07|src/writer.py scripts/m15_bridge.py|token → yazım, tick, readback[3]|normalize pedal ve direksiyon|GAINS, 50 ms|S|tests/test_vcu.py|
|M16 · Zaman ve IPC|6 · R-08|src/generation.py scripts/async_pipeline.py|input.json → tek nesil .done|monoton ns, sim ms|ASTRA_PIPELINE|B|tests/test_continuous.py|
|M17 · Karar ve aday izi|6 · R-12|scripts/async_pipeline.py|plan ve komut → ticks.jsonl|ns, SI|ASTRA_REPLAY|B|tests/test_continuous.py|
|M18 · Replay ve XAI|6 · R-10|scripts/replay_keyframes.py|kayıt → tercih ve VCU farkı|m/s,m/s²,rad|yazıcısız CPU|D|tests/test_audit_evidence.py|
|M19 · Ölçüm|6 · R-11|scripts/smoke_evidence.py scripts/eval_stats.py|kare → fizik, eşli rota → tahmin|SI ve GA|beta, seed 307|D|tests/test_eval_stats.py|
|M20 · Eşli rakipler|6 · R-11|scripts/run_antigravity.py scripts/experiment_arms.py|arm → müdahale profili|aynı SI|--arms, --pipeline|D|tests/test_vcu.py|
|M21 · Damıtma ve veri|6 · R-12|scripts/session_split.py scripts/adapt_options.py|oturum → bölme ve uyarlama|oturum|28/7 sözleşmesi|D|tests/test_audit_evidence.py|
|M22 · Son yetki|5 · R-07|src/control.py src/guardian.py|referans,seq,gen → token|monoton ns|Writer.send|S|tests/test_vcu.py|
|M23 · Hareket telafisi|6 · R-08|scripts/trajectory_tracker.py src/vcu.py|plan_frame,origin,path → kalan yol ve times[8]|gövde m, s|teslim ≤24, takip <48 adım|S|tests/test_plan_clock.py|
|M24 · Üst RL politikası|4 · R-06|src/options_head.py|durum → options[3]|olasılık|.local/options.pt manager|K|tests/test_vcu.py|
|M25 · Ön doğrulama|4 · R-05|scripts/continuous_policy.py|adaylar → geçerlilik maskesi|m|screen, ilk 4 düğüm <1 m|K|tests/test_astra.py|
|M26 · Öğrenilmiş dünya|4 · R-03|src/future_world.py scripts/continuous_worker.py|18 yol ve aktörler → risk[18,8]|0,5 s ve olasılık|.local/m26.npz, K=32, parametrik olmayan bellek|K|tests/test_astra.py|
|M27 · Zaman profili|5 · R-07|src/longitudinal.py|8 zaman noktası → 20 hız adımı|s,m/s|M14-B ile birleşik|S|tests/test_plan_clock.py|
|M28 · Aktüatör dönüşümü|5 · R-07|src/vcu.py|pred[20],delta → 5 VCU alanı|SI|plan_request, eski pedal rolü değişti|S|tests/test_vcu.py|
|M29 · Çevrimiçi tanılama|5 · R-07|src/release.py|ters pedal tanılama → eski hat|pedal|VCU içinde kanıtlanmadı|X|tests/test_drive.py|
|M30 · Çoklu aktör geleceği|4 · R-03|src/future_world.py|aktörler → nominal[aktör,8,2] ve artıklar|0,5 s, m|M26 içinde, bağımsız başlık yok|K|tests/test_astra.py|
|M31 · Görüş ve örtülme|2 · R-02|src/mapfree.py scripts/continuous_policy.py|radar ve izler → shadow|gövde, gölge sayısı|occupancy, tam 3B ışın yok|K|tests/test_astra.py|
|M32 · Güven kalibrasyonu|3 · R-06|src/astra_policy.py|risk kalibrasyonu eksik|olasılık|8<19 birim, kapsam güvencesi yok|X|tests/test_astra.py|
|M33 · Dağılım dışı girdi|3 · R-06|src/astra_policy.py|belirsizlik var, bağımsız OOD çıkışı yok|kategori|ayrı ağırlık doğrulanmadı|X|tests/test_astra.py|
|M34 · Toparlanma|5 · R-07|scripts/trajectory_tracker.py|fren sonrası bağımsız toparlanma yok|kare|ayrı yönetici kanıtlanmadı|X|tests/test_vcu.py|
|M35 · Uzman yönlendirme|4 · R-06|src/options_head.py|durum ve seçenek → trust[3]|olasılık|.local/options.pt router|K|tests/test_vcu.py|
|M36 · Senaryo üretimi|6 · R-11|scripts/generate_scenarios.py|seed → kilitli tarifler|m,s|yeniden üretme yasak|D|tests/test_continuous.py|
|M37 · Pareto seçimi|6 · R-11|scripts/eval_stats.py|Pareto terfisi uygulanmadı|rota|yalnız değerlendirme|X|tests/test_eval_stats.py|
|M38 · Regresyon|6 · R-12|scripts/benchmark_tests.py scripts/legacy_tests|test → sonuç|sayı|arşiv ayrık|D|tests/test_audit_evidence.py|
|MID · Maske ve iz kimliği|2 · R-02|src/mask_link.py src/evidence.py|izler ve maskeler → continued,mask_run|id, bool|4 görüntü, kamera geçişi açık|K|tests/test_astra.py|
|MOT · Sınıf tutarlı izler|2 · R-02|src/vision.py src/evidence.py|kutu,poz,radar → id,x,y,vx,vy,age_ms|dünya → gövde, m/s|association_frames=10 anahtar geçmişi|B|tests/test_astra.py|
|NAV · Kaba navigasyon|1 · R-01|scripts/continuous_smoke.py src/generation.py|frame,forward_m,right_m,maneuver → hedef,indeks,4 vektör|gövde, m|0<x, norm≤120|S|tests/test_continuous.py|
|PAIR · Çift kamera füzyonu|2 · R-02|src/surround.py|görüş bitleri → overlap_cells|hücre sayısı|BEV içinde, stereo yok|K|tests/test_astra.py|
|RAD · Ön radar|1 · R-01|scripts/sensors.py src/vision.py|float32 N×4 → x,y,Doppler|m, rad, m/s|65 m, 12000 nokta/s|S|tests/test_drive.py|
|RGB · Altı RGB kamera|1 · R-01|scripts/rig.py scripts/sensors.py|arr_0…5 BGRA uint8 → 6 görünüm|ön 960×540, diğer 384×216|RIG, FOV 70°|S|tests/test_plan_clock.py|
|ROAD · Yol ve kavşak|2 · R-02|src/mapfree.py|ön RGB ve seyrek hedef → yol[N,2],ok|sağ pozitif m|Corridor, en az 8 destek|B|tests/test_drive.py|
|RTR · Komut yönlendiricisi|5 · R-07|scripts/m15_bridge.py|BRK veya VCU → tek payload|normalize veya SI|Endpoint.send|S|tests/test_vcu.py|
|SAM · Maske çıkarımı|2 · R-02|scripts/astra_bench.py scripts/continuous_worker.py|kutular ve görüntü → maske logitleri|eşik >0|.local/sam, görüntü modu|K|tests/test_astra.py|
|SCN · Sahne anlık kaydı|1 · R-01|scripts/continuous_smoke.py scripts/async_pipeline.py|anlık görüntü ve 4 geçmiş → .npz|0/10/20/30 kare|ASTRA_REPLAY|B|tests/test_continuous.py|
|SPEC · Deney protokolü|6 · R-12|scripts/verify_prefix.py|kanıt → doğrulama|hash|SHA-256|D|tests/test_smoke_evidence.py|
|SSD · Yardımcı tespit|2 · R-02|scripts/astra_bench.py src/evidence.py|ön görüntü ve 2 kırpma → kutular|320×320 piksel|V/ssd.pth|K|tests/test_astra.py|
|TXT · Açık sözlük|2 · R-02|scripts/astra_bench.py scripts/continuous_worker.py|6 RGB ve istem → prompt kutuları|piksel|.local/dino|K|tests/test_astra.py|

### Numaralı modüllerin soy ağacı

|Modül|Durum ve güncel karşılık|Birincil inceleme|
|---|---|---|
|M01|Birleşik · sensör ve BEV izdüşümü, ayrı karar yok|R-09|
|M02|Etkin · algı ve gözlem bağlama, yan iz kapsamı açık|R-02|
|M03|Etkin · anahtar kare semantiği, bağımsız davranış açık|R-04|
|M04|Birleşik · altı alanlı iddianın ayrıştırılması|R-04|
|M05|Etkin · damıtılmış beş ufuk, doygunluğu sınanacak|R-05|
|M06|Birleşik · risk ve çelişki hesabı, katkı açık|R-04|
|M07|Etkin · altılı Flow üreticisi|R-05|
|M08|Etkin · ortak gövdeye bağlı DiT, katkı açık|R-05|
|M09|Birleşik · seçici içinde 18 satırlık havuz|R-05|
|M10|Birleşik · özellik, maske, iddia ve geri besleme|R-06|
|M11|Etkin · tek öğrenilmiş seçim yetkisi|R-06|
|M12|Birleşik · M11 eyleminden sekiz bileşenli artık|R-03|
|M13|Etkin · aday ve takip zarfı, veto ve BRK|R-07|
|M14|Etkin · A yanal, B boyuna, C ortak zarf|R-07|
|M15|Etkin · VCU ve BRK aynı uçtan|R-07|
|M16|Birleşik · dağıtık yayın ve nesil denetimi|R-08|
|M17|Birleşik · kayıt yolu, seçim yetkisi yok|R-12|
|M18|Çevrimdışı · karşı olgu ve tekrar|R-10|
|M19|Çevrimdışı · ölçüm ve tahmin|R-11|
|M20|Deney kolu · RB-1 tanımı açık, RB-2 ayrı karşılaştırma|R-11|
|M21|Çevrimdışı · eğitim ve oturum ayrımı|R-12|
|M22|Etkin · komut yetkisi ve makbuz|R-07|
|M23|Birleşik · eski yol ve izlerin ego telafisi|R-08|
|M24|Birleşik · M11 başlığında üst seçenek|R-06|
|M25|Birleşik · ön geçerlik taraması|R-05|
|M26|Etkin · parametrik olmayan risk belleği, katkı açık|R-03|
|M27|Birleşik · boyuna zaman profili|R-07|
|M28|Değişti · ters pedal yerine VCU isteği|R-07|
|M29|Eski yol · güncel VCU içinde bağımsız tanılama kanıtlanmadı|R-07|
|M30|Birleşik · dünya yanıtı içinde aktör geleceği|R-03|
|M31|Birleşik · örtü hesabı, tam 3B iddiası açık|R-02|
|M32|Canlı kapsam dışında · bağımsız kalibrasyon kanıtı yok|R-06|
|M33|Canlı kapsam dışında · ayrı OOD kararı gösterilmedi|R-06|
|M34|Canlı kapsam dışında · bağımsız toparlanma gösterilmedi|R-07|
|M35|Birleşik · M11 başlığının kaynak güveni|R-06|

## Tablodan uygulamaya

1. `sablonlar/dugum_kapsami.csv` içindeki her anahtar için dosyada gerçek tanım ile çağrı noktasını ayrı bul. Tarihsel modül birleştirilmişse hangi işlevinin hangi tüketiciye taşındığını göster.
2. Aynı üreticiye iki farklı giriş yolu varsa varsayılan profilin seçtiği yolu belirle. Yalnız tekrar, eğitim veya hakem yolunda çalışan kodu canlı diye sınıflandırma. Birleştirilmiş, sadece değerlendirme, çevrimdışı, kapsam dışı ve belirsiz durumlar ayrı kalır.
3. Her bağlantıda sayı türü, eksen sırası, referans pozu, fiziksel birim, geçerlilik maskesi, kaynak saati ve hata yolunu not et. Bazı riskler ilk kez modül sınırında oluşur. Örneğin hızın yalnız bir kez 3,6 ile çarpıldığını hem çağıran hem alan fonksiyonda doğrula.
4. Her etkin düğüm için birbirinden bağımsız altı kanıt ara. Çağrılma, sessiz yedek yokluğu, giriş sözleşmesi, çıktının tüketimi, aynı girdide karar farkı ve zamana yayılan canlı kararlılık. Son ikisi için mevcut kayıt yetersizse sonraki doğrulamanın tasarımını yaz. Yeni koşu başlatma.
