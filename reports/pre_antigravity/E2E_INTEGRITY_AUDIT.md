# V4-Astra | Antigravity öncesi bütünlük denetimi

| 30 Aralık 2026 | Karar ve kanıt |
|---|---|
| Sistem tamamen devrede mi? | **NO-GO.** general-medium-52 başlangıcında 100/100 yazım, 0 M15 reddi, 0 temas. 20 km/sa üzeri 4 kare. Tam rota, 68 düğümde sıfır pasiflik ve dinamik olay başarısı kanıtlanmadı. |
| Yeni bulgular | Geride kalan düğümün pozitif yay uzunluğuna eklenmesi düzeltildi. Sıfır uzunluklu aday tekrar sırasında çökmeye yol açıyordu. M13 artık bu adayı reddediyor. |
| Bilinen onarım ve eğitim | DAQP, duruş fizibilitesi, VCU ve yeni tanıtıcı ile BRK. PID taraması veya ağırlık güncellemesi yapılmadı. |
| Zaman, fizik ve bellek | 14,645 ms hızlı P95, 0,534 sıcak ve 0,143 soğuk RTF. NVML 17.225,63 / 16.733,44 MiB. Fizik başarısız. |
| Yürütücü | Tam, M26 çıkarılmış, RB-1 ve RB-2 dört adım. 116 güncel test, 13 benchmark testi, 351 arşiv testi ve 59 alt test geçti. |
| Kalan açıklar | Kaynak aileleri arasında seçim, plan yaşı, fren sonrası dönüş, 1→2 canlı V4, uzun süreli bellek, 4 ölçek ve dinamik rota kanıtı açık. Altı saat bütçesi sağlanmıyor. |

## Ölçüm kapsamı

[Makine çıktısı](ready/verified.json) · [100 satır](ready/full-100-82d54c4ba4c4.csv) · [Aynı girdide karşı olgu](ready/probes.csv) · [Önceki denemeler](ready/prior_prefixes.json) · [Yerel dosyaların özetleri](ready/artifacts.sha256)

Sürüş revizyonu `82d54c4ba4c4a7f35df7ca58f07b92228c455e0e`. Sonraki `fbfb880` düzeltmesinde dört kısa kol ve CPU tekrarı yapıldı. 100 adım önceki sürüş revizyonuna aittir. İlk 31 gözlem kontrol denemesinin öncesinde yer alır. 5 saniyelik fizik süresi 100 ardışık 50 ms adımdan oluşur. Ölçüm başlangıcı aktör ve sensör hazırlığı sonrasıdır. Bu kesitte dinamik aktör uyaranı yoktur.

| Ölçüm | Değer |
|---|---|
| Kontrol ve yol | 100 ayrı token, 100 ardışık üst kare, 0 yetki reddi, 0 raporlanan temas, 10,485 m XY yol |
| Hız km/sa | 1 / 20 / 40 / 60 / 80 / 100. adımda 0 / 0 / 5,886 / 10,346 / 12,007 / 21,657. Ortalama 7,647. 97–100. adımlar 20,22–21,66. |
| Hızlı CPU kontrolü, güncel radar, M13, M14 ve M15 | P50 / P95 / P99 / en yüksek 10,650 / 14,645 / 15,921 / 16,566 ms. Yetki başlangıcından istemci gönderimine kadar. |
| Ayrı M11 ve aday denetimi | 5 yeni seçim. P50 / P95 / P99 / en yüksek 11,289 / 15,477 / 15,499 / 15,504 ms. Her karede yeni bir M11 seçimi yapılmadı. |
| Algı girişi alındıktan fizik komutuna kadar | P50 / P95 20,93 / 28,76 ms. İlk yükleme dahil en yüksek 24.996,20 ms. 25 ms tüm zincir için karşılanmıyor. |
| Zaman | İlk kabul edilen plandan itibaren 9,36 s, RTF 0,534. Yükleme ve sonda beklenen iş dahil 34,887 s, RTF 0,143. |
| İvme ihlali | +3,5 sınırını adım 33, 34 ve 35 aştı. 12,522 / 7,375 / 4,278 m/s². Vites sırasıyla 0 / 1 / 1. |

