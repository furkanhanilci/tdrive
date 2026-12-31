# Performans günlüğü | 30 Aralık 2026

**Geçmiş protokol.** [Güncel hesap ve optimizasyon sırası](KARSILASTIRMA_SURESI.md) · [Yürürlükteki kararlar](../../DURUM.md). Takvim kısıtı yok. 65,44 saat yalnız karşılaştırma tahmini. 6–8 saat hedefi örnek sayısını değiştirmez.

Ana veri [doğrulanmış önekler](ready/verified.json) ve [önceki denemelerdir](ready/prior_prefixes.json). Her satır bir geliştirme denemesidir. Ayrı oturumların kare sayacı ve asenkron karar anları farklıdır. Bir teknik için bağımsız hızlanma katsayısı veya bilimsel üstünlük çıkarılamaz.

| Uygulama | Sınıf | Sıcak RTF | Tepe km/sa | Hızlı P95 ms |
|---|---|---:|---:|---:|
| Tam bariyer ve VCU | taban | 0,030 | 8,85 |11,45|
| Tek uçuşlu üretim ve takip, async1 | B |0,360|24,57|21,13|
| BGR dönüşümü ve standart sapma, async2 | A |0,437|13,04|21,54|
| Ayrı arşiv ve sabit ön görüntü tamponu, async3 | A |0,542|11,74|14,12|
| İmzalı kalan yay, yeniden oynatma ve ana yürütücü | A+B |0,534|21,66|14,64|

### Yöntem ve eşdeğerlik

