# τDRIVE · V4-AETHRA

CARLA 0.9.15 üzerinde **haritasız otonom sürüş** araştırması. Üç farklı üretici aday yollar önerir, öğrenilmiş bir seçici aralarından seçer, bağımsız bir güvenlik katmanı uygun olmayan planı reddeder. Yüksek lisans tezi kapsamında geliştiriliyor.

> **Durum: NO-GO.** Sistem uçtan uca çalışıyor, ancak kabul ölçütleri henüz karşılanmadı. Güncel durumun tek kaynağı [DURUM.md](DURUM.md) dosyasıdır.

[Araştırma](#araştırma-sorusu) · [Mimari](#mimari) · [Sonuçlar](#güncel-sonuçlar) · [Değerlendirme](#değerlendirme-planı) · [Kurulum](#kurulum-ve-doğrulama) · [Depo](#depo-yapısı) · [Kaynaklar](#kaynaklar)

## Araştırma sorusu

**Aynı algı girdisinde birden çok yol üreticisi, öğrenilmiş risk duyarlı seçim ve fiziksel veto birlikte kullanıldığında hangi bileşen gerçekten fayda sağlar?**

Uçtan uca sürüş sistemleri çoğu zaman yalnız toplam skorla değerlendirilir. Bir modülün belleğe yüklenmesi, onun kararı değiştirdiğini göstermez. Bu çalışma her modül için üç şeyi ayrı ölçer: çıktı üretti mi, seçimi değiştirdi mi, aracın hareketini değiştirdi mi.

| | Sınanacak varsayım | Durum |
|---|---|---|
| H1 | Flow, DiT ve geometrik adayların ortak havuzu tek üreticiden daha iyi aday içerir | Sınanmadı |
| H2 | Öğrenilmiş seçim (M11), aynı havuzda kural tabanlı referanslardan daha iyi ilerleme ve risk dengesi kurar | Sınanmadı |
| H3 | Aday koşullu dünya modeli (M26) riskli seçimleri azaltır | Yalnız çevrimdışı karar değişimi görüldü |
| H4 | VLM yorumu ve çapraz doğrulama (M03, M06) etkileşimli sahnelerde kararı iyileştirir | Bugünkü bağlantıyla sınırlı sınanabilir: sonuç yalnız iki Geo adayına ulaşıyor |
| H5 | Bağımsız veto, öğrenilmiş kararı değiştirmeden güvensiz planları durdurur | Kısa sürüşlerde çalıştı, genel kanıt yok |

**Özgün yön.** Tek tek parçalar literatürden gelir. Sınanan katkı bunların birleşimidir: üç üreticinin öğrenilmiş tek seçicide buluşması, vetodan sonra yeni kural yerine aynı durumdan yeniden seçim yapılması ve her kararın araca giden komuta kadar izlenmesi. Üstünlük henüz iddia edilmiyor.

**Şu an gösterilen:** uçtan uca kapalı çevrim çalışma, tek yazıcı ve geri okuma, bayat planın atılması, kısa sürüşlerde temassızlık.
**Gösterilmeyen:** başka sistemlere üstünlük, tam rota başarısı, dinamik trafikte güvenlik, ışıklı kavşak, yeni haritalara genelleme, gerçek araç.

## Mimari

```mermaid
flowchart TB
    subgraph IN["Girdi"]
        CAM["6 RGB kamera"]; RADR["Ön radar"]; EGO["Ego · GNSS/IMU"]; NAV["Seyrek yön"]
        M00["M00 sağlık · M01 kalibrasyon<br/>M16 zaman · M23 hareket telafisi"]
    end
    subgraph SLOW["Yavaş hat · eşzamansız"]
        PER["M02 algı<br/>RT-DETR · SSDLite · DINO · SAM 2 · derinlik"]
        TRK["MOT · Mask-ID"]; BEV["BEV"]; OCC["M31 örtülme · M30 gelecekler"]
        M03["M03 VLM · M04 iddialar"]; M05["M05 beş ufuk"]; M06["M06 çapraz doğrulama"]
        M32["M32 kalibrasyon"]; M33["M33 dağılım dışı"]; M34["M34 toparlanma"]
        M24["M24 üst politika · M35 yönlendirme"]
        M07["M07 Flow · 6"]; M08["M08 DiT · 6"]; GEO["Geo · 6"]
        M09["M09 havuz · M25 ön eleme"]; M26["M26 dünya modeli"]; GTRS["GTRS"]
        M10["M10 özellikler"]; M11["M11 GRU + CVaR-PPO<br/>tek yol seçicisi"]; M12["M12 sınırlı artık"]
        M13["M13 Guardian vetosu"]
    end
    subgraph FAST["CONTROL · 20 Hz · CPU"]
        FOL["Onaylı plan · yeniden denetim"]; M27["M27 zaman profili"]
        LAT["M14-A yanal<br/>örneklemeli"]; LON["M14-B boyuna<br/>MPC · QP"]
        JOINT["M14-C ortak zarf"]; M29["M29 tanılama"]; VCU["M28 Ackermann VCU"]
        BRK["BRK 0,95"]; MRC["MRC denetimli duruş"]
    end
    subgraph AUTH["Yetki ve yürütme"]
        RTR["Komut yönlendiricisi"]; M22["M22 yetki · 50 ms"]; M15["M15 tek yazıcı"]
    end
    CAR["CARLA aracı"]
    subgraph EV["Değerlendirme · sürüşe kanalı yok"]
        LOG["M17 iz"]; GT["Yalıtılmış hakem · harita"]; ANA["M18 tekrar · M19 ölçüm"]; M37["M37 Pareto"]
    end
    CAM & RADR & EGO & NAV --> M00
    M00 --> PER & M03 & M07 & M08 & FOL
    PER --> TRK --> BEV & M05
    TRK --> OCC --> M06
    M03 --> M06
    M05 --> M06
    M06 -->|yalnız iki fren adayı| GEO
    TRK --> M10
    M24 -->|aile güveni| M11
    M07 & M08 & GEO --> M09 --> M26 --> M10
    BEV --> M10 --> M11 --> M12 --> M13
    M13 -.->|ret: aynı durumdan yeniden seç| M11
    M13 -->|kabul edilen plan| FOL --> M27 --> LAT & LON --> JOINT --> VCU --> RTR --> M22 --> M15 --> CAR
    M13 -->|kabul yok| MRC
    FOL -->|tehdit| BRK --> RTR
    FOL -->|geçerli plan yok| MRC --> RTR
    CAR -->|geri okuma| M15
    CAR --> EGO
    M32 -.-> M06
    M33 -.-> M13
    M34 -.-> M24
    GTRS -.-> M10
    M29 -.-> JOINT
    M15 --> LOG --> ANA
    GT --> ANA -.-> M37
    classDef on fill:#d7efe0,stroke:#2b7a4b,color:#12301f
    classDef part fill:#fdeec4,stroke:#a87a10,color:#3d2c05
    classDef off fill:#f3f3f3,stroke:#999,color:#555,stroke-dasharray:5 4
    classDef eval fill:#dfe8f7,stroke:#476a9e,color:#1b2b45
    class CAM,RADR,EGO,M00,PER,BEV,M03,M05,M07,M08,GEO,M09,M26,M10,M11,M12,M13,FOL,M27,LON,VCU,BRK,RTR,M22,M15,CAR on
    class NAV,TRK,OCC,M06,M24,LAT,JOINT,MRC part
    class M32,M33,M34,GTRS,M29,M37 off
    class LOG,GT,ANA eval
```

**Yeşil** canlı yolda etkin · **sarı** kısmi · **kesikli gri** hedef mimaride var, henüz bağlı değil · **mavi** yalnız değerlendirme.

Yavaş hat her anahtar karede algıyı ve planı üretir. Hızlı hat 50 ms'de bir son geçerli planı izler, tehlikeyi denetler ve komutu yazar.

**Değişmeyen sınırlar**

- Sürüşte HD harita, LiDAR veya trafik ışığı API'si yoktur. Ego hızı ve konumu simülatörden okunur.
- Yolu yalnız M11 seçer. Yedek kural tabanlı sürücü yoktur. Geçerli plan yoksa araç yalnız durabilir (MRC).
- Tehlikede 0,95 ham fren aynı karede uygulanır ve yumuşatılmaz (BRK).
- Araca yalnız M15 yazar. Kazançlar doğrulanmadan simülasyon ilerlemez.
- **Tasarım farkı:** yanal NMPC, ufuk boyunca ortak zarf, M29 ve M06'nın seçiciye bağlantısı hedef tasarımda var, canlı yolda yok. Ayrıntı: [Rapor 09](aethra_governance_reports/09_2027-01-01_kontrol_ve_m06.md).
- Ağlar BF16/FP16, seçici ve sayısal denetim FP32/FP64 çalışır. Kuantizasyon yoktur. VLM sayısını iki karttaki eşzamanlı tepe bellek sınırlar, bugün bir genel VLM (M03) bağlıdır.

| Bileşen | Model veya yöntem |
|---|---|
| M07 · Flow | Qwen-Drive-1.0-4B |
| M03 · VLM ve M08 · DiT | ReCogDrive 2B (InternVL tabanlı) ve difüzyon planlayıcısı |
| Algı | RT-DETR, SSDLite, Grounding DINO, SAM 2, Depth Anything V2 |
| M11 · Seçici | GRU belleği, CVaR-PPO, 655 parametreli uyarlama katmanı |
| M14 · Takip | Boyuna MPC (CasADi + DAQP, 20 adım) ve örneklemeli yanal denetim |
| M28 · Araç arayüzü | CARLA Ackermann denetleyicisi (VCU) |

### 68 düğümün durumu

40 etkin, 14 kısmi, 6 eksik, 8 yalnız ölçüm. **Etkin**, canlı yolda çalışıyor demektir. Faydası kanıtlandı demek değildir. Durumlar 1 Ocak 2027'de canlı koddan okundu.

<details>
<summary>Tabloyu aç</summary>

| Katman | Düğüm | İşlev | Durum | Not |
|---|---|---|---|---|
| Girdi | CAR | CARLA · MKZ 2020 | Etkin | Lincoln MKZ 2020, 20 Hz |
| Girdi | RGB | Altı RGB kamera | Etkin | Altı kamera |
| Girdi | RAD | Ön radar | Etkin | Yalnız ön radar |
| Girdi | EGO | Ego telemetrisi | Etkin | Simülatörden okunur |
| Girdi | NAV | Kaba navigasyon | Kısmi | Seyrek yön noktası. Kavşak seçimi sınanmadı |
| Girdi | M00 | Girdi ve sağlık | Etkin | Donmuş ve eksik kare denetimi |
| Girdi | M01 | Koordinat dönüşümü | Etkin | Altı kamera dış dönüşümü |
| Girdi | M16 | Zaman ve IPC | Etkin | Kare ve nesil eşleşmesi |
| Girdi | M23 | Hareket telafisi | Etkin | Plan ve izler ego hareketiyle taşınır |
| Görsel algı | M02 | Görsel kanıt | Etkin | Ayrı algı süreci |
| Görsel algı | DET | RT-DETR | Etkin |  |
| Görsel algı | SSD | SSDLite320 | Etkin | Üç ölçek |
| Görsel algı | TXT | Açık sözlük | Etkin | Grounding DINO |
| Görsel algı | SAM | SAM 2 segmentasyonu | Etkin |  |
| Görsel algı | DEP | Metrik derinlik | Etkin | Depth Anything V2 |
| Görsel algı | FUS | Radar ve derinlik | Kısmi | Radar ölçeği yalnız ön görüntüde |
| Görsel algı | MOT | Sınıf tutarlı izler | Etkin |  |
| Görsel algı | MID | Maske ve iz kimliği | Kısmi | Kameralar arası kimlik devri kanıtlanmadı |
| Sahne | PAIR | Çift kamera füzyonu | Kısmi | Örtüşme var, stereo kestirim yok |
| Sahne | BEV | Çevresel BEV | Etkin | 400×400 hücre, aday desteği |
| Sahne | M31 | Görüş ve örtülme | Kısmi | Radar gölgesi. Tam 3B görünürlük yok |
| Sahne | ROAD | Yol ve kavşak | Kısmi | Çizgi koridoru. Kavşak kanıtı yok |
| Sahne | LAMP | Uzak ışık ve çizgi | Kısmi | Çalışıyor, canlı ışık senaryosu yok |
| Sahne | M30 | Çoklu aktör geleceği | Kısmi | Komşu gelecekleri M26 içinde. Yaya çıkışı eksik |
| Sahne | SCN | Sahne anlık kaydı | Etkin |  |
| Anlam ve üst politika | M03 | Asenkron VLM | Etkin | InternVL. Aktörsüz sahnede etkisi ölçülemedi |
| Anlam ve üst politika | M04 | İddia kaydı | Kısmi | Şema denetimi var, iddia geçmişi yok |
| Anlam ve üst politika | M05 | Beş ufuklu damıtma | Etkin | Beş ufuk |
| Anlam ve üst politika | M32 | Güven kalibrasyonu | Eksik |  |
| Anlam ve üst politika | M33 | Dağılım dışı girdi | Eksik |  |
| Anlam ve üst politika | M06 | Epistemik doğrulama | Kısmi | Sonucu yalnız iki Geo adayının frenini değiştirir. M10, M11, M24 ve M26 bağlantıları eksik |
| Anlam ve üst politika | M34 | Toparlanma | Eksik |  |
| Anlam ve üst politika | M24 | Üst RL politikası | Kısmi | Üç seçenekli taklit başlığı, öğrenilmiş sonlanma yok |
| Anlam ve üst politika | M35 | Uzman yönlendirme | Kısmi | Güven değeri neredeyse sabit |
| Üretim ve seçim | M07 | Qwen-Drive Flow | Etkin | 6 aday |
| Üretim ve seçim | M08 | ReCogDrive DiT | Etkin | 6 aday |
| Üretim ve seçim | GEO | Geometrik üretici | Etkin | 6 aday |
| Üretim ve seçim | M09 | Birleşik havuz | Etkin | 18 aday. İki devamlı dal açık |
| Üretim ve seçim | M25 | Ön doğrulama | Etkin | İlk dört noktada koridor |
| Üretim ve seçim | M26 | Öğrenilmiş dünya | Etkin | Aday başına risk |
| Üretim ve seçim | GTRS | Öğretmen skorları | Eksik |  |
| Üretim ve seçim | M10 | Aday özellikleri | Etkin | 18×10 özellik |
| Üretim ve seçim | M11 | GRU · CVaR-PPO | Etkin | Tek yol seçicisi |
| Üretim ve seçim | M12 | Sınırlı artık | Etkin | Sekiz kanal, en çok 0,4 m |
| Güvenlik ve takip | M29 | Çevrimiçi tanılama | Eksik | Çevrimiçi lastik ve kütle kestirimi yok |
| Güvenlik ve takip | M27 | Zaman profili | Etkin | Seçilen yolun zamanları |
| Güvenlik ve takip | M13 | Guardian · ön kontrol | Etkin | Veto ve yeniden seçim |
| Güvenlik ve takip | M14 | Takip kolları | Etkin |  |
| Güvenlik ve takip | LAT | M14-A · yanal | Kısmi | 23 direksiyon adayı, 24 adımlık dinamik model. TUM tabanlı NMPC değil |
| Güvenlik ve takip | LON | M14-B · boyuna | Etkin | Boyuna QP |
| Güvenlik ve takip | JOINT | M14-C · ortak zarf | Kısmi | Yanal ivme yalnız ilk adımdan, sınır bütün boyuna ufka |
| Güvenlik ve takip | M28 | Aktüatör dönüşümü | Etkin | Ackermann VCU. Ters pedal haritasının yerini alan onaylı karar |
| Güvenlik ve takip | CHECK | M13 · çıkış kontrolü | Etkin |  |
| Yetki ve yürütme | BRK | Bağımsız fren | Etkin | 0,95 ham fren |
| Yetki ve yürütme | RTR | Komut yönlendiricisi | Etkin |  |
| Yetki ve yürütme | M22 | Son yetki | Etkin | 50 ms geçerlilik |
| Yetki ve yürütme | M15 | Tek yazıcı | Etkin | Geri okumalı |
| Yetki ve yürütme | HW | İki GPU ve CPU | Etkin | 2 × RTX A5000 |
| Yetki ve yürütme | M17 | Karar ve aday izi | Etkin |  |
| Değerlendirme | M36 | Senaryo üretimi | Ölçüm | 1.920 dondurulmuş tarif |
| Değerlendirme | M20 | Eşli rakipler | Ölçüm | RB-1 ve RB-2 kodu var, kampanya yok |
| Değerlendirme | GT | Yalıtılmış hakem | Ölçüm | Sürüşe kanalı yok |
| Değerlendirme | M18 | Replay ve XAI | Ölçüm | Karşı-olgu tekrarı. XAI doğruluğu ölçülmedi |
| Değerlendirme | M19 | Ölçüm | Ölçüm | Tam rota tabloları henüz yok |
| Değerlendirme | M21 | Damıtma ve veri | Ölçüm | Çevrimdışı |
| Değerlendirme | M37 | Pareto seçimi | Eksik | Yalnız değerlendirme aracı olacak |
| Değerlendirme | M38 | Regresyon | Ölçüm |  |
| Değerlendirme | SPEC | Deney protokolü | Ölçüm |  |

</details>

Düğümlerin bağlantıları [mimari dosyasında](docs/research/current_phase/v4_onay/README.md), sürüm öncesi inceleme [modül denetiminde](docs/audit/FULL_MODULE_AUDIT.md) bulunur.

## Güncel sonuçlar

31 Aralık 2026, sürüş kodu `dc98c2c`, `general-medium-52`, 600 adımlık (30 saniye) dört sürüş, dinamik aktör yok:

| Ölçüm | Sonuç | Hedef |
|---|---|---|
| Kayıtlı temas | 0 | 0 |
| Ortalama hız | 7,3–22,3 km/sa | Koşul izin verdiğinde 50 km/sa |
| Tepe hız | 26,6–51,8 km/sa | 50 km/sa |
| Hızlı hat P95 | 15,4–16,0 ms | ≤ 25 ms |
| Sıcak gerçek zaman oranı | 0,51–0,52 | ≥ 0,50 |

Bu senaryo geliştirme sırasında tekrar tekrar kullanıldı. Sonuçlar bağımsız test veya genel başarı kanıtı değildir.

**Başlıca açık konular:** virajda şeritten çıkan planlar yüzünden sık duruş, bağlı olmayan modüller, dinamik aktörlü ve tam rotalı sürüşlerin henüz yapılmamış olması.

## Değerlendirme planı

Hiçbir karşılaştırma kampanyası henüz çalıştırılmadı. Nihai kapsam ayrıca kararlaştırılacak.

| Kol | Değişen |
|---|---|
| `full` | Tam sistem |
| `no_m26` · `no_bev` | Dünya modeli · BEV aday desteği |
| `no_gru` · `no_m24` · `no_m35` · `no_m24_m35` | Seçici belleği · üst politika · yönlendirme · ikisi birden |
| `no_m03` · `no_m06` | VLM · çapraz doğrulama |
| `rb1` · `rb2` | Ayrıcalıklı harita destekli referans · haritasız geometrik referans |

**Ana karşılaştırma:** 42 rota × 11 kol = **462 sürüş**, yaklaşık 34,9 simülasyon saati.

| Düzey | İçerik |
|---|---|
| L0 | Statik analiz, matematik ve regresyon testleri |
| L1 | İzole model ve bileşen ölçümleri |
| L2 | Kayıtlı sensörle açık çevrim tekrar |
| L3 | Karşı-olgusal karar ve modül etkisi |
| L4 | Reaktif olmayan simülasyon |
| L5 | Fizik, kontrol ve kısa kapalı çevrim |
| L6 | Tam sistem, reaktif kapalı çevrim ve dayanıklılık |

- **VLM havuzu:** InternVL 2B, Qwen3-VL 2B ve 4B, Gemma 4 E2B ve E4B. Cosmos-Reason2-2B en sona bırakıldı. Her model tek başına, BF16 ve aynı sahnelerle ölçülecek.
- **İstatistik:** rota düzeyinde eşli fark, %95 güven aralığı, 10.000 blok bootstrap (tohum 307), ikili sonuçta McNemar, Holm düzeltmesi.
- **Veri ayrımı:** [scenarios_manifest.json](scenarios_manifest.json) içindeki 1.920 senaryo dondurulmuştur (SHA-256 `f5f7796b…`). Bunlar eğitimde veya ayarda kullanılmaz. Town01, 02, 06 ve 07 saklı haritalardır.
- **Ek eğitim verisi:** M11 yanındaki küçük katman için manifest dışındaki Town12 (eğitim) ve Town15 (doğrulama) yolları denendi. [İlk iki deneme](aethra_governance_reports/10_2027-01-01_m11_carla_egitimi.md) ölçütleri geçmedi, sisteme girmedi. Bu veriden bir katman girerse dış karşılaştırmalarda açıkça belirtilecek.

Ölçütlerin tamamı [ölçüm planında](docs/KARSILASTIRMA_METRIKLERI.md), süre hesabı [ayrı belgede](reports/pre_antigravity/KARSILASTIRMA_SURESI.md).

## Gereksinimler

- Linux ve CARLA 0.9.15
- İki NVIDIA RTX A5000 (kart başına 24.564 MiB). Son sürüşlerde CARLA dahil kart tepesi: GPU0 17226 MiB, GPU1 17483 MiB. Başka donanımda sınanmadı.
- Yerel model ağırlıkları, Python ortamları ve NAVSIM/OpenScene verisi

**Klonlamak tek başına sistemi çalıştırmaya yetmez.** Ağırlıklar, lisanslı veriler ve CARLA ayrıca sağlanmalıdır. Model sürümleri [models.csv](manifests/models.csv), dosya özetleri [astra_models.sha256](manifests/astra_models.sha256), beklenen dizinler [çalışma kılavuzunda](ASTRA_RUNBOOK.md) yer alır.

## Kurulum ve doğrulama

```bash
git clone -b V4_aethra https://github.com/furkanhanilci/tdrive.git
cd tdrive
source scripts/env        # Python ve CARLA konumlarını yerel yapılandırmadan okur
```

Testler GPU veya simülatör gerektirmez, ancak yerel ortam ve ağırlıkları kullanır:

```bash
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest -q -p no:cacheprovider tests   # güncel testler
CUDA_VISIBLE_DEVICES='' "$PY" scripts/benchmark_tests.py               # karşılaştırma araçları
bash scripts/legacy_tests                                              # eski testler, sıralı
python3 scripts/preflight.py HEAD                                      # sızıntı ve dosya denetimi
```

## Sürüş çalıştırma

Simülatörü ayrı bir terminalde başlatın:

```bash
bash scripts/world
```

Ardından 100 adımlık kapı sınamasını çalıştırın. Çalışma ağacı temiz olmalıdır:

```bash
source scripts/env
SIM=$(pgrep -f 'CarlaUE4-Linux-Shipping.*carla-rpc-port=28940' | head -1)
"$CPY" scripts/run_antigravity.py --pipeline --world "$SIM" --out <çıktı-dizini> --ticks 100 --arms full
```

Çıktıyı depo dışında, yeni bir dizine yazın.

## Depo yapısı

| Klasör veya dosya | İçerik |
|---|---|
| [src](src/README.md) | Algı, planlama, seçim, güvenlik ve denetim çekirdeği |
| [scripts](scripts/README.md) | Sürüş, işçi süreçleri, ölçüm ve doğrulama betikleri |
| [tests](tests) · [validation](validation/README.md) | Güncel testler ve dondurulmuş regresyon paketi |
| [configs](configs) · [manifests](manifests) | Yapılandırma ve bütünlük özetleri |
| [scenarios_manifest.json](scenarios_manifest.json) | 1.920 dondurulmuş karşılaştırma senaryosu |
| [reports](reports/README.md) | Ölçümler ve karşılaştırma kayıtları |
| [thesis_plan](thesis_plan/README.md) | Tezin adım adım planı |
| [aethra_governance_reports](aethra_governance_reports/README.md) | Tarih sırasıyla ara raporlar |
| [docs](docs/README.md) | Mimari, araştırma ve proje geçmişi |
| [Denetim](Denetim/README.md) · [aethra](aethra/README.md) | Bağımsız denetim ve bekleyen AETHRA yönergeleri |
| [sync_pack](sync_pack/README.md) | Tez aktarım kaynakları |

## Belgeler

- [Güncel durum ve açık işler](DURUM.md)
- [Çalışma kılavuzu](ASTRA_RUNBOOK.md)
- [Karşılaştırma ölçütleri](docs/KARSILASTIRMA_METRIKLERI.md)
- [Karar kronolojisi](docs/gecmis/06_KARAR_KRONOLOJISI.md)

## Dallar

| Dal | Rol |
|---|---|
| [`V4_aethra`](https://github.com/furkanhanilci/tdrive/tree/V4_aethra) | Etkin geliştirme |
| `main` | Önceki sürüm, değiştirilmiyor |

Eski kayıtlarda geçen "V4-Astra" bu mimarinin önceki adıdır. Tarihsel belgeler ve "tek dal `main`" ifadesi yazıldıkları günü yansıtır. V4-AETHRA adı, `aethra/` altında bekleyen denetim kampanyasının başladığı anlamına gelmez.

## Kaynaklar

- **Planlayıcılar:** [ReCogDrive](https://arxiv.org/abs/2506.08052) · [Qwen-Drive-1.0](https://arxiv.org/abs/2609.00111)
- **Dünya modeli ve puanlama:** [WoTE](https://arxiv.org/abs/2504.01941) · [GTRS](https://github.com/NVlabs/GTRS)
- **Algı:** [RT-DETR](https://arxiv.org/abs/2304.08069) · [SAM 2](https://github.com/facebookresearch/sam2) · [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2)
- **Değerlendirme:** [Bench2Drive](https://arxiv.org/abs/2406.03877) · [NAVSIM](https://github.com/autonomousvision/navsim) · [CARLA Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/)

Tam liste: [references.bib](docs/audit/references.bib).

## Atıf ve lisans

Tez yayımlanana kadar depoya commit kimliğiyle atıf verin:

```bibtex
@misc{tdrive_v4_aethra,
  title  = {tauDRIVE V4-AETHRA: Map-Free Driving with Learned Selection and Physical Veto},
  author = {Hanilci, Furkan},
  year   = {2027},
  note   = {Master's thesis project, commit <sha>},
  url    = {https://github.com/furkanhanilci/tdrive}
}
```

Depoda henüz bir lisans dosyası yok, bu yüzden yeniden kullanım izni verilmiş sayılmaz. Modeller, veri kümeleri ve CARLA kendi lisanslarına tabidir.
