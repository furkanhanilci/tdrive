# 16 · Geo yolları araçtan başlamıyordu

1 Ocak 2027 · Kod düzeltildi, kayıtlı karelerde denetlendi, **canlı sürülmedi** · **NO-GO sürüyor.**

## Hata

Geo, yolu aracın bulunduğu yerden değil, okunan şeridin ortasından başlatıyordu. Araç ortadan kaymışsa aday, ilerlemeden yana sıçrıyordu. Sürüş s2'de dururken seçilip M13'ten geçen plan: ileri 0,01 m, yana 0,75 m.

Son 12 sürüşte (r, s, t; 430 plan) Geo adaylarının 516 / 2.580'i böyleydi, 7'si seçilip uygulandı. Koridor kapısı bunları yakalayamaz, çünkü yol zaten koridorun ortasında görünüyor.

## Düzeltme

`src/astra_policy.py`, `geometry`: yol araçta ve aracın yönünde başlıyor, `max(8 m, 3 s × hız)` içinde şerit ortasına yumuşakça katılıyor. Altı hız profili ve aday sayısı aynı. M11, M12, M13 ve eşikler değişmedi, Geo'ya öncelik verilmedi.

## Önce ve sonra, aynı 430 kare

Eski kod 430 karenin hepsinde kayıttaki Geo'yu birebir üretti, karşılaştırma buna dayanıyor.

| | Önce | Sonra |
|---|---|---|
| Yana sıçrayan aday | 516 / 2.580 | **0** |
| Koridor kapısından geçen aday | 2.580 | 2.565 |
| Hakem şeridine en büyük sapma, ortalama | 0,13 m | 0,32 m |
| Aynısı, 0,4 m'den fazla kaymış araçta (81 kare) | 0,12 m | 0,69 m |
| Gereken en yüksek yanal ivme | ölçülmedi | 2,4 m/s² |

Sapmanın büyümesi beklenen sonuçtur. Eski küçük değer, yolun şeride ışınlanmasından geliyordu. Yeni değer aracın gerçek kaymasını taşıyor.

## Sınırlar

- **s2'nin bütünü açıklanmadı.** İlk yana dönüş, seçilmiş bir Flow planıyla başladı. Sıçrayan Geo planları sonra geldi. D-035 açık.
- Yeni Geo'nun M11 seçimlerini nasıl değiştirdiği ve hıza etkisi ölçülmedi. Seçici eski Geo özellikleriyle eğitildi.
- 50 km/h'de 0,75 m ve 12° birlikte olursa katılım 3,7 m/s² ister, M13 3,2 üstünü reddeder. Kayıtlarda 8 m/s üstünde en büyük kayma 0,59 m ve 3,6° idi. Testin ivme sınırı 2 m/s² kaldı, yüksek hız girdileri bu aralığa çekildi.
- Flow'da 7, DiT'te 173 benzer aday var. 3 Flow planı seçildi. Dokunulmadı, ayrıca incelenecek.
- Kayıtlar `general-medium-52` geliştirme sürüşleridir. Yalnız hata bulma ve doğrulama için kullanıldı, eğitim ve ayar yapılmadı.

## Son 12 sürüşte koridor duruşları

Koridor duruşu yaşanan 45 planda: 20'sinde havuzda iyi bir Flow veya DiT adayı vardı, seçilmedi. 14'ünde yalnız Geo iyi görünüyordu. 11'inde plan hakeme göre şeritteydi; bunların 10'u s sürüşlerinde. Şeritten sapan 37 planın 34'ü ilk 2 saniyede şeritteydi, sapma plan eskirken ortaya çıktı. "Yalnız Geo iyi" sayısı eski Geo ile hesaplandı, sıçrama yüzünden olduğundan iyi görünebilir.

Buradan çıkan sonuç: sıradaki en büyük kazanç **plan gecikmesinde ve seçimde**, şerit okumasında değil.

## Testler ve kanıt

Yeni test `tests/test_geometry_start.py`, düzeltmeden önce başarısız görüldü. Eski takım 351 geçti. `/media/otonom/DATADRIVE1/taudrive_archive/20270101_i`, `SHA256SUMS` özeti `48551d4920ab7a8b…`.

## Sıradaki iş

Bilgisayar yeniden başladıktan sonra: kapı koşusu, ardından aynı rotada dört uzun sürüş. Gecikme çözümlemesi CARLA olmadan sürebilir.
