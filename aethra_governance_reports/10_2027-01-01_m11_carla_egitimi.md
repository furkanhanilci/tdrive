# 10 · M11'in CARLA eğitimi, plan gecikmesi ve canlı hata sınaması

1 Ocak 2027 · Sürüş kodu commit `6609d01` · **NO-GO sürüyor.**

## Özet

| İş | Sonuç |
|---|---|
| M11 yanına şerit katmanı, Town12 eğitimi | **Olumsuz.** Sisteme eklenmedi |
| Flow'un gecikme süresini sabitleyerek üretimi | **Olumsuz.** Bırakıldı |
| B-06 canlı hata enjeksiyonu | Yeni bir açık bulundu ve kapatıldı, 12/12 güvenli |
| M14-C ortak zarf | Açık gerçek, etkisi küçük |

## 1 · M11 eğitimi

**Veri:** Town12'den 478 sahne (eğitim), Town15'ten 195 sahne (doğrulama), her biri gerçek ve bozulmuş ego geçmişiyle. Town12'de 205 yol, Town15'te 21 yol. NAVSIM'den 24 eğitim ve 7 doğrulama oturumu. İki sahne çekimde atlandı. Kullanıcı bu iki haritayı onayladı. Manifest ve saklı haritalar kullanılmadı. Aktör yoktur.

**Yöntem:** M11 ve uyarlaması donuk. Yanlarına başlangıçta etkisiz küçük bir katman eklendi. Adım sayısı yola ve oturuma göre ayrılmış çapraz doğrulamadan seçildi. Beş ölçüt ve esas kol, sonuçlardan önce yazıldı.

Town15 virajları, 250 örnek:

| Kol | Şerit dışı seçim | 4 s ilerleme | Flow + DiT payı | NAVSIM ADE | Karar |
|---|---|---|---|---|---|
| E0 · donmuş M11 | %27,2 | 31,2 m | %85 | 2,66 | Referans |
| E1 · yalnız NAVSIM | %27,6 | 29,5 m | %61 | 2,28 | Kaldı |
| E2 · yalnız Town12 | %24,8 | 38,5 m | %29 | 6,09 | Kaldı |
| **E3 · ikisi, esas kol** | %26,4 | 38,3 m | %24 | 3,81 | **Kaldı** (1, 3, 4) |
| E3 · karıştırılmış kontrol | %36,4 | 40,0 m | %23 | 3,70 | Kontrol |
| **E4 · düzeltilmiş etiket** | **%14,8** | **27,9 m** | %70 | 2,50 | **Kaldı** (2) |
| E4 · karıştırılmış kontrol | %22,4 | 29,3 m | %84 | 2,79 | Kontrol |

- **E3 neden kaldı:** Eğitim etiketi ilerlemeyi de ödüllendiriyordu. Katman, hızlanan Geo adayını seçmeyi öğrendi. O adayın Town15 virajlarında şeritten çıkma oranı %47.
- **E4:** E3'ün başarısızlığından sonra, ayrı bir deney olarak yazıldı. Etiket yalnız yanal sapma ve donmuş M11'den uzaklaşma. Tek ayar yalnız Town12 ve eğitim oturumlarında seçildi, Town15'e o ayarla bir kez bakıldı.
- **E4 neden kaldı:** İlerleme %10,8 düştü, sınır %5'ti. 250 virajın 22'sinde −6,5 m/s² ile tam fren adayını seçti (önce 3). Kazancın bir kısmı durmaktan geliyor. Bu başarı sayılmaz.
- **Kazanılan bilgi:** Şerit girdisi gerçek sinyal taşıyor. E4'teki düşüşün yol bazlı %95 aralığı −18,7 ile −6,3 puan, karıştırılmış kontrol belirgin biçimde daha zayıf. Virajların %99,2'sinde havuzda şeritte kalan bir aday var, %81,6'sında bu aday Flow veya DiT'ten.

