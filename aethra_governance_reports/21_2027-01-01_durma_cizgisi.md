# 21 · Boyalı durma çizgisi, geniş koridor ve sahte şerit

1 Ocak 2027 · Sürüş kodu `ff230d8`, `59729a8`, `6e49098` · **NO-GO sürüyor.**

## Özet

- Araç kırmızıda artık yerdeki boyalı çizgiyi kameradan görüp ona göre duruyor (D-034). 1 numaralı kavşakta üç denemenin ikisinde çizgiye ulaştı ve tamponu çizgiden **1,0 m ve yaklaşık 2 m önce** durdu. Önceki iki sürüşte aynı çizgiyi 7–8 m geçmişti. Üçüncü denemede çizgiye varmadan süre bitti.
- **Resmi CARLA ölçütü bu iki duruşu yine ihlal sayar.** O ölçüt boyalı çizgiye değil haritadaki kavşak sınırına bakar. Bu kavşakta sınır, çizgiden yaklaşık 7 m önce. Ölçüt koşulmadı, sonuç ölçülen konumlardan hesaplandı.
- Çizgiyi görme mesafesi kısa. Birinci deneme 51 km/h hızdaydı, tam frenle ancak durdu. Yüksek hızda çözüm sayılmaz.

## Koridor (`ff230d8`) ve sahte şerit (`59729a8`)

Görüş şeridi ±4 m'den ±8 m'ye çıktı, arama hedefin iki yanından da başlıyor. Yan etkisi: çizgisiz 3 numaralı yolda kaldırım ve gölge şerit sanıldı, araç şeridinden yaklaşık 3 m kaydı, temas olmadı. Kabul için gereken çizgi noktası 8'den 20'ye çıktı. Aynı kayıtlarda sahte okuma 115'ten 0'a indi. Bedeli: Town12'de 478 karenin 38'i artık okunmuyor ve araç çizgisiz yolda yine hiç kalkmıyor (D-038).

| | `c8056d5` | `ff230d8` | `59729a8` |
|---|---|---|---|
| Uzun sürüş ortalaması, dört koşu km/h | 10,3 / 21,3 / 23,3 / 19,6 | 26,4 / 19,4 / 15,6 / 13,4 | 11,3 / 21,2 / 8,0 / 10,7 |
| Uzun sürüşlerde MRC adımı | 299 | 183 | 257 |
| Koridor duruşu | 16 | 14 | 10 |
| Sıcak RTF | 0,490–0,505 | 0,462–0,473 | 0,476–0,498 |

Son setin ortalaması 12,8 km/h, önceki 18,7. Bu set öncekine göre p = 0,20, önceki dört setin tümüne göre p = 0,057. Yeni eşiğin uzun sürüşlerde bir okumayı düşürdüğüne dair iz yok (`lane_missing` 0 adım), ama yavaşlama **dışlanmış değil**. RTF 0,50 hedefinin altında, 0,25 tabanının üstünde.

Ayrıca bilinen kötüleşme: bir kayıtta (isik2, 2 kırmızı) 10 m'de 1 m'den büyük hata 0'dan 26 kareye çıktı.

## Durma çizgisi (`6e49098`)

Koridor boyunca şeridin en az %70'ini kesen parlak çizgi aranır. En az 1 m arayla üç ayrı yerden görülürse onaylanır, görüntüden çıkınca yol ölçümüyle taşınır. Yalnız tutulan bir kırmızı veya sarı varken kullanılır, tek başına durdurmaz. Çizgi, lambadan gelen tahmini yalnız öne çekebilir. Yeni model yok, maliyet adım başına yaklaşık 0,5 ms.

Kayıtlı 48 kırmızı yaklaşma (Town03, 04, 05, 10HD), lamba tutulanlar içinde hedefi çizgiyi aşanlar:

| CARLA durma noktasına kalan | 3 m/s, önce → sonra (47) | 13 m/s, önce → sonra |
|---|---|---|
| 10 m | 35 → 25 | 27 → 21 (43) |
| 6 m | 35 → 18 | 28 → 16 (43) |
| 2 m | 36 → 5 | 29 → 5 (45) |
| 0 m | 36 → 8 | 29 → 7 (45) |

- Bir yaklaşmada çizginin yeri yanlış. Kalan 8 aşımın 5'inde yerde hiç çizgi okunamadı, 3'ü 0,2 m içinde.
- Çizgisi okunamayan kavşaklarda yer 7,4 m varsayıldı. Ayarlar bu kayıtlarda seçildi, ayrı doğrulama yoktur.
- Kavşaksız sekiz uzun sürüşün 292 ana karesinde yanlış çizgi 0.

## Canlı kavşaklar (`6e49098`)

Konumlar ön tampondan, CARLA durma noktasına göredir. Çizgi bu noktanın 11,6–12,2 m ilerisinde, videodan yeniden kuruldu ve gözle doğrulandı.

| Sürüş | Sonuç |
|---|---|
| 1 kırmızı, a | Noktayı 47,4 km/h ile geçti, 11,2 m ileride, çizgiden 1,0 m önce durdu. Fren 51 km/h'de başladı |
| 1 kırmızı, b | 900 adımda noktaya 10,3 m kaldı, sonuç yok |
| 1 kırmızı, c | Noktayı 8,1 km/h ile geçti, 9,4 m ileride, çizgiden yaklaşık 2 m önce durdu. Dururken kısa frenleri tekrarladı |
| 2 kırmızı, a | Noktaya 3,7 m kala süre bitti, hız 11,5 km/h, sonuç yok |
| 2 kırmızı, b | Takıldı: 900 adımın 639'u MRC |
| 1 yeşil | Yeşilde 30,8 m kala takıldı: 600 adımın 264'ü MRC |

Temas 0. Kapı koşusu geçti: P95 16,8 ms, RTF 0,493.

`59729a8` setindeki 2 kırmızı sürüşü 454. adımda "archive backlog" ile düştü. O sırada aynı diskte ağır bir ölçüm koşuyordu, en olası neden budur. Kayıt geçersiz ve saklandı.

## Testler ve kanıt

`tests/test_stop_line.py` (8 test) önce başarısız görüldü. 268 güncel, 13 karşılaştırma aracı, 351 eski test geçti. Kanıt: `/media/otonom/DATADRIVE1/taudrive_archive/20270101_n` ve `20270101_o`.

## Kırmızı çizgiler

Yol seçimi, M11, ağırlıklar ve eşik sınırları değişmedi. Harita ve lamba durumu yalnız hakemde. Eğitim yapılmadı.

## Sıradaki iş

1. Kırmızı görülünce daha erken yavaşlama: bugün araç son ana kadar hızlanabiliyor (D-034).
2. Resmi ölçüt ile boyalı çizgi arasındaki fark: benchmark kararıyla birlikte kullanıcıya sorulacak.
3. Kavşaklarda takılma (D-037), çizgisiz yol (D-038), RTF.
