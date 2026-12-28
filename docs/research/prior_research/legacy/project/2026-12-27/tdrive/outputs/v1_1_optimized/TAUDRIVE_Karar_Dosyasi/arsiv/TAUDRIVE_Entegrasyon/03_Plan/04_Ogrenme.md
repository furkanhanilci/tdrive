# Eğitim protokolü ve matematiksel kontroller

## 1. Kaynak model verisini üret

- Eğitim sahnesini görüntü ve izinli geçmişle M03’e ver. Çıktıyı M04 taksonomisine dönüştür. Aynı aktör ve zaman için birbirini dışlayan sınıfları işaretle.
- Örnek istem olarak “Yalnız sağlanan kamera geçmişini kullan. Her aktör için görülen durumu, öngörülen hareketi, bölgeyi, ufku ve belirsizliği ayrı alanlarda bildir. Görünmeyen alanı boş sayma.” kullanılabilir. İstem dilini ve örnek yanıt biçimini sürümle.
- Eğitimde gelecekte gözlenen konumları ayrı etiket katmanında kullan. Gelecek bilgisini içeren kaynak model girdisini çevrim içi servisle paylaşma. Kullanılamayan ufukları sıfır risk olarak öğretme.
- İddia kimlikleriyle bölge ve iz bağını denetle. Örtülme, duran araç, kırmızı ışık ve çelişki örneklerini ayrı örnekle. Etiket kaynağı otomatik, geometri veya insan olarak kalsın.

## 2. Kompakt modeli eğit

1. Kaynak modelin 0/1/2/3/4 s sınıf dağılımlarını ve geçerlilik maskesini üret. Yalnız metin etiketi varsa yapay olasılık oluşturmadan sınıf kaybı kullan.
2. BEV özelliklerini projeksiyon katmanıyla ufuk başlığına taşı. Her ufuk için aktör ilişkisi, tehlike ve belirsizlik öngör. Temel modelin etkin olmayan reasoning ağırlığını eğitilmiş kabul etme.
3. Sınıf kaybını geçerli hedef sayısına böl. Yumuşak hedef mevcutsa sıcaklık T ile `T² KL(p_teacher || p_compact)` terimini ekle. Zamansal tutarlılığı yalnız eşleşen aktör ve örtüşen mutlak zamanlarda ölç.
4. Doğrulamada makro F1, Brier, güven kalibrasyonu ve seçilen adayın değişimini karşılaştır. Güven dönüşümünü farklı bir kalibrasyon bölümünde öğren.
5. P2’de kaynak model çıkışlarını çalışma anından kaldır. Kompakt modelin girdilerinde M02 özellikleri varsa M06 ile paylaşılan hata kaynaklarını belirt. Ayrı işlem yolları istatistiksel bağımsızlık sağlamaz.

## 3. M06 karar tablosu

Aşağıdaki öncelik uygulanacak başlangıç kuralıdır. Duruma ek olarak bütün kaynak bayraklarını koru.

| Aynı aktör, bölge ve ufuk için koşul | Birincil durum |
|---|---|
| Yalnız süresi geçen ilişkili ölçüm var | STALE |
| Uygun kaynak bulunmuyor, görüş yetersiz veya kimlik belirsiz | UNKNOWN |
| Geçerli kaynaklar hem destek hem karşı kanıt taşıyor | CONFLICT |
| Geçerli karşı kanıt var, destek yok | CONTRADICTED |
| Geçerli destek var, karşı kanıt yok | SUPPORTED |

İz yokluğu yalnız yeterli görünürlük ve kapsama gösterilmişse bir yokluk önermesini destekleyebilir. Gelecek iddiası için modelin bilgisi tahminle uyumdur. Gerçekleşme doğruluğu daha sonra etiket katmanında hesaplanır. Güven eşiği, görünürlük ve yaş kesimleri testten önce sabitlenir.

## 4. Aday sıralama ve denetimli başlangıç

Eğitim loglarında tüm adayları aynı değerlendiriciyle puanla. Üst sıradaki tek etikete aşırı bağlılığı görmek için yumuşak sıralama hedefi ve en iyi aday çapraz entropisini karşılaştır. Gelecek ground truth kullanan oracle puanını M10 özelliklerine katma. Karar anında yalnız fiziksel tahmin, doğrulanmış önermeler ve geçmiş geri bildirim bulunmalıdır.

Önerilen sezgisel maliyet `J = w_r risk + w_c konforsuzluk + w_u belirsizlik + w_f takip_zorluğu − w_p ilerleme`. Ağırlık ve ölçekleri eğitim pilotunda kaydet. Uygun olmayan adayları önce maskele. Puan eşitliğinde sabit ve belgelenmiş bir kimlik sırası uygula. Bandit kıyasında seçilen eylemin geri bildirimine erişim biçimini ve varsa davranış olasılıklarını açıkla.

