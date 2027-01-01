# 0 · Bugünkü seviye

## Çalışanlar

- Altı kamera ve radarla, canlı hatta bağlı modüllerin tamamı kapalı çevrimde sürüyor. Bağlı olmayanlar [sınırlılıklarda](08_tezden_sonra.md).
- Araç 50 km/h'ye çıkıyor.
- Sınanan kavşakta kırmızıda boyalı çizgiden yaklaşık 3 m önce duruyor.
- 1.920 senaryo tarifi, 8 ablasyon kolu ve 2 kural tabanlı kol tanımlı.

## Son canlı set

Boş yol, `general-medium-52`, sürüş başına en çok 30 s, duran kalkış dahil ([Rapor 24](../aethra_governance_reports/24_2027-01-01_carpisma_ve_hiz_tavani.md)):

| Ölçü | Sonuç | Hedef |
|---|---|---|
| 6 sürüşün ortalama hızı | 28,0 km/h (25,6–31,8) | yaklaşık 30 |
| Çarpışma | 0 | 0 |
| Hızlı hat gecikmesi, P95 | 18,6–19,2 ms | ≤25 ms |
| Gerçek zaman oranı (RTF) | 0,47–0,49 | ≥0,50, taban 0,25 |

Aynı rotada birkaç tekrar olduğu için bu sayılar genel başarı ölçüsü değildir. Otoyolda hız 32 km/h'de takıldı: hazır planlayıcılar son hızı sürdürüyor (D-043).

## Tez için eksikler

- **Trafikli tam rota hiç koşulmadı.** Canlı koşturucu yalnız boş yolu ve kısa kesitleri destekliyor.
- Rota tamamlama, sürüş skoru ve ihlalleri birleştiren puanlama henüz canlı hatta bağlı değil.
- RB-1 belgede harita destekli, kodda kamera koridoruyla çalışıyor.
