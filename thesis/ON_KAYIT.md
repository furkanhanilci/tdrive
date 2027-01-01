# Ön kayıt: hazır modelle ana sürüşler

**Durum: kilitli.** 2 Ocak 2027, ilk ana sürüşten önce. Bu dosyanın ilk sürümünün commit zamanı kilit zamanıdır. Sonradan gereken her değişiklik alta tarihle eklenir, üstteki metin değişmez.

## Sürücü

Yayımlanmış SimLingo modeli (Renz ve ark., CVPR 2025, Apache-2.0) ve yazarların kendi sürüş kodu. Ağırlığı biz eğitmedik. Girdi: ön kamera, GNSS, pusula, hız ve seyrek hedef. Lidar ve harita yok. Simülatör modeli bekler, yani gecikme ölçülmez.

Bizim eklediklerimiz bütün kollarda aynıdır:

- Sürüş 4 m/s'ye itilerek başlar, önünde kırmızı ya da sarı ışık varsa itilmez. Duran model kendi sıfır hızına bakıp durmayı sürdürüyor.
- 20 adımdan uzun duran araç, model 2,5 saniyede en az 6 m ilerlemeyi planlıyorsa yazarların itmesiyle kalkar. Sınır pilot kayıtlarından seçildi: kırmızıda en uzun plan 5,0 m, boş yolda en kısa plan 7,4 m.
- Model cümlesini her beşinci adımda yeniler, planını her adımda.
- Ek ağırlıklar (LoRA) ana ağırlığa katıldı. Beş karede iki ayarla on denemenin hepsinde cümle aynı kaldı, plan en çok 0,5 m oynadı.

## Kollar

| Ad | Hedef | Açıklama cümlesi | Görüntü |
|---|---|---|---|
| N0 | Sayı (iki hedef noktası) | Yazmaz | 256 parça |
| N1 | Sayı | Yazar, sonra sürer | 256 parça |
| K0 | Söz ("go right … in 58 meter") | Yazmaz | 256 parça |
| K1 | Söz | Yazar, sonra sürer | 256 parça |
| P0 | Sayı | Yazmaz | 2 × 2 ortalama, 64 farklı parça |

## Sorular ve birincil ölçüler

| Soru | Karşılaştırma | Birincil ölçü | Rota | Sınama |
|---|---|---|---|---|
| Ö1 · Dil | N1 − N0 | Başarı oranı | 30 | Kesin McNemar |
| Ö2 · Görsel temsil | P0 − N0 | Rota tamamlama | 30 | Eşli işaret çevirme |
| Ö3 · Öğrenme | Kendi sürüşlerinden önce ayrıca kilitlenir | | | |

p değerleri Holm ile üç soru üzerinden düzeltilir. Her fark için 10.000 çekimli %95 bootstrap aralığı verilir. K0 − N0, K1 − K0 ve iki etkenin etkileşimi ikincildir. Tek tohum (307) sürülür. Bütün yönler iki taraflı sınanır, olumsuz sonuç da aynı yerde verilir.

Ö1'de yön bilgisi iki kolda da sayısaldır. Fark yalnız modelin yazdığı cümledir.

## Puan

Başarı: yolun tamamı, temas yok, kırmızı geçiş yok, yolun %1'inden azı ters yönde ya da yol dışında. Aynı yöndeki yan şerit ihlal sayılmaz. CARLA'nın açık sıralaması da böyle sayar. Sözlü hedef şeridi söylemediği için katı ölçü K kollarına haksızlık olurdu. Kendi şeridinden 1,75 m'den fazla ayrılmayı ihlal sayan eski katı ölçü bütün kollar için yan yana verilir.

Sürüş puanı = tamamlanan yol (%) × ceza. Yaya 0,50, araç 0,60, sabit cisim 0,65, kırmızı 0,70, ayrıca 1 − (ters yön + yol dışı) payı. Bu yerel bir puandır.

Sürüş varışla, temasla, süre sonuyla, boş yolda 15 saniye durmayla ya da rotayı kaybetmeyle biter. Simülatör arızası bir kez yinelenir, arızalı kayıt saklanır.

İkincil ölçüler: hız, hedef hızı aşma payı, konfor (jerk, ivme), cümlenin doğruluğu (kırmızı ışık ve öndeki araç hakkında söylediği, hakem kaydına göre).

## Kullanılan pilotlar

Kararlar Town15 (12 pilot sürüşü) ve hiçbir sınav listesinde olmayan üç Town05 rotasıyla verildi. Sessiz pilot: 11/12 varış, 0 temas, ortalama 26 km/h. Yan şerit ölçüsü bu pilot görüldükten sonra, ana sürüşlerden önce değiştirildi. Eski pilot ölçütündeki "geçerli plan payı" eski sistemin iç denetimine aittir, bu modelde karşılığı yoktur.

## Bilinen sınırlar

- Yazarların yayımladığı eğitim rota dosyalarında Town12 13.645, Town13 9.433, Town01–05 ve Town10HD toplam 1.845 kez geçer. Town06 ve Town07 hiç geçmez. Bu yüzden Town06'daki dokuz ana rota "görülmemiş harita" alt kümesidir ve ayrıca raporlanır (ikincil, betimleyici). Öbür 21 rotada harita modele yabancı değildir.
- Dil eğitimi görmüş bir modelin susturulması, dilsiz eğitilmiş model demek değildir.
- P0 eğitilmeden sınanır. Sonuç, temsilin eğitilmiş hâli hakkında bir şey söylemez.
- Ambulans, geç niyet, gecikmiş işçi ve yarım yazma olayları sahnelenmez, rotaları olaysız sürülür.
