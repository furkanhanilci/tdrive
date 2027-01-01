# 24 · Virajdaki çarpışma ve 60 km/h tavanı

1 Ocak 2027 · Canlı set `b75a2ba` (sürüş kodu `a88bca7`), tavan denemesi `cc0cff7` · **NO-GO sürüyor.**

## Özet

| İş | Sonuç |
|---|---|
| 49 km/h'de virajdan çıkma | Düzeltildi. Altı uzun sürüşte temas 0 |
| Ortalama hız | 25,8'den **28,0 km/h**'ye çıktı, hedef yaklaşık 30 |
| 60 km/h tavanı | Kodda var, **kapalı**. Canlıda etkisi yok |
| Otoyolda 32 km/h'yi geçememe | Nedeni bulundu, **açık** (D-043) |

## 1 · Çarpışma

**Neden:** Bitmek üzere olan duruş planının kalan kısmı çok kısaydı. Direksiyon bu kısa parçaya bakınca soldaki virajda sağa döndü (−0,036'dan +0,045 rad'a). Ardından denetimli duruş (MRC) bu yanlış açıyı durana kadar tuttu.

**Düzeltme:** Direksiyon, biten planın ardından kameranın ölçtüğü şeride paralel devam eder. Hız yine M11'in planını izler. MRC de ölçülen şeridi izler (kullanıcı onayı). Kinematik testte şeritten sapma 3,5 m'den 0,6 m'nin altına indi.

İlk açıklamam yalnız MRC'yi suçluyordu. Canlandırma testi eski kodla da geçince eksik olduğu anlaşıldı.

| Canlı set, `general-medium-52`, 600 adım | Önce (`0944007`) | Sonra |
|---|---|---|
| Temas | 6 sürüşün 1'i | 0 / 6 |
| Ortalama hız | 25,8 (tamamlanan 5) | 28,0 (25,6–31,8) |
| MRC adımı | – | 0–33 |
| BRK adımı | – | 0 |
| Hızlı hat P95 | 17,3–19,5 ms | 18,6–19,2 ms |
| RTF | 0,44–0,46 | 0,47–0,49 |

Kavşaklar: 1 yeşilde geçti, sonra çizgisiz yerde durdu. 1 kırmızıda CARLA sınırını 9,3 m geçip durdu, önceki setle benzer. 2 yine takıldı (D-037).

**Sınır:** Altı tekrar aynı boş yolda. Çarpışma olasılığının sıfır olduğunu göstermez. `set_mrc` adlı ilk deneme, disk başka bir aramayla meşgulken kesildi (4 sürüşün 3'ü yarım). Kaydı duruyor, sonuçlara katılmadı.

## 2 · 60 km/h tavanı

Tavan yalnız koşu isterse açılır. Koşul: çizgisi 50 m'ye kadar okunan düz yol, 60 m boşluk, kırmızı ışık yok, hepsi 1 s boyunca. Kilitli rotalar istemez, onlarda sınır 40 veya 50 kalır.

Town04 otoyolunda dört deneme: tepe 29,8–32,3 km/h, ortalama 15,3–23,4. **Tavan hiç kullanılmadı.** Park etmiş araca da hiç yaklaşılamadı, o sınama yapılmamış sayılır. 70 km/h bu yüzden denenmedi.

## 3 · Hız neden takılıyor?

| Araç hızı | Flow'un önerdiği | DiT'in önerdiği | Seçilen |
|---|---|---|---|
| 31 km/h, otoyol | 27–33 | 30–35 | çoğunlukla Flow |
| 49–50 km/h, `general-medium-52` | 50–52 | 46–49 | çoğunlukla Flow |

Otoyolda ana karelerde hiçbir aday reddedilmedi. Hazır eğitilmiş planlayıcılar son hızı sürdürüyor, hedef hızı bilmiyor. Hızlanan Geo adayı (42 km/h) havuzda var, M11 onu otoyolda seçmedi.

Çözüm ya planlayıcıya hedef hızı öğretmek ya seçiciyi yeniden eğitmektir. Hızlı adaya elle öncelik vermek kırmızı çizgidir. Tezde sınırlılık olarak kalır.

## 4 · Dondurulan sürüm

Son kodla kabul seti yeniden koşuldu (`21b7f74`):

| Ölçü | Sonuç | Sınır |
|---|---|---|
| Temas, 6 uzun sürüş ve 3 kavşak denemesi | 0 | 0 |
| Ortalama hız | 27,6 km/h (26,2–31,6) | yaklaşık 30 |
| Hızlı hat P95 | 18,5–19,0 ms | ≤25 ms |
| RTF, uzun sürüşler | 0,50–0,52 | hedef 0,50 |
| BRK | 0 | – |

Kavşak sonuçları değişmedi: 1 yeşilde geçti, 1 kırmızıda CARLA sınırını aştı, 2'de takıldı. 2 numaralı sürüş bir kez daha koşuldu, sonuç aynı.

Etiket: `tez-surus-v1`. Bu, **karşılaştırma için dondurulmuş sürüm** demektir, hazır veya güvenli sürüm demek değildir. NO-GO sürer.
