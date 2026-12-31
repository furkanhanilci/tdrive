# 03 · Viraj sorununun kök neden incelemesi

31 Aralık 2026 · dal `V4_aethra` · **Teşhis. Sürüş kodu değişmedi. NO-GO sürüyor.**

## Sonuç

Flow, yolu görüntüden çok **aracın kendi geçmiş hareketinden** uzatıyor. Araç viraja düz girdiğinde plan da düz kalıyor, araç dışa kayıyor ve sonraki plan yine eksik dönüyor. Plan şeritten 1 m sapınca M13 reddediyor ve araç duruyor.

M11 bu sapmayı ayırt edemiyor, çünkü girdilerinde şerit çizgisiyle ilgili bir özellik yok (`src/astra_policy.py`, `features`).

## Yöntem

73 sahne: Town03, Town04 ve Town05'te sağ, sol ve düz yol. Araç gerçek şerit merkezine yerleştirildi, üç ön kamera ve hareket geçmişi kaydedildi. Harita yalnız cetvel olarak kullanıldı. Saklı haritalara (Town01, 02, 06, 07) girilmedi. Sahneler ikiye bölündü: ilk yarıda adaylar arandı, ikinci yarıda ana bulgu doğrulandı.

**Viraj oranı**, planın 2 saniyeye kadar olan yanal kaymasının gerçek şeridinkine oranıdır. 1,0 tam dönüş demektir.

| Girdi | İlk yarı, sağ / sol (29 viraj) | İkinci yarı, sağ / sol (29 viraj) |
|---|---|---|
| Bugünkü girdi, doğru dönen geçmiş | 0,82 / 0,95 | 0,77 / 0,92 |
| Aynı görüntüler, düz geçmiş | 0,44 / 0,52 | 0,38 / 0,53 |
| Siyah görüntüler, doğru dönen geçmiş | 0,55 / 0,68 | 0,54 / 0,59 |

İkinci yarıda düz geçmiş en büyük sapmayı ortalama 0,95 m artırdı (%95 GA 0,63–1,29). Canlı sürüşlerde ölçülen oran yaklaşık 0,42 idi.

## Elenen açıklamalar

| Aday | Bulgu |
|---|---|
| Kamera açısı 70° yerine yaklaşık 64° | Fark −0,02 m, %95 GA −0,07…+0,03 (37 sahne). İlk 12 sahnedeki iyileşme tekrarlanmadı |
| "Düz git" yerine "sağa/sola dön" komutu | 12 sahnede iyileşme yok |
| Daha yüksek çözünürlük ve dar açı | Fark −0,07 m, %95 GA −0,15…+0,01. Çıkarım 1,0 s'den 2,3 s'ye çıkıyor, plan yaşı sınırıyla uyuşmuyor |
| Şerit algısının yanlış olması | 20 m'ye kadar ortalama hata 0,05–0,12 m, 73/73 geçerli |

Ek bulgu: Şerit ölçümünün P95 hatası 20 m'de 0,42 m iken 25 m'de 0,74 m ve 30 m'de 1,70 m'ye çıkıyor. Bu, D-018'deki uzak nokta reddini açıklayabilir. Eşik değiştirilmedi.

## Sınırlar

- Araç sahnelere yerleştirildi, sürülmedi. Kapalı çevrimde hatanın kendini beslemesi bu sonuçlardan çıkarımdır, ayrıca doğrulanmalı.
- Düz geçmiş ile viraj görüntüsü birlikte yapay bir durumdur. Hassasiyeti gösterir, sürüş başarısını ölçmez.
- Aynı yoldan en çok iki sahne alındı, bu yüzden güven aralıkları biraz iyimser olabilir. Tek örnekleme tohumu kullanıldı.
- DiT için aynı test henüz yapılmadı.

## Tez için anlamı

Bu, [Is Ego Status All You Need?](https://arxiv.org/abs/2312.03031) (CVPR 2024) çalışmasındaki ego bağımlılığı sorununun kendi sistemimizdeki ölçümüdür. Üreticilerin neden tek başına yeterli olmadığını ve öğrenilmiş seçim katmanının neden gerektiğini gösteren bir kanıt olarak kullanılabilir.

## Eğitimsiz A/B · işe yaramadı

Beş canlı sürüşün planları çevrimdışı tekrarlandı. Tekrar, M11'in canlı seçimlerini 122/122 aynen üretti. Şerit uyumu, M11'in zaten kullandığı iki açıklık girdisinden birine çarpan olarak verildi.

| Kol | Flow / DiT / Geo (70 hareketli plan) | Ortalama sapma | 0,6 m ve üzeri |
|---|---|---|---|
| Bugünkü M11 | 54 / 0 / 16 | 0,33 m | 13 |
| Yan açıklık girdisine şerit uyumu | 56 / 4 / 10 | 0,41 m | 21 |
| Ön açıklık girdisine şerit uyumu | 56 / 4 / 10 | 0,41 m | 21 |

Mevcut ağırlıklar bu bilgiyi doğru yönde kullanmıyor, sapma artıyor. Yöntem sürüş koduna alınmadı. Bu nedenle küçük uyarlama gerekli görünüyor.

## Sonraki adım

M11 çevresindeki küçük öğrenilmiş katmana şerit uyumunu girdi olarak vermek. Kota veya sabit "Geo seç" kuralı konmayacak, orijinal ağırlıklar korunacak. Eğitimsiz A/B tamamlandı. Sırada 28 eğitim ve 7 doğrulama günlüğüyle en çok 90 dakikalık uyarlama var. Kalibrasyon günlükleri seçimde kullanılmayacak. Kabul ölçütü canlı sürüştür: daha az plan reddi ve duruş, daha yüksek sürekli hız, temas 0.
