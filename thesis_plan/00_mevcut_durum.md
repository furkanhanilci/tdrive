# 0 · Bugünkü seviye

## Çalışanlar

- Altı kamera ve radarla, canlı hatta bağlı modüllerin tamamı kapalı çevrimde sürüyor. Bağlı olmayanlar [sınırlılıklarda](08_tezden_sonra.md).
- Araç 50 km/h'ye çıkıyor.
- Sınanan kavşakta kırmızıda boyalı çizgiden yaklaşık 3 m önce duruyor.
- 1.920 senaryo tarifi, 8 ablasyon kolu ve 2 kural tabanlı kol tanımlı.

## Son canlı set

Boş yol, `general-medium-52`, sürüş başına en çok 30 s, duran kalkış dahil:

| Ölçü | Sonuç | Hedef |
|---|---|---|
| Tamamlanan 5 sürüşün ortalama hızı | 25,8 km/h (24,7–27,9) | yaklaşık 30 |
| Çarpışma | 6 sürüşün 1'i | 0 |
| Hızlı hat gecikmesi, P95 | 17,3–19,5 ms | ≤25 ms |
| Gerçek zaman oranı (RTF) | 0,44–0,46 | ≥0,50, taban 0,25 |

Aynı rotada birkaç tekrar olduğu için bu sayılar genel başarı ölçüsü değildir. Çarpışan sürüş (33,8 km/h, 23 saniyede kesildi) ortalamaya katılmadı.

## Çarpışmanın nedeni

1. Araç viraja 49 km/h ile girdi. M11 sert bir duruş planı seçti.
2. Plan yaklaşık 1 s gecikmeyle devreye girdi. O sırada araç planın son noktasını geçmişti, izlenecek yol kalmadı.
3. Yedek duruş (MRC) devreye girdi. MRC fren yapıyor ama direksiyonu son açıda tutuyor. Viraj keskinleşince araç yoldan çıktı.

Virajın en küçük yarıçapı 80 m. 49 km/h'de yanal ivme 2,3 m/s², sınır 3,2 m/s². Hız tek başına sınırı aşmıyordu, ama araca toparlanacak pay bırakmadı. Bu açıklama tek olayın kayıtlarına dayanıyor.

## Tez için eksikler

- **Trafikli tam rota hiç koşulmadı.** Canlı koşturucu yalnız boş yolu ve kısa kesitleri destekliyor.
- Rota tamamlama, sürüş skoru ve ihlalleri birleştiren puanlama henüz canlı hatta bağlı değil.
- RB-1 belgede harita destekli, kodda kamera koridoruyla çalışıyor.
