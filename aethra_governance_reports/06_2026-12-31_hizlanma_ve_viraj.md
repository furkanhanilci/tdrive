# 06 · Hızlanma isteği ve viraj duruşları

31 Aralık 2026 · Commit `dc98c2c` · **NO-GO sürüyor.**

## Özet

Yavaşlamadan hızlanmaya geçişte eski fren isteği CARLA denetleyicisinde kalıyordu, düzeltildi. Sürüş ortasındaki "koridor dışı" duruşların yanlış alarm olmadığı görüldü: seçilen planlar virajı yeterince dönmüyor. Bu sorun **açık**.

## 1 · Hızlanma isteği

CARLA, biriken ivme isteğini iki istek arasında saklıyor. Yavaşlarken biriken negatif istek, yeni plan hızlanma istediğinde bir saniyeye kadar etkisini sürdürüyordu. M15 artık yön değişiminde bu birikimi boşaltıyor. Hızlanmadan yavaşlamaya geçiş daha önce aynı yolla düzeltilmişti. Kazançlar değişmedi.

Canlı tezgâh, 17 adımda bir değişen aynı plan dizisi. İki kol da ikişer kez koştu, tekrarlar aynı sonucu verdi.

| Ölçüm | Eski | Yeni |
|---|---|---|
| Hızlanma isteğinin gerçekleşen oranı | 0,17 | 0,38 |
| Vites dışı en yüksek jerk (m/s³) | 88,4 | 3,4 |

4 m/s³ jerk sınırıyla, gecikmesiz bir araçta aynı oran 0,51 olurdu.

## 2 · Canlı sürüşler · 600 adım

| Koşu | Ort. / tepe km/sa | MRC adımı | Sıcak RTF | Temas |
|---|---|---|---|---|
| p1 | 14,6 / 43,2 | 43 | 0,513 | 0 |
| p2 | 11,9 / 45,6 | 26 | 0,509 | 0 |
| p3 | 22,3 / 51,8 | 48 | 0,513 | 0 |
| p4 | 7,3 / 26,6 | 51 | 0,518 | 0 |

Ortalama 14,0 km/sa, önceki beş sürüşte 11,0 idi. Koşular arası fark (7–22) bu artıştan büyük, bu yüzden **hız artışı kanıtlanmış sayılmaz.** Düşen plan ve BRK 0, hızlı P95 15,4–16,0 ms.

## 3 · Viraj duruşları

Dört sürüşte 19 denetimli duruş var. 14'ünün nedeni planın şerit koridorundan 1 m sapması. 144 plan, CARLA haritası **yalnız çevrimdışı hakem** olarak kullanılıp denetlendi. Harita sürüşe girmedi.

3 saniye sonrası için planın şerit ortasından sapması, medyan / P90 (m):

| Planlar | Seçilen | Flow | DiT | Geo |
|---|---|---|---|---|
| Hız ≥ 5 m/s (42) | 0,48 / 1,36 | 0,61 / 1,72 | 0,78 / 1,91 | 0,12 / 0,61 |
| Hız < 5 m/s (102) | 0,21 / 0,64 | 0,37 / 0,81 | 0,27 / 0,94 | 0,01 / 0,03 |
| Koridor duruşuna yol açan (13) | 1,15 / 2,74 | 1,16 / 1,69 | 0,78 / 2,02 | 0,13 / 1,03 |

- Araç plan anında şerit ortasına ortalama 0,20, en çok 0,77 m uzaktaydı. Duran, aracın kendisi değil planı şeritten çıkaran karardır. **M13 eşiği gevşetilmeyecek.**
- 13 planın 9'u Flow. Onlarda aynı kareye ait Geo adayları şeritte kalıyordu, M11 seçmedi.
- Kalan 4'ü Geo ve hepsi 11 m/s üstünde. Çizgi okuması 22 m'de bittiği için uzak noktaların zayıf kaldığı düşünülüyor. Doğrulanmadı.

## Sıradaki iş

M11'in viraj verisiyle küçük uyarlaması. Eğitim ve seçim yalnız NAVSIM günlükleriyle yapılacak. Bu senaryonun kayıtları manifestte olduğu için eğitime girmeyecek. "Virajda Geo seç" gibi bir kural yazılmayacak.

## Açık kalanlar

- Sıcak RTF dört sürüşte de 0,50 üstünde, ama pay dar.
- p3 tepe hızı 51,8 km/sa.
- p4'te olağan duruşta teker kilitlenmesi yine görüldü (jerk 165 m/s³, D-021).

## Kanıt

Testler: 177 güncel, 13 benchmark, 351 eski test geçti. 100 adımlık kapı temassız tamamlandı. Kayıtlar `/media/otonom/DATADRIVE1/taudrive_archive/20261231_c` altında, 1291 dosya, `SHA256SUMS` özeti `8cbbf80cffd92669…`.
