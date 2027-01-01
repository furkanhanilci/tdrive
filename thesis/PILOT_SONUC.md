# Tek planlayıcı pilotunun sonucu

Pilot, 24 sürüşün tamamı koşulmadan durduruldu. Flow 12 sürüşün ikisini (kavşak) tamamladı; iki yoğun trafik sürüşü uygun yol bulunamadığı için hiç başlamadı. DiT'nin pilotu koşulmadı.

| Sürüş | Yol, 30 s | Ortalama hız | Temas |
|---|---|---|---|
| Flow, kavşak 1 | 6 m | 0,7 km/h | 0 |
| Flow, kavşak 2 | 8 m | 1,7 km/h | 0 |
| Flow, sol viraj (ön deneme) | 30 m | 3,6 km/h | 0 |

**Okuma:** Duran araçta Flow'un planı "git" ile "dur" arasında gidip geliyor. Tek başına sürücü olarak kullanılamaz. Bu, 12 sürüşlük ölçüte göre verilmiş resmi bir karar değildir, çünkü pilot tamamlanmadı.

**Karar:** Onaylanan tasarımda donuk plan zaten küçük katmanın girdisidir. Aynı geçme ölçütü, katman eğitildikten sonra bütün sisteme uygulanacak. Temel planlayıcı (Flow veya DiT), Town15 doğrulama kayıtlarında öğretmene uzaklığa göre seçilecek. Ana test rotalarına bakılmayacak.

## Sonraki adımın kuralı (doğrulama kayıtlarından önce yazıldı)

1. Uzman kaydı ancak temassızsa, yolunun %1'inden azında şerit dışındaysa ve tamamlanmışsa eğitime girer. Elenenler ayrı klasörde saklanır ve sayısı yazılır. En az 18/20 eğitim ve 4/5 doğrulama kaydı gerekir.
2. V3 katmanı Flow ve DiT için aynı kayıtlarla, üç tohumla eğitilir. Town15'te düzeltmeden sonra öğretmene ortalama uzaklığı küçük olan planlayıcı seçilir (`thesis/choose.py`).
3. Seçilen planlayıcı + V3 (tohum 307), `PILOT.md`'deki 12 sürüş ve aynı geçme ölçütüyle sınanır.
