# τDRIVE V2 • Kalibre edilmiş CARLA profili

27 Aralık 2026 · [Önceki deney](TAUDRIVE_V2_DEVREYE_ALMA.md) · [Kontrol kodu](tdrive/src/taudrive/v2/preview.py) · [Deney tablosu](tdrive/outputs/v2/campaign.csv) · [Rota bazında denetim](tdrive/outputs/v2/revision/audit.json)

**Kapsam.** Town04, Lincoln MKZ 2020, 50 ms simülasyon adımı. Yeni profil düşük hızlı sürüş için seçildi. Mevcut M05 ve M11 ağırlıkları, CPU kontrol ortamı ve komut denetimi korundu. Yörünge adaylarını rota geometrisi oluşturuyor. Görüntüden gelen Qwen yörüngelerini ayrı bir süreç kaydediyor. Fiziksel araca veya ana V1.1 giriş noktasına değişiklik uygulanmadı.

## Eşli sekiz rota

|Ölçü|Önceki V2, isolated|Kalibre, preview5|
|---|---:|---:|
|5 m içinde sonlanan rota|7/8|8/8|
|Hedefe göre ortalama ilerleme|%91,77|%94,53|
|Çarpışma / şerit olayı|0 / 0|0 / 0|
|M15 dışından gelen komut|328 / 3.385|14 / 4.102|
|Mutlak boyuna jerk P95, m/s³|24,24|18,54|
|Mutlak boyuna jerk tepe, m/s³|404,18|249,98|
|Gözlemden komut uygulamasına P95|18,95 ms|18,81 ms|
|M14 P95|2,77 ms|2,92 ms|
|50 ms üzerindeki karar|0|0|
|Toplam simülasyon süresi|169,25 s|205,10 s|

Aynı başlangıç ve bitişlerde 620 adımlık üst sınır kullanıldı. Yeni hız tavanı 4,8 m/s (17,28 km/sa). Önceki tavan 8,5 m/s idi. Yeni profil daha uzun sürüyor. Rota 26 eski koşuda hedefe ulaşamadığı için toplam süreleri aynı işi tamamlama süresi gibi yorumlamamak gerekir. Zamanlamalar farklı makine yüklerinde ölçüldü. 0,14 ms P95 farkından hızlanma sonucu çıkarmıyorum. Tek araç ve haritadaki geliştirme tekrarı genelleme testi sayılmamalı.

### Kararları değiştiren üç bulgu

