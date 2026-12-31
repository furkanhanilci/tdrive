# V4-Astra çalışma kılavuzu

Önce [güncel kararları](DURUM.md) kontrol et. Zaman kısıtı yok. 50 km/sa açık yol hedefidir. Güvenlik bulguları açıkken canlı hızı yükseltme. Yeni sürüş çıktısına depo dışında benzersiz dizin ayır. `.local/results/` geçmiş kanıtların okuma konumudur.

Çalışma kökü `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner`. Komutları burada çalıştırın. [Durum kaydı](DURUM.md) karar ve sınırları tutar. Tez ve geliştirme dosyaları aynı Git geçmişini izler.

## İş istasyonu

`scripts/env` kökü seçer ve `.local/runtime/configs/environment.json` üzerinden Python ile CARLA konumlarını okur. Ana Python `.local/runtime/.venv/bin/python`. İki üretici ortamı `.local/runtime/envs/` üzerinden dış diske bağlanır. Donanım iki RTX A5000, kart başına 24.564 MiB. Sistemdeki diğer kullanıcıların süreçlerini durdurmayın.

| Yerel konum | İçerik |
|---|---|
| `.local/runtime/` | Python, yapılandırma, veri bölümleri, ek paketler, model önbelleği bağlantıları |
| `.local/runtime/outputs/` | M05 ve M11 ağırlıkları, `v2/vision` ve `v2/pool` girdileri |
| `.local/` | M26, seçenek başlıkları, algı ağırlıkları, derlenmiş kontrol, `queue_start` ve `trial2` kayıtları |
| `.local/regression/` | Dondurulmuş testlerin makineye özgü verilerle çalıştırılabilen kopyası |
| `.local/results/<manifest SHA-256>/continuous/ready/` | Ham kayıt, video, telemetri ve karar paketleri |
| `.local/results/cm-4857ebc/` | Bileşen karşılaştırmalarının ham çıktıları |
| `.local/recovery/` | Git paketi, önceki çalışma ağaçları, yerel değişiklik listesi ve geri alma kayıtları |
| `docs/gecmis/ozel/` | Yerel sohbet ve istemler. Paylaşıma kapalıdır. |

Git klonu tek başına model önbelleğini, lisanslı verileri, CARLA'yı, ortamları veya çalışma istasyonundaki özel kayıtları taşımaz. Dış disk ve ResearchLab bağlantıları gereklidir. Eski sürüm klasörlerini yeniden oluşturmayın.

## Yerel doğrulama

```bash
cd "$HOME/Desktop/FH/Academic/Thesis/Astra-Runner"
source scripts/env
git branch --show-current
git rev-parse 'v4-astra-baseline-frozen^{commit}'
sha256sum scenarios_manifest.json
sha256sum -c manifests/astra_models.sha256
python3 -c 'import csv; [print(x["sha256"], " "+x["path"]) for x in csv.DictReader(open("manifests/models.csv"))]' | sha256sum -c -
CUDA_VISIBLE_DEVICES='' "$PY" -m pytest -q -p no:cacheprovider tests
CUDA_VISIBLE_DEVICES='' "$PY" scripts/benchmark_tests.py
bash scripts/legacy_tests
python3 scripts/preflight.py HEAD
```

Sıralı eski testler geçici yerel TCP portu ve derleme dizini kullanır. Birden fazla eski test paketini aynı anda çalıştırmayın. İmza beklenenleri [durum kaydında](DURUM.md) yer alır. Bir uyumsuzlukta çalışmayı durdurun. Ölçüm dosyalarını, kabul eşiklerini veya beklenen özetleri değiştirmeyin.

## Deney sınırı

[Mevcut 100 adımın kanıtı](reports/pre_antigravity/ready/verified.json) ve [devir kaydı](reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) çevrimdışı okunabilir. `scripts/run_antigravity.py` kısa kesit yürütücüsüdür. Halen belirli tek senaryo ve 100 adım sınırı vardır. [Sürekli koşu notları](reports/pre_antigravity/CONTINUOUS.md) önceki deney komutlarını belgeler. Eski `live_tick.py` tek müdahaledir. [Plan ve fiilî koşu ayrımı](DURUM.md) kapanmadan kampanya, eğitim veya AETHRA başlatılmaz.
