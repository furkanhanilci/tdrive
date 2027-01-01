# 10 · Ölçütler

Her ölçütün tanımı, birimi ve iyi yönü. Daha geniş ölçüm sözleşmesi: [KARSILASTIRMA_METRIKLERI.md](../docs/KARSILASTIRMA_METRIKLERI.md).

## 10.1 Sürüş sonucu

| Ölçüt | Tanım | İyi yön |
|---|---|---|
| Rota tamamlama (RC) | Gidilen rota ÷ toplam rota, % | ↑ |
| İhlal çarpanı (IP) | 1'den başlar, her ihlalde katsayıyla çarpılır | ↑ |
| **Sürüş skoru (DS)** | Rota başına RC × IP, sonra rotaların ortalaması | ↑ |
| Başarı oranı (SR) | Rotayı süresinde, ihlalsiz bitirenlerin oranı | ↑ |
| Olay başarı oranı | Geçerli tetiklenen olaylardan doğru çözülenlerin oranı | ↑ |

İhlal katsayıları için [CARLA Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/) esas alınır:

| İhlal | Katsayı |
|---|---|
| Yayaya çarpma | 0,50 |
| Araca çarpma | 0,60 |
| Sabit cisme çarpma | 0,65 |
| Kırmızı ışık | 0,70 |
| Dur işareti | 0,80 |

Katsayılar ve kalan kurallar (yol dışı, rota sapması, takılma, zaman aşımı) hakem yazılırken resmî sayfayla karşılaştırılıp ön kayda sürümüyle yazılır. Rotalarımız farklı olduğu için sonuç resmî sıralamayla kıyaslanmaz.

## 10.2 Güvenlik

| Ölçüt | Tanım | İyi yön |
|---|---|---|
| Çarpışma/km | Benzersiz temas olayı ÷ km. Yaya, araç ve sabit cisim ayrı | ↓ |
| En düşük TTC | Aynı şeritte mesafe ÷ yaklaşma hızı, olay boyunca en küçüğü | ↑ |
| Kritik süre | TTC'nin 1,5 s altında kaldığı süre | ↓ |
| En küçük açıklık | Araç ile en yakın yol kullanıcısı arasındaki mesafe, m | ↑ |
| Geçiş aralığı (PET) | Çatışma alanından birinin çıkışı ile diğerinin girişi arası, s | ↑ |
| Kırmızı ihlali | Boyalı çizgiye ve CARLA sınırına göre ayrı iki sayı | ↓ |
| Şerit dışı süre | Gövdenin şerit sınırını izinsiz aştığı süre, % | ↓ |
| Kaçırılan tehlike, gereksiz fren | Hakemin tehlike kaydına göre | ↓ |

## 10.3 İlerleme ve konfor

| Ölçüt | Tanım | İyi yön |
|---|---|---|
| Ortalama hız | Yol ÷ toplam süre. Hareketli ortalama ayrıca | ↑ |
| Gereksiz duruş | Önü boş ve yeşilken duruş süresi, s | ↓ |
| Yeniden kalkış gecikmesi | Yol açıldıktan sonra 5 km/h'ye ulaşma süresi, s | ↓ |
| Takılma | Engel yokken rotayı bitirmeyi önleyen duruş, sayı | ↓ |
| Boyuna ve yanal ivme | P95 ve tepe, m/s² | ↓ |
| Jerk | Aynı filtreyle P95, m/s³. Acil fren ayrı tabloda | ↓ |

## 10.4 Sistem maliyeti

| Ölçüt | Tanım | Sınır |
|---|---|---|
| Hızlı hat gecikmesi | P50, P95, P99 | P95 ≤ 25 ms |
| Plan yaşı | Kameradan uygulamaya geçen süre, s | Raporlanır |
| RTF | Simülasyon süresi ÷ duvar süresi | Hedef ≥ 0,50. Taban 0,25 |
| GPU belleği | Kart başına tepe, MiB | Taşma 0 |
| MRC ve BRK | Denetimli duruş ve acil fren sayısı/km | Raporlanır |

