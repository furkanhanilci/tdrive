# 4 · Ana karşılaştırma

> **Güncel koşu sayıları [13 · Süre optimizasyonu](13_sure_optimizasyonu.md) belgesindedir.** Ana karşılaştırma 30 rotada yapılır. Aşağıdaki 42 rotalık tablo ilk tasarımdır.

**Soru:** Tam sistem, kural tabanlı sürücülere göre nerede ne kadar iyi veya kötü?

Hipotezler [9](09_sorular_ve_hipotezler.md), senaryolar ve kollar [11](11_testler_ve_senaryolar.md) numaralı belgede.

## Kapsam

| Küme | Rota | Kol | Sürüş | Simülasyon | RTF 0,45 ile süre |
|---|---|---|---|---|---|
| Ana | 42 | 3 | 126 | 9,5 saat | yaklaşık 21 saat |
| Odak | 24 | 3 | 72 | en çok 2,4 saat | en çok 5,3 saat |

Süreler sürüşlerin üst bütçesidir. Model yükleme, harita değiştirme ve yeniden koşular dahil değil. Haritası eksik RB-1 koşuları ayrıca eklenir.

42 rotanın yapısı:

| Özellik | Dağılım |
|---|---|
| Ölçek | 10 küçük, 10 orta, 10 büyük, 12 maraton |
| Harita | Town06 13, Town04 9, Town05 6, Town03 5, Town01 4, Town02 3, Town10HD 2 |
| Daha önce görülme | 20 saklı aday, 22 önceden görülmüş bölge |
| Hava | 12 yağmur, 10 kuru, 10 parlama, 10 alacakaranlık |
| Hedef hız | 24 rota 40 km/h, 18 rota 50 km/h |

## Koşu düzeni

- Her rotada üç kol aynı tohum, hava, trafik ve süreyle koşulur. Kol sırası değiştirilir.
- Plan gecikmesi duvar saatine bağlı olduğundan koşular birebir tekrarlanmaz. 10 küçük rota her kolda 3 kez koşulup bu oynama ölçülür (60 ek sürüş, en çok 1,1 saat).
- Canlı koşu sırasında aynı makinede başka ağır iş çalışmaz.

## Tablolar

1. Ana sonuç: sürüş skoru, tamamlama, başarı, çarpışma/km, farklar ve güven aralıkları.
2. Kırılım: harita, ölçek, hava, olay türü, saklı ve görülmüş bölge.
3. Hız ve konfor: ortalama hız, gereksiz duruş, jerk.
4. Maliyet: gecikme, RTF, GPU belleği.
5. Başarısızlık listesi: her kol için neden ve örnek görüntü.

## Sonuç nasıl yorumlanır?

- Tam sistem kazanırsa hangi olaylarda kazandığı gösterilir.
- Kural tabanlı kol kazanırsa nedeni açıklanır. Katkı, mimarinin nerede kazandırıp nerede kaybettirdiğini ölçmektir.
- Kilitli rotalar sonucu görüp sistemi ayarlamak için kullanılmaz.

## İsteğe bağlı: öğrenilmiş rakip

TCP, AD-MLP, UniAD ve VAD'nin [Bench2Drive](https://arxiv.org/abs/2406.03877) ağırlıkları diskte var. Zaman kalırsa biri aynı rotalarda koşulur. Bu ağırlıkların bizim sensör düzenimizle çalışması henüz denenmedi.
