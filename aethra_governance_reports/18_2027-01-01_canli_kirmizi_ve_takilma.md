# 18 · Canlı kırmızı ışık ve Geo düzeltmesinin açtığı takılma

1 Ocak 2027 · Sürüş kodu `3b188f2`, bu turda değişmedi · **NO-GO sürüyor.**

## Özet

- **Kırmızıda doğru durduğu kanıtlanmadı.** Dört kavşağın yalnız birinde araç ışığın önüne kadar geldi. Orada çizgiyi geçmedi, ama yavaşlamayı ışık değil koridor duruşu (MRC) başlattı. Aynı yerde yeşilde de geçmeden yavaşladı.
- **Geo düzeltmesi (D-036) bir gerileme açtı.** Koridor yanlış okunup araç ortadan 1 m'den uzak görünürse, araçtan başlayan hiçbir aday kapıdan geçemiyor. Araç bir daha kalkamıyor. Rapor 17'nin dört sürüşünde bu durum hiç oluşmadığı için orada görülmedi.
- **Çizgisiz yolda araç hiç kalkmıyor.**

## Yöntem

Town04, dört kavşak, ana kararla aynı sürüş kodu. Kavşaklar sonuçlara bakılmadan, sabit tohumla (5) sıralanan listenin ilk dördüdür. Araç duran halde, orta noktası durma noktasından 66–80 m (yol boyunca) geride başladı. Bütün ışıklar ya kırmızı ya yeşil tutuldu. Kırmızı 700, yeşil 450 adım. Işık durumu ve durma noktası yalnız hakem kaydındadır. Dinamik aktör yok. Aşağıdaki "kalan" uzaklık, durma noktasının yönünde ölçülen düz uzaklıktır, virajlı yolda yol uzunluğundan kısadır.

## Sonuç

| Kavşak | Işık | Tepe km/h | Kalan m, ilk → son | MRC adımı | Ne oldu |
|---|---|---|---|---|---|
| 1, düz | kırmızı | 35,4 | 77,7 → 3,8 | 125 / 700 | Geçmedi. 26,9 ve 21,3 m'de de neredeyse durdu |
| 1, düz | yeşil | 34,2 | 77,7 → 6,3 | 26 / 450 | Geçmedi, son hız 2,3 km/h |
| 0, viraj | kırmızı | 8,9 | 41,3 → 27,8 | 52 / 700 | Işığa varmadı |
| 0, viraj | yeşil | 17,4 | 41,3 → 30,6 | 39 / 450 | Işığa varmadı |
| 3, çizgisiz | ikisi de | 0,0 | 73,6 → 73,6 | tümü | Hiç kalkmadı |
| 2, viraj | kırmızı | 17,4 | 40,5 → 40,2 | 499 / 700 | Kalıcı takıldı |
| 2, viraj | yeşil | 9,0 | 40,5 → 40,0 | 138 / 450 | Virajda durdu |

Sekiz sürüşte temas, acil fren ve kırmızıda geçiş yok. Kırmızıda geçiş olmaması başarı sayılmaz, çünkü araç çoğunlukla ışığa varmadı.

## Işık (D-034)

1 numarada kırmızı ilk adımdan tanındı. Takipçinin önündeki boşluk 38–46 m kala gerçeğe yakındı (38,4 m'de 37,4 m), sonra bozuldu: 18,2 m kala 40,8 m, 3,9 m kala 21,4 m. Yani araç yalnız ışığa göre dursaydı çizginin yaklaşık 17–23 m ilerisini hedefleyecekti. Rapor 13'teki ölçümle uyumlu. Kırmızı sahnede 16 adımda "yeşil" okundu.

## Takılma (D-036, D-037)

Kayıtlı kareler üretim koduyla yeniden hesaplandı, CARLA şeridi yalnız hakemdir.

- 2 numara, kırmızı: 43 karenin 28'inde hiçbir Flow, DiT veya Geo adayı ön kapıdan geçmedi. Bu 28 karenin hepsinde eski Geo geçerdi.
- Duran araçta gerçek kayma 0,28 m ve 12°, okunan kayma 1,26–1,45 m. Asıl kaynak yanlış koridor okumasıdır. Okuma önceki karenin sonucuna dayandığı için araç dururken kendini düzeltmiyor.
- Eski Geo kapıyı ancak şerit ortasına ışınlandığı için geçiyordu. O planla aracın gerçekten yola devam edeceği gösterilmedi.
- Yeşilde aynı virajda 27 karenin 2'sinde aynı durum var.
- u1–u4'ün 144 karesinde bu durum 0.

**Karar:** Eski Geo geri alınmadı, çünkü bilinen bir hatayı (yana sıçrama) geri getirir. Kapının 1 m eşiği gevşetilmedi. D-036 yeniden açıldı.

## Çizgisiz yol (D-038)

3 numaralı yolda şerit çizgisi yok. Koridor 41 karenin hiçbirinde okunamadı, M13 bütün planları `lane_missing` ile reddetti. Araç güvenli biçimde duruyor ama sürüş yok. Bu, tam rotalarda doğrudan başarısızlık demektir.

## Sınırlar

Tek harita, dört kavşak, kol başına bir sürüş, gündüz. Yeşil koşular daha kısa. Kırmızıda 400 adımlık bir ön deneme çizgiye varmadan bitti, ilk kurulum da ortam değişkeni eksik olduğu için başlamadan kesildi. İkisi de arşivdedir. Town04 geliştirme haritasıdır; eğitim ve ayar yapılmadı.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_k`, 2.586 dosya, `SHA256SUMS` özeti `47649e4dd4bbb…`. Betikler: `isik.py`, `isik_ozet.py`, `takil.py`.

## Sıradaki iş

1. Koridorun virajda ve dururken yanlış çizgiye kilitlenmesi (D-037). Önce bu karelerle başarısız test, sonra düzeltme. Eşik değişmeyecek.
2. Aynı dört kavşağı yeniden sürmek.
3. Çizgisiz yol (D-038): yüklü modellerin yol yüzeyi çıktısı yeterli mi, ölçmek.
4. Durma yeri (D-034).

Testler: 234 güncel, 13 karşılaştırma aracı, 351 eski test geçti.
