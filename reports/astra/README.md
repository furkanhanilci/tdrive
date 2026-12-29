# V4-Astra · Faz 1 deneyleri
[Sonraki canlı tek karar denetimi ve modül kapsamı](INTEGRATION.md)

**Durum 29 Aralık 2026 — Ara kesit, dondurma yok.** [Onaylı mimari](../../docs/research/current_phase/v4_onay/README.md) ve önceki urban_v2, V3 kanıtları tarihsel kaynaklar. Bu dizindeki deneyler önceki başarı iddialarını yeni sürüme taşımaz. CARLA simülasyonu dışında kullanım için doğrulanmadı.

## İki kart

Dokuz boş simülasyon ve beş eski deney işçisi kapatıldı. [Başlangıç](before.csv), [kapanış sürerken](idle.csv) ve [boş kartlar](clean.csv) ayrı. Masaüstü süreçleri açık kaldı. [Eşzamanlı ölçüm](joint2/monitor.jsonl) sırasında 78 örnekte beş cihaz-süreç eşlemesi birlikte görüldü. [Özet](joint2/gpu.csv) ve [modül bazlı süreler](joint2/timing.csv) yeniden üretilebilir.

| Fiziksel kart | Kullanılan en yüksek MiB | En az boş MiB | Eşzamanlı GPU kullanım medyanı | Süreçlerin ayrı örneklenmiş tepe değerleri, MiB |
|---|---:|---:|---:|---|
| 0 | 17220 | 6893 | %95 | Flow 11980, tek InternVL 4530 |
| 1 | 14874 | 9231 | %99 | CARLA 3842, birleşik algı 9234, DiT 414 |

nvidia-smi örneklem aralarında daha kısa tepeler kaçabilir. timing.csv ayrıca her ölçüm aralığının PyTorch işlem ayırıcısı yüksek su seviyesini verir. Bellek sayıları modül başına artış gibi toplanamaz. Bir süreçte InternVL kart 0, DiT kart 1. Tek bir görsel dil omurgası DiT'ye gizli durum gönderdi. Üreteçlerin omurgaları farklı. Aynı anda alternatif M03 yok. Ortamda expandable_segments açık, model parametreleri BF16, M11 CPU FP32. Ayrılmış simülatör 28940 portunda yüklü, ölçüm boyunca senkron beklemede. 6 veya 12 sıcak çağrının yüzdelikleri yalnız kapasite taraması. Tam çevrim RTF, genel bellek üst sınırı veya doğruluk kanıtı sayılamaz.

* joint2 için kayıtlı 3194 numaralı kare ve geçmişi kullanıldı. RT-DETR ve Depth Anything V2 Metric altı gerçek görüntü, SSDLite ön görüntünün üç ölçeği, DINO ve SAM 2 altı görüntü ile yürütüldü. SAM 2 sabit kutu yük sınaması. Ölçümde maskeler MOT'a akmadı. M05 girdisi dört anlık RT-DETR ve radar ilişkilendirmesinden geldi. 500 ms örnek aralığı iz ömründen uzun olduğundan kimlik sürekliliği kanıtlanmadı.
* M03 ön görüntüden altı seçenekli ilk belirteç skorlarını üretti. Süre tam serbest metin veya JSON üretimini kapsamaz. M08'in görsel bağlam süresi ayrı satır. M07 BF16 SDPA altı adet sekiz noktalı yörünge üretti. M07 P95 1115,83 ms, duvar saatinde 2 Hz için 500 ms bütçeyi aşıyor. Deneyde ağır modellerin bitmesi bekleniyor. Gerçek zamanlılık iddiası yok.
* V4 tam profilindeki M26, altı kameralı BEV ve Mask-ID bu koşuda yok. Hızlı çekirdeğin 25 ms kapısı, model katkıları ve sistemin tümü için bellek kapısı açık. Bu kısmi profili tam profil adıyla başlatan bir komut bulunmuyor. Karşılaştırma modelleri yüklenmedi.
* İlk denemeler de saklandı. pre_rule önceki hassasiyet talimatındaki tarihsel maliyet taraması. vis1 farklı giriş boyutlarından dolayı derinlikte başarısız oldu. vis2 960×540 ortak en-boy oranıyla geçti. heads1 DiT sonlu değer üretemedi. heads2 zaman katsayıları düzeltildikten sonra geçti ancak ön üçlü görüş sırası hatalı olduğu için aday kararı olarak kullanılmadı. joint1 M05 boyut denemesiydi. joint2 girdi bağlantısını sınadı.
* [M11 ilk deneme](policy_before_raw_check.json) tüm düzeltmeleri reddetti. [Sözleşme onarımı](policy.json) aynı sahnede 6 Flow + 6 DiT + 6 geometri adayıyla gerçek CVaR-PPO best_state_dict ve GRU kullandı. DiT 5 seçildi. M12 en büyük yanal sapması 0,511 m, deneydeki 0,4 m sınırını aştı. Aynı ham yol yeniden geometri kontrolünden geçti. Bu kontrol çarpışma onayı vermez. M11 dışı sıralayıcı yok. Araç bu tek kare deneyiyle sürülmedi. M05 ve M03 farklı sınıf sıralarıyla işleniyor. Tarihsel değerlendirmede yalnız ilk artık bileşeni ödüle yansımış, sekiz bileşenin öğrenildiği varsayılamaz.

