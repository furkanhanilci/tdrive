# M10 → M11 → M12 deneyi

Kaynaklar [ReCogDrive](https://arxiv.org/abs/2506.08052), [eylem maskesi](https://arxiv.org/abs/2006.14171) ve yerel e6_real_navsim_cvar_ppo.py satır 90–97, 148–204, 269–271. M11 arşiv ve yüklü kopyanın SHA-256 değeri 4a0708aa1aa37d599a6859e1678a043517b20f42f7b057f4ee7ea7235df620a6.

## Aynı girdi

[3194 ham karşı olgu](joint6/audit.json) iki iz, tek sahne, aynı gerçek üretici çıktıları. 7,364 m/s. [Müdahale](joint6/rescaled.json) çevrimdışı. Tüm kollar aynı durumla başlıyor.

| İşlem | M11 ilk seçim | Maske sonrası Flow / DiT / Geo |
|---|---|---|
| Eski ikili fren özelliği, M26 yok | DiT 5 | 6 / 6 / 6 |
| Eğitimdeki altı oran üzerinden parçalı doğrusal fren etiketi, M26 yok | DiT 5 | 6 / 6 / 6 |
| Aynı ölçek ve yalnız M26 ile iki saniyelik açıklık indirimi | Geo 5 | 6 / 6 / 6 |
| Ek olarak dört saniyelik M26 deney maskesi | Geo 5 | 3 / 0 / 2 |

Açıklık, iki saniyelik ilerleme sonrası kalan mesafenin 25 metreye oranı ile ilk dört ufuktaki en yüksek örtüşme payının tümleyeninin çarpımıdır. Son maske tahmin eşiğidir, gerçek temas kanıtı sayılmaz. İlk deney [joint6](joint6/replay.json) farklıdır, eski ikili fren etiketi ve yalnız M26 maskesi Flow 5 seçmiştir.

Aday özellikleri sırayla 2 s ortalama hız/15, sola yanal konum/2, kalan açıklık, savunmasız yol kullanıcısı yakınlığı, fren, yan açıklık, ego hızı, yakın iz sayısı, hız oranı, yakın ön engel. Her sütun havuz ortalamasına çekilerek logit etkisi ayrı kaydedildi. Aile, eğrilik ve jerk bu ağa doğrudan girmez. Örneğin Geo 5 / Flow 5 / DiT 5 için yarım saniye örnekli jerk vekili 9,04 / 8,06 / 7,23, buna rağmen Geo 5 en yüksek puanı aldı. M26 azami örtüşmesi 0 / 0,4375 / 0,9375. Bu sahnede daha kısa durma mesafesinin etkisi var. Tek sahne genellenemez.

## İki yapısal kusur

1. Eğitim ödülünün eski artık katkısı sadece ilk hız bileşenini okumuş. Yeni V4 değerlendirmesi dört hız ve dört yanal düzeltmeyi yörüngeye uygular, sekiz zamandaki ortalama karesel konum farkını, ilerlemeyi, hız ve türev etkilerini ve tek bileşen çıkarma farklarını ölçer. Geo 5 üzerindeki ham karesel fark ilk bileşenle 1,654 m², tamamıyla 4,413 m². Bu değer güvenlik ödülü değildir. M12 yönleri koruyup tüm ufukta en fazla 0,35 m sapmaya küçültür. Bu örnekte 3,109 m ham tepe, 0,11258 ölçek. Kontrol düzeltilmiş yolu reddetti, aynı ham yol tekrar denetlendi. Eski eğitim çalıştırıcısı ve ağırlıkları korunmuştur. Ödül hatasının öğrenilmiş politikadaki etkisi yeniden eğitim olmadan silinmiş sayılmaz.
2. Lineer seçim başlığı birleşik aday ve GRU vektörüne uygulanıyor. Ortak GRU terimi bütün logitlere aynı sayıyı ekliyor. Başlangıç belleğini birler vektörüyle değiştirince adaylar arası kayma aralığı en fazla 5,97e-7. GRU artık başlığını etkileyebilir. Sıralamada hiyerarşik bellek etkisi kanıtlanamadı. Bu nedenle mimari kabulü açık. Modeli yeniden eğitmeden bir kural veya kota ile kaynak değiştirme uygulanmadı.

