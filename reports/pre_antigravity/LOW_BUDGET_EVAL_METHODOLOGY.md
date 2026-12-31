# Antigravity • düşük bütçeli değerlendirme protokolü

[Ölçüm planı](../../docs/KARSILASTIRMA_METRIKLERI.md) süre optimizasyonundan önce gelir. Bir öneri zorunlu bir ölçümün paydasını, ufkunu veya kanıt türünü değiştiriyorsa aynı sonuç olarak sunulamaz. Kısaltılmış koşu tam rotanın yerini alamaz.

**Geçmiş protokol.** [Güncel hesap ve optimizasyon sırası](KARSILASTIRMA_SURESI.md) · [Yürürlükteki kararlar](../../DURUM.md). Takvim kısıtı yok. 65,44 saat yalnız karşılaştırma tahmini. 6–8 saat hedefi örnek sayısını değiştirmez.

**Durum** 2026-12-30. Tasarım ve sentetik testler. Tez üstünlüğü veya kampanya sonucu çıkarılamaz.

## Hedef ve örnekleme

Ana birim rota ve oturum. Aynı trafik, hava, fizik adımı, aktör ve sensör tohumuyla eşli potansiyel çıktı farkı Y = deney − referans. Kaza ve ihlalde azalma, ilerlemede artış yararlı yöndür. Maliyet, erişim ve güvenlik nedeniyle yarıda kalan rotalar ihmal edilmez. Arızayı ayrı say, tamamlanma ve güvenlikte kötümser sınır da yayımla. Eksik y değerini 0 başarı gibi doldurma. Yalnız gerçekten rastgele seçilmemiş birimler null olabilir.

Town03/04/05/10HD_Opt ve Town01/02/06/07 evrenlerini ayrı değerlendir. 960+960 kimliği orijinal manifestle birleştir. Yol paylaşan kesitleri bağlı bileşen olarak kodla. Aynı günlüğün, aynı yolun veya aynı aktör çiftinin karelerini bağımsız örnek sayma. Harita başına yalnız bir bağlı bileşen varsa küme aralığı tanımsızdır. Dört haritadan evrensel harita genellemesi iddia edilmez.

**Kritik sınır.** 480 içinden 42/84 seçimi tüm 1.920 için pozitif seçim olasılığı sağlamaz. 480'in ilk aşama seçim olasılığı ve her tabakanın kapsama kanıtı olmadan 1.920'ye ağırlıkla genişletme yasaktır. Kısa duman testi bu çıkarım evrenlerine dahil edilmez. Kol, ölçek, yön, beta, örnekleme ve kayıp sınıfları sonuçlara bakmadan kaydedilir. A/B bütçesi RTF ve toplam kilitli adım sayısıyla ölçülür. Donanım kurulum süresi ayrıca eklenir.

## Tahmin ve belirsizlik

| Yaklaşım | Mekanizma | Kullanım ve sınır |
|---|---|---|
| [CRN, Glasserman ve Yao](https://business.columbia.edu/faculty/research/some-guidelines-and-guarantees-common-random-numbers) | Rota ve olay bazında bağımsız ortak rassal akışlar | Tek global RNG yetmez. Pozitif kovaryansta kazanç beklenir. Negatifse ham farkı da göster. |
| [PPI++](https://arxiv.org/abs/2311.01453) | Yardımcı tahmin katsayısını varyansa göre seç | Katsayı için sadece izinli eğitim ve ayrık validasyon. Testte katsayı ayarlanmaz. Burada sabit beta kullanılır. |
| [IPW-PPI](https://arxiv.org/abs/2508.10149) ve [fark tahmincisi](https://arxiv.org/abs/2603.19160) | Her rota için ucuz X, örneklenenler için gerçek Y ve bilinen pi | Tasarım yansızlığı için pi>0, gözlem mekanizması kayıtlı, yardımcı model önceden sabit olmalı. Rastgele olmayan başarısızlıkları kapsamaz. |
| Tabakalı Hájek | Ağırlıkları toplamlarına böl | Daha kararlı olabilir. Sonlu örnekte mutlak yansızlık garantisi yoktur. HT ve ham ortalamayı birlikte ver. |
| [İki aşamalı sözde simülasyon](https://arxiv.org/abs/2506.04218) | İlk kestirimden sonra değişen ego ve sahne durumu için ikinci kestirim | Sadece yardımcı değişken. Kapalı çevrim etiketinin yerine geçmez. İşaret uyumu, MAE, hata kuyruğu ve kalibrasyon değişimini ayrı incele. |
| [Grup sıralı test](https://onlinelibrary.wiley.com/doi/10.1002/9781118445112.stat06962) | Ön kayıtlı ara bakış ve alfa harcaması | Bu sürümün uyguladığı erken kesme yalnız güvenlik ve kaynak arızasıdır. Üstünlük için ardışık p değeri üretilmez. Faydasızlık kesmesi bağlayıcı olacaksa etki alt sınırı ve koşullu güç eşiği kampanya öncesinde simüle edilmelidir. |

Ek varyans azaltma önerisi, her harita ve uzunluk tabakasında sabit adetli geri koymasız örneklemedir. Tabaka ağırlığı N_h/N, ortalamanın varyans çarpanı (1−n_h/N_h) olur. Tüm rota maliyetleri eşit değilse bağımsız pilotta belirlenen s_h ve c_h ile n_h ∝ N_h s_h / √c_h, her tabakada pozitif seçim. Sabit popülasyon ortalaması için birinci aşama ve koşullu ikinci aşama olasılıklarını çarp. Henüz gözlenmemiş maliyeti sıfır varsayma.

scripts/eval_stats.py satır başına id, town, section, pi, proxy, y alanlarını okur. Tam evrende y yalnızca gözlenen eşlerin skor farkıdır. Tahmin ortalaması N⁻¹ Σ[βX + I(Y−βX)/π] ve n_eff = (Σw)²/Σw². Betayı sıfırlamak HT verir. Harita içinde yol bileşeni bloklarıyla 10.000 tekrar, seed 307 ve %95 yüzdelik aralığı kullanılır. Bu aralık küme duyarlılığı içindir. Az küme ve eşit olmayan dahil olma olasılığında kesin tasarım aralığı iddiası taşımaz. Nihai 8 müdahalede Holm, temas çiftlerinde kesin McNemar, n<300 için CVaR90 yalnız keşifsel. Sürüş sırasındaki kesintiler ile rastgele örneklenmemiş rotalar ayrı kayıtlardır.

[Comfortably Stuck](https://arxiv.org/abs/2610.21741) kaynaklı duruş yanlılığına karşı yerel alt sınır, hareketli ve konforlu örnek sayısının tüm örneklere oranıdır. Standart hareketli paydanın yanında raporlanır. Hareket yoksa hareketli skor tanımsızdır. Kırmızıda yasal bekleme ayrıca etiketlenir. Yerel alt sınır makalenin resmi skoru olarak kullanılamaz.

```bash
source scripts/env
"$PY" -m pytest tests/test_eval_stats.py tests/test_smoke_evidence.py -q
"$PY" scripts/eval_stats.py "$R/paired.jsonl" --beta 1
```

Son komut yalnızca belirtilen örnekleme kanıtı ve tam rota çerçevesi varsa geçerlidir. Dört birimlik sentetik evrende altı olası ikili örneklemin tümü üzerinden test edilen ortalama 3,5'tir. Gerçek bir kampanya etkisi ölçülmedi.