### Fizik ve altı görünüm

Tüm örneklere uygulanan iki türev yöntemi aynı fizik kaydını karşılaştırır. Bunlar ayrık olay olarak toplanamaz. Olay ataması önce BRK, ardından bırakma sonrası 20 kare, 0→1 veya 1→2 geçişi ±3, sonra v > 0,5 m/s seyir ve kalan kareler sırasındadır. SG5 ikinci dereceden, 0,05 s aralıklı, çevrimdışı ve merkezlidir. Sınır uçlarında polinom kullanılır.

| Görünüm | n | a min / maks m/s² | mutlak jerk P95 / tepe m/s³ |
|---|---:|---:|---:|
| Ham |100|≈0 / 12,522|7,021 / 250,442|
| SG5 |100|−1,073 / 9,122|14,623 / 54,543|
| Hareketli seyir |63|0,020 / 2,997|5,191 / 6,587|
| BRK |0|ölçülmedi|ölçülmedi|
| Bırakma |0|ölçülmedi|ölçülmedi|
| Vites |7|≈0 / 12,522|206,194 / 250,442|
| Kalan düşük hız |30|≈0 / ≈0|<0,001 / <0,001|

Üç ham ihlal aynı kavrama çevresinde. SG tepe ivmesi de sınırı aşıyor. İki arayüzde benzer olay görülmesi ortak güç aktarımı hipotezini destekliyor. Fizik motorunun tek neden olduğunu göstermek için motor torku ve kavrama iç durumuna dayalı ayrı bir deney gerekir.

### Bağımsız PhysX tezgâhları

Sabit kazançlar 0,15 / 0 / 0 ve 0,012 / 0 / 0,003. Yeni PID taraması yok. Aynı M15 ile sentetik 50 km/sa talebinde 100/100 komut, tepe 46,21 km/sa. Bu testte rota planlayıcısı yoktur. 1→2 geçişinde iki boş vites karesi oluştu.

| Vites | Adım | ±3 tepe ivme | ±3 jerk P95 / tepe |
|---|---:|---:|---:|
|0→1|28|10,256|139,74 / 159,81|
|1→2|68|8,395|126,21 / 154,92|
|2→3 ek kontrol|88|7,326|79,14 / 86,86|

Önceki aynı ayarlı 40 km/sa BRK testinde sıfır tabanlı 80–83 ve 91. komutların beşinde de gaz 0, fren 0,949999988. Ayrı BRK P95 / tepe 64,24 / 65,70, kesilmiş bırakma penceresi n=15 için 14,42 / 14,81. 84 ve 92. karelerde arayüz Ackermann'a dönse de okunan fizik freni 1,0. Bırakma minimum ivmesi −7,106 m/s². Yumuşak dönüş kanıtlanmadı. Ham fren ikinci kesmede CARLA istemci önbelleğine takılmasın diye M15 her kesmede aynı aktör için yeni tanıtıcı kullanır. Normal geri okuma araç pedallarını ölçer, istenen beş VCU alanını simülatörden geri okumaz.

## Canlı karar ve karşı olgu

Altı kamera, ön radar, GNSS/IMU zaman uyumu ve M15 zinciri izlendi. Odometri ego pozundan gelir. GNSS/IMU'nun planlama katkısı, yan ve arka algının doğrudan MOT katkısı ve gerçek SAM video belleği bağımsız doğrulanmadı. Hakem harita erişimi, yerel tek hedefi sürücüye veren senaryo sürecindedir. Yalıtılmış sürücüye yoğun yol noktaları verilmez. Harita bağımsız sürüş üstünlüğü açık.

