# τDRIVE · V4-aethra

CARLA 0.9.15 üzerinde **haritasız otonom sürüş** araştırması. Öğrenilmiş planlayıcılar aday yollar üretir, öğrenilmiş bir seçici aralarından seçer, bağımsız bir güvenlik katmanı uygun olmayan planı reddeder. Yüksek lisans tezi kapsamında geliştiriliyor.

> **Durum: NO-GO.** Sistem uçtan uca çalışıyor, ancak kabul ölçütleri henüz karşılanmadı. Açık sorunlar [DURUM.md](DURUM.md) dosyasında tutuluyor.

## İçindekiler

- [Öne çıkanlar](#öne-çıkanlar)
- [Mimari](#mimari)
- [Güncel sonuçlar](#güncel-sonuçlar)
- [Gereksinimler](#gereksinimler)
- [Kurulum ve doğrulama](#kurulum-ve-doğrulama)
- [Sürüş çalıştırma](#sürüş-çalıştırma)
- [Depo yapısı](#depo-yapısı)
- [Belgeler](#belgeler)
- [Dallar ve lisans](#dallar-ve-lisans)

## Öne çıkanlar

- **Haritasız sürüş.** Sürüş sırasında HD harita, LiDAR veya trafik ışığı API'si kullanılmaz. Girdiler altı kamera, radar, GNSS/IMU, ego durumu ve seyrek yön bilgisidir. Hız ve konum gibi ego ölçümleri simülatörden okunur.
- **Öğrenilmiş karar.** Yolu elle yazılmış bir kural değil, M11 seçicisi (GRU ve CVaR-PPO) belirler.
- **Bağımsız güvenlik.** M13 planı veto edebilir. Acil fren, algılandığı karede 0,95 ham fren ister.
- **Tek yazıcı.** Araca komut gönderen tek bileşen M15'tir. Her komut kaydedilir ve geri okunur.
- **Ayrık hakem.** Harita ve simülatör gerçeği yalnız değerlendirme için kullanılır.

## Mimari

```mermaid
flowchart LR
    S["Sensörler<br/>6 kamera · radar · GNSS/IMU"] --> A["Algı<br/>takip · derinlik · maske · BEV"]
    S --> V["M03 · VLM<br/>sahne yorumu"]
    S --> F["M07 · Flow<br/>6 aday"]
    S --> D["M08 · DiT<br/>6 aday"]
    A --> G["Geo<br/>6 aday"]
    V --> G
    A --> W["M26 · Dünya modeli<br/>aday başına risk"]
    F --> W
    D --> W
    G --> W
    W --> P["M11 · Seçici<br/>GRU + CVaR-PPO"]
    P --> R["M12 · Sınırlı düzeltme"]
    R --> C["M13 · Güvenlik vetosu"]
    C --> T["M14 · Takip"]
    T --> X["M22 · Yetki"]
    X --> Y["M15 · Tek yazıcı"]
    Y --> E["Araç"]
```

Sistem iki hızda çalışır. Yavaş hat her anahtar karede algıyı ve planı üretir. Hızlı hat 50 ms'de bir son geçerli planı izler, tehlikeyi denetler ve komutu yazar. Bayat plan uygulanmaz. Geçerli plan yoksa araç kontrollü olarak durdurulur.

| Bileşen | Kullanılan model veya yöntem |
|---|---|
| M07 · Flow | Qwen-Drive-1.0-4B |
| M03 · VLM ve M08 · DiT | ReCogDrive 2B (InternVL tabanlı) ve difüzyon planlayıcısı |
| Algı | RT-DETR, SSDLite, Grounding DINO, SAM 2, Depth Anything V2 |
| M11 · Seçici | GRU belleği, CVaR-PPO ve küçük uyarlama katmanı |
| M14 · Takip | Boyuna QP ve yanal model öngörülü denetim |

Ağlar BF16/FP16, seçici ve sayısal denetim FP32/FP64 çalışır. Kuantizasyon yoktur. 68 düğümün tamamı [mimari atlasında](docs/research/current_phase/v4_onay/README.md), canlı bağlantı durumları [modül denetiminde](docs/audit/FULL_MODULE_AUDIT.md) yer alır.

## Güncel sonuçlar

31 Aralık 2026, `general-medium-52` senaryosu, 600 adımlık (30 saniye) dört sürüş, dinamik aktör yok:

| Ölçüm | Sonuç | Hedef |
|---|---|---|
| Kayıtlı temas | 0 | 0 |
| Ortalama hız | 7,3–22,3 km/sa | Koşul izin verdiğinde 50 km/sa |
| Tepe hız | 26,6–51,8 km/sa | 50 km/sa |
| Hızlı hat P95 | 15,4–16,0 ms | ≤ 25 ms |
| Sıcak gerçek zaman oranı | 0,51–0,52 | ≥ 0,50 |

Bu sayılar tek bir kısa senaryodan gelir. Genel başarı, başka sistemlere üstünlük veya gerçek araç güvenliği kanıtı değildir.

**Başlıca açık konular**

- Seçilen planlar virajı yeterince dönmüyor, bu yüzden güvenlik katmanı aracı sık sık durduruyor.
- M29, M32, M33, M34, M37 ve GTRS henüz canlı yola bağlı değil.
- Dinamik aktörler, tam rotalar ve karşılaştırma kampanyası henüz çalıştırılmadı.

## Gereksinimler

- Linux ve CARLA 0.9.15
- İki NVIDIA RTX A5000 (kart başına 24 GB). Başka donanımda sınanmadı.
- Yerel model ağırlıkları, Python ortamları ve NAVSIM/OpenScene verisi

Depo yalnız kodu, yapılandırmayı ve kanıt kayıtlarını içerir. **Klonlamak tek başına sistemi çalıştırmaya yetmez.** Ağırlıklar, lisanslı veriler ve CARLA ayrıca sağlanmalıdır. Beklenen yerel dizinler [çalışma kılavuzunda](ASTRA_RUNBOOK.md) listelenir.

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
| [aerthra_governance_reports](aerthra_governance_reports/README.md) | Tarih sırasıyla ara raporlar |
| [docs](docs/README.md) | Mimari, araştırma ve proje geçmişi |
| [Denetim](Denetim/README.md) · [aethra](aethra/README.md) | Bağımsız denetim ve bekleyen AETHRA yönergeleri |
| [sync_pack](sync_pack/README.md) | Tez aktarım kaynakları |

## Belgeler

- [Güncel durum ve açık işler](DURUM.md)
- [Çalışma kılavuzu](ASTRA_RUNBOOK.md)
- [Karşılaştırma ölçütleri](docs/KARSILASTIRMA_METRIKLERI.md)
- [Karar kronolojisi](docs/gecmis/06_KARAR_KRONOLOJISI.md)

## Dallar ve lisans

Güncel geliştirme [`V4_aethra`](https://github.com/furkanhanilci/tdrive/tree/V4_aethra) dalında sürer. `main` önceki sürümü korur.

Depoda henüz bir lisans dosyası yok. Kullanılan modeller, veri kümeleri ve CARLA kendi lisanslarına tabidir.
