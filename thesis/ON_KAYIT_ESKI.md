# Ön kayıt: ana sürüşler

> Bu taslak hiç kilitlenmedi ve kullanılmadı. Yerini 2 Ocak 2027de `ON_KAYIT.md` aldı. Nedeni `PILOT_SONUC.md` içinde.

**Durum: taslak.** İlk ana sürüşten önce kilitlenir. O ana kadar yalnız Town12 ve Town15 sonuçları görülür. Tek istisna: ana koşturucunun teknik denemesi için hiçbir sınav listesinde olmayan üç Town05 rotası sürüldü (cognition-small-29, perception-small-08, surround-small-14). Bu denemede iki hata bulundu ve düzeltildi, ayrıntı `PILOT_SONUC.md`.

## Sorular ve birincil ölçüler

| Soru | Karşılaştırma | Birincil ölçü | Rota | Tohum | Sınama |
|---|---|---|---|---|---|
| Ö1 · Dil | V2 − V1 | Başarı oranı | 30 | 307 | Kesin McNemar |
| Ö2 · Temsil | S0 − V2 | Rota tamamlama | 30 | 307 | Eşli işaret çevirme |
| Ö3 · Öğrenme | E3 − E0 | Sürüş puanı | 10 küçük | 307, 431, 719 ortalaması | Eşli işaret çevirme |

Üç p değeri birlikte Holm ile düzeltilir. Her fark için 10.000 çekimli %95 bootstrap aralığı verilir. V3 − RB, E1 − E0, E2 − E0 ve V3 − V2 tanımlayıcıdır.

Diğer iki tohumda V1, V2, V3 ve S0 on küçük rotada sürülür. Bu bir duyarlılık testidir.

## Ayrı dil testi

On iki yeni kısa rota, `thesis/language_routes.json`. Hepsi daha önce hiç kullanılmamış ayrılmış adaylardan. Her birinde 25–75. metrede tek kavşak dönüşü var, altısı sola altısı sağa. Liste, eğitilmiş herhangi bir sistem sürülmeden önce sabit tohumlu kuralla seçildi.

| Koşul | Planlayıcı | Katman | Tohum |
|---|---|---|---|
| V1 | "Düz git" | Komutu görmez | 3 |
| V2 | Gerçek komut | Gerçek komut | 3 |
| V2, başka sözlerle | Gerçek komut | Komut başına on söyleyişten biri | 307 |
| V2, yanlış komut | Ters yön | Ters yön | 307 |

Bu rotalar dilin işe yarayacağı durumlar için özellikle seçildi. Bu yüzden sonuç ayrı tabloda verilir, Ö1'in birincil cevabına katılmaz. Yanlış komut koşulunda sayısal hedef doğru kalır.

## Kavşakta güvenlik denetimi

Plan, kameranın gördüğü şeridin ya da dönüş eğrisinin 1 m yakınında olmalıdır. Yalnız eğriye uyan plan en çok 20 km/h ile sürülür. Kural bütün kollarda ve RB'de aynıdır (`thesis/junction.py`).

## Kollar

| Ad | Girdi | Eğitim |
|---|---|---|
| V1 | Donuk plan, hareket, hedef, görüntü | Tek geçiş |
| V2 | V1 + komut ve sahne cümlesi | Tek geçiş |
| V3 = E0 | V2 + algılanan şerit | Tek geçiş |
| S0 | V3'ten görüntü çıkarılmış | Tek geçiş |
| E1 / E2 / E3 | V3 | Artırma / üç DAgger turu / ikisi |
| RB | RB-2, haritasız kural sistemi | Yok |

Bütün öğrenen kollar 600 adım ve 32'lik grup kullanır. E2 ve E3'te 240 + 3 × 120. Sayı önce 2.000'di. Geçmeyen iki pilottan sonra, hiçbir ana sürüş yapılmadan, Town15 doğrulama kayıtlarında üç tohumla yeniden seçildi. 1 m'den fazla yana sapan plan payı 2.000 adımda %10,5, 600 adımda %4,8, katmansız Flow'da %2,6'ydı. İlerleme hatası aynı kaldı (2,1 m; katmansız 4,1 m).

Duran aracın planında geriye titreşen nokta "olduğun yerde kal" diye okunur (`layered.settle`). Hareketli araçta ya da bir metreden fazla geri giden planda bu yapılmaz, o plan reddedilir. Kural bütün öğrenen kollarda aynıdır.

Eğitim verisine 12 hatadan dönme sürüşü (Town12) eklenebilir. Kural, kayıtlar görülmeden kondu: eklenen veri, Town15'te öğretmene ortalama uzaklığı büyütmüyorsa kullanılır, büyütüyorsa kullanılmaz. Hangisi seçilirse bütün öğrenen kollar aynı veriyle eğitilir.

RB her simülatör adımında karar verir ve simülatör onu bekler, yani gecikmesi yoktur. Öğrenen kollar yaklaşık bir saniyelik planla sürer. Bu fark RB'nin lehinedir ve sonuçla birlikte yazılır.

Bir anahtar karede plan reddedilirse araç, aynı planlayıcının son onaylı planını sürer. Plan yaşı sınırı (48 tik), engel ve şerit denetimi her tikte yeniden uygulanır. Acil durum bu hakkı bitirir. Kural bütün tez kollarında aynıdır ve kayıtta `kept` ile görünür.

## Puan

Sürüş puanı = tamamlanan yol (%) × ceza. Yaya teması 0,50, araç 0,60, sabit cisim 0,65, kırmızı ışık 0,70, ayrıca 1 − şerit dışı yol payı. Başarı: yolun tamamı, temas yok, kırmızı geçiş yok, şerit dışı %1'den az. Bu yerel bir puandır, CARLA sıralamasıyla karşılaştırılamaz.

Sürüş şu hâllerde biter: varış, süre sonu, açık yolda 15 saniye takılma, rotayı kaybetme. Süre içinde bitmeyen veya takılan sürüş geçerlidir ve sayılır. Simülatör arızası bir kez yinelenir, arızalı kayıt saklanır.

## Bilinen sınırlar

- Ambulans, geç niyet, gecikmiş işçi ve yarım yazma olayları sahnelenmez. Rotaları olaysız sürülür.
- V1'de donuk planlayıcıya sabit "düz git" verilir ve katman komut sözcüğünü görmez. V2, V3, S0 ve E kollarında planlayıcı gerçek komutu duyar, katman da görür. Sayısal hedef noktası bütün kollarda vardır. V1 yine de görsel-dil eğitimli bir modelin özelliklerini kullanır.
- Komut sözcüğü hedef noktasının açısından türetilir. Bu yüzden dil, dönüş yönü için sayısal hedefe göre yeni bilgi taşımaz. Ek bilgi sahne yorumundan gelebilir.
- Katman planı hızlandırabilir, yavaşlatabilir, 1,5 m kaydırabilir ve en çok 0,2 1/m bükebilir. Yetki bütün kollarda aynıdır. Bükme yetkisi eğitimden önce eklendi, çünkü 30 rotanın 21'inde toplam 111 kavşak dönüşü var.
- Öğretmen hakem bilgisini kullanır ve yalnız eğitimde vardır.
- 30 rotada %80 güçle görülebilen en küçük fark yaklaşık 0,53 standart sapmadır. On rotada bu daha büyüktür.