1. **Virajdan erken hızlanma.** 26 numaralı rotada yaklaşık 90 derecelik dönüş devam ederken hedef 3,2’den 7,2 m/s’ye çıkabiliyordu. [Regulated Pure Pursuit](https://docs.nav2.org/rolling/configuration_and_development/configuration_guide/controller_plugins/configuring_regulated_pp/) yaklaşımında kullanılan eğrilik ve öngörü fikrini mevcut ileri simülasyona uyarladım. Yinelenen noktalar ayıklanıyor. Üç noktadan yaklaşık eğrilik hesaplanıyor. 1,45 m/s² yanal bütçe, 1,5 m/s² yavaşlama ve 4 m payla ileriye bakılıyor. Tavan artışı her 50 ms’de 0,025 m/s ile sınırlı. Virajda direksiyon adaylarının maliyetine yol merkezine uzaklık da giriyor. M13 ve ortak hareket denetimi korunuyor.
2. **Kalkış ve vites.** [CARLA VehicleControl](https://carla.readthedocs.io/en/0.9.15/python_api/#carlavehiclecontrol) üzerinden 24 gaz profili × dört konumda otomatik vites ve birinci viteste kalkışı karşılaştırdım. 3,5 m/s² üzerindeki yatay ivme büyüklüğü 96/96’dan 12/96’ya indi. Koşu tepesinin medyanı 7,38’den 2,27 m/s²’ye düştü. Bu taramada birinci vites sabitti. Kampanyada istemci 2 m/s’ye ulaşınca otomatiğe dönüyor. Gaz artışı ve hıza bağlı üst sınır yalnız pozitif gazı azaltabiliyor. Deneydeki 3,5 eşiği bir konfor standardı değil. [Autoware boyuna kontrolü](https://autowarefoundation.github.io/autoware.universe_planning/pr-5562/control/pid_longitudinal_controller/) duruş ve aktüatör dönüşümünü ayırmak için referans alındı.
3. **Direksiyon doygunluğu.** 2, 3,5 ve 5 m/s hız komutlarıyla 11 direksiyon seviyesi, iki yön ve yedi örnekten 462 ölçüm topladım. Testte hız dışarıdan verildi. Gerçek ortalamalar yaklaşık 1,8 / 3,15 / 4,53 m/s. Pozitif yöndeki medyanlardan ters tablo kuruldu, karşı yön testte kullanıldı. [Ölçümler](tdrive/outputs/v2/steer_sweep.json) tek araç için geçerli. Rota 26’da 0,25 rad üzeri açılarda istenen açı ile sonraki ölçüm arasındaki ortalama mutlak fark 0,02375’ten 0,00178 rad’a düştü. Doğrusal dönüşümle bir şerit olayı görüldü. Yeni dönüşümle iki ayrı koşuda da sıfır şerit olayı, sıfır çarpışma ve hedefe ulaşma görüldü. İki tekrar istatistiksel güvence sağlamıyor.

## Kamera ve asenkron VLM

[DriveVLM-Dual](https://arxiv.org/abs/2402.12289) hızlı ve yavaş katmanların ayrılmasına, [CARLA senkronizasyon belgeleri](https://carla.readthedocs.io/en/0.9.15/foundations/) kare eşlemesine dayanak sağladı. Üç ön kamera 10 Hz ve arka üçlü 5 Hz, 384 × 216 RGB. Bunlar sabit simülasyon frekansları. Arka kameraların kare kimlikleri kaydedildi. Qwen yalnızca ön üçlüden 0,5 saniye aralıklı dört eşleşmiş kare ve 16 geçmiş hareket örneği aldı. Tek yuvalı dosya aktarımı eski işi biriktirmiyor. Sabit düz yön komutuyla yalnızca rota 1 sınandı.

|Ölçü|İlk deneme|Kalibre sürüm|
|---|---:|---:|
|İletilen geçmiş paketi|59|56|
|Tamamlanan çıkarım|15|16|
|500 ms üzerindeki sonuç|15|16|
|Medyan sonuç yaşı|1.198 ms|1.163 ms|
|Karar süresi P95|48,08 ms|45,87 ms|
|Dünya adımı ve görüntü aktarımı dahil P95|50,14 ms|48,53 ms|
|50 ms üzerinde komut|17|7|
|Hedefe 5 m yakınlık|Hayır|Evet|

Her çıkarım altı aday üretti. En hızlı sonuç bile 1.023 ms yaşındaydı. Sonuç yaşını görüntünün ait olduğu gözlemin ana bilgisayar zamanından hesapladım. Kamera çalışırken 25 ms hedefi kaçıyor. Altı kamera ve VLM bu nedenle yalnız gölge çalışma komutuyla açılıyor. Yedi geç komut dahil tüm kareler raporda tutuldu. Altı görüşten algılama doğruluğu, uyarlanır kamera seçimi ve VLM kontrollü sürüş bu deneyde sınanmadı.

## Dur-kalk ve stres sonuçları

Her grupta ikişer öndeki araç frenlemesi, araya girme ve düşük tutunma koşusu var. Her koşu 320 kare, toplam 1.920 kare. Tekerlek sürtünmesi düşük tutunma koşusunda 1,1 olarak doğrulandı.

|Ölçü|Eski V2|Kalibre|Kalibre ve duruşu koruyan son profil|
|---|---:|---:|---:|
|İlerleme|%39,14|%33,33|%32,25|
|Mutlak jerk P95, m/s³|36,60|43,33|26,75|
|Tepe jerk, m/s³|350,67|367,56|373,66|
|Komut süresi P95|22,47 ms|23,44 ms|19,73 ms|
|M15 dışı komut|51|25|18|
|Çarpışma / şerit olayı|0 / 0|0 / 0|0 / 0|

Öndeki araç 0,2 m/s’den yavaş, tahmini boşluk 9 m’den kısa, kendi hızımız 1,2 m/s altında ve üst hız sınırı 0,55 m/s altında olunca duruş isteği tutuluyor. Bekleme sırasında çıkış eşikleri 0,5 m/s ve 10,5 m. Görüş, ışık ve referans kontrolleri geçerliliğini koruyor. Bu parametreler geliştirme koşullarına göre seçildi. Dört dinamik senaryo sonunda hız sıfıra yakındı. Aynı süre içinde daha az yol gidilmesi bir ödünleşim. Özellikle tepe jerk ve komut kaynakları arası geçiş hâlâ sorunlu. Düşük tutunmaya ayrıca 620 kare ayrıldığında iki rota 450 ve 472 karede hedefe ulaştı. Bu uzun test ve sekiz açık rota, son bekleme ekinden önce koşuldu. Son ekin devreye girmesi önde bir araç olmasını gerektiriyor.

**Yeniden kalkış deneyi.** İki ek senaryoda öndeki araç 340. adımda tekrar gaz verdi. Her iki koşuda da kendi aracımız o anda HOLD durumunda ve 0,1 m/s altında kaldı. Sonra FOLLOW durumuna geçti ve 2 m/s üzerine çıktı. Toplam 1.280 karede çarpışma veya şerit olayı görülmedi. Deneyler sürede sonlandı, hedefe ulaşma ölçütünü karşılamadı.

## Yerel çalıştırma

Komutları tdrive dizininde çalıştırın. 19522 önceki V2 köprüsü, 19523 kalibre araştırma köprüsü. Her ikisi yalnızca yerel bağlantı kabul ediyor. Otomatik sistem açılışı ayarlanmadı. Köprü süreci kapalıysa ilk komutla ön planda başlatılabilir. İkinci komut ayrı terminalde profili ve M05/M11 durumunu doğrular.

```bash
bash scripts/v2/calibrated.sh serve
bash scripts/v2/calibrated.sh health
```

Kampanya için boş 26280 portunda ayrılmış CARLA örneği gerekir. Deney betiği mevcut dünyayı senkron moda geçirir. RELOAD yüklü haritayı değiştirir. Başka deneylerin bağlı olduğu dünyayı kullanmayın. İlk satır ayrı terminalde çalışır. Her deney için benzersiz ad seçin.

```bash
bash scripts/v2/sim.sh sim
RELOAD=Town04 bash scripts/v2/calibrated.sh trial yeni_acik 620 8 v2 clear
bash scripts/v2/calibrated.sh trial yeni_stres 320 2 v2 lead_brake cut_in low_grip
bash scripts/v2/calibrated.sh trial yeni_kalkis 640 2 v2 lead_resume
bash scripts/v2/live_shadow.sh yeni_kamera
.venv/bin/python scripts/v2/audit_revision.py
```

Kalkıştaki birinci vites ayarı CARLA istemcisinde uygulanıyor. Sadece köprüye bağlanan harici istemci aynı ayarı kendiliğinden almaz. Kalibrasyon özetleri yüklemede doğrulanıyor. Tam test koşusunda 333 test, 59 alt test geçti, 189 uyarı vardı. Son duruş değişikliğinden sonra V2’ye özel 20 test ayrıca geçti. [Ham test günlüğü](tdrive/outputs/v2/logs/test_revision) ve [kamera çıktıları](tdrive/outputs/v2/shadow5/) yerel dizinde.
