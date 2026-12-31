# Sürekli yürütme · Ön doğrulama

Bu dalın çıkış noktası 0b114ca. Sürüş kodunun tarihsel etiketi v4-astra-baseline-frozen korunur. Yeni deneylerin tabanı ancak doğrulandıktan sonra v4-astra-continuous-base olacaktır. Eski v1 planındaki deney dalı başlangıcı bu noktada geçersizdir. Hiçbir deney dalı mevcut geliştirme HEAD'inden üretilmez.

## Tekrar üretim

Yerel `.local/runtime` ortamı, imzaları denetlenen yerel model önbellekleri ve 28940 üzerinde yalnız bu deneye ait CARLA 0.9.15 gerekir. R değişkeni sürüm ağacının dışında, yazılabilir ve tekil bir çıktı dizini olmalı. Önceki paketlere yazmamak için komutlar yeni dizin bekler.

```bash
source scripts/env
export R="$PWD/.local/results/$(sha256sum scenarios_manifest.json | cut -d' ' -f1)/repeat-$(date +%s)"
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
