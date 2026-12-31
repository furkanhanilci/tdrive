# Sürekli yürütme · Ön doğrulama

**Geçmiş protokol.** [Güncel hesap ve optimizasyon sırası](KARSILASTIRMA_SURESI.md) · [Yürürlükteki kararlar](../../DURUM.md). Takvim kısıtı yok. 65,44 saat yalnız karşılaştırma tahmini. 6–8 saat hedefi örnek sayısını değiştirmez.

Tarihsel kesit 0b114ca üzerinden gelişti. Tek aktif dal main. Eski dal ve etiket üretme planı yürürlükten kalktı. Komutlar geçmiş eşzamanlı kontrolü açıklar, yeni koşu izni vermez.

## Tekrar üretim

Yerel `.local/runtime` ortamı, imzaları denetlenen yerel model önbellekleri ve 28940 üzerinde yalnız bu deneye ait CARLA 0.9.15 gerekir. R değişkeni sürüm ağacının dışında, yazılabilir ve tekil bir çıktı dizini olmalı. Önceki paketlere yazmamak için komutlar yeni dizin bekler.

```bash
source scripts/env
R=$(mktemp -d /tmp/astra-smoke.XXXXXXXX) && export R
mkdir -p "$R"/{phase0,phase1}
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest tests -q
"$PY" scripts/benchmark_tests.py
bash scripts/legacy_tests
"$CPY" scripts/audit_routes.py
python3 scripts/audit_bibliography.py
CUDA_VISIBLE_DEVICES='' HF_HUB_OFFLINE=1 .local/runtime/envs/recogdrive/bin/python scripts/audit_loaders.py
"$PY" scripts/audit_vision.py
CUDA_VISIBLE_DEVICES='' "$PY" scripts/audit_speed.py
CUDA_VISIBLE_DEVICES='' "$PY" scripts/check_continuity.py
```

GPU aşaması öncesinde çalışan hesap işçisi olmamalı. Yukarıdaki üç kayıt testi manifestin yanındaki özel queue_start/ arşivine bağlıdır. Ağırlık ve ham kareler Git dışında kalır. İzole terminalde `exec bash scripts/world` başlatılır. Aşağıda WORLD_PID, bu oturumun 28940 sürecidir.

```bash
"$CPY" scripts/continuous_survey.py "$R/phase1/rig.jsonl"
"$PY" scripts/phase1_evidence.py
"$CPY" scripts/continuous_smoke.py "$WORLD_PID" "$R/phase1/probe" general-medium-52 --ticks 4
"$PY" -c 'from phase1_evidence import *; print(summarize_probe(Path(os.environ["R"])/"phase1/probe"))'
```

Sensör taraması 480 başlangıç × 5 kare. Duman testi yalnız başlangıçtaki dört komutu sınar. Dinamik olaylar ve tam sürüş puanına dahil edilmez. Anahtarlar kare ve yakalama zamanına bağlıdır. Geçici IPC klasörü her adımda silinir. NVML v2 sürücü rezervini ayrı tutar. GPU işçileri sırayla kapatılır. Kalıntı 64 MiB üstünde veya işçi çıkışı hatalıysa otomatik devam edilmez.

## Ölçüm sınırı

Simülasyon zamanı adımı 0,05 s. Süreçler bağımsız başlatılır. Nominal karar için aynı neslin algı, semantik, Flow, DiT ve dünya kanıtı beklenir. Bu bekleme gerçek duvar saati gecikmesidir. Hızlı süre son dünya paketinin alınması ile CARLA uygulama yanıtı arasında ölçülür. Tüm yakalama–uygulama süresi ayrıca saklanır. BRK önce iz kanıtını gerektirir ve tehlike algılandıktan sonra VLM, yörünge veya QP beklemez. Algı maliyeti ve toplam RTF açıklanmadan bu süreler gerçek zamanlılık kanıtı sağlamaz. Dünya koordinatı, ışık ve nesne gerçeği yalnız hakemdedir. Sensör paketinde ego pozu bulunur. NAV tek bir yerel hedef ve manevra taşır.

Ayrı doğrulama isteyenler arasında tarihsel dört yakalamalı MOT penceresi, M05 bağlamı, görüntü SAM ile video belleği farkı, M11 geri bildirim çiftinin tek kararlık sıfır başlangıcı, geçiş dinamiği, M26/BEV katkıları ve geliş-zamanlı zaman aşımı vardır. Harici paketler üzerindeki statik tarama tek başına işletim sistemi seviyesinde süreç yalıtımını kanıtlamaz.
