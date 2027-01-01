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

## İkinci pilot: Flow + V3 (tohum 307), 1 Ocak 2027: geçmedi

Seçim kuralı Flow'u seçti: Town15'te öğretmene ortalama uzaklık 1,27 m, DiT için 1,62 m. Kayıt denetimi 20/20 eğitim, 4/5 doğrulama.

| Ölçü | Sonuç | Sınır |
|---|---|---|
| Bitişe varan | 1 / 12 | 9 |
| Geçerli plan anı | %64,5 | %90 |
| Temas | 2 | 0 |
| Virajda başarı | yok | her yönde 1 |

Karar ilk basıldığında temas 0 görünüyordu. Hakem, sürüşü bitiren son karedeki teması saymıyordu. Düzeltilince iki temas çıktı; ikisinde de yavaş giden araca arkadan gelen trafik değdi.

**Nedenler (kayıtlardan):**

| Neden | Sürüş | Düzeltme |
|---|---|---|
| Şerit okuyucu park cebi çizgisini şerit kenarı sandı (1,2–2 m), doğru planlar reddedildi | straight-1, lead-1, lead-2, junction-1, junction-2 | Adaylar arasında seyrek hedefe giden şerit tercih edilir. 1 m sınırı aynı |
| Tabela veya zemin boyası "sarı ışık" sanıldı, duruş hiç bırakılmadı | left-1, right-2; left-2 ve dense-2 yavaşladı | Yalnız sarıyla başlayan duruş 5 s içinde kırmızıya dönmezse bırakılır. Kırmızı kuralı aynı |
| Flow ve katman sağa giden şeride yeterince dönmedi | dense-1 | Düzeltilmedi, planlayıcı hatası |
| Kalkarken arkadan/yandan temas | straight-2, right-1 | Düzeltilmedi |

Şerit düzeltmesi 36 kayıtta ölçüldü (duran kareler sayılmadan, 1 m üstü hata): pilot %3,4 → %0, eğitim %0,8 → %0,2, doğrulama %0,4 → %0,4. Katman yeniden eğitilmedi.

Üç sürüş de kapanış belleği denetimine takıldı (72–112 MiB). Artışın CARLA'nın kendi dokuları olduğu süreç ölçümünden görüldü. Sınır 64 MiB kaldı, CARLA'nın kendi değişimi düşülüyor.

Pilot bu düzeltmelerden sonra aynı 12 sürüş ve aynı ölçütle yinelenir (`pilot_v4`).
