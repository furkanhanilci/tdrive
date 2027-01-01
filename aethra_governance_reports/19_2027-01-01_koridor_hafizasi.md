# 19 · Koridor hafızası düzeltmesi ve kapının dönüşe izin vermemesi

1 Ocak 2027 · Sürüş kodu `58780c4` · **NO-GO sürüyor.**

## Özet

- Kamera koridoru virajda kendi hatasını besliyordu. Düzeltildi, kayıtlı ve ayrı haritada doğrulandı.
- **Canlı sürüşte ölçülebilir kazanç yok.** Araç iki kavşakta yine uzun süre durdu.
- Kalan takılmanın ayrı bir nedeni var: araç gerçekten yaklaşık 1 m kayınca ön kapı, şeride dönen planları da reddediyor. Bu, eşik tanımıyla ilgilidir, kod değiştirilmedi (D-039).

## Neden

`src/mapfree.py` her karede şeridi yalnız önceki okumanın çevresinde arıyordu. Virajda küçük bir hata sonraki karenin başlangıcı oluyor, koridor sonunda yandaki çizgiye kayıyordu. 2 numaralı kavşakta gerçek orta 0,12 m iken 1,16 m okundu, aynı karenin hafızasız okuması −0,31 m idi.

## Düzeltme

Her kare iki başlangıçtan okunuyor: önceki koridor ve seyrek hedef. İki sonuçtan, şerit kenarları görüntüdeki çizgilere daha çok oturan tutuluyor. Çizgi görünmüyorsa davranış eskisi gibidir. Bu algı değişikliğidir; planlama, M11, M13 ve eşikler aynı. Okuma başına yaklaşık 0,7 ms ekledi.

Altı seçenek yalnız Town12'de karşılaştırıldı, biri seçildi. Town15 ve kayıtlı sürüşler yalnız doğrulama içindir.

| 1 m'den büyük hata, sahne payı | Yer | Önce | Sonra |
|---|---|---|---|
| Town12 virajı (319) | 20 / 28 m | %5,3 / 12,5 | %1,3 / 6,9 |
| Town15 virajı (125) | 20 / 28 m | %3,2 / 10,4 | %0,8 / 8,0 |
| Town12 virajı, hafıza +1,5 m bozuk | araç hizası | %67,7 | %0,3 |
| Town15 virajı, hafıza +1,5 m bozuk | araç hizası | %72,8 | %0,0 |
| 2 numara, kırmızı (43 kare) | araç hizası / 10 m | 28 / 31 kare | 10 / 0 kare |

Önceki sekiz uzun sürüşün (t1–t4, u1–u4) karelerinde 20 m'ye kadar büyük hata her iki okumada da 0.

## Canlı

| | Önce (`3b188f2`) | Sonra (`58780c4`) |
|---|---|---|
| Uzun sürüş ortalaması, dört koşu km/h | 16,9 / 21,3 / 14,9 / 16,2 | 13,9 / 13,7 / 22,5 / 20,0 |
| Genel ortalama | 17,3 | 17,5 |
| Koridor duruşu, toplam | 9 | 12 |
| MRC adımı, toplam | 203 | 229 |
| Sıcak RTF | 0,492–0,502 | 0,501–0,514 |
| Kavşak 0, 1, 2 MRC adımı, toplam | 879 | 910 |
| Aynı kavşaklarda hiç adayı geçmeyen ana kare | 30 | 12 |

Farklar az sayıda sürüşe dayanır, iyileşme veya kötüleşme kanıtı sayılmaz. RTF artışının nedeni incelenmedi. Temas ve acil fren 0, kapanışta bellek artışı yok. Kırmızıda doğru duruş yine gösterilemedi: 1 numarada araç kırmızıda 10,3 m kala 4,4 km/h ile giderken süre bitti. 3 numara (çizgisiz) yine hiç kalkmadı.

## Kalan iki neden

1. **Ana karar ve izleyici ayrı okuyor.** İkisinin de kendi koridor hafızası var. 2 numarada araç 0,75 m kaymış dururken ana karar ortayı +0,37 m, izleyici yaklaşık −1,16 m okudu. Doğrusu −0,75 m. Ana kararın seçtiği planı izleyici reddetti. İzleyici değeri kayıplı videodan yeniden hesaplandı, yaklaşıktır.
2. **Kapı dönüşe izin vermiyor (D-039).** 0 numarada araç gerçekten 0,97 m kaymıştı, koridor da 0,99–1,21 m okudu. Her plan araçtan başladığı için ilk noktası zaten sınırın dışında. Şeride dönen plan dahil hiçbir aday geçemiyor. Eski Geo bunu şerit ortasına ışınlanarak geçiyordu.

## Kırmızı çizgiler

Eşik, kural, modül ve ağırlık değişmedi. Eğitim yapılmadı. Town12 ve Town15 kareleri burada eğitim için değil, algı seçiminde ve doğrulamasında kullanıldı. Bu, bir görüntü okuma ayarının Town12 kareleriyle seçildiği anlamına gelir ve tezde açıklanmalıdır.

## Testler ve kanıt

Yeni `tests/test_corridor_memory.py`: altı toparlanma testi düzeltmeden önce başarısız görüldü. 242 güncel, 13 karşılaştırma aracı, 351 eski test geçti. `/media/otonom/DATADRIVE1/taudrive_archive/20270101_l`, 3.607 dosya, `SHA256SUMS` özeti `9b37b015c23bd1ea…`.

## Sıradaki iş

1. D-039 için kullanıcı kararı.
2. Ana karar ile izleyicinin koridor farkı (D-037).
3. Çizgisiz yol (D-038).
