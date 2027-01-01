# 13 · Süre optimizasyonu

Karar: Kullanıcı, 1 Ocak 2027. Modüller **ayrı ayrı ve kayıtlı sahnelerde** ölçülür. Kapalı çevrim yalnız sistem iddiası gereken yerde kullanılır. Bu belge önceki koşu sayılarının yerine geçer. Araştırma soruları azalmaz.

## Sonuç

| | Önce | Şimdi |
|---|---|---|
| Canlı sürüş | 858–1.026 | **en çok 640** |
| Sürüş süresi, RTF 0,45 | yaklaşık 89–118 saat | **yaklaşık 26 saat** |
| Model yükleme, sürüş başına 0,5 dk | 7–9 saat | yaklaşık 5 saat |

Süreler üst bütçedir. Yeniden koşular, harita değiştirme ve veri toplama dahil değil.

## Ne değişiyor?

| No | Adım | Kazanç | Bedeli |
|---|---|---|---|
| 1 | 12 maraton rota ana karşılaştırmadan çıkar, 4'ü yalnız tam sistemle dayanıklılık testi olur | Kol başına 5 saat. Maratonlar sürenin %71'i | Uzun yol için kural tabanlılara karşı iddia kurulmaz |
| 2 | Ablasyon önce kayıtlı karede yapılır. Yalnız kararı değiştiren kollar canlı koşar | En az 26 saat | Kararı değiştirmeyen modül için sürüş skoru verilmez |
| 3 | VLM, algı, yol üreticisi, seçici ve risk karşılaştırması tamamen çevrimdışı | Canlı süre 0 | Sürüş iddiası kurulmaz |
| 4 | Bütün modüller aynı sahne kaydını kullanır | Tek veri toplama | Yok |
| 5 | Çevrimdışı çıkarım iki GPU'da paralel, canlı sürüş yokken | Yaklaşık yarı süre | Süre ölçümleri ayrıca tek başına alınır |
| 6 | Rota bitince veya araç kurtarılamaz biçimde takılınca koşu biter | Ölçülecek | Takılma sınırı ön kayda yazılır, bütün kollarda aynıdır |
| 7 | Sürüşler gözetimsiz kuyrukta art arda koşar | Gündüz makine boş kalmaz | Yok |

Tam sistem canlı koşarken aynı makinede başka iş çalışmaz. Plan gecikmesi duvar saatine bağlı olduğundan bu, sonucu değiştirir.

## Hangi iddia hangi testten gelir?

| İddia | Yeterli test | Kapalı çevrim |
|---|---|---|
| "Bu VLM sahneyi daha doğru yorumluyor" | Etiketli sahneler | Gerekmez |
| "Bu algılayıcı daha az yaya kaçırıyor" | Etiketli sahneler | Gerekmez |
| "Üçlü havuzda daha iyi yol var" | Kayıtlı sahneler | Gerekmez |
| "Bu modül kararı değiştiriyor" | Karar tekrarı | Gerekmez |
| "Bu modül sürüşü iyileştiriyor" | Yeterli değil | **Gerekir** |
| "Sistem kural tabanlıdan iyi" | Yeterli değil | **Gerekir** |

Modülleri ayrı ölçmek literatürde yaygındır: algıda AP, planlamada ADE veya [NAVSIM](https://github.com/autonomousvision/navsim) ölçütleri. Ancak çevrimdışı başarı tek başına kapalı çevrim başarısını göstermez. Tezde iki kanıt türü ayrı tablolarda verilir.

## Ablasyonda eleme kuralı

Sekiz kolun tamamı aynı kayıtlı karelerde denenir. Kural sonuçtan önce sabittir:

1. Seçilen yol karelerin **en az %5'inde** değişiyorsa kol canlı aday olur.
2. Adaylardan en çok değiştiren **üçü** 20 küçük ve orta rotada koşar.
3. Diğerleri için tezde "karar etkisi şu kadar, sürüş etkisi ölçülmedi" yazılır.

## Yeni canlı koşu listesi

| Koşu | Hesap | Sürüş | Saat |
|---|---|---|---|
| Pilot | 6 rota × 3 kol | 18 | 1,2 |
| **Ana karşılaştırma** | 30 rota × 3 kol | 90 | 6,2 |
| Dayanıklılık | 4 maraton × tam sistem | 4 | 1,7 |
| Oynama ölçümü | 10 küçük × 3 kol × 2 tekrar | 60 | 0,7 |
| Odak kümesi | 24 × 3 | 72 | en çok 5,3 |
| RB-1 eksik harita | 6 | 6 | en çok 0,4 |
| Gecikme | 10 küçük × 3 | 30 | 0,4 |
| Ö1 · dil (`no_language`) | 30 | 30 | 2,1 |
| Ö2 · temsil (`pixel_only`, `structured_only`) | 30 × 2 | 60 | 4,1 |
| Ö3 · veri | 4 kol × 3 tohum × 10 küçük | 120 | 1,4 |
| Talimat | 10 × 3 | 30 | 0,4 |
| Görüntü bozulması | 10 × 2 × 3 | 60 | 0,7 |
| Ablasyon, elemeyi geçenler | en çok 3 × 20 | 60 | 1,7 |
| **Toplam** | | **640** | **yaklaşık 26** |

`no_text` ve `no_m03` yalnız karar tekrarında ölçülür. Elemeyi geçerlerse ablasyonun üç canlı kolu arasına girebilirler.

**Ana küme:** Kilitli listedeki 10 küçük, 10 orta ve 10 büyük rotanın tamamı. Sonuca göre seçilmez. 90 olay durağı, 7 harita, 14 saklı aday ve 16 görülmüş bölge içerir. 30 rotada %80 güçle saptanabilen en küçük fark yaklaşık 0,53 standart sapmadır (42 rotada 0,43). Kalan 8 maraton rota zaman kalırsa koşulur.

## Çevrimdışı ölçümler

| İş | Örneklem | Canlı sürüş |
|---|---|---|
| Ortak kayıt | Hedef 600 sahne, Town03/04/05/10HD | Bir kez toplanır |
| VLM'ler | 600 sahne, önce 100 | Yok |
| Nesne algısı | Aynı 600 sahne | Yok |
| Yol üreticileri, seçici, risk | Aynı sahneler | Yok |
| Ablasyon elemesi, `no_text`, `no_m03` | Aynı sahneler | Yok |
| Talimat ve görüntü bozulması | Aynı sahnelerin alt kümesi | Kısa canlı test ayrıca |
| Yanal ve boyuna denetim | Denetim tezgâhı | Tam sistem gerekmez |

## İş sırası

1. Sürümü dondur.
2. Ortak sahne kaydını topla, çevrimdışı karşılaştırmaları başlat. **İlk tez tabloları buradan gelir.**
3. Koşturucuyu ve hakemi tamamla, pilotu koş.
4. Ölçütleri sabitle, ana karşılaştırmayı ve öneri sorularını kuyruğa al.
5. Elemeyi geçen ablasyon kollarını koş.
