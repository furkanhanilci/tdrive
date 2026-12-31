# 02 · Mühendislik kararları ve deney sonuçları

Tarihsel kayıt. [Son kararlar ve geçerlilik sırası](06_KARAR_KRONOLOJISI.md) · Zaman kısıtı yok. Güncel nominal seyir hedefi 50 km/sa.

## Bir sonuç hangi soruyu yanıtlıyor?

| Soru | Uygulanan işlem | Gözlenen sonuç ve sınır |
|---|---|---|
| Hız tavanı başarılı sürüşü maskeledi mi? | V1.1 hız, vites ve bekleme kısıtları kaldırıldı. | Town04 0/32. Rota bitişi ve hedef hız payı birlikte tutuldu. |
| Radar ve takip etkili mi? | İkinci sürümde aynı koşulda radar, MOT ve örtülme ayrı çıkarıldı. | 16 eşli deneyde radar çıkarılınca 5 koşuda çarpışma görüldü. Bu sayılar V4’e taşınamaz. |
| Karar süresi iyileşirken ne kayboldu? | Üst katmanların fiilî komut etkisi kontrol edildi. | Tarihsel 8 iyimser semantik yargının 2.709 tekrar üzerindeki komut etkisi %0. Üretici ve seçici yetkisi V4'te zorunlu oldu. |
| Kamera ve radar neyi kanıtlıyor? | Altı görüş, maske kimliği, BEV ve örtülme desteği birleştirildi. | Ortak uzay ve kapsama, takip sürekliliği ya da çarpışma kazanımı yerine kullanılamaz. Ön/yan/arka katkı ayrı sınanmalı. |
| Dünya modeli faydalı mı? | [Aday koşullu M26](../../reports/astra/WORLD.md) ayrı oturumlarda değerlendirildi. | Tek müdahale ve tekrar sırasında seçim etkisi var. Kapalı çevrim üstünlüğü açık. |
| Seçicinin öğrenmesi sağlıklı mı? | [Sekiz artık ve seçici](../../reports/astra/SELECTION.md) incelendi. | 7 günlük × 3 tohumda 21/21 aynı aile. Nötr yönlendirici ADE 2,778 m, uyarlanmış 0,254 m. Aile yanlılığı ve fayda aynı anda bulunabilir. |
| Fiziksel çıktı karar ile uyuşuyor mu? | SI birimli VCU, M22 onayı, M15 geri okuması ve ayrı 0,95 kesmesi uygulandı. | 5/5 kesme başarılı. Fren bırakma anındaki 1,0 geri okuması ayrı açık. |
| Hakem uyaranı gerçekten gözlüyor mu? | Çarpışma, şerit, ışık, ön araç ve örtülme gerçek aktörlerle kontrol edildi. | 5/5 tarihsel kontrol, görünür yaya 391 pikselden 0'a düştü. Tüm rota havuzundaki olayların geçerli olduğu çıkarılamaz. |
| Gecikme çözüldü mü? | Plan işçisi ve hızlı takip ayrıldı. | Sıcak RTF 0,030 civarından 0,534'e çıktı. Plan kullanım yaşı ayrı açık kaldı. |
| Kampanya kaç saat sürer? | Eşit tahsisli 42 × 11 planı incelendi. | 65,44 saat tahmin. 6–8 saat önerisi pilot ve eşleştirilmiş maliyet ölçümü bekliyor. |

## Fizik ve sürüş

Ham 50 ms türev ve beş örnekli ikinci derece filtre aynı olayın iki görünümüdür. Seyir, acil fren, 20 örneklik bırakma ve vites çevresi olay sınıfları ayrıca izlenir. Aynı karelerin farklı ölçümlerini bağımsız gözlem gibi toplamayın. İvme ve jerk gerçekleşen araç hareketinden hesaplanır.

İlk kavramadaki üç ihlal 33–35. adımlarda görüldü. Bağımsız araç tezgâhı 0→1 için 10,26, 1→2 için 8,40, 2→3 için 7,33 m/s² gösterdi. Bunlar aynı 100 adımlık sürüşte ölçülmüş üç geçiş değildir. Kavrama etkisi raporda görünür kalır. Yeni PID taraması planlanmıyor. Seyir ve fren bırakma kendi kabul ölçütlerine tabidir.

## Deneyler ve kanıt düzeyi

- [İlk tek müdahaleler](../../reports/astra/STATUS.md) hareketli başlangıç ve komut teslimi hakkında bilgi verir. Sürekli sürüşteki hatanın birikmesini ölçmez.
- [Sürekli deneme](../../reports/pre_antigravity/ready/verified.json) ve [karşı olgular](../../reports/pre_antigravity/ready/probes.csv) aynı koşudan türemiştir. 55 kayıt bağımsız rota sayısı değildir.
- [Karşılaştırmalar](../../reports/comparisons/README.md) risk özeti, üretim, anlam, takip, tahmin ve algı arayüzlerini sınar. Tekrarda girdi sabitlenebilir. Araç hareketinin gelecekteki girdileri değiştirdiği iddialar için eşli dinamik sürüş gerekir.
- [Bütçe ve istatistik](../../reports/pre_antigravity/LOW_BUDGET_EVAL_METHODOLOGY.md) ölçüm planıdır. Oturum, ortak yol kesiti, görülmüş ve saklı harita ayrımı korunur. Seçilmiş küçük alt kümelerden tüm rota evreni için kesin sonuç verilmez.
- [Yeni incelemenin bulguları](../../DURUM.md) kaynak ile ölçüm arasında hangi varsayımların yeniden sınanacağını gösterir. Bu aşamada model değiştirilmedi.
