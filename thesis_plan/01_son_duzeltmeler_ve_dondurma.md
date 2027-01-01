# 1 · Son düzeltmeler ve dondurma

**Amaç:** Karşılaştırmada kullanılacak tek sürüş sürümünü elde etmek. Bu listede olmayan iyileştirme yapılmaz.

## 1.1 Viraj hızı

Viraj riskini artırma isteği, hız sınırı olarak uygulanır. Yol seçimine elle ağırlık eklenmez.

- M11'in yolu değişmez. M14-B o yolda daha yavaş gider. Kırmızıda erken yavaşlama da böyle çalışıyor.
- Sınır, kameranın ölçtüğü şeridin eğriliğinden gelir: `v = √(a_yanal / eğrilik)`.
- Araç viraja girmeden, en çok 2 m/s² ile yavaşlar.

Çarpışılan 80 m yarıçaplı virajda seçenekler:

| İzin verilen yanal ivme | Viraj hızı |
|---|---|
| 1,5 m/s² | 40 km/h |
| 2,0 m/s² | 46 km/h |
| 2,5 m/s² | 51 km/h |

Değer, `general-medium-52` dışındaki Town03/05 virajlarında seçilir, Town10HD'de doğrulanır. Başlangıç noktası 1,5 m/s².

## 1.2 MRC'nin şeridi izlemesi

- MRC fren yaparken kameranın ölçtüğü şeridi izler. Şerit okunamazsa bugünkü gibi son açıyı korur.
- Hızlanamaz, yeni yol seçemez, duruşu uzatamaz. Normal plan dönünce devreden çıkar.
- BRK (tam fren) değişmez.
- Testler: virajda şeritte kalma, şerit yokken eski davranış, MRC'nin hiçbir durumda gaz vermemesi.

## 1.3 Şerit takibi ayarı

Bağımsız kayıtlarda önceden konan kural "boya bitince de takibi sürdür" seçeneğini buldu. Dondurulacak sürüm bunu kullanır.

| 30–45 m ileride ortalama hata | Eski | 6 m boşluk | Sınırsız |
|---|---|---|---|
| Seçim, Town03/05, 359 sahne | 0,83 m | 0,61 m | **0,57 m** |
| Doğrulama, Town10HD, 152 sahne | 1,11 m | **0,60 m** | 0,65 m |

İki seçenek birbirine yakın. Sınırsız takip kavşakta 6 m'den biraz kötü. 6 m değeri ilk seçilirken `general-medium-52` kayıtlarına da bakılmıştı. Bu kural ihlaliydi, seçim bu yüzden yenilendi.

## 1.4 Hız tavanı

Bugün tavan kodda 50 km/h. Kademeli açılır: önce 60, temiz geçerse 70.

- Yalnız düz, şeridi 50 m'ye kadar okunan, önü boş yolda uygulanır.
- Takipçinin acil sınırı 60 km/h'de yaklaşık 30 m, 70 km/h'de yaklaşık 40 m açıklık ister. Radar düz yolda duran aracı 40 m'de 24 denemenin 22'sinde, virajda 66 denemenin 40'ında buldu. **70 km/h sınırda kalır**, kanıt yetmezse 60'ta bırakılır.
- Kilitli 42 rota 40 ve 50 km/h hedefli kalır. Yüksek hız ayrı tabloda raporlanır.

## 1.5 Kabul ve dondurma

| Koşul | Sınır |
|---|---|
| Canlı set (6 uzun sürüş ve 3 kavşak denemesi) | Çarpışma 0 |
| Hızlı hat P95 | ≤25 ms |
| RTF | Taban 0,25, hedef 0,50 |
| Ortalama hız | Hedef yaklaşık 30 km/h |
| Testler | Bütün takımlar geçer |

Hız hedefi tutmazsa sonuç kullanıcıya gösterilir ve birlikte karar verilir. Koşullar sağlanınca commit etiketlenir, sürüş kodu, ağırlıklar ve ayarların özeti kaydedilir. Sonrasında bulunan hata yalnız ölçümü geçersiz kılıyorsa düzeltilir. O durumda etkilenen bütün kollar yeniden koşulur.
