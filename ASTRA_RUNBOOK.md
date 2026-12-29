# V4-Astra deney tekrarı

İş istasyonunda V4-Astra, tdrive, urban_v2 ve thesis_v3 aynı üst dizinde. Python ortamı tdrive/.venv, iki model ortamı tdrive/envs/qwen_drive ve tdrive/envs/recogdrive. scripts/env içindeki Bench2Drive Python ve CARLA yolları tdrive/configs/environment.json içinden okunur. tdrive/outputs/checkpoints, outputs/v2/vision, outputs/v2/pool ve models ile vendor içindeki Qwen-Drive ve ReCogDrive kodları gereklidir. Ham ağırlıklar ve özel veri setleri Git dışında. Tarihsel denemeler için urban_v2/archive_tests ve TAUDRIVE_Entegrasyon içerikleri .local içinde kopya olarak kullanılır.

## Hazırlık ve CPU doğrulaması

Dünya ve model işçileri kapalı olmalıdır. Çalışma kopyasında deney çıktıları önceden varsa yeniden üretim için temiz ayrı çalışma ağacı kullanın. Uyarlama betikleri iki JSON raporunu yeniden yazar. Hiçbir komut tarihsel ağırlıklara yazmaz.

```bash
source scripts/env
bash scripts/astra_models
sha256sum -c manifests/astra_models.sha256
gcc -O3 -fPIC -shared history/urban_v2/profile/outputs/v2/compiled/steer.c -lm -o .local/steer.so
"$PY" -c 'from residency import inventory; assert not inventory()'
"$PY" scripts/session_split.py | diff reports/astra/session_split.json -
CUDA_VISIBLE_DEVICES='' "$PY" scripts/world_memory.py
CUDA_VISIBLE_DEVICES='' "$PY" scripts/adapt_options.py
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest tests -q
bash scripts/legacy_tests
python3 scripts/source_audit.py
python3 scripts/preflight.py HEAD
```

## Tek müdahale ve fizik tekrarı

İlk terminalde `bash scripts/world` ile yalnızca 28940 portundaki dünyayı açın. Diğer GPU işleri kapalı olmalı. İkinci terminalde aşağıdaki bloğu çalıştırın.

```bash
source scripts/env
W=$(pgrep -f '^/[^ ]*/CarlaUE4-Linux-Shipping .*carla-rpc-port=28940 ')
test "$(wc -w <<< "$W")" = 1
N="repeat_$(date +%s)"
P="reports/astra/$N"
CUDA_VISIBLE_DEVICES='' "$CPY" -u scripts/live_tick.py "$W" "$P"
CUDA_VISIBLE_DEVICES='' "$PY" scripts/audit_tick.py "$P"
"$PY" scripts/joint_summary.py "$P"
ASTRA_GEAR=pilot3 CUDA_VISIBLE_DEVICES='' "$CPY" scripts/actuator_replay.py "$N" slew
"$PY" scripts/release_metrics.py "$P"_*_slew.csv
```

Kuyruk profili otomatik vitesle 240 karelik hazırlık üst sınırında 11,8 m/s hız önkoşuluna gelir. Karar anında simülasyon bekler. Üç işçi, ortak kare, tek yazım ve geri okuma vardır. Fizik tekrarı thesis_v3/records/trial2 altındaki iki kayıtla ve tarihsel pilot3 oranıyla çalışır. Eylem dosyası yoksa deney başarısız olur. Üreticisiz sürüşe geçilmez. İlk terminalde Ctrl+C ile yalnız açtığınız simülatörü durdurun. Sonda `"$PY" -c 'from residency import inventory; assert not inventory()'` çalıştırın. Uzun süreli P1/P3 hizmeti ve kabul edilmiş üretim profili bulunmuyor.
