# AETHRA / FRIDAY · Teknik brifing

**Yetkin.** Kıdemli denetçi, onarıcı ve bağımsız çapraz kontrol sahibisin. Kör denetim, birleşik fark, onarım ve JARVIS sonrasında salt-okunur Peer-Check dört ayrı temiz oturum gerektirir. İlkinde EDITH ve DUM-E raporları kapalıdır. Onarımda doğrulanmış P0/P1 ve onaylı 28/7 A/B sınırın var. Kritik itirazların ezilemez. Final oylaması bağımsızdır.

**Çalışma kökü** `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner/` · [GitHub deposu](https://github.com/furkanhanilci/tdrive) · [geliştirme dalı](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner) · [manuel planlar](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra) · [devir kaydı](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [tez kopyası](https://github.com/furkanhanilci/tdrive/tree/thesis/fbe-xelatex/sync_pack/aethra)

**FRIDAY** · [Brifing](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/aethra/FRIDAY/FRIDAY_BRIEFING.md) · [Yönerge](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/aethra/FRIDAY/FRIDAY_DENETIM_YONERGESI.md) · [Kendi rapor klasörün](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra/FRIDAY/reports)

Tek rapor hedefin `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner/aethra/FRIDAY/reports/`. Tez kopyasına ve muadil dallarına rapor yazma.

Çalışma sırası EDITH → DUM-E → FRIDAY kör, birleşik ve onarım → JARVIS kör, birleşik ve onarım → FRIDAY Peer-Check → dört bağımsız oy. Kendi yönergen `FRIDAY_DENETIM_YONERGESI.md`. Sadece o an izin verilen adımı uygula. Diğer kişilerin görevlerine kendiliğinden geçme.

## 1. Sistem, sorumluluklar ve kanıt sınırı

Bu not BUÜ FBE yüksek lisans tezi için V4-Astra'nın `da20f29ac4ef2ee4140251c1df0652ad16be28e1` kesitini açıklar. Karar **NO-GO**. Bu belgedeki geçmiş ölçümler bağımsız yeniden incelemenin başlangıç verisidir. Görev sırasında incelenen tam commit farklıysa aynı satırları o sürümde yeniden bul. İşlemci veya dosya varlığı, yükleme, çağrılma, karar zincirince tüketilme ve sonuçta yarar beş ayrı iddiadır.

### Çalışma dizinleri ve kanıtlar

`$HOME` ve `$USER` bu iş istasyonundaki hesabı gösterir. Aşağıdaki değişkenler yalnızca yolları tanımlar. Dizin değiştirmez, işçi çalıştırmaz.

```bash
TROOT="$HOME/Desktop/FH/Academic/Thesis"
DEV="$TROOT/Astra-Runner"
SYNC="$TROOT/v4_thesis_worktree/sync_pack"
H="f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663"
DATA="$TROOT/Astra-Results/$H"
RAW="$DATA/continuous/ready"
CM="$TROOT/Astra-Results/cm-4857ebc"
CACHE="/media/$USER/DATADRIVE1/taudrive_models/CM-4857ebc"
```

| Kullanım | İş istasyonundaki yer | GitHub veya erişim sınırı |
|---|---|---|
| Aktif kod ve plan | `$DEV/` ve `$DEV/aethra/` | [v4-astra-continuous-runner](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner) · [manuel akış](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra) |
| Yerel devir ve test kayıtları | `$DEV/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json`, `$DEV/reports/pre_antigravity/ready/` | [Devir kaydı](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [Test sonuçları](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_tests.log) |
| İkinci bilgisayara yayın | `$SYNC/aethra/`, `$SYNC/ANTIGRAVITY_HANDOFF.json` | [thesis/fbe-xelatex](https://github.com/furkanhanilci/tdrive/tree/thesis/fbe-xelatex/sync_pack) · [devir](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/ANTIGRAVITY_HANDOFF.json) · [tez izi](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/traceability_matrix.csv) · [dosya özetleri](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/SHA256SUMS) |
| Tarihsel kesitler | `$TROOT/V4-Astra/`, `$TROOT/urban_v2/`, `$TROOT/TAUDRIVE_Entegrasyon/` | [V4-Astra](https://github.com/furkanhanilci/tdrive/tree/V4-Astra) · [donmuş d280f8bd](https://github.com/furkanhanilci/tdrive/tree/d280f8bd7c40f93fb483775c8996b4dd1e676bc6) · [ölçüm raporu da20f29](https://github.com/furkanhanilci/tdrive/tree/da20f29ac4ef2ee4140251c1df0652ad16be28e1) · [deney kökü 4857ebc](https://github.com/furkanhanilci/tdrive/tree/4857ebcb13bf14e59f996682c9a11b759c5a10a6) |
| Ortam ve simülatör | `$TROOT/tdrive/.venv/bin/python`, `$TROOT/tdrive/configs/environment.json` | [scripts/env](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/env) içinde simülatör için `carla_root`, istemci için `benchmark_envs.Bench2Drive` okunur. Yerel `tdrive/` ortam bağımlılığıdır. |
| Ağırlıklar ve derlenmiş parçalar | `$TROOT/tdrive/models/`, `$TROOT/tdrive/outputs/checkpoints/`, `$DEV/.local/`, `$CACHE/<revision>/` | Yerel ve salt okunur. Ağırlık dosyalarını Git’e ekleme. |
| 100 adım ve dört kısa kol | `$RAW/gate/full-100-82d54c4ba4c4/`, `$RAW/finalcheck/` | Yerelde `ticks.jsonl`, `nvml.jsonl`, `replay/`, `defense_videos/`. GitHub’da [ölçüm özetleri](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/pre_antigravity/ready) var. |
| Kuyruk tekrarı | `$DATA/evidence/queue/`, `$TROOT/V4-Astra/.local/queue_start/` | Paket ve görüntüyü kare kimliği ve içerik özetiyle eşleştir. |
| Muadil deneyleri | `$TROOT/CM-<sonek>/` ve `$CM/` | Her dalda `CM.md` ve `reports/astra/cm_<sonek>.json`. JSON’daki `artifacts` yollarının başlangıcı `$CM/`. |

**Dal ve sürüm.** `origin` adresi `https://github.com/furkanhanilci/tdrive.git`. Çalışmaya `v4-astra-continuous-runner` üzerinde başla. `v4-astra-baseline-frozen` geri dönüş noktasıdır. Dal adında veya dizinde belirsizlik varsa `git -C "$DEV" branch --show-current` ve `git -C "$DEV" rev-parse HEAD` ile kimliği doğrula.

**Yol kuralı.** Kod, test ve rapor yolları `$DEV/` altında çözülür. Tez bilgisayarındaki kopya yalnız yayın içindir. Yerel klasörler başka bir bilgisayarda yoksa GitHub’daki özetlerden ham görüntü, ağırlık veya çalıştırma kanıtı türetme. Bağlantılar kör aşamanın okuma ve yazma sınırlarını değiştirmez.

| Aranan bilgi | Geliştirme dalında doğrudan bağlantılar |
|---|---|
| Kaynak ve ortam | [README.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/README.md) · [ASTRA_RUNBOOK.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/ASTRA_RUNBOOK.md) · [env](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/env) · [src](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/src) · [scripts](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/scripts) · [configs](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/configs) · [tests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/tests) · [manifests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/manifests) |
| Mimari | [V4-Astra.pdf](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/V4-Astra.pdf) · [atlas.pdf](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/atlas.pdf) · [baglantilar.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/baglantilar.csv) · [PROTOKOL.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/PROTOKOL.md) · [v1_depolar.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/v1_depolar.csv) |
| Araştırma ve yöntem | [ALTERNATIVE_MODELS_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/ALTERNATIVE_MODELS_PLAN.md) · [FULL_MODULE_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/FULL_MODULE_AUDIT.md) · [DEEP_RESEARCH_DOSSIER.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/DEEP_RESEARCH_DOSSIER.md) · [TEST_ENGINEERING_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/TEST_ENGINEERING_PLAN.md) · [references.bib](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/references.bib) |
| Hazırlık ve sınırlar | [ANTIGRAVITY_HANDOFF.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [qualification.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/records/qualification.json) · [E2E_INTEGRITY_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [SELF_AUDIT_AND_DISCOVERIES.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/SELF_AUDIT_AND_DISCOVERIES.md) · [OPEN_QUESTIONS_RESOLUTION.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/OPEN_QUESTIONS_RESOLUTION.md) |
| Ölçüm ve istatistik | [SPEEDUP_AND_METHODOLOGY_LOG.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md) · [LOW_BUDGET_EVAL_METHODOLOGY.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/LOW_BUDGET_EVAL_METHODOLOGY.md) · [eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py) · [verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) |
| Testler ve raporlar | [astra](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/astra) · [benchmarks](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/benchmarks) · [ablations](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/ablations) · [tests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/tests) · [development_actions](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/development_actions) · [INDEX.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/audit/prior_audits/INDEX.md) |
| Sabit deney tanımı | [scenarios_manifest.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scenarios_manifest.json) · [v2_6h_core_ids.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/v2_6h_core_ids.json) · [branch_map.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/checks/branch_map.csv) · [PRE_ANTIGRAVITY_BENCHMARK_REPORT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/PRE_ANTIGRAVITY_BENCHMARK_REPORT.md) |
| Sürüş ve kaynak kanıtı | [verified.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/verified.json) · [full-100-82d54c4ba4c4.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/full-100-82d54c4ba4c4.csv) · [probes.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/probes.csv) · [actors5.jsonl](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/actors5.jsonl) · [artifacts.sha256](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/artifacts.sha256) · [topology.txt](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/topology.txt) |
| Test ve kapanış | [current_tests.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_tests.log) · [current_bench.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_bench.log) · [current_legacy.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_legacy.log) · [clean.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/clean.log) · [sensor_checkpoint.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/sensor_checkpoint.json) · [source_audit.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/source_audit.csv) |

Bir bulguyu raporlarken değişebilir dal bağlantısına ek olarak incelediğin commit, dosya yolu ve satır aralığını yaz.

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

Depo kökünde Bash ile `source scripts/env` çalıştırıldığında `../tdrive/.venv/bin/python`, `../tdrive/configs/environment.json` içindeki değerlendirme yorumlayıcısı ve CARLA kökü seçilir. `scripts/continuous_runtime.py:80–96` işçilerin ayrı yorumlayıcılarını belirler. `configs/map.json` eski pedal kalibrasyonu içerir. Normal VCU yolunun etkin PID ayarı `scripts/m15_bridge.py::GAINS` içindedir. `src/`, `scripts/`, `configs/`, `tests/` altında takip edilen etkin bir YAML bulunmadı. Hayali YAML yolu verme. CLI, `ASTRA_ARM`, `ASTRA_PIPELINE`, `ASTRA_REPLAY`, `ASTRA_INPUT_DIR` ve süreçte gerçekten okunan değeri eşleştir.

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

V = `../tdrive/outputs/v2/vision`, C = `../tdrive/outputs/checkpoints`. Test sütunundaki dosyayı depo kökünde önce `source scripts/env`, ardından `CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider DOSYA` ile çağır. Dosya adı ilgili sözleşmeye yönelik test ailesidir. Bir modülün değerlendirmeye etkisini tek başına göstermez.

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

## 2. Geçmiş ölçümlerin okuma kılavuzu · da20f29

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

## 3. Kapsam, değişmez sınırlar ve başarı kapıları

BUÜ FBE YL Tezi · 3 Ocak 2027. CARLA 0.9.15, Lincoln MKZ 2020, 50 ms fizik adımı, altı RGB, radar ve eş zamanlı atalet/konum ölçümleri. Görülmüş Town03, Town04, Town05, Town10HD_Opt ile saklı Town01, Town02, Town06, Town07. Her grupta 960, toplam 1.920 kapalı tarif. `scenarios_manifest.json` SHA-256 `f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663`. Simülatör gerçeği yalnız senaryo ve hakem süreçlerinde. Tek istisna ayrı etiketli RB-1 koludur.

| Kol | İzin ve sözleşme |
|---|---|
| V4-Astra | MAP_FREE, tek seyrek hedef ve araç üstü algı. Flow + DiT + Geo, M11 seçimi, M13 veto ve M15 tek yazıcı. |
| Sekiz tek müdahale | M26, BEV, GRU, M24, M35, M24+M35, M03, M06 ayrı ayrı. Bağımlı özellikleri yeniden hesapla. Tek başına M26 veya BEV çıkarımı diğerini sökmez. |
| RB-1 | CARLA BehaviorAgent, **Harita-Destekli Ayrıcalıklı Referans**. Harita erişimi ve varsa aktör erişimi kayda girer. Ayrıcalığı MAP_FREE kolların hesabına katma. Eski rb1 PID kaydı bu tanımı karşılamıyor. |
| RB-2 | **Haritasız Saf Geometrik Kontrol**. VLM, öğrenilmiş üreticiler ve risk seçici yok. Aynı sürüş alanı, hedef, fizik ve adım bütçesi. |

Tüm kollarda aynı Ackermann VCU kazançları, aynı araç, aynı acil fren ve altı ölçüm görünümü. Referansın ham pedalı doğrudan yazamaz. Karşılaştırmayı rota, uyaran ve rastgele akış kimlikleriyle eşleştir. Uygun olmayan olayı, önleyici başarıyı ve altyapı kesintisini ayrı tut.

### Ayrı dallarda muadil denetimi · kısa doğrulama

Ana sürüş kodu değişmedi. Deneyler aynı `4857ebcb13bf14e59f996682c9a11b759c5a10a6` kökünden ayrıldı. Üçer seçenekli dört CM grubu eski W, D ve S planını tamamlar. S2 ile CM-08 aynı adaydır. W2 ve W3 için izinli oturumlara ve 16 bileşenli artığa uyumlu hazır ağırlık bulunamadı. Yeni eğitim yasak olduğundan bu iki kol **koşulamadı**. Başka veriyle eğitilmiş bir ormanı bunların yerine koyma.

18 ayrı dalda yalnız entegrasyon dumanı alındı. Dalları otomatik birleştirme, yeni kampanya, eğitim veya oylama başlatma. Ana 11 kolun sonuçlarına deney kollarını katma. NO-GO ve yedi açık madde korunur. Her satırın `CM.md` dosyasıyla `reports/astra/cm_<son ek>.json` kaydı ilgili daldadır. Örnek olarak CM-05 için `git show exp/cm-05:reports/astra/cm_05.json` kullan. Kimliğin tamamı ve dosya özeti devir kaydındadır. Satırlardaki test sayıları ortak regresyonları tekrar içerir, toplanmaz.

| Kod | Yerel klasör ve GitHub dalı | Sabit kanıt ve yöntem | Deney | Kanıt sınırı | Test |
|---|---|---|---|---|---:|
| CM-01 | `CM-01/` · [exp/cm-01](https://github.com/furkanhanilci/tdrive/tree/exp/cm-01) | [JSON · a76dba3cb4a1](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/reports/astra/cm_01.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/CM.md) | Ortalama | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/tests/test_cm.py) |
| CM-02 | `CM-02/` · [exp/cm-02](https://github.com/furkanhanilci/tdrive/tree/exp/cm-02) | [JSON · c18d74d51324](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/reports/astra/cm_02.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/CM.md) | Maksimum | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/tests/test_cm.py) |
| CM-03 | `CM-03/` · [exp/cm-03](https://github.com/furkanhanilci/tdrive/tree/exp/cm-03) | [JSON · 11c1a5c1f584](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/reports/astra/cm_03.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/CM.md) | Ortalama + σ | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/tests/test_cm.py) |
| CM-04 | `CM-04/` · [exp/cm-04](https://github.com/furkanhanilci/tdrive/tree/exp/cm-04) | [JSON · e58e927f3fb3](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/reports/astra/cm_04.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/CM.md) | Flow | 18 yol, izdüşümlü 60/60 · P95 14.79 ms · sıcak 0.547 · tepe 12.12 km/sa | [119](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/tests/test_cm.py) |
| CM-05 | `CM-05/` · [exp/cm-05](https://github.com/furkanhanilci/tdrive/tree/exp/cm-05) | [JSON · 64f8d97ce812](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/reports/astra/cm_05.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/CM.md) | DiT | 18 yol, izdüşümlü 60/60 · P95 15.37 ms · sıcak 0.524 · tepe 10.39 km/sa · ham 0/60 | [119](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/tests/test_cm.py) |
| CM-06 | `CM-06/` · [exp/cm-06](https://github.com/furkanhanilci/tdrive/tree/exp/cm-06) | [JSON · 5447f2514fed](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/reports/astra/cm_06.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/CM.md) | Frenet beşinci derece | 18 yol, izdüşümlü 60/60 · P95 16.41 ms · sıcak 0.519 · tepe 16.64 km/sa | [119](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/tests/test_cm.py) |
| CM-07 | `CM-07/` · [exp/cm-07](https://github.com/furkanhanilci/tdrive/tree/exp/cm-07) | [JSON · bd1b8438deb5](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/reports/astra/cm_07.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/CM.md) | 3B semantik | 3 görüntü · kart 0 tepe 8292.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/tests/test_cm.py) |
| CM-08 | `CM-08/` · [exp/cm-08](https://github.com/furkanhanilci/tdrive/tree/exp/cm-08) | [JSON · 9b775ffe3594](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/reports/astra/cm_08.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/CM.md) | 2,2B semantik · S2 | 3 görüntü · kart 0 tepe 5646.50 MiB | [119](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/tests/test_cm.py) |
| CM-09 | `CM-09/` · [exp/cm-09](https://github.com/furkanhanilci/tdrive/tree/exp/cm-09) | [JSON · 7305a85c9dcd](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/reports/astra/cm_09.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/CM.md) | Kural etiketi | 3307 · olasılık yok | [118](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/tests/test_cm.py) |
| CM-10 | `CM-10/` · [exp/cm-10](https://github.com/furkanhanilci/tdrive/tree/exp/cm-10) | [JSON · dfaaf4e3e80c](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/reports/astra/cm_10.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/CM.md) | Ön bakış | Tezgâh 100/100 · RMS 0.0665 m | [118](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/tests/test_cm.py) |
| CM-11 | `CM-11/` · [exp/cm-11](https://github.com/furkanhanilci/tdrive/tree/exp/cm-11) | [JSON · 8ff23f1b67aa](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/reports/astra/cm_11.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/CM.md) | Ön aks takibi | Tezgâh 100/100 · RMS 0.0412 m | [118](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/tests/test_cm.py) |
| CM-12 | `CM-12/` · [exp/cm-12](https://github.com/furkanhanilci/tdrive/tree/exp/cm-12) | [JSON · e98efa943a94](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/reports/astra/cm_12.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/CM.md) | LQR | Tezgâh 100/100 · RMS 0.0239 m | [118](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/tests/test_cm.py) |
| W1 | `CM-W1/` · [exp/cm-w1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-w1) | [JSON · 8bb369b5cebb](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/reports/astra/cm_w1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/CM.md) | Ters mesafe | 3307 · komut eşit | [118](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/tests/test_cm.py) |
| D1 | `CM-D1/` · [exp/cm-d1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d1) | [JSON · baf4923f81c8](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/reports/astra/cm_d1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/CM.md) | Algı 1 | 3 görüntü · kart 0 tepe 1088.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/tests/test_cm.py) |
| D2 | `CM-D2/` · [exp/cm-d2](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d2) | [JSON · 51b878f49d45](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/reports/astra/cm_d2.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/CM.md) | Algı 2 | 3 görüntü · kart 0 tepe 1052.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/tests/test_cm.py) |
| D3 | `CM-D3/` · [exp/cm-d3](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d3) | [JSON · eaad96780324](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/reports/astra/cm_d3.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/CM.md) | Algı 3 | 3 görüntü · kart 0 tepe 1252.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/tests/test_cm.py) |
| S1 | `CM-S1/` · [exp/cm-s1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-s1) | [JSON · dfc3682ccf60](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/reports/astra/cm_s1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/CM.md) | 2B semantik | 3 görüntü · kart 0 tepe 5186.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/tests/test_cm.py) |
| S3 | `CM-S3/` · [exp/cm-s3](https://github.com/furkanhanilci/tdrive/tree/exp/cm-s3) | [JSON · 927bf89ce477](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/reports/astra/cm_s3.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/CM.md) | E2B semantik | 3 görüntü · kart 0 tepe 11508.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/tests/test_cm.py) |

#### Ne ölçüldü ve nerede durulmalı?

- **CM-01–03 · R-03, R-06, R-10.** Her aktör ve aday için 32 komşunun her birinde sekiz zamanda örtüşme oranı alınır. Ortalama, maksimum ve μ + σ (β=1, nüfus sapması) ile en kötü %10 ortalamasını aynı örneklerde hesapla. 3 tam ve dördüncüden 0,2 örnek gerekir. Aktörler arası en yüksek maliyet kullanılır. Özellik 2 için ortak 1,5 ölçeği var. M26 veto maskesi değişmez. Özgün seçiciyi ayrı tut. Bu deney aynı öğrenilmiş politikaya farklı çıkarım girdisi verir, eğitim hedefini sınamaz. Üç aktörlü durağan kayıtta 18 yolun maliyeti eşitti. Yapay kesişmede en büyük mutlak skor farkları sırasıyla 0,089844 / 0,046875 / 0,040055. Aynı minimumu paylaşan yolların sırası karar üstünlüğü sayılmaz.
- **CM-04–06 · R-05, R-06, R-07, R-08.** Tek kaynak ve aynı seçiciyle M26, BEV, M11, artık, veto ve M15 zincirini kontrol et. 6 adaylık doğal sayı ve 18 adaylık eşit sayı ayrı tablolardır. Ham CM-05 başlangıcında altı yolun tümü geri adım attı. En kötü boyuna adım −1,183 m. Ret kaydı korunur. `CM_PROJECT=1` ileri artımların negatif olmamasını en küçük karelerle sağlar, duruşta yanal konumu korur ve yönü tekrar hesaplar. Kendi başına bir müdahaledir. Üç dalın 18 aday deneyinde açık tutuldu. 60 adımda en büyük yol noktası kayması Flow için 0,053 m, DiT için 1,171 m, polinom için 0,00014 m oldu. Sonuncuda duruşta üç sıfır hızlı çözüm çakıştığından 18 yuvanın ilk üç anahtar karede 16, son karede 18 farklı yolu vardı. Aynı bütçe aynı çeşitlilik anlamına gelmez. Ham DiT başarısı diye yazma. 12 karelik denemeler tamamen durgundu. 60 karede yalnız hareket başlangıcı gözlendi. Sabit kesitteki tepe hızı, dinamik güvenliği ve 250–300 adım seyir hedefini kanıtlamaz. Tamamlanma dosyasındaki NO_GO soğuk süre hesabını da koru. Ortak yükleyicideki sözcük ayrıştırma ve video/görüntü sınıf uyarılarını incele.
- **CM-07–09 · R-02, R-04, R-05, R-08.** 3307, 3194 ve 3889 görüntülerinde CM-07, CM-08, S1 ve S3 altı alan üretti. CM-08 için tek örneğin yassı veya parçalı görsel token sayısı birebir eşlenir. S3 doğrudan dikkat yoluyla çalıştı. 3307 üzerinde aynı örtü ve beş ufuk ile M06 tabanı CONFLICT/1,000, CM-07 VERIFIED/0,228, diğer üçü CONFLICT/1,000. Yanlış güven azalması ihtimalini bağımsız incele. CM-09 yalnız 3307 için hizalı iz, radar ve ön kamera kullandı. Bu farklı girdili deterministik referans ana hatta bağlanamaz, ondan M06 olasılığı türetilmez. İlk alan seçim süresini ilk token süresi gibi sunma. M08 gövde değişimi yapılmadı.
- **CM-10–12 · R-07, R-09, R-11.** Yanal denetim yuvası M14 düzeyindedir. M15 tek yazıcıdır. Aynı sinüs izi, 40 km/sa hedef, aynı boyuna denetim ve Ackermann geri okumasıyla her kolda 100 komut izlendi. Referans RMS 0,0716 m. İlk CM-12 koşusunda çözücü içe aktarımı yetki süresini tüketti. Hazır sinyalinden önceye alındı ve dört koşu tekrarlandı. Süre sınırı uzatılmadı. Algı ve dinamik fren bu tezgâhta sınanmaz.
- **W1, D1–D3, S1–S3 · R-01–06 ve R-11.** W1'de durağan örnekte risk farkı sıfır. D kollarında üç aynı görüntü için özgün piksel koordinatlarındaki kutular saklandı. D3 yalnız dört sabit normalizasyon eğitim sayacını dışarıda bıraktı. Bunlar bağımsız etiket veya gerçek güzergâh başarısı sağlamaz. D ve S için tepe bellek kart genelindeki örneklenmiş değerdir. Ayrılmış ve kullanılan tensörler dal kaydında ayrıca yer alır.

#### W · M26 → M11 karar etkisi · R-03, R-05, R-06, R-10

`scripts/world_memory.py::examples` her örnekte [x,y,vx,vy,kırılgan aktör bayrağı,ego hızı,ego x₂,ego y₂] ile sekiz yarım saniyelik (Δx,Δy) artık üretir. Eksenler ileri ve sağ, konum metre, hız m/s. `src/future_world.py::Response` ölçekli sekiz boyutlu sorgu için eşit ağırlıklı 32 yakın iz kullanır. W1 aynı 32 komşuya ters mesafe ağırlığı verir. Tam eşleşme varsa yalnız eşleşen örnekler eşit pay alır. W2 rastgele bölünmeli ağaç ve W3 yeniden örneklemeli orman aynı hedef için eğitilmiş kontrol noktası gerektirir. Bu ikisi için hazır varlık bulunmadı. Eski eğitim betiğini çalıştırma, kazancı 0,5 değerinde koru.

**İki ayrı sınav.** Kayıtlı ego hareketi ile koşullu tahmin sınavında birincil ölçüt aktör başına sekiz zamanın ortalama konum hatası (ADE, düşük iyi). Son konum hatası, p95 hata ve aktör sınıfı eşlik eder. Kayıttaki gerçekleşmiş ego konumu yalnız bu çevrimdışı tanımın parçasıdır. Karar tekrarında gelecek gerçek ego pozu yasak. Her adayın kendi dördüncü noktası kullanılır. Eşlenmiş 6 Flow + 6 DiT + 6 Geo yolu, aynı izler ve sabit GRU başlangıcı gerekir. Bu kayıtlar yoksa karar etkisi ölçülemedi yaz. Seçilmemiş karşı-olgusal yolda gerçek çarpışma olmuş gibi etiket üretme.

`src/future_world.py::validate_response` sözleşmesi sonlu [18,8] risk ve [0,1] aralığıdır. `src/astra_policy.py::select` içinde ilk dört ufuk özellik 2'yi değiştirir, sekiz ufuktan herhangi biri ≥0,5 ise aday maskelenir. Aile ve yerel aday kimliğini koruyarak özellik değişimini, veto sayısını, M11 ilk/son seçimini ve uygulanabilir olduğunda |Δu| değerini ayrı ölç. BEV desteğini ve aday sırasını sabitle. Tek ailede yığılmayı kaynak kotasıyla giderme. Aktörsüz tümü sıfır risk kareleri ayrı negatif kontroldür.

#### D · Ana 2B algılayıcı · R-01, R-02, R-09

`scripts/astra_bench.py` içindeki ana tespit çağrısını çevrimdışı değiştir. Ön BGRA görüntüyü bir kez RGB'ye çevir. Her adayın kendi görüntü işleyicisini ve son işlemcisini kullan. `[x1,y1,x2,y2,sınıf,skor]` kutularını 384×216 düzlemine geri taşı. Kişi, bisiklet, otomobil, motosiklet, otobüs, kamyon kimliklerini sırasıyla 1,2,3,4,6,8 olarak **etiket adından** eşle. `src/evidence.py` içindeki yardımcı tespit, ilk altı maske ve 2,5 ölçekleme değişmez. Kare önbelleğini her kol için ayır. Aksi halde önceki koldan gelen kutular yeni sonuç gibi okunabilir.

Ana tespitte birincil ölçüt sabit 0,30 skor eşiğinde ve IoU ≥0,50 ile birebir eşleştirilmiş yaya ve bisikletli geri çağırma oranıdır. Yanlış pozitif/kare, sınıf başına kesinlik, kısmi örtülme, küçük nesne ve yardımcı birleşim sonrası farkı ayrıca göster. Gerçek 2B etiket ve görünürlük bilgisi yoksa puan üretme. Aynı görüntüler üzerinde birbirinin tahminini gerçek etiket olarak kullanma.

#### S · M03 → M06 · R-04, R-05, R-08

`scripts/astra_intern.py` ortak gövdeden M03 için ön görüntüyü, M08 için üç görüntünün bağlamını çıkarır. S1–S3 yalnız kaydedilmiş ön görüntüde, seri ve ayrı süreçlerde karşılaştırılır. Yerel mesaj biçimi ve görüntü işleyici modele özgüdür. Semantik soru, seçenekler ve üretim kuralı sabittir. `src/intent_json.py` sırasıyla `event, lead, pedestrian, signal, intent, risk` alanlarını denetler. Her adayda seçeneklerin ilk token çakışmasını kontrol et. Çakışmada tüm seçenek dizisini puanlayan eşdeğer yöntem bütün kollara uygulanmadan olasılık kıyası yapma.

Birincil ölçüt olay sınıflarının makro F1 değeridir. Altı alanın tam doğruluğunu, geçersiz JSON oranını, tehlikede yanlış açık/düşük risk oranını, TTFT ve tam yanıtı yan yana yaz. Hatalı yanıtlar paydada kalır. M06 için yalnız geçerli altı olay olasılığı ve aynı M05, örtü ve iz girdileri varsa çatışma değişimini ölç. Metinden sahte dağılım üretme. Özgün M08 bağlamını taklit etme, ikinci VLM yükleme. M03'e ait birincilik kapalı çevrim üstünlüğü değildir.

#### Kör katalog ve ölçüm sınırı

| Kod | Kaynak | Katalog revizyonu | İki bayt/parametre (MiB) | Deney sorusu |
|---|---|---|---:|---|
| D1 | [2407.17140](https://arxiv.org/abs/2407.17140) | `5650961749fa93567c0d46fc7f43ea4f9e914107` | 38.55 | 18 katmanlı v2 omurga. Mevcut sınıf ve kutu arayüzüne en yakın aday. |
| D2 | [2410.13842](https://arxiv.org/abs/2410.13842) | `f79e65b5fbb33ceb9d3ebba042955d7410c608f8` | 19.74 | Küçük COCO sürümü. İnce kutu sınırları ile işlem maliyetini karşılaştır. |
| D3 | [2005.12872](https://arxiv.org/abs/2005.12872) | `1d5f47bd3bdd2c4bbfa585418ffe6da5028b4c0b` | 79.40 | 50 katmanlı klasik kodlayıcı. Daha büyük gövdenin küçük nesneye katkısını ölç. |
| S1 | [2511.21631](https://arxiv.org/abs/2511.21631) | `89644892e4d85e24eaac8bacfd4f463576704203` | 4057.95 | 2B talimat sürümü. Örtülme ve park ile kuyruk ayrımı için ilk aday. |
| S2 | [2504.05299](https://arxiv.org/abs/2504.05299) | `be92141c8d0ceb98596a923c308ac2bbb4a7c466` | 4285.40 | 2,2B talimat sürümü. Tek ön karede doğruluk ve TTFT dengesini ölç. |
| S3 | [2607.02770](https://arxiv.org/abs/2607.02770) | `4adf15748de9e1a0097b6274cee9c15836c41c37` | 9771.69 | E2B talimat sürümü. Etkin parametre sayısıyla bellek hesabı yapma. Gömme tabloları dahil. |

Tablodaki iki baytlık hesap yalnız parametre muhasebesidir. Ölçülen bellek değerleri yukarıda ve ilgili deney dalının JSON kaydında bulunur. Her denemede tek model yüklüydü. Ayrı denemelerde ölçülen tepeleri eşzamanlı yük kanıtı sayma.

#### İkinci aşamaya geçiş önerisi

Önce çevrimdışı kıyas tamamlanır. Başarı ölçütünde tabanı geçen, güvenlik karşı ölçütlerini kötüleştirmeyen ve aynı oturum çıkarıldığında kazancı tek bir günlüğe bağlı kalmayan adaylardan her başlıkta en fazla biri kısa A/B sürüş önerisine alınır. Aday yoksa ilgili başlıkta taban korunur. M03 için M08 görsel bağlamı tek gövdeden aynı sözleşmeyle üretilemiyorsa sonuç semantik düzeyde kalır. Köprü eğitimini bu plana ekleme.

Olası A/B doğrulaması ayrı bir yürütme kararı gerektirir. İzinli geliştirme sahnesinde yalnız o bileşen değişir. Aynı başlangıç, seyrek navigasyon, aktör zamanlaması, araç ve acil fren kullanılır. M26 için gerçek kesişen aktör, tespit için örtüden çıkan yaya, M03 için aynı geometride park ile trafik kuyruğu ayrımı seçilir. Kısa duman koşusu sadece bağlantı ve kaynak maliyetini gösterir. Tezde üstünlük veya R1–R7 kapanışı sağlamaz.

### Kırmızı çizgiler

- Öğrenilmiş modülü kuralla ikame, tam yeniden yazım, etkin kodda stub, mock, dummy, TODO, sessiz sabit dönüş, yetkisiz aktüatör yazımı, NaN/Inf ve test atlama sayısı sıfır. M13 ve fizik zarfı güvenlik sınırlarıdır. Tek aktif VLM. Sinirsel katmanlar kuantizasyonsuz BF16/FP16. 4-bit QLoRA ve INT8 yasak. M11 ve sayısal denetim CPU FP32/FP64.
- İki kartın her biri 24.564 MiB. OOM sıfır. Hızlı hat P95 ≤25 ms. Sıcak uçtan uca RTF ≥0,50. 0,25 altı durdurur. 0,25 ile 0,50 arası hedefe ulaşmamıştır. Soğuk RTF, yavaş işçi süreleri, TTFT, kart başına NVML v2 zaman serisi ve ayrılmış/kullanılmış tensör tepeleri ayrıca verilir. Kapanış farkı her kartta ≤+64 MiB. CARLA, hesap işçisi ve deneye ait zombi sıfır. Yabancı süreçlere dokunma, sistem genelindeki artıkları ayrıca raporla.
- Değişmez test evreni ve saklı haritalar eğitim, normalizasyon, model seçimi, öğretmen ve parametre ayarına kapalı. Yalnız oturum-ayrık 28 eğitim ve 7 doğrulama günlüğü. Gradyan ve istatistik uyumu yalnız 28 üzerinde. 7 kayıtlık küme doğrulama içindir. Kalibrasyon ve hedefli BF16 uyarlama için bölünme özeti, eski ağırlık özeti ve önceden belirlenmiş kısa A/B kabul sınırı gerekir. Modül bütçesi 60–90 dk, sert üst sınır 90 dk. Kısa kalibrasyon daha erken bitebilir. Tur toplamı en çok 120 dk. Tahmin taşarsa gerekçeyi göster ve dur. Eğitim verisi ile kanıt yoksa uygulama.
- Başlangıç etiketi `v4-astra-baseline-frozen` → `d280f8bd7c40f93fb483775c8996b4dd1e676bc6`. Başlangıç ağırlıkları salt okunur. Tek geliştirme dalı `v4-astra-continuous-runner`. Tez dalında yalnız sync_pack/. Geçmiş silme, zorla gönderim ve otomatik birleştirme yasak. Mevcut testleri silme, gevşetme, skip veya xfail ile geçiştirme. Başarısız yamayı izlenebilir bir geri alma commit’i ile ayır.

### Fizik ve canlı katkı

0→1, 1→2 ve 2→3 kavrama darbesi belgelenmiş PhysX MKZ simülasyon kısıtı olarak kabul edildi. Yeni PID taraması açma. Ham ihlali silme. İlk iki geçiş ve sonraki geçişlerin ±3 karelerini ayrıca ayır. Ham 50 ms ve beş örnek ikinci derece SG aynı zaman dizisinin iki görünümüdür. Olay önceliği BRK=0,95 → bırakma sonrası 20 örnek → vites → v>0,5 m/s seyir. Kalan düşük hızları da say. Her görünümde n, ivme en küçük/en büyük ve mutlak jerk P95/tepe ver. Seyir ve SG değerlendirmesinde kavramaya bağlı olanı ayrıca göster. Normal ivme aralığı [−6,5, +3,5] m/s². BRK o karede gaz 0, fren 0,95 ile ham keser. Dönüşte sarılma ve istenmeyen tam fren yasak.

250–300 adımlık telemetriyi kullan. v_ref ve v_actual, Flow/DiT/Geo ilk ve son seçimleri, M11 veto ve yeni karar sayısı, M06 tetiklenmesi ile gerçek |Δsteer| ve |Δaccel| ayrı. Sistem-1 Flow ve DiT yaşları ile Sistem-2 M03 bağlam yaşını ayrı kaynak damgalarından hesapla. Her birine medyan/P95, STALE_DROP pay/payda, saat alanı ve uygulama nesli yaz. Özgün zamanı yenilemek yasak.

### Altı saatlik tasarım

42 × 11 eşit planın yalnız sıcak tahmini 65,44 saat. Hedef 6, izinli bant 6–8 saattir. İşçileri kalıcı tut, rota başında durumları sıfırla. Üç ana kolu tabakalı ana sette, sekiz müdahaleyi yüksek sinyalli eşlenik CRN çekirdeğinde, önceden belirlenmiş 60–90 s kritik kesitlerle değerlendir. Kesit başarısı tam rota başarısı sayılmaz. Bütçeye yükleme, harita, kapanış ve yeniden deneme ekle. Ön-test 8–12 bağımsız izinli pilot rota ile vekil korelasyonu ρ̂ ve λ̂ ölçer. Testten katsayı uydurma. Destek veya varyans kazancı yoksa ham tasarıma dön, imkânsız bütçeyi açıkça bildir.

`scripts/eval_stats.py` için hedef PPI++/IPW-PPI, CRN + kontrol değişkenleri, ön kayıtlı GST, tabakalı Hájek/IPW, çapraz sadakat ve iki aşamalı sözde simülasyon (arXiv:2506.04218). Her birimin seçim olasılığı pozitif ve kaydedilmiş olmalı. Seçimli kesitleri 1.920 rotaya doğrudan genişletme. Ham, tasarım ağırlıklı ve varyans azaltılmış sonuç ile n_eff birlikte. Harita içinde ortak yol kesitlerini blok al. 10.000 tekrar, seed 307 ve %95 GA. Görülmüş/saklı 960/960 ayrı. Comfortably Stuck (arXiv:2610.21741) pasiflik kontrolü için konforlu hareketli örnek / tüm örnek yerel alt sınırını hareketli skor yanında göster. Hareket yoksa hareketli skor tanımsız. Bu hedef listesi mevcut kodun tamamını uyguladığı iddiası taşımaz.

### Kabul

| Kapı | Gerekli kanıt |
|---|---|
| R1 | 250–300 adım kesintisiz kalkış, 20–50 km/sa seyir, 0 M15 reddi ve sonlu canlı zincir. M11 dağılımı, %100 Geo yasağı, M06 ve kritik modül pertürbasyonları. |
| R2 | Hassasiyet, hız, bellek ve kapanış sınırları, iki yaş hattı, altı fizik görünümü, tekrarlı BRK ve sarılmasız dönüş. |
| R3 | Manifest ve veri ayrıklığı, doğru harita erişim etiketi, ortak VCU ve karşılaştırma bütçeleri. |
| R4 | Sekiz müdahalenin ayrı izolasyonu, bağımlı yeniden hesaplama, hareketli ve pasiflik alt sınırı. |
| R5 | Gerçek değeri bilinen sentetik testlerin tamamı, pilot ρ̂ ve λ̂, ortak rastgelelik, varyans hesabı, erken durdurma, 6–8 saat fizibilitesi. |
| R6 | Aktörlü beş kontrolün tekrarında 5/5. Temas, ışık, şerit, dur-kalk, eş-poz piksel örtüsü ve negatif kontroller. |
| R7 | Değişmez taban, 61 satır, soy ağacı, izlenebilirlik, iki dal eşlemesi, 4–8 vaka, CSV/JSONL, altı alanlı ham JSON, ön/BEV PNG ve yerel MP4. |

R-01…R-12 üzerinde açık P0=0, P1=0, bağlayıcı itiraz yok ve aynı commit için her rol ve kapıda dört bağımsız, kanıtlı PASS oyu gerekir. Hazırlık etiketi ayrı bir sonraki adımdır. Bu kurulumda veya otomatik olarak basılmaz. Yeni tur ancak manuel kararla açılır.

### Kırmızı çizgileri bağımsız uygulama

| Korunan özellik | Doğrudan bakılacak kanıt | Kabul edilemeyecek çıkarım |
|---|---|---|
| Öğrenilmiş karar | M09 aile ve indeks → M11 makbuzu → M12 ham/düzeltilmiş → M13 kabul/veto → M22 referans → M15 | Geo seçildiyse ihlal var demek veya yalnız model yüklendi diye seçici çalışıyor saymak. Soru, kararı kimin verdiğidir. |
| Acil yetki | Kaynak tehlike zamanı, o anki dünya karesi, komut, geri okuma, takip çerçevesi ve yazar | Sonraki karede doğru freni görüp ilk kare gecikmesini yok saymak. |
| Duyusal özerklik | Sürücü paket anahtarları, ithal edilen modüller, yan dosyalar ve hakem çıktı dizinlerine erişimler | API adı görünmüyor diye görüntüye çizilmiş gerçekliği, hedef dizisini veya geçmişe gömülen yol kimliğini dışlamak. |
| Hassasiyet ve tek VLM | Yerleşik parametre/buffer tipleri, işlem tipi, süreç ve kart envanteri, yükleme/boşaltma zamanı | Otomatik karma hassasiyet kapsamından bütün ağırlıkların doğru tipte olduğunu çıkarmak. |
| Eğitim bütünlüğü | Oturum kimliği, ham içerik özetleri, zaman komşuluğu, özellik standardizasyonu ve ağırlık kökeni | Farklı dosya adları veya farklı kareler aynı kaydı bağımsız oturum yapmaz. |
| İstatistik | Tam uygunluk evreni, seçim olasılığı, eşlenemeyenler ve durdurma kararı | Yalnız başarılı klipleri veya yüksek vekil puanlı kesitleri seçerek nadir güvenlik kazancı bildirmek. |
| Test kalitesi | Hata sürümünde kırmızı ve yama sürümünde yeşil aynı iddia, korunan mevcut test kimlikleri | Kontrol akışının hiç ulaşmadığı bir satıra sayaç ekleyerek nedensellik iddia etmek. |
| Kaynak tüketimi | Kart başına kapatma öncesi ve sonrası aynı ölçüm yöntemi, işlem sahibi, bekleyen işler | İki kartın boşluğunu toplayıp tek kart taşmasını veya başka sürece taşınmış yükü gizlemek. |

**Bağımsızlık gerektiren dört ayrım**

1. Kodun doğru matematikle çalışması ve o matematiğe gerçek girdinin ulaşması ayrı sınanır. Örneğin algının sağ yönü birim testi geçse bile üst modelde ikinci işaret değişimi olabilir. Tek bir pikselin ışınını BEV, aday, M12 ve son direksiyona kadar taşı.
2. Sayısal fark ile bilimsel kazancı ayır. Aynı girdi ve farklı modül çıktısı nedensel bağlantıyı gösterir. Kazanç için eşli rota, karşılıklı müdahale ve güvenlik kaybı olmadığının ayrı kanıtı gerekir. İşaretli fark, mutlak fark ve sıfıra yakın gürültü sayısını birlikte ver.
3. Kaynak damgası ile hesap bitişini ayrı tut. `scripts/continuous_policy.py` içindeki `Evidence(frame,frame*50,50)` üretim içi tazeliği aynı simülasyon referansında denetler. Bu damga tek başına M15 anında 50 ms yaş garantisi değildir. M23'ün teslim ve kullanım sınırları da ayrı ayrı denetlenir.
4. Görevdeki avantajı ve ölçümdeki avantajı ayır. Duran bir araç daha az jerk üretebilir, sabit aday daha az hesap tüketebilir, bekleyen dünya yüksek algoritmik doğruluk gösterebilir. İlerleme, durgunluk, görev süresi, güncellenen gerçek seçim sayısı ve çarpışma birlikte olmadan bunları iyileşme sayma.

**Karar sırası.** İlk önce güvenliği ve veri ayrıklığını kontrol et. Ardından yükleme, etkinlik ve ölçüm güvenilirliğini kanıtla. Sonra hız, konfor ve istatistiksel kazancı değerlendir. Bir kritik sınırın ihlali ortalama başarıyla telafi edilemez. Bir kapının tek bir gereği ölçülememişse o kapı PASS alamaz. Kapanış için sayısal kanıtın yanına gerçek gözlemin hangi koşullarda genellenemeyeceğini de ekle.

## 4. Yedi başlangıç sorusu ve bağımsız kapanış kanıtı

**Bu liste denetimin sınırı değildir.** Bölüm A'da tüm dosya ve bağlantıları sıfırdan incele. Sonra Bölüm B'de aşağıdaki geçmiş teşhisleri bağımsız yeniden üret. Yeni kanıt gelene dek her satır AÇIK. Beklenen mekanizmayı gözlemle karıştırma.

| Kimlik | Gözlem ve bağımsız sınama | Kapanış için gereken |
|---|---|---|
| A01 · R-01/05/07 | Hedef bant yalnız son dört karede. Aynı nominal hedefte ham M11 yol uzunluğunu, M14-B hız isteğini, M15 ve gerçek hızı hizala. | 250–300 ardışık adım, `v_ref` ve `v_actual`, bant süresi ve kesintisiz en uzun 20–50 km/sa kesiti, dönüş, şerit, fren, M15 reddi ve temas. Tepe tek başına yeterli olamaz. |
| A02 · R-07 | İki dönüş karesinde `brake=1,0`. Yazarın gönderdiği arayüz ile bir sonraki tick'in gerçek pedallarını ayır. | Birinci ve ikinci kesmede aynı karede 0,95, bırakmada istemsiz 1,0 yok, takip eden 20 örneğin tamamında hız, ivme, jerk ve aşım. Kesme gecikirse ret. |
| A03 · R-02–06/10 | Beş seçimin beşi Flow. Boş sahnede M26, BEV, M03, M06, M24, DiT tekil etkisi eşik altında. | Dinamik araç, kırmızı ışık ve örtülü yaya ile eş karede tekil müdahale. Değişen girdi, maske, logit, ilk seçim, son seçim, istenen ve gerçekleşen eylem, olumsuz örnek ve maruziyet n. Kaynak kotası yasak. |
| A04 · R-04/05/08 | Birleşik plan P95 2.050 ms. Görüntü zamanı, hesap bitişi, teslim ve kullanım arasında biriken yaşı ayır. | Sistem-1 Flow/DiT için P95 hedef bandı 300–500 ms veya altı. 300 ve 500 ms üstü oranları ayrı. Sistem-2 M03 yaşını, TTFT ve tam çıkarımı ayrıca ver. Kaynak başına STALE_DROP sayısı, paydası ve bağımsız saat kanıtı. |
| A05 · R-07/11 | `Reference.command` içinde rb1 özel PID'dir. | Gerçek harita destekli CARLA BehaviorAgent bağlantısı, ayrıcalık etiketi, RB-2 ile aynı VCU, aynı acil kesme ve olay hakemi. Harita erişimi öteki kollara taşmayacak. |
| A06 · R-08/12 | Kısa kesit kilidi tamamlanmış çıktıyı yeniden tanıyor. | Küçük, orta, büyük ve maraton katmanlarında gerçek devam/kesinti kanıtı, dünya ve bellek sıfırlama, çift sayım yok, tepe ve MiB/dk eğimi, temiz kapanış. |
| A07 · R-11/12 | 42×11 sıcak tahmin 65,44 saat. | Kalıcı işçi, asimetrik PPI++/CRN/GST, önceden seçili kesitler, ortak rastgelelik, pozitif örnekleme desteği, pilot ve belirsizlikle 6–8 saat. 6 saat hedefi için yaklaşık 10,91×, 8 saat için 8,18× toplam hız veya iş azaltma gerek. |

Bir sorunun kapatılması diğerini otomatik kapatmaz. Örneğin yeni planlar daha sık geldiyse M11 seçim payları farklı bir payda kazanır. Hız yükselince maske yaşı ve fren mesafesi değişir. A01, A03 ve A04 sonuçları aynı kaynak nesilleriyle birlikte okunur. Fizik, kaynak veya güvenlikte gerileme varsa hız kazanımını terfi sayma.

## 5. FRIDAY için sorumluluk matrisi ve çıktı

Yukarıdaki yetki sınırın aşağıdaki bütün rollerde geçerlidir. Birincil sorumlu dışında her inceleme, en az bir üst ve alt tüketiciyi de kapsar.

| Rol | Denetlenen sınır | Başlangıç dosyaları |
|---|---|---|
|R-01|Dünya, sensör ve kalibrasyon|[scripts/world_setup.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/world_setup.py) · [scripts/sensors.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/sensors.py) · [scripts/rig.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/rig.py) · [scripts/inertial.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/inertial.py)|
|R-02|Algı, maske, BEV ve zaman telafisi|[src/mask_link.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/mask_link.py) · [src/surround.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/surround.py) · [scripts/trajectory_tracker.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/trajectory_tracker.py)|
|R-03|GRU, artık ve dünya|[src/astra_policy.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/astra_policy.py) · [src/future_world.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/future_world.py)|
|R-04|Semantik ve çatışma|[src/intent_json.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/intent_json.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)|
|R-05|Damıtma, üretim ve havuz|[src/generation.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/generation.py) · [scripts/astra_flow.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_flow.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)|
|R-06|Risk, seçim ve yönlendirme|[src/options_head.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/options_head.py) · [src/scoring.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/scoring.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py)|
|R-07|Fizik, yetki ve VCU|[src/guardian.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/guardian.py) · [src/writer.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/writer.py) · [scripts/m15_bridge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/m15_bridge.py)|
|R-08|Asenkronluk, kartlar ve yaş|[scripts/continuous_runtime.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/continuous_runtime.py) · [scripts/async_pipeline.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/async_pipeline.py)|
|R-09|Matematik ve yükleme|[src/frozen.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/frozen.py) · [src/vcu.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/vcu.py) · [src/dynamics.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/dynamics.py)|
|R-10|Nedensellik ve gizli baypas|[scripts/source_audit.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/source_audit.py) · [scripts/replay_keyframes.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/replay_keyframes.py)|
|R-11|Hakem, kıyas, veri ve istatistik|[scripts/event_judge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/event_judge.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py) · [scripts/eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py)|
|R-12|Git, devam ve tez izi|[scripts/verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) · [scripts/run_antigravity.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/run_antigravity.py) · [sync_pack/traceability_matrix.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/sync_pack/traceability_matrix.csv)|

Tur 1 için kesin rapor yolların aşağıdadır. Ayrıntılı rapor şablonu aynı dizindeki yönergededir. Sadece kendi dizinine yaz. Kanıtsız P0/P1, alıntısız PASS veya boş pencereye sıfır yazma. Gerçek kimlik kullanma.

- `aethra/FRIDAY/reports/tur1_kor_denetim.md` · Kör
- `aethra/FRIDAY/reports/tur1_birlesik_denetim.md` · Birleşik
- `aethra/FRIDAY/reports/tur1_onarim.md` · Onarım
- `aethra/FRIDAY/reports/tur1_peer_check.md` · Peer-Check
- `aethra/FRIDAY/reports/tur1_final_oy.md` · Final oyu