Beş yeni kaynak kare 7541, 7542, 7563, 7584, 7607. Her birinde M11 Flow seçti. Bu **5/5** seçim, 100 farklı seçim değildir. M06 beşinde HIGH_UNCERTAINTY üretti. Her çağrıda 0 izlenen aktör var. M26 parmak izinin değişmesi risk katkısı anlamına gelmez. Arşivden beş karar yeniden çalıştırıldığında makbuzlar birebir aynı ve VCU alan farkları 1e−6 içinde. Aşağıdaki müdahaleler komut yazıcısızdır. Ölçüm M11 sonrası anahtar kare VCU isteğidir. Çevrimde fiziksel pedal farkı veya güvenlik üstünlüğü çıkarılamaz.

| Müdahale | Seçim değişimi | En büyük mutlak hız / ivme / direksiyon isteği farkı (m/s, m/s², rad) |
|---|---:|---|
|GRU|5/5|1,8053 / 1,2773 / 0,02816|
|M35|5/5|1,8079 / 1,2718 / 0,03878|
|M24 ve M35|5/5|1,8079 / 1,2718 / 0,03878|
|M26, BEV, M24, M03, M06 ayrı ayrı|her biri 0/5|her kanalda <1e−6|
|Flow düğümlerine 0,025–0,2 m yanal kaydırma|0/5|0,00260 / 0,00196 / 0,11714|
|DiT aynı kaydırma|0/5|her kanalda <1e−6|

## Kök nedenler ve sınırlar

| Kök neden | Yer | Etki | Onarım | Önce → sonra |
|---|---|---|---|---|
| Sınır dışı ilk durum ve çözücü tekrarları | src/longitudinal.py 32–75 | yetki süresi aşılıyor | DAQP ve duruş fizibilitesi, 2f709f5 | full2 yazma hatası → 100/100, 49/50 ms sınırları korunuyor |
| İkinci aynı BRK istemcide bastırılabiliyor | scripts/m15_bridge.py 34–72 | fren iletilemeyebilir | 63f14c5 yeni tanıtıcı | tekrarda 5/5, dönüşte yüksek fren kaldı |
| Her sensör adımında tüm üreticilere bariyer | scripts/async_pipeline.py 16–132 | düşük RTF | tek bekleyen nesil, ayrı takip, 8955d88 ve 82d54c4 | sıcak 0,030 → 0,534, karar sıklığı değişti |
| Geçilmiş noktanın mesafesi pozitif sayılıyor | src/longitudinal.py 6–13 | gereksiz yol talebi | imzalı ilk bölüm, 82d54c4 | düz sentetik −2…5 m örneğinde kalan mesafe 9 yerine 5 m |
| Çok kısa adayda yerel yol oluşturma istisnası | scripts/continuous_policy.py 22 ve 119–126 | kuru tekrar kesiliyordu | aday reddi ve aynı M11 içinde tekrar, fbfb880 | route exhausted → 55 satır, tekrar CSV özdeş |
| Karşı olguda M26 yüklü kalıyordu | scripts/continuous_worker.py 33–64 | bellek kıyası yanlış | 9b703ad | no_m26 çıktısında risk null, BEV mevcut |

[Statik iz](ready/source_audit.csv) aktif kaynak ve betikleri tarar. Tek anahtar sözcük eşleşmesi tarayıcının kendi deseni. İki pass sürecin kapatılmasındaki istisna dalları. 23 yükleme noktası, 28 incelenecek istisna kolu ve 57 sabit dönüş kaydedildi. Açık strict=False çağrısı bulunmaması tüm ağırlıkların doğrulandığını ispatlamaz. SAM video → görüntü sınıfı uyarısı sürüyor. M28 pedal tersleme ve M29 düzeltme bu Ackermann yolunda etkin olarak doğrulanmış sayılmıyor. [68 düğümün önceki sınırları](../../docs/audit/FULL_MODULE_AUDIT.md) geçerlidir.

[Gerçek aktörlü beş bağımsız kontrol](ready/actors5.jsonl) çarpışma, şerit, yeşil/kırmızı karşılaştırması, duruş 43 → kalkış 70 ve 391 → 0 görünür yaya pikseli içeriyor. Bunlar kural tetikleme kontrolleridir. 480 sensör kontrolü ile dinamik sürüş başarısı ayrı tutuldu. Tüm test kampanyaları ve dış modeller kapalı kaldı.