## Rota 107

[Tüm rejimler](release.csv) ve [temas kaydı](traffic_replay.log). A uyaran yok, B simülatör aktörleri var. İki kolda da direksiyon, BRK zamanları, hedef ivme ve kaynak kaydın vites 3 seçimi sabit. İlk acil çağrıya kadar kaydedilmiş pedallar kullanıldı. Referans kayıtlı gaz ve freni tekrarlar, deney kolu ilk BRK'den itibaren ölçülen hız ve ivmeye bağlıdır. Bu bir aktüatör deneyi. Algı ve planlama kapalı çevrimi, otomatik vites veya tam rota başarısı ölçülmedi.

| Durum | BRK sonrası örnek | Ham P95 → yeni | Hareketli P95 → yeni | Tepe → yeni | Penceredeki yol m → yeni |
|---|---:|---:|---:|---:|---:|
| A örtülü yaya kaydı | 28 | 47,33 → 6,56 | 7,10 → 6,56 | 112,25 → 7,72 | 3,00 → 3,33 |
| B örtülü yaya | 28 | 109,74 → 6,56 | 7,11 → 6,56 | 173,76 → 7,72 | 2,98 → 3,33 |
| A ön aracın yeniden hareketi | 20 | 7,24 → 7,30 | hareket yok | 133,86 → 134,88 | <0,001 |
| B ön aracın yeniden hareketi | 20 | 7,24 → 7,23 | hareket yok | 133,86 → 133,65 | <0,001 |

Jerk birimi m/s³. Her komut t ile t+1 arasındaki gerçek boyuna ivme farkıyla eşlendi. Her bırakmanın ilk 20 karesi, sonraki BRK öncelikli. 5 örnekli ikinci derece Savitzky–Golay türevi, Δt=0,05 s. Hareketli ölçüt v>0,5 m/s. B kolunda dört temas listesi boş. Duruşa çok yaklaşırken temel kayıt aynı girdilerle değişebiliyor. Yeni profil yaya örneğinde en az 0,635 m/s ile yuvarlanıyor, fazladan yol alıyor. Sabit duruşta BRK sonrası jerk hâlâ yüksek. Rahatlık için 4 m/s³ talebi fiziksel olarak erişilemediğinde düzeltici 9'a kadar çıkabiliyor, gereken değer CSV'de. Acil fren 0,95 aynı komut karesinde. Hız, fiziksel güvenlik ve durma sonuçları nedeniyle varsayılan sürüş profiline terfi ettirilmedi.

Önceki [pilot](paired01.log) 620 karede örtülü yayada %46,15 ve lead_brake durumunda %60,26 ilerledi. İkisi de bitmedi. pilot3 ayarı yalnız tarihsel kıyas içindir. Pilotun kural destekli seçim hattı V4 olarak kabul edilmedi.

[Eski regresyon](regression_host.log) 351 geçti. [İlk korumalı ortam](regression.log) soket engeliyle başarısız oldu. [Yerel testler](tests.log) ayrıca çalıştırıldı. Tüm sonuçlar yalnız belirtilen kapsam için geçerlidir.
