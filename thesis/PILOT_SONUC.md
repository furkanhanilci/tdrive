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

## Üçüncü pilot (`pilot_v4`), düzeltmelerden sonra: geçmedi

| Ölçü | Sonuç | Sınır |
|---|---|---|
| Bitişe varan | 1 / 12 | 9 |
| Geçerli plan anı | %76,5 | %90 |
| Temas | 1 | 0 |
| Virajda başarı | yok | her yönde 1 |

Kilitlenmeler çözüldü, ortalama hız 3,5'ten 6,1 km/h'ye çıktı. Kalan iki neden:

1. Reddedilen tek bir plan, hâlâ geçerli olan önceki onaylı planı da iptal ediyordu. Araç her seferinde durup yeniden kalktı. Artık önceki plan, mevcut yaş sınırına (48 tik) kadar sürülür.
2. Katman 2.000 adımda aşırı uydu. Reddedilen planların %74'ünde ham Flow planı şerit denetiminden geçecekti. Bütün kollar 600 adımla yeniden eğitilir (`ON_KAYIT.md`).

Planlayıcı seçimi aynı kuralla 600 adımda yinelenir. Ardından aynı 12 sürüş ve aynı ölçüt (`pilot_v5`).

## Dördüncü pilot (`pilot_v5`): geçmedi, ama iki ölçü sağlandı

| Ölçü | Sonuç | Sınır |
|---|---|---|
| Bitişe varan | 7 / 12 | 9 |
| Geçerli plan anı | %80,7 | %90 |
| Temas | 0 | 0 |
| Virajda başarı | sol ve sağ | her yönde 1 |

Ortalama hız 12,3 km/h. Bitmeyen beş sürüşün dördü (straight-1, straight-2, lead-1, lead-2) aynı başlangıç noktasındadır: şeride taşan eğik park edilmiş araçların bulunduğu bir sokak. Orada şerit sağa kaymış ölçülüyor ve park araçları yol üstünde görünüyor. left-2'de duran araçta plan sola yeterince dönmüyor.

Şerit seçiminde hedefe uyumun ölçeği 1 m tahminiydi. Eğitim kayıtlarından ölçüldü: gerçek şerit karelerin %99'unda hedef hattına 0,43 m'den yakın. Ölçek 0,4 m yapıldı. Hedef kaba olduğunda iki kenarı boyalı şerit korunsun diye ağırlık 0,3'ün altına inmez; bunu mevcut bir test istedi. 1 m üstü şerit hatası pilot_v5'te %5,4 → %2,3, pilot_v4'te %2,5 → %0,2, doğrulamada %0,4 → %0,2. Engel mesafesi ve 1 m plan sınırı aynı. Sıradaki deneme `pilot_v6`, aynı 12 sürüş ve ölçüt.

## Beşinci pilot (`pilot_v6`): geçmedi, öncekinden kötü

| Ölçü | `pilot_v5` | `pilot_v6` | Sınır |
|---|---|---|---|
| Bitişe varan | 7 / 12 | 3 / 12 | 9 |
| Geçerli plan anı | %80,7 | %84,3 | %90 |
| Temas | 0 | 1 | 0 |
| Virajda başarı | sol ve sağ | yalnız sol | her yönde 1 |

İki deneme arasında yalnız şerit ölçeği değişti. Fren anları iki ölçekle aynı videolarda yeniden hesaplandı: ölçülen şerit neredeyse aynı, yani farkı ölçek açıklamıyor. Frenlerin çoğunu duran park araçları başlatıyor. Yanlarından geçerken 0,5–0,8 m/s yanal hız ölçülüyor, kural sınırı 0,65 m/s. Aynı sistemin sonucu koşudan koşuya çok oynuyor; 12 sürüşlük tek bir pilot kaba bir ölçüdür. En iyi deneme seçilip öne çıkarılmaz, beşi de burada durur.