Bugün RTF 0,44–0,48, yani 0,50 hedefinin altında. Sınırlılık olarak yazılır.

## 10.5 Modül ölçütleri

| Modül | Birincil | İkincil |
|---|---|---|
| VLM | Altı alanın makro F1 ortalaması | Tehlikede yanlış "yol açık" oranı, bozuk yanıt oranı, ilk sözcük ve tam yanıt süresi, bellek |
| Nesne algısı | 35 m içinde yaya ve bisikletli geri çağırması (IoU ≥ 0,50, skor ≥ 0,30) | AP50, AP50–95, kare başına yanlış kutu, ilk görülme mesafesi, süre |
| Yol üreticisi | Seçilen yolun ADE'si (4 s, m) | minADE, minFDE, şeritte kalan aday oranı, çeşitlilik, süre |
| Seçici | Seçim kaybı: seçilen adayın hatası − en iyi adayın hatası | İlk tercihin ret oranı, aile dağılımı |
| Dünya riski | Brier puanı | PR-AUC, kalibrasyon hatası, ADE/FDE, seçim değişimi |
| Yanal denetim | Yanal hata RMS, m | P95 ve en büyük hata, yön hatası, direksiyon hızı, süre |
| Boyuna denetim | Durma konumu hatası, m | Hız hatası, jerk, en küçük takip mesafesi |

- **Makro F1:** Her sınıfın F1'inin eşit ağırlıklı ortalaması. Nadir sınıfların kaybolmasını önler. Bozuk yanıt yanlış sayılır, paydadan çıkarılmaz.
- **ADE / FDE:** Yolun gerçek izden ortalama / son noktadaki uzaklığı. Birden çok doğru yol olabileceğinden çarpışma ve şeritte kalma ile birlikte okunur.
- **Brier:** Tahmin edilen olasılık ile gerçekleşen olay arasındaki karesel hata. Risk skoru önce ayrı veride olasılığa dönüştürülür.

## 10.6 Tez önerisinden gelen ölçütler

| Konu | Birincil | İkincil |
|---|---|---|
| Dil katkısı | Başarı oranı farkı | Sürüş skoru, çarpışma/km, ihlal/km |
| Görsel temsil | Rota tamamlama farkı | Jerk, seçim değişme sıklığı, tekrarlar arası oynama |
| Veri çeşitliliği | Sürüş skoru | Toparlanma oranı, şeritten sapma, tohumlar arası oynama |
| Gerekçe | Doğrulanan iddia oranı | Anlaşılırlık, güven, hareketi tahmin doğruluğu |
| Talimat | Farklı söyleyişte planın değişme oranı | Yön doğruluğu, ADE farkı |
| Görüntü bozulması | Temiz koşula göre skor kaybı | Modül doğruluğu kaybı |

## 10.7 İstatistik

| Konu | Yöntem |
|---|---|
| Birim | Canlıda rota, kayıtlı testte sahne. Aynı sürüşün kareleri bağımsız sayılmaz |
| Fark | Aynı rota veya sahnede eşli fark, ortalama ve medyan |
| Belirsizlik | 10.000 tekrarlı bootstrap, %95 güven aralığı, tohum 307. Aynı yolu paylaşan örnekler birlikte çekilir |
| Başarı oranı | Kesin McNemar testi |
| Çoklu karşılaştırma | Birincil sorular birlikte, ikinciller kendi ailesinde Holm düzeltmesi |
| Geçersiz uyaran | Ayrı sayılır, oranı her kol için verilir |
| Sistem çökmesi | Sürücüden kaynaklanırsa başarısız. Disk veya simülatör kaynaklıysa kaydı saklanır ve koşu yinelenir |

Saptanabilen en küçük fark (%80 güç, düzeltmesiz): 42 rotada yaklaşık 0,43, 30 rotada 0,53, 24 rotada yaklaşık 0,6 standart sapma.