**Sınırlar:** Town15 iki kez kullanıldı; bağımsız doğrulama gücü azaldı. Bir sonraki deneme kullanılmamış yollar ister. Deney yalıtılmıştır: M26, BEV, GRU geçmişi, M13 yeniden seçimi ve aktörler yok (B-07 açık).

## 2 · Plan gecikmesi

Yöntem [Real-Time Chunking](https://arxiv.org/abs/2506.07339) fikrinden uyarlandı: gecikme sırasında zaten sürülecek kısım örneklemeye sabitlenir, ağırlık değişmez. Özgün yöntemin yönlendirme (guidance) terimi uygulanmadı.

| Sabitlenen başlangıç, 106 Town12 virajı | 1–3 s'de ≥1 m sapma |
|---|---|
| Yok | %26,3 |
| 0,9 s, gerçek şerit | %25,9 |
| 1,7 s, gerçek şerit | %25,3 |

Gerçek şerit verildiği halde plan devamını değiştirmiyor ve birleşme yerinde hız sıçraması oluşuyor. Flow kararını sahneden ve ego geçmişinden veriyor.

## 3 · B-06 canlı sınaması

Gerçek CARLA aracında dört hata, üçer deneme. **İlk denemede açık bulundu:** kazanç sorgusu sürekli hata verirse BRK de aynı sorguya takılıyor ve kare ilerlemiyordu. Rapor 08'deki birim testi, sorguyu frenden önce onardığı için bunu göstermemişti. Test sıkılaştırıldı, iki yeni hata üretildi, sonra kod düzeltildi. Sorgu hatası artık ham freni tutmuyor; frenin gerçekten uygulandığı geri okumayla denetleniyor.

| Hata | Olağan komut | BRK |
|---|---|---|
| Kazanç hiç ulaşmıyor | Kare durur | Aynı karede 0,95, 3/3 |
| Sorgu sürekli hata veriyor | Kare durur | Aynı karede 0,95, 3/3 |
| Sorgu 60 ms sürüyor | Kare durur | Aynı karede 0,95, 3/3 |
| Kazanç geç ulaşıyor | Doğrulanınca ilerler, 3/3 | Gerekmedi |

İlk turda "geç ulaşma" denemelerinden biri 50 ms sınırını aştı ve kare güvenli biçimde durdu.

## 4 · Tam sistem

| Koşu | Ort. / tepe km/sa | MRC / BRK | Hızlı P95 / maks | RTF | Temas |
|---|---|---|---|---|---|
| Kapı, 100 adım | 7,6 / 20,4 | 3 / 0 | 15,2 / 21,3 ms | **0,489** | 0 |
| q1, 600 adım | 18,4 / 47,5 | 58 / 0 | 15,1 / 23,0 ms | 0,508 | 0 |

Kapı koşusunun gerçek zaman oranı 0,50 hedefinin altında (taban 0,25). D-025 açık. q1'deki 58 duruş adımının 56'sı yine şerit koridoru. Tek sürüş hız artışı kanıtı değildir.

## 5 · M14-C

Town15 sahnelerinde ilk adıma bakan zarf, 1 saniyelik ufukta 1.107 Flow planının hiçbirinde, 388 Geo planının 14'ünde aşıma yol açtı. DiT ve aktörler ölçülmedi. Öne alınmadı.

## Testler

182 güncel, 351 eski ve benchmark araçlarının testleri geçti.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_c`, 451 dosya, `SHA256SUMS` özeti `6cf008b82d149c5d…`. Sahneler `/media/otonom/DATADRIVE1/taudrive_datasets/m11_carla`.

## Sıradaki iş

1. Şerit katmanını tam karar zincirinin çıktısıyla ve kullanılmamış yollarda yeniden kurmak. Yavaşlayarak kazanmayı engelleyen ölçüt korunacak.
2. M06'yı aynı öğrenilmiş yoldan bağlamak (D-031). Aktörlü sahneler gerekir.
3. RTF payını artırmak (D-025).
