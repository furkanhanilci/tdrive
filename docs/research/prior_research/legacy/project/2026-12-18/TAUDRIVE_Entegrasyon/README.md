# τDRIVE • Kanıta dayalı otonom sürüş

[**Mimari ve entegrasyon dokümanı**](01_Dokuman/TAUDRIVE_Mimari_ve_Entegrasyon_TR.pdf) · [HTML sürümü](01_Dokuman/TAUDRIVE_Mimari_ve_Entegrasyon_TR.html) · [Sistem posteri](02_Mimari/TAUDRIVE_Sistem_Mimarisi.pdf) · [Yüksek çözünürlüklü görsel](02_Mimari/TAUDRIVE_Sistem_Mimarisi.png)

## Teknik okuma sırası

| Bölüm | Sayfa | Uygulama dosyaları |
|---|---:|---|
| Mimari ve bağımlılıklar | 3–5 | [G0–G7 iş akışı](03_Plan/01_Yol_Haritasi.md) |
| GitHub bağlantıları, hazır modeller ve kurulum | 6–18 | [Kaynak kataloğu](03_Plan/02_Kaynaklar.md) · [67 kaynak dosyası](05_Sablonlar/kaynak_dosyalari.csv) · [Sürüm kilitleri](05_Sablonlar/source_pins.json) |
| Veri sözleşmeleri ve çevrim | 19–23 | [Entegrasyon planı](03_Plan/03_Entegrasyon.md) · [Sentetik uygulama](07_Uygulama/README.md) |
| Hazır kod ve yerel geliştirme sınırı | 24–48 | [24 modülün dizini](04_Moduller/README.md) |
| Öğrenme, araç modeli ve komut yetkisi | 49–53 | [Eğitim](03_Plan/04_Ogrenme.md) · [Kontrol](03_Plan/05_Kontrol_Runtime.md) |
| Kıyas, hata analizi ve deney protokolleri | 54–63, 74–77 | [Deneyler](03_Plan/06_Deneyler.md) · [Karar analizi](03_Plan/07_Karar_Analizi.md) |
| Senaryo ve grafik katalogları | 64–73 | [CARLA](06_Deney_Tasarimi/C_CARLA.md) · [NAVSIM](06_Deney_Tasarimi/N_NAVSIM.md) · [Grafikler](06_Deney_Tasarimi/G_Grafikler.md) |
| Kabul kaydı | 78 | [İzleme çizelgesi](05_Sablonlar/izleme.csv) · [Koşu bilgileri](05_Sablonlar/example_run.json) |

## İlk kontroller

Paket kökünde çalıştırılır. Python 3.9 veya üzeri yeterlidir. Her deneme için yeni bir çıktı dizini kullanılır.

```bash
python3 05_Sablonlar/contract_tests.py
python3 07_Uygulama/ilk_deney.py cikti/temel
python3 07_Uygulama/ilk_deney.py cikti/kisa --kisa
python3 07_Uygulama/ilk_deney.py cikti/gec --gec
python3 05_Sablonlar/checkout.py --help
```

Betiğin hangi sürümleri çağıracağı [kilit dosyasında](05_Sablonlar/source_pins.json) belirtilir. Ağ erişimi gerektiren kaynak alımında ilk argüman anahtar, ikinci argüman üst dizindir. Örneğin `python3 05_Sablonlar/checkout.py navsim_v1.1 vendor` ayrı bir kaynak dizini açar. Git alt modüllerini, haritaları ve model ağırlıklarını ayrıca hazırlamak gerekir.

## Kapsam ve kanıt

Kaynak dosyaları envanteri, incelenen depo ve Git kimliğiyle erişilen dosyaların bağlantılarını içerir. Dizinde yer alan yardımcı betikler sentetik veri üretimi, temel sözleşme testleri, kaynak alımı ve grafik dışa aktarımı sağlar. `src/taudrive`, `workers`, `configs` ve `tests/test_m*.py` uygulama planında oluşturulacak hedeflerdir. Eğitim, tam ajan, model ağırlıkları, veri kümeleri ve ölçülmüş sürüş sonuçları pakete dahil değildir.

[Deney protokolünde](06_Deney_Tasarimi/README.md) kayıt şemaları ve hesap kuralları bulunur. Ana çizelge kopyalanarak kullanılır. Katalogları yeniden üreten `tasarim.py` yalnız kendi dizininde çalıştırılır. Paket bütünlüğü Linux üzerinde `sha256sum -c SHA256SUMS` ile sınanabilir.

## E18 · Mimari karşılaştırma akışı

Önce E18_methods ile uygunluğu doğrula. E18_runs içine deneme başına, E18_decisions içine kare başına bir satır yaz. run_id ile birleştir. Çıktıları E18_figures içinde kaydet. Varsayılan E18-A, G32 için E18-B, G34 için E18-C kullan. Ek protokol panellerini ayrı sakla.

| ID | Çıktı | Kabul kaydı |
| --- | --- | --- |
| T15 | G31–G34 | Sistem skorları, protokol ve kontrolcü |
| T16 | G35–G39 | Mesafe, konfor ve olay sayıları |
| T17 | G40–G42 | Gecikme, sınır ve yeni haritalar |
| T18 | G43–G45 | Hata, karar izi ve senaryo paydaları |

[E18](03_Plan/06_Deneyler.md) · [G01–G45](06_Deney_Tasarimi/G_Grafikler.md) · [Atlas · EN](TAUDRIVE_Atlas.pdf)