## 5. Hibrit politika

1. Aday başına zamansal özellikleri kodla. İddia ve kanıt özellikleriyle attention üzerinden etkileştir. Geçmiş müdahale ve takip hatasını tek yönlü GRU’ya gir.
2. Geçerli adaylar üzerinde kategorik j örnekle. Seçilen j’ye bağlı sekiz boyutlu Gaussian için ortalama ve log standart sapma üret. Eğitimde z örnekle, değerlendirmede deterministik seçim kuralını önceden sabitle.
3. `a = b ⊙ tanh(z)` dönüşümünde ölçekler kanal başına pozitif olmalı. Log olasılığı kategorik terim, normal log yoğunluk ve dönüşümün log-Jacobian düzeltmesinden hesapla. Doygunlukta kararlı tanh dönüşümü kullan. Aynı düzeltmeyi dağılım içinde ve dışında iki kez uygulama.
4. `log π = log p(j|s) + log p(z|s,j) − Σ log[b_i (1−tanh² z_i)]`. Yeni ve eski politika aynı j, z ve maske üzerinde değerlendirilir. Önem oranı `exp(logπ_new − logπ_old)`.
5. M13 veya M22 müdahalesinde orijinal eylem ve logp sabit kalır. Uygulanan komut çevrenin sonucudur. Tümü maskeli örnekte sahte bir kategorik eylem oluşturma. Böyle adımları aktör kaybından ayır, bölüm maliyetinde tut.
6. GRU dizilerini bölüm sınırında böl. Parça başlangıcında doğru gizli durumu yükle. Padding kaybını maskele. Sonlanma ile süre kesilmesinde bootstrap kuralını ayrı uygula.

## 6. Risk duyarlı CARLA eğitimi

Performans ödülünü rota ilerlemesi, hız hedefi, konfor ve gereksiz duraklamadan oluştur. Bölüm maliyeti C için çarpışma, kural ihlali, yakın geçiş ve kontrol başarısızlığını ayrı birimlerle kaydet. Eğitim pilotunda normalleştir ve d sınırını seç. Sabit durarak düşük risk elde edilmesini ilerleme ve takılma ölçüleriyle kontrol et.

```text
CVaRα(C) = minη [η + mean(max(C−η,0))/(1−α)]
amaç     = J_R − λ (CVaRα(C)−d)
```

- Aynı davranış sürümüyle tamamlanmış bölümleri topla. Başlangıç α=0,90, duyarlılık α=0,95. Eşik eşitlikleri için seçilen alt türev kuralını kaydet.
- η değerini `η − lr_eta × (1 − mean(C>η)/(1−α))` ile güncelle. CVaR tahminini yeni eşikle hesapla. `λ = max(0, λ + lr_lambda × (CVaR−d))` uygula.
- İlgili PPO epoch’larında η ve λ’yı sabitle. Bölüm sonu maliyeti `max(C−η,0)/(1−α)` için ayrı değer başlığı ve avantaj hesapla. Ödül avantajından λ ile ağırlıklandırılmış kuyruk avantajını çıkar. İskonto kuralını bölüm maliyeti tanımıyla eşleştir.
- Kırpılmış PPO, değer kaybı ve entropi katsayılarını eğitim pilotunda seç. Ortalama ödül, sabit ceza, ortalama maliyet Lagrange ve kuyruk maliyeti koşullarında aynı denetleyiciyi koru.
- Kuyruk örneği sayısını ve güven aralığını yayımla. Örneğin 100 bölümde üst %5 yaklaşık beş gözlem içerir. Bu örnek sayısı tek başına güvenilirlik garantisi vermez.

## 7. Eğitim başarısızlığını ayır

Önem oranı başlangıçta 1’den sapıyorsa önce maskeyi, aday sırasını, normalizasyonu ve GRU geri yüklemesini incele. Ödül artarken müdahale yükseliyorsa ham politika ihlallerini ayrıca say. Kompakt model skorları yüksek fakat sürüş katkısı zayıfsa ufuk karıştırma ve aynı adaylarda semantik kaldırma deneyi yap. Alan değişimindeki düşüşte önce sabit model sonucunu sakla, sonra varsa adaptasyon koşusunu ayrı adlandır.

## E18 · Mimari karşılaştırma akışı

Ağırlıkları değerlendirmeden önce dondur. Ayrılmış haritaları ve E18 test izlerini ayarlamada kullanma.

[E18 • G31–G45](06_Deneyler.md)
