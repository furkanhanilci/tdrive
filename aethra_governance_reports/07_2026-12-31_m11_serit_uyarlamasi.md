# 07 · M11 şerit uyarlaması denemesi

31 Aralık 2026 · **Sonuç olumsuz. Katman sisteme eklenmedi, sürüş kodu değişmedi. NO-GO sürüyor.**

## Soru

M11'e adayların şeride göre sapması öğrenilmiş bir girdi olarak verilirse, şeritten kaçan planları daha az seçer mi?

## Eğitim verisi

- 28 eğitim ve 7 doğrulama günlüğü. Kalibrasyon günlükleri, test günlükleri ve manifest senaryoları kullanılmadı.
- İlk ölçüt (4 saniyede en az 2 m yanal hareket) hatalıydı. Bulduğu pencerelerin çoğu çizgisiz kavşak dönüşü veya otopark girişi. Orada canlı çizgi okuyucusu insan yoluyla ters yönde ilişkili (korelasyon −0,57).
- Sıkı ölçütle 251 şeritli viraj kaldı. Çizgisi güçlü okunanların 41'i eğitimde, 42'si doğrulamada. Eğitimdekilerde okuyucu dönüşün yalnız 0,37'sini, doğrulamadakilerde 0,76'sını görüyor.
- Bu yüzden viraj yerine şeride göre sapma öğretildi: 931 pencere, her biri gerçek ve bozulmuş ego geçmişiyle, donmuş Flow ve DiT'ten 6'şar aday.

## Yöntem

Özgün M11 ve mevcut uyarlama donduruldu. Yanına başlangıçta etkisiz, 7 girdili küçük bir katman eklendi. Hedef, adayların insan yoluna uzaklığı. Adım sayısı yalnız eğitim günlükleri içinde çapraz doğrulamayla seçildi. Kontrol kolunda aynı şerit bilgisi adaylar arasında karıştırıldı.

## Sonuç · doğrulama günlükleri, şeridi okunan pencereler

| Grup | n | ADE (m) | Şeritten ≥1 m sapan seçim |
|---|---|---|---|
| Viraj, gerçek geçmiş | 58 | 0,48 → 0,50 | %26 → %26 |
| Viraj, bozuk geçmiş | 58 | 0,60 → 0,60 | %24 → %24 |
| Düz, gerçek geçmiş | 95 | 0,61 → 0,57 | %19 → %21 |
| Düz, bozuk geçmiş | 95 | 1,24 → 1,26 | %27 → %32 |

Çapraz kayıp 2,841'den 2,772'ye indi, karıştırılmış kolda hiç inmedi. Yani şerit bilgisi az da olsa sinyal taşıyor, ama **hedeflenen davranışı düzeltmiyor.** Canlı sürüşe geçilmedi.

## Neden

- NAVSIM'de Flow zaten iyi: virajda ortalama ADE 0,49 m. CARLA'daki az dönme hatası bu veride neredeyse yok, bozuk geçmiş de onu yeterince üretmedi.
- Canlı çizgi okuyucusu gerçek yolda gürültülü. Öğrenilmiş adaylarda şeritten sapma ile gerçek yanal hata arasındaki korelasyon 0,18.

## Sınırlar

- Çapraz kayıp en yüksek adım sayısında (400) hâlâ iniyordu. Daha uzun eğitim denenmedi.
- Tek bir ağ boyutu ve tek bir bozma biçimi denendi.
- Doğrulama virajları yalnız 4 günlükten geliyor.

**1 Ocak 2027 eki, bağımsız denetim sonrası:**

- Bu yalıtılmış bir uyarlama deneyidir. Bütün adaylar geçerli sayıldı. M26, BEV, gerçek GRU geçmişi ve M13 sonrası yeniden seçim yoktu, aktörler etiketten geldi. Sonuç tam karar zincirine taşınamaz.
- Çapraz doğrulama günlüğe göre ayrıldı, oturuma göre değil. 28 günlük 24 oturumdan geliyor ve dört oturum iki kata düştü. Çapraz kayıp ve adım seçimi iyimser olabilir. Doğrulama günlüklerinin eğitimle ortak oturumu yok.

## Karar gerektiren konu

Hata CARLA'ya özgü. Onu içeren eğitim verisi, manifest senaryoları dışındaki CARLA yollarından üretilebilir. Bu, "yalnız 28 eğitim günlüğü" kuralını genişletir ve kullanıcı onayı ister. Onaysız yapılmayacak.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20261231_d`, 27 dosya, `SHA256SUMS` özeti `93f6d5f66b886a1c…`.
