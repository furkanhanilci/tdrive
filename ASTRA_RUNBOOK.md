# Faz 1 · Tekrarlama

Bu deney dalı tez iş istasyonundaki kardeş tdrive ortamlarını, CARLA 0.9.15 kurulumunu ve thesis_v3/records/trial2 içindeki özgün iki MKZ kaydını kullanır. Dışarıdan tek başına klonlandığında bu kaynaklar ayrıca gerekir. Testler için eski urban_v2/archive_tests ve TAUDRIVE_Entegrasyon salt okunur kaynaklardır. Model ikilileri Git'e girmez. Tüm komutlar V4-Astra kökünde çalışır. Python ortamlarını güncellemeyin.

İlk terminalde, yalnız boş fiziksel kartlarla başlayın. Xorg ve uzak masaüstü belleği ölçümde kalır. Mevcut bir dünyayla çakışmamak için 28940'ın boş olması gerekir.

```bash
source scripts/env
bash scripts/astra_models
sha256sum -c manifests/astra_models.sha256
"$PY" -c 'import residency; assert not residency.inventory()'
echo "Bash PID $$"
exec bash scripts/world
```

İkinci terminalde dünya hazır olduğunda aşağıdaki bloğu çalıştırın. Çalıştırma kayıtları yeni bir adla yazılır. Kayıtlı vites oranı yalnız bu fizik tekrarının eşleştirme koşuludur. Senaryo dosyası uzunluğuna kadar, son BRK sonrasında 50 ek örnek alınır. 620 karelik tam rota kıyası kapsam dışındadır.

```bash
source scripts/env
W=$(pgrep -f '^/.*CarlaUE4-Linux-Shipping .*carla-rpc-port=28940 ')
test "$(wc -w <<< "$W")" = 1
N="repeat_$(date +%s)"
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest tests -q
bash scripts/legacy_tests
CUDA_VISIBLE_DEVICES='' ASTRA_GEAR=pilot3 taskset -c 18-21 "$CPY" scripts/actuator_replay.py "$N"
"$PY" scripts/release_metrics.py reports/astra/"$N"_*.csv > "reports/astra/$N.csv"
"$PY" scripts/resident_probe.py "$W" "reports/astra/$N"
"$PY" scripts/joint_summary.py "reports/astra/$N"
CUDA_VISIBLE_DEVICES='' "$PY" scripts/policy_replay.py "reports/astra/$N"
```

Ölçüm tamamlanınca GPU işçileri çıkar, işlem kimlikleri aygıt listesinden kaybolmadan sonraki model başlamaz. İlk terminalde V4 simülasyonunu kapatın. Çevrimdışı M03 kıyası ancak simülatör kapalıyken tekil olarak yapılır. `"$PY" scripts/astra_probe.py internvl` tek kontrol karesinde sınıflandırma maliyeti ölçer. Kontrolcü veya MAP_FREE sürüşü başlatmaz.

Kaynak taraması için `python3 scripts/preflight.py HEAD` kullanılır. [Ölçüm sınırları](reports/astra/README.md) ve [mühendislik kararları](docs/research/current_phase/astra_phase1.md) sonuçlarla birlikte okunmalıdır.

## Tek kare müdahalesi

İş istasyonunda aynı 28940 süreci, boş profil kilidi ve diğer GPU işçilerinin çıkışı gerekir. Bu deneyi yukarıdaki CARLA terminali açıkken çalıştırın. Komut geometri veya fizik vetosunda başarısız olur. Başarısızlık halinde başka sürücüye geçmez.

```bash
source scripts/env
gcc -O3 -fPIC -shared history/urban_v2/profile/outputs/v2/compiled/steer.c -lm -o .local/steer.so
W=$(pgrep -f '^/.*CarlaUE4-Linux-Shipping .*carla-rpc-port=28940 ')
test "$(wc -w <<< "$W")" = 1
N="reports/astra/live_$(date +%s)"
CUDA_VISIBLE_DEVICES="" "$CPY" -u scripts/live_tick.py "$W" "$N"
"$PY" scripts/joint_summary.py "$N"
```

Başlangıçta tek yazıcıdan sabit 0,55 gazla otomatik viteste 11,8 m/s test başlangıcına ulaşılır. Bu bölüm planlama başarısı olarak ölçülmez. Son dört kamera anı, 16 geçmiş ego durumu ve radar kullanılır. Tek test komutu için simülasyon saati bekler. Başlatma, ısınma, aynı karede birden fazla süre ölçümü, işçi kapanışı, disk ve IPC zamanı toplam duvar süresinde bulunur. P0 profili için tazelik simülasyon zamanıdır. Gerçek zamanlı sürüş komutu veya P3 ölçümü değildir.

Tek müdahalenin çıktı denetimi için aynı kabukta `CUDA_VISIBLE_DEVICES="" "$PY" scripts/audit_tick.py "$N"` çalıştırılır. Python assert denetimleri açık olmalıdır.