Sıradaki adım: 12 hatadan dönme sürüşü (Town12, `collect.py recover`). Öğretmen ara sıra yana itilir ve durdurulur. Bütün öğrenen kollar aynı ek veriyi alır.

### Nedeni bulunan iki hata (ana koşturucu denemesinden)

Ana koşturucu, hiçbir sınav listesinde olmayan üç Town05 rotasında denendi. Sonuçları ölçüm değildir.

1. **Duran aracın planı reddediliyordu.** Planlayıcı "yerimde duruyorum" derken noktalar birkaç santim ile bir metre arası geriye titreşiyor. Kabul denetimi 5 cm'den fazla geri giden planı reddeder. İlk rotada araç bu yüzden hiç kalkmadı (24 ret / 24). `pilot_v6`'da duran araçtaki 33 reddin 24'ünde bu titreşim var. Denetim ve sınırı değişmedi. Artık duran araçta geri kayan nokta "olduğun yerde kal" diye okunuyor (`layered.settle`), bütün öğrenen kollarda aynı. Hareketli aracın geri giden planı ve bir metreden fazla geri giden plan yine reddedilir. Kayıtlarda yeniden hesap: `pilot_v6`'da duran araçta kabul edilen plan 3'ten 21'e çıkıyor (33 ret içinde).
2. **Kural tabanlı kol (RB) ana koşturucuda hiç çalışmıyordu.** Zaman uyumsuz döngü bu kolu kabul etmiyor. RB için ayrı, her adımda karar veren bir döngü yazıldı (`steady.py`). Simülatör RB'yi beklediği için RB'nin gecikmesi yoktur, öğrenen kollar ise yaklaşık bir saniyelik planla sürer. Bu fark RB'nin lehinedir ve sonuçla birlikte yazılır.

## Yön değişikliği: hazır model (2 Ocak 2027)

Beş pilotta sınır geçilemedi. Temel sürücü olarak yayımlanmış SimLingo modeline geçildi. Aynı 12 rotada:

| Ölçü | `pilot_v6` (Flow + katman) | SimLingo, sessiz |
|---|---|---|
| Bitişe varan | 3 / 12 | 11 / 12 |
| Temas | 1 | 0 |
| Katı şeritle başarı | 3 | 5 |
| Ortalama hız | 11,0 km/h | 25,9 km/h |

Katı şerit ölçüsünde sağ viraj sürüşlerinin ikisi de başarısızdır, araç aynı yöndeki yan şeridi kullandı. Eski ölçüte göre pilot bu yüzden tam geçmiş sayılmaz. İki kavşak sürüşünde yolun %9–11'i ters yönde ya da yol dışındaydı. Varamayan sürüş (lead-2) boş yolda yeniden kalkamadı.

**İkinci sessiz deneme, iki öndeki-araç rotası.** Yeni kalkış kuralıyla lead-2 artık takılmadan yola devam etti. lead-1'de araç 55 km/h ile giderken 20 km/h'lik öndeki araca arkadan çarptı. Kalkış itmesi o sürüşte hiç çalışmadı, hata modelin. Aynı rotanın ilk sürüşünde temas yoktu. Tek bir pilottaki "0 temas" bu yüzden modelin çarpmadığı anlamına gelmez.

**Cümle yazan model, aynı 12 rota.** 12/12 varış, 0 temas, 28,7 km/h, katı şeritle 6/12. Ters yön ya da yol dışı payı iki kavşakta %9 ve %8, sol virajlarda yaklaşık %1. Sağ virajlarda yolun %73–90'ı aynı yöndeki yan şeritte geçti. Sessiz modelle arasındaki fark tek pilottan çıkarılamaz, bunu ana sürüşler ölçer.

Şerit ölçüsündeki harita sorgusu düzeltildikten sonra (2 Ocak, 03.15) cümle yazan pilotta ters yön ya da yol dışı payı kavşaklarda %8,4 ve %7,6, sol virajlarda %0'dır. Yukarıdaki %1'lik sol viraj değerleri ölçü hatasıydı.
