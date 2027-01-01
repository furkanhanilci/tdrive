# 1 · Son düzeltmeler ve dondurma

**Amaç:** Karşılaştırmada kullanılacak tek sürüş sürümünü elde etmek. Bu listede olmayan iyileştirme yapılmaz.

## 1.1 Çarpışmanın kök nedeni

İlk açıklama (MRC'nin sabit direksiyonu) eksikti. Gerçek olayı canlandıran ilk test eski kodla da geçince kayıt adım adım incelendi:

| Halka | Kanıt | Yapılan |
|---|---|---|
| 1 · Bitmek üzere olan duruş planı direksiyonu ters yöne çevirdi | 421–426. adımlarda teker açısı −0,036'dan +0,045 rad'a döndü. Planın kalan kısmı çok kısaydı | Direksiyon, plan bittikten sonra ölçülen şeride paralel devam eder |
| 2 · MRC bu yanlış açıyı durana kadar tuttu | Açı +0,045'te sabit, yön hatası 14° | MRC ölçülen şeridi izler (1.2) |
| 3 · Önü boşken sert duruş planı seçildi | Flow adayları virajı az döndü, M11'in ilk tercihi koridor denetiminden döndü | Bilinen seçici zayıflığı (D-028), sınırlılık olarak kalır |

Hız neden değil: kayma en çok 0,4°, 49 km/h'de yanal ivme 2,3 m/s², sınır 3,2 m/s². Genel viraj yavaşlatması eklenmez.

## 1.2 MRC'nin şeridi izlemesi

- MRC fren yaparken kameranın ölçtüğü şeridi izler. Şerit okunamazsa veya araç neredeyse durmuşsa son açıyı korur.
- Hızlanamaz, yeni yol seçemez, duruşu uzatamaz. BRK (tam fren) değişmez.
- 80 m yarıçaplı virajda, teker dışarı dönükken 49 km/h'den duruş: eski kod şeritten 3,5 m, yeni kod 0,6 m'den az uzaklaşıyor (kinematik test).

## 1.3 Şerit takibi ayarı

Bağımsız kayıtlarda önceden konan kural "boya bitince de takibi sürdür" seçeneğini buldu. Dondurulacak sürüm bunu kullanır.

| 30–45 m ileride ortalama hata | Eski | 6 m boşluk | Sınırsız |
|---|---|---|---|
| Seçim, Town03/05, 359 sahne | 0,83 m | 0,61 m | **0,57 m** |
| Doğrulama, Town10HD, 152 sahne | 1,11 m | **0,60 m** | 0,65 m |

İki seçenek birbirine yakın. Sınırsız takip kavşakta 6 m'den biraz kötü. 6 m değeri ilk seçilirken `general-medium-52` kayıtlarına da bakılmıştı. Bu kural ihlaliydi, seçim bu yüzden yenilendi.

## 1.4 Hız tavanı

**Sonuç:** 60 km/h kodda var ama kapalı. Otoyol denemesinde araç 32 km/h'yi geçmediği için etkisi yok, 70 denenmedi ([Rapor 24](../aethra_governance_reports/24_2027-01-01_carpisma_ve_hiz_tavani.md)). Aşağısı ilk plandır.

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
