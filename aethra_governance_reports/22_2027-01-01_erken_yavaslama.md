# 22 · Kırmızıda erken yavaşlama

1 Ocak 2027 · Sürüş kodu `0f15030` · **NO-GO sürüyor.**

## Özet

- Kırmızı tutulurken M14-B, M11'in seçtiği yolu durma noktasında rahat durabilecek hızla izliyor (D-034). Kullanıcı onayladı.
- 1 numaralı kavşakta üç denemenin ikisinde araç boyalı çizgiden **yaklaşık 3 m önce, acil fren olmadan** durdu. Üçüncüsünde süre araç çizgiye yaklaşık 13 m kala, 18,6 km/h ile giderken bitti, sonuç sayılmaz.
- Resmi CARLA ölçütünde bu duruşlar hâlâ ihlal görünür (Rapor 21): araç haritadaki kavşak sınırını geçip çizgide duruyor.

## Değişiklik

Yol, seçim ve dümen hesabı değişmedi, aynı yol üzerinde alınan mesafe sınırlandı. Tutulan bir sarı da aynı biçimde işler. Planlanan yavaşlama 2 m/s², izleyici gecikmesi için 1 s rezerv, durma noktasından 2 m önce nişan. Acil fren sınırı ve 0,95 fren aynı kaldı; geç görülen kırmızıda yine devreye giriyor. Bu üç sayı, kavşak sürüşlerinde değil, üretim izleyicisinin kapalı döngü hesabında seçildi. Oradaki araç modeli basittir.

İlk deneme, yalnız anlık hız sınırı, kapalı döngü testinde acil fren sınırına girdiği için bırakıldı.

## Canlı, 1 numaralı kavşak

| Son 30 m | Önce (`6e49098`), a / c | Sonra (`0f15030`), a / b / c |
|---|---|---|
| En yüksek hız km/h | 51 / 23 | 18 / 26 / 24 |
| En sert ivme m/s² | −13,1 / −10,2 | −3,4 / −3,6 / −5,1 |
| Acil fren adımı | 563 / 70 | 0 / 0 / 0 |
| Çizgiye kalan, duruşta | 1,0 / yaklaşık 2 m | süre bitti / yaklaşık 3 / yaklaşık 3 m |
| Koridor nedeniyle duruş (MRC) adımı | 0 / 5 | 85 / 17 / 13 |

"b" denemesinde yavaşlamanın bir kısmı koridor duruşundan geldi. Az sayıda sürüş vardır, oran çıkarılamaz. 2 numaralı kavşakta araç yine takıldı (900 adımın 356'sı MRC). Yeşilde 1 numaralı kavşakta 600 adımın 101'i MRC. Temas 0.

## Uzun sürüşler

Dört koşu: 22,8 / 9,8 / 21,6 / 20,7, ortalama 18,7 km/h. MRC 279 adım, koridor duruşu 10, acil fren ve temas 0. P95 16,4–17,5 ms, RTF 0,486–0,493. Rapor 21'de görülen 12,8 km/h düşüşü aynı koridor koduyla tekrarlanmadı. Setler arası oynama büyük olduğu için bu, kesin bir aklama değildir. Bu sürüşlerde kırmızı hiç tanınmadı.

## Testler ve kanıt

`tests/test_red_approach.py`: 4 test. İkisi önce başarısız görüldü, diğer ikisi değişmemesi gereken davranışı korur. 272 güncel, 13 karşılaştırma aracı, 351 eski test geçti. Kanıt: `/media/otonom/DATADRIVE1/taudrive_archive/20270101_p`.

## Sıradaki iş

1. Kavşaklarda takılma: `reprojected path outside corridor` (D-037).
2. Çizgisi okunamayan kavşaklarda durma yeri (D-034).
3. Resmi ölçüt ile boyalı çizgi farkı, benchmark kararıyla birlikte.
