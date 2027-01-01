# 1 · Son düzeltmeler ve dondurma

**Amaç:** Karşılaştırmada kullanılacak tek sürüş sürümünü elde etmek. Bu listede olmayan iyileştirme yapılmaz.

## 1.1 Çarpışmanın kök nedeni

Virajın en küçük yarıçapı 80 m. 49 km/h'de yanal ivme 2,3 m/s², sınır 3,2 m/s². **Viraj hızı kök neden değil**, bu yüzden genel bir viraj yavaşlatması eklenmez. Kayıtların gösterdiği zincir üç halkalı:

| Halka | Ne oldu? | Yapılacak |
|---|---|---|
| 1 | Önü boşken sert duruş planı seçildi | Nedeni kayıttan incelenir. Seçime elle ağırlık eklenmez |
| 2 | Plan yaklaşık 1 s geç devreye girdi, araç son noktasını geçmişti | Duruş planının yolu bitince ne yapılacağı tanımlanır |
| 3 | MRC fren yaparken direksiyonu sabit tuttu | MRC ölçülen şeridi izler (1.2) |

Yoldan çıkışı doğrudan açıklayan üçüncü halkadır, önce o düzeltilir. Ardından aynı rota yeniden koşulur. Çarpışma sürerse viraj hızı tekrar ele alınır.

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
