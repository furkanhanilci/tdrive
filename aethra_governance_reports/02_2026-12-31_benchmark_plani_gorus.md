# 02 · Genişletilmiş benchmark planı üzerine görüş

31 Aralık 2026 · **Taslak görüş. Kapsam kararı verilmedi, hiçbir deney başlatılmadı.**

## Özet

Yaklaşım doğru ve tezi belirgin biçimde güçlendirir. Muadilleri tek tek, sistem dışında ölçmek hem literatürde yerleşik hem de kırmızı çizgilerle uyumlu: ana mimari değişmez, tek VLM kuralı korunur, eğitim gerekmez. 462 sürüşlük ana karşılaştırma aynen kalır.

Asıl darboğaz GPU süresi değil, **güvenilir etiket ve disk alanı**. Önce viraj sorunu çözülmeli, çünkü bozuk çalışan bir sistemden alınan kayıtlar bütün alt testlere aynı hatayı taşır.

## Kontrol edilen iddialar

| İddia | Sonuç |
|---|---|
| Gemma 4 E2B duman testi (3 görüntü, 11.508,5 MiB, 2.870/2.059/2.121 ms) | Depodaki `reports/comparisons/cm_s3.json` ile aynı |
| Arşivde 61 satır, 51 plan ve 10 onarım | Doğru |
| [DriveBench](https://arxiv.org/abs/2501.04003) sayıları (12 VLM, 17 koşul, 19.200 görüntü, 20.498 soru) | Doğru, ICCV 2025 |
| [Beyond Binary Success](https://arxiv.org/abs/2603.13616), RSS 2026 | Doğru |
| [Sim2Val](https://arxiv.org/abs/2506.20553) | Doğru, CoRL 2025. Kazanç platformlar arası korelasyona bağlı |
| [RAMACoBench](https://arxiv.org/pdf/2612.10347) ve [Comfortably Stuck](https://arxiv.org/pdf/2610.21741) | Var. Ön baskı olarak anılmalı |

Bu kontrol arama özetleriyle yapıldı. Tam metinler ve değerlendirme kodları henüz okunmadı.

## Düzeltilmesi gereken noktalar

1. **1.920 senaryoda 245.760 karşı-olgu.** Bu senaryoların kaydı yok ve kilitliler. Faktöriyel analiz önce bağımsız geliştirme kayıtlarında kurulmalı, kilitli küme yalnız son değerlendirmede açılmalı.
2. **128 yapılandırma.** M06, M03 iddiasını denetler. M03 kapalıyken M06 açık kollar anlamsız sayılırsa geriye 96 yapılandırma kalır. Shapley hesabı bu kısıta göre tanımlanmalı.
3. **Kategori başına 50 sahne.** %50 civarındaki bir doğrulukta tek kategorinin %95 aralığı yaklaşık ±14 puan. 600 sahne genel karşılaştırmaya yeter, kategori bazında üstünlük iddiasına çoğu zaman yetmez. Örneklem pilotla belirlenmeli.
4. **Bozulma testi.** Model başına 48.600 girdi, Gemma E2B'nin ölçülen yaklaşık 2,1 s süresiyle 28 saat eder. Yapılabilir, ama dört VLM için süre günlerle ölçülür. Bağımsız örnek sayısı yine 600 sahnedir.
5. **K = 24 ve 36.** M11 18 aday için kurulu. Bu bütçeler yalnız üretici ve oracle düzeyinde raporlanabilir.
6. **Qwen3-VL.** Eski listede 2B, yeni planda 4B geçiyor. Hangisinin kullanılacağı sabitlenmeli.
7. **On beş ayrı belge.** Plan kendi içinde tek kaynak ilkesini istiyor. Bir protokol, bir envanter CSV'si ve bir kaynakça yeterli olur. Bölümler gerektikçe ayrılır.

## Uygulama engelleri

- **Disk:** 13 GB boş, disk %97 dolu. Gemma 4 E4B ağırlığı tek başına yaklaşık 16 GB (8 milyar parametre, BF16). Yeni model indirmeden önce yer açılması gerekir.
- **Bellek:** [Google](https://ai.google.dev/gemma/docs/core) BF16 için yaklaşık E2B 11,4 GB, E4B 17,9 GB veriyor. İkisi de tek A5000'e yalnız başına sığmalı. Yerel ölçümle doğrulanmalı.
- **Etiket:** Örtülü yaya, park/kuyruk ayrımı ve çelişki için etiketi CARLA hakemi üretebilir. Niyet ve alışılmadık engel için elle doğrulama gerekir.

## Önerilen öncelik

| Sıra | Çalışma | Neden önce |
|---|---|---|
| 1 | Gecikme duyarlılığı eğrisi | Planlar 19–24 adım (0,95–1,2 s) yaşında geliyor. [SWIFT](https://arxiv.org/pdf/2611.23813) 1.000 ms gecikmede Bench2Drive skorunun 11,32'ye indiğini bildiriyor |
| 2 | Görsel dayanak ve ego bağımlılığı | Kendi kaydımızda M03 ve M06 0/86 istek değiştirdi. Etkisiz mi, yoksa koşul mu uygun değildi, bunu ayırır |
| 3 | Yedi üretici kombinasyonu | Ucuz, aynı kayıtla yapılır ve üç üreticinin gerekçesini doğrudan sınar |
| 4 | VLM muadilleri | Etiketli havuz hazır olunca |
| 5 | 96 yapılandırmalı katkı analizi | Kayıt altyapısı oturduktan sonra |
| 6 | Algı, derinlik, takip, BEV muadilleri | Her biri ayrı etiket ve uyarlama ister |

Optimizasyonlar için önce/sonra eşdeğerlik ölçümü listenin dışında, her değişiklikte zorunlu tutulmalı.

## Birlikte verilecek kararlar

1. Yukarıdaki öncelik sırası uygun mu?
2. Disk alanı nasıl açılacak?
3. Bozulma testi bütün VLM'lerde tam mı koşulacak, yoksa önce pilot mu?
4. Qwen3-VL için 2B mi, 4B mi?
