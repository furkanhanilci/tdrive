# τDRIVE · V4-Astra

**Sürekli çalışma dalı · NO-GO** · [18 soru](reports/pre_antigravity/OPEN_QUESTIONS_RESOLUTION.md) · [Öz denetim](reports/pre_antigravity/SELF_AUDIT_AND_DISCOVERIES.md) · [Ölçüm kılavuzu](reports/pre_antigravity/CONTINUOUS.md) · [Deney envanteri](reports/pre_antigravity/checks/branch_map.csv)

## Antigravity öncesi doğrulama · 30 Aralık 2026

[100 adımlık doğrulama](reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [Zaman ve bellek](reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md) · [İstatistik protokolü](reports/pre_antigravity/LOW_BUDGET_EVAL_METHODOLOGY.md) · [Komutlar ve R1–R7 devir kaydı](reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json)

Son kayıt 100/100 yetkili komut, 10,485 m, 21,66 km/sa tepe, 14,645 ms hızlı hat P95 ve 0,534 sıcak RTF içeriyor. Üç ham ivme ihlali ve yalnız dört karelik 20 km/sa üzeri sürüş nedeniyle kabul açık. Aşağıdaki tarihsel sürüm notları kendi ölçüm dönemlerini anlatır.

[Denetim](docs/audit/FULL_MODULE_AUDIT.md) · [Deney sonuçları](reports/astra/STATUS.md) · [Mimari atlası](docs/research/current_phase/v4_onay/README.md) · [Çalıştırma](ASTRA_RUNBOOK.md) · [Kabul kaydı](records/qualification.json)

CARLA üzerinde altı RGB kamera, radar ve araç telemetrisi ile öğrenilmiş yörünge üretimi, risk duyarlı seçim ve bağımsız komut denetimi araştırması. **Geliştirme sürümü.** Sürüm dondurulmadı. Fiziksel araç kullanımı için doğrulanmadı.

## Ölçülen kapsam

| Deney | Sonuç | Kanıt |
|---|---|---|
| Town04 · 107 · kuyruk · 42,74 km/sa | 581 → 582, bir karar ve geri okuma | [Müdahale](reports/astra/live19/intervention.json) |
| Gerçekleşen ivme ve jerk | 2,863 → 2,700 m/s², −3,269 m/s³ | [Hazırlık dahil](reports/astra/live19.approach.csv) |
| GPU 0 / GPU 1 | 16.769 / 18.641 MiB örneklenen tepe | [81 eşzamanlı örnek](reports/astra/live19/gpu.csv) |
| M11 başından gönderime | 24,69 ms, tek ölçüm | [İşçi profili](reports/astra/live19/timing.csv) |
| Dünya modeli | 18.527 doğrulama penceresi, ADE 0,780 → 0,742 m | [NAVSIM mini](reports/astra/world_fit.json) |
| Ön araçta fren bırakma | 114,69 m/s³ tepe, kabul açık | [Fizik tekrarları](reports/astra/physics.csv) |

**Kabul açık.** [Oturum ayrımı](docs/research/emergent_research/session_split.md) sonrasında iki müdahale tekrarlandı. Son [karşı olguda](reports/astra/live19/audit.json) M26 tahmininin çıkarılması komutu 0,050715 değiştirdi. Otomatik viteste 4,617 m/s² ivme ihlali sürüyor. Sürekli 20 Hz, kapalı çevrim üstünlüğü ve sıfır pasif modül kanıtlanmadı.

## Veri akışı

| Katman | Sorumluluk ve yetki |
|---|---|
| Yavaş | M00–M06 ve M23. Altı görüş, radar, MOT, derinlik, maskeler, beş semantik ufuk ve InternVL JSON. M32–M34 için kalibrasyon, dağılım kayması ve toparlanma açık. |
| Orta | M07 Flow, M08 DiT ve geometri, M09 havuz, M10 özellikler, M24/M35 deneysel üst başlık, M25 ön denetim, M26 tahmin, M11 tek seçim ve M12 sınırlı düzeltme. M30–M31 gelecek ve örtülme kanıtı kısmi. |
| Hızlı | M13 zarf denetimi, M14 yanal ve boyuna izleme, M27–M29 zamanlama ve aktüasyon. M22 yetkilendirir, M15 tek komutu verir. Bağımsız BRK konfor yumuşatmasını atlar. |
| Araştırma | M16–M21 kayıt, ölçüm ve tekrar. M36–M38 senaryo, Pareto ve regresyon. [Tüm 68 bileşen ve kanıt sınırları](docs/audit/FULL_MODULE_AUDIT.md). |

Döngüler hedef mimariyi tarif eder. Son deneyde soğuk işçiler aynı simülasyon karesinde buluştu. Kesintisiz çok hızlı sürüş, tüm uzmanların nedensel etkisi ve 25 ms P95 henüz kanıtlanmadı.

## Başlangıç

Ubuntu 22.04, CARLA 0.9.15, Lincoln MKZ 2020, iki RTX A5000 24 GiB ve 256 GB sistem RAM'i. Tek aktif InternVL ve BF16 sinirsel algı/üretim. CPU seçim başlığı FP32, fizik ve QP FP64. LiDAR ve kayıplı kuantizasyon yok.

Bu kesit yerel araştırma ortamlarına bağlıdır. Kardeş tdrive dizini, CARLA istemcisi, ağırlıklar, NAVSIM mini ve tarihsel doğrulama kayıtları için [önkoşullara](ASTRA_RUNBOOK.md) bakın. Yeni bir klon bu varlıkları içermez.

```bash
source scripts/env
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest tests -q
CUDA_VISIBLE_DEVICES='' "$PY" scripts/audit_tick.py reports/astra/live19
python3 scripts/preflight.py HEAD
```

## Depo haritası

| Dizin | İçerik |
|---|---|
| [src](src/README.md) · [scripts](scripts/README.md) | Çekirdek, izole işçiler, deney ve ölçüm girişleri |
| [configs](configs) · [manifests](manifests) | Kalibrasyon, model kaynakları ve bütünlük özetleri |
| [tests](tests) · [records](records) | Sözleşme testleri ve kabul durumu |
| [docs](docs/README.md) · [reports](reports/README.md) | Tasarım, canlı kanıt, araştırma ve başarısız denemeler |
| [history](history) | [urban_v2](history/urban_v2/SONUCLAR.md) ve tarihsel kayıtlar. [Eski denetimler](reports/audit/prior_audits/INDEX.md) ayrı tutulur. |