| Yöntem ve teknik dayanak | Sınıf | Ölçüm veya sınama |
|---|---|---|
| [Sabit adımlı senkron CARLA](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) ve [ekransız çizim](https://carla.readthedocs.io/en/0.9.15/adv_rendering_options/) | A | Epic ve RenderOffScreen. Sensör görüntüsü kapatılmadı. Ekransız mod önceki komutta da vardı. İzole kazanç ölçülmedi. |
| Kalıcı işçi, atomik nesil yayını, tek bekleyen iş, [Python eşzamanlılık](https://docs.python.org/3/library/concurrent.futures.html) | A+B | Süreçleri rota boyunca koru. M03, DINO/SAM, M07, M08 ve M26 için fizik adımı başına bariyer kaldırıldı. Ortak anahtar kare içinde iç bağımlılıklar sürüyor. Çıkış frekansı değiştiği için politika eşdeğerliği varsayılmıyor. |
| Kaydedici kuyruğu, [OpenCV istatistiği](https://docs.opencv.org/4.x/d2/de8/group__core__array.html) | A | BGR özeti eşit, standart sapma toleransı 1e−10. Kayıt en fazla 16 bekleyen görev. Kuyruk dolarsa başarısız. Arşiv işçisi kare yayınını da taşıdığından bu iki iş arasında rekabet olabilir. /dev/shm dosyaları gerçek sıfır kopya sayılmaz. |
| [CARLA istemcisi](https://github.com/carla-simulator/carla/blob/0.9.15/LibCarla/source/carla/client/Vehicle.cpp) ve [sunucu denetleyicisi](https://github.com/carla-simulator/carla/blob/0.9.15/Unreal/CarlaUE4/Plugins/Carla/Source/Carla/Vehicle/AckermannController.cpp) | A+B | Sticky istemci önbelleği için yeni vekil. Sunucu hız döngüsünde mutlak ivme sınırı uygulanır, sıfır tam sınır anlamına gelir. Köprü alt büyüklüğü 0,0002. Jerk alanına fiziksel garanti atfedilmedi. |
| [CUDA stream ve allocator](https://docs.pytorch.org/docs/stable/notes/cuda.html), [sabitlenmiş bellek](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html) | A adayı | P2P ve sabitlenmiş dönüş denetimi yavaş işçide. 288 baytlık dönüş tanı içindir. Büyük paket davranışı buradan türetilmez. |
| [SDPA](https://docs.pytorch.org/docs/stable/generated/torch.nn.functional.scaled_dot_product_attention.html), [torch.compile](https://docs.pytorch.org/docs/stable/generated/torch.compile.html) | B adayı | Sabit şekillerde derleme ve bellek etkin dikkat için ayrı doğrulama gerekir. BF16 aritmetik sırası, maske ve çıktı sapmaları kontrol edilmeden terfi yok. Yeni derleme kazancı ölçülmedi. |
| Harita gruplama ve durdurma | A / B | Dondurulmuş üyeliği koruyarak harita bazında sıra, rota başı durum sıfırlama ve sıcaklık etkisi kontrolü gerekir. Kısa deneme tek haritalı. Arızalı koşu silinmez. Başarıya bağlı erken kesme uygulanmadı. |

### Saatler ve yük

20 Hz simülasyon zamanı, duvar saati garantisi vermez. Plan işleri orijinal karede 50 ms nesil denetimi ile birleşir. Süresi geçmiş VLM cevabı yeni görüntü olarak damgalanmaz. Tamamlanmış 4 s plan kabulünde en çok 24 adım, takipte 48 adımdan az yaş koşulu vardır. Bunlar **plan** yaş sınırlarıdır. Kaynak sensör veya VLM için 50 ms duvar saati tazeliği sağlandığı anlamına gelmez. Aktif izleme yolu her adımda ön RGB, radar ve ego pozu alır. Eski izleri ileri taşır. Düzenli yeni çok kameralı algı 20 Hz değildir. Biriken gecikmeyi göstermek için yaş P50/P95/tepe 1.400 / 2.050 / 2.150 ms. Beş kabulün teslim yaşları 0 / 1.050 / 1.050 / 1.150 / 1.050 ms. Koşu sonu henüz uçuşta olan iş tüketilmedi. Kabul edilen beşte kayıp yok. Uzun süreli STALE_DROP oranı belirlenmedi.

| Aşama | P50 ms | P95 ms |
|---|---:|---:|
| Isınma sonrası komut öncesi hazırlık |1,26|1,73|
| Hızlı kontrol ve gönderim, 100 adım |10,65|14,64|
| Fizik RPC |2,70|3,47|
| RPC sonrası sensör okuma |57,27|103,51|
| Bütünlük ve gözlem |6,72|10,92|
| Arşiv kuyruğu ve adım sonu |1,08|2,02|
| M03 tam çıkarım |529,85|809,51|
| İlk belirteç |97,88|461,65|
| 0→1 ana kopya |0,53|3,61|
| 1→0 doğrudan tanı |0,10|7,70|
| 1→0 sabitlenmiş tanı |1,18|2,04|

Yüzdelikler toplanmaz. Kaynak anından hazır olana kadar soğuk yükleri içeren uzatılmış tablolar JSON içinde. İlk/son adım komşu örneği gerektiren aralıklar dışında bırakıldı. En büyük sıcak maliyet sensörlerin gelişidir.

### Kart yerleşimi

[NODE topolojisi](topology.txt). Tek InternVL ve Flow GPU 0, birleşik algı ve CARLA GPU 1. DiT süreci her iki kartta yer kaplıyor. Bellekler MiB, süreç tepeleri farklı anlarda olabilir. Model yerleşimi zaten ayrılmıştı. Önceki tek kart toplaması güncel bir NVML tepesini temsil etmiyor.

| Kart | NVML v2 tepe / marj | Hesap süreci tepeleri | PyTorch süreç allocated / reserved | Deneme sonrası fark |
|---|---:|---|---|---:|
|0|17.225,63 / 7.338,37|Flow 11.980, heads 4.536|Flow 11.632,35 / 11.722, heads 4.225,62 / 4.278|0|
|1|16.733,44 / 7.830,56|algı 10.778, heads 414, CARLA 3.947,97|algı 8.549,52 / 10.496, heads 139,40 / 160|−32|

NVML örnekleme beklemesi 50 ms. PyTorch değerleri son tüketilen paketlerdeki süreç yüksek su işaretleridir. CARLA PyTorch kullanmaz. OOM gözlenmedi. [Başlangıç](ready/start.csv) 700 / 1.565, [kapanış](ready/clean.log) 700 / 1.510. Kalan iki uzaktan erişim sürecine müdahale edilmedi. Sistem genelinde üç ilgisiz zombi süreç gözlendi. Maraton eğimi ölçülmedi.

Kilitli 11 kolu aynı 0,534 RTF ile çalıştırma varsayımı altında salt fizik bütçesi A için 116,57 saat, B için 65,44 saat. Bu bir ekstrapolasyondur. Dört adımlık referans testleri ayrı yavaş bariyeri kullanıyor. Altı saatlik planın gerçek süresi olduğu iddia edilemez. Otomatik seçim NO_GO döndürdü.
