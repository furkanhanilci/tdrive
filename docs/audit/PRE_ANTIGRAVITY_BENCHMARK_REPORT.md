Version: v2_pre_antigravity_frozen | Manifest-SHA256: f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663

# τDRIVE V4-Astra · deney öncesi kanıt kaydı

**30 Aralık 2026 ek kaydı.** [Sürekli kısa sürüş ve müdahale kanıtı](../../reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [Donanım ve hız](../../reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md). Tarihsel satırlar ilk inceleme kapsamındadır. Güncel sensör taraması 8 haritada 480/480, bağımsız hakem kontrolü 5/5, tamamlanmış dinamik rota 0. Dış model ve sinerji çalışmaları 61 kayıtla makale kapsamına ayrıldı.

**Yalnız senaryo tanımları ve hakem rota eşlemeleri kilitlendi.** Dinamik geçerlilik, tam baz çizgi ve kapalı çevrim ablasyonları açık. [Makine kaydı](../../reports/pre_antigravity/checks/status.json) bu aşamada `benchmark_freeze=false` ve `release_v2b=false` tutar. Etiket referansı, sürüş yeterliliği beyanı taşımaz.

## v1_pre_antigravity

[68 düğüm ve adaylar](ALTERNATIVE_MODELS_PLAN.md) · [Test mühendisliği](TEST_ENGINEERING_PLAN.md) · [Araştırma ve yük deneyi](DEEP_RESEARCH_DOSSIER.md) · [Kaynakça](references.bib)

Taban `d280f8bd7c40f93fb483775c8996b4dd1e676bc6`. [Açıklamalı etiket](https://github.com/furkanhanilci/tdrive/tree/v4-astra-baseline-frozen) aynı commit'e açılır. Değişmeyen SHA yürütücüde ayrıca denetlenir. Uzak etiket koruması için yönetici kuralı eklenmedi. V4-Astra altında sürüş koduna, modellerin yerleşimine veya ağırlıklara müdahale edilmedi.

## v2_pre_antigravity_frozen

### 1 · Tanım ve rota kilidi

[Manifest](../../scenarios_manifest.json) · [Ayrık özet](../../reports/pre_antigravity/scenarios_manifest.sha256) · [Rotalar](../../reports/pre_antigravity/roads.csv) · [Paket ve ölçek kırılımı](../../reports/pre_antigravity/coverage.csv)

| Kapsam | Küçük | Orta | Büyük | Maraton | Toplam |
|---|---:|---:|---:|---:|---:|
| 11 odak paketi | 352 | 352 | 352 | 352 | 1408 |
| Bileşik | 64 | 64 | 64 | 64 | 256 |
| Genel dağılım | 64 | 64 | 64 | 64 | 256 |
| Önceden seçilen kapalı alt küme | 120 | 120 | 120 | 120 | 480 |
| Geçerli kapalı sürüş | 0 | 0 | 0 | 0 | 0 |

Tohum 307. 40 ve 50 km/sa hedefleri, 0,05 s simülasyon adımı. Olay sayıları 1/3/5/8. Önce ölçüm sonuçları olmadan kimlik, hedef hız, TTC, kapanma hızı, aktör sayısı, hava, ölçek ve kapalı alt küme belirlendi. Ardından yerel sekiz OpenDRIVE grafiğinde yaklaşık 5 m aralıklı bağlantılı kesitler tarandı. Başlangıç açıklığı, kesit tekrarı, ilk olay çevresinde gerekli yol tipi ve eğim denetlendi. Yol kimliği, şerit ve 5 m istasyonları dizisinin özeti kullanıldı. Bu veri yalnız hakeme aittir.

İlk geçişte 1723 uygun güzergâh vardı. 75 olay geometrisi, 22 eğim, 91 tekrar, 7 tekrar ve geometri, 2 tekrar ve eğim reddi kaydedildi. Aynı maruziyet grubu içinde yeni yer seçildi. Tam çakışan 16 ek rota izi de kilitten önce değiştirildi. 1920 farklı dizi elde edildi. Rotaların kısmen ortak olma olasılığı sürer. `initial`, `original_status`, `duplicate_retries`, `rebind` ve `attempt` sütunları taramayı saklar. Tarama yardımcı tohumu doğal sayıdır, CARLA olay tohumuna dönüşmez.

| Maruziyet | Harita ve sayı | Sınır |
|---|---|---|
| Önceki deneylerde görülmüş | Town03 241 · Town04 283 · Town05 242 · Town10HD_Opt 194 | 960 tanım |
| Saklı harita adayı | Town01 207 · Town02 157 · Town06 367 · Town07 229 | 960 tanım. Tüm geçmiş eğitim ve kalibrasyon oturumlarıyla ayrıklık belgesi eksik |

Kapalı alt kümenin tek kolunda 2.399.000 adım üst bütçesi var. Tüm havuzda 9.549.980 adım. Bunlar planlanan fizik adımı sayılarıdır. Gerçek sürüş süresi, bağımsız örnek sayısı veya başarı olarak yorumlanamaz. Güç varsayımları [ön kayıtta](TEST_ENGINEERING_PLAN.md#istatistiksel-ön-kayıt). Sekiz eşlik küçük tabaka veya tek kareden güvenilir kuyruk üstünlüğü hesaplanamaz.

### 2 · CARLA 0.9.15 geçerliliği

| İşlem | Ölçüm | Kanıt |
|---|---|---|
| İlk tarama | 1920 aktör oluşturuldu, ilk fizik adımından önce okunan konumlar sıfır. Tamamı dışlandı | [Kesinti](../../reports/pre_antigravity/discarded/ego1.log), [ilk 1130](../../reports/pre_antigravity/discarded/ego1.jsonl), [kalan 790](../../reports/pre_antigravity/discarded/ego2.jsonl) |
| Fizik karesi ile tekrar | 1920/1920 MKZ aktör kimliği bulundu. 3B konumda azami fark 0,013017 m | [İstenen ve gözlenen pozlar](../../reports/pre_antigravity/ego_checked.jsonl) |
| Town04 sensör denetimi | 13 paket × 4 ölçek × 5 ardışık kare. 260 radar paketi ve 1560 RGB görüntü | [Kare, radar bayt sayısı, görüntü standart sapmaları](../../reports/pre_antigravity/sensors.jsonl) |
| Tam olay | Doğrulanmış dinamik rota 0/1920 | Uyarıcı ve etkileşim kanıtı eksik |

Town06 geçişinde ilk kimlik denetimi hata verdi. Sonraki sorguda beklenen harita görüldü. Yeni tarama fizik anlık görüntüsündeki aktörü kullanıyor. Sensör alt kümesi ilk rota eşleme turunda seçildi, 52 rotanın tamamı nihai özetle eşleşti. Ek bir seçim komutu yanlış sütunu filtreledi ve sıfır satır üretti. Sayıya dahil edilmedi. Görüntü varyansı ve artan kare numarası, görüntü içeriğinin hiç donmadığının kapsamlı kanıtı değildir. İlk olay yakınında yol bulunması, sonraki tüm olayların yapılabilirliği, trafikte başlangıç çakışması, gerçek örtülme, kavşağa ait sinyal ve kesme gerçekleşmesi için yeterli değildir.

### 3 · İlk tam işçi grubu, baz çizgi ve ablasyon ayrımı

[Kuyruk girdisi](../../reports/pre_antigravity/startup.json) · [İşçiler](../../reports/pre_antigravity/queue/finished.json) · [Kart kayıtları](../../reports/pre_antigravity/queue/monitor.jsonl) · [Karar](../../reports/pre_antigravity/queue/attempt.jsonl) · [Kuru tekrar](../../reports/pre_antigravity/queue_cf.jsonl)

Kilitli `cognition-small-25` başlangıcı, Town04, beş duran araç, alçak güneş ve altı kamera. İlk araç 28,21 m mesafede. Trafik kuyruğu bu başlangıç denemesinde ilk kareden itibaren mevcut. Dört gözlem zamanı kullanıldı. 3307 numaralı tek karar karesi, ego 0 m/s. Tüm hesaplar araç yazıcısı kapalı yürütüldü. 18 aday, üç iz ve M26 mevcut. Tek InternVL ve BF16 görsel/üretici modeller. GPU 0 / GPU 1 örneklenmiş tepeler 17224 / 20544 MiB. M03 JSON P95 770,020 ms (n=3), paylaşılan M08 bağlamı 205,014 ms (n=6), DiT 53,078 ms (n=12). CPU seçiminde tek örnek 11,634 ms. Bu bir P95 veya araç kontrolü uçtan uca süresi sayılmaz.

| Sabit sensör girdisi, başlangıç durumu | Seçilen kaynak ve yerel indeks | Risk | Komutun en büyük mutlak farkı |
|---|---|---:|---:|
| Baz | Flow 4 | 1 | referans |
| M26 tahmin desteği çıkarıldı | Flow 4 | 1 | 0 |
| BEV aday desteği çıkarıldı | Flow 4 | 1 | 0 |
| GRU çıkışı ve yeni gizli durum sıfırlandı | Flow 4 | 1 | 0,03989822 |
| M24 etkisi çıkarıldı | Flow 4 | 1 | 0 |
| M35 etkisi çıkarıldı | Flow 4 | 1 | 0,000000179 |
| M24 ve M35 birlikte | Flow 4 | 1 | 0,000000179 |
| M03 semantik katkısı çıkarıldı | Flow 4 | 1 | 0 |
| M06 çatışma denetimi çıkarıldı | Flow 4 | 0,182006 | 0 |

Bunlar aynı kayıt üzerinde sinyal müdahaleleri. M03 katkısı çıkarılırken M08 görsel bağlamı kayıttan kullanıldı. Yeni bir VLM açılmadı. M26 tahmini nötrleştirilirken BEV korundu. GRU durum çıkışının çıkarılması, yalnız etkileşim terimini kaldıran eski [denetimden](../../reports/pre_antigravity/queue/audit.json) ayrıdır. Kuru tekrar sürücü API'si kullanmıyor. M03 ve M06 müdahalelerinde oluşan havuzun M26 parmak izi doğrulanmazsa çalışma durur. Bu yöntem hareketli sahnede değişen adaylar için M26 hesaplamasını yeniden yapmadan kullanılamaz.

[Yanlış açık iddiası](../../reports/pre_antigravity/queue/heads.log) M06'da yakalandı. M06 etkisi bu karede komuta taşınmadı. [Neden](DEEP_RESEARCH_DOSSIER.md#yeni-gözlem--ilk-hareket-öncesi-semantik-çelişki) ve [işçi uyarıları](../../reports/pre_antigravity/warnings.txt) kayda alındı. Yalnız GRU müdahalesi iki komut eşiğini de geçti. Bu bulgu GRU'nun güvenlik veya konfor yararını kanıtlamaz.

**Tam kampanya engeli.** [live_tick](../../scripts/live_tick.py#L14) sabit 107 rotasında bir hazırlık ve tek yetkili komut çalıştırır. [policy_replay](../../scripts/policy_replay.py#L90) her çağrıda seçiciyi yeniden başlatır. [Sürekli eski yol](../../src/decision.py#L26) farklı taktik seçici kullanır. Tek komutu döngü içinde tekrar çağırmak GRU geçmişini, aktüatör belleğini ve gerçek asenkron zamanlamayı kaybeder. Mevcut V4 giriş noktaları manifestten sahne alan kalıcı bir kontrol oturumu sağlamıyor. Bağımsız yürütücü gerçek sürücü ve hakem adaptörü gerektiriyor. Tüm olay türlerinin gerçek CARLA uyaranları ve gerçekleşme denetimleri tamamlanmadı. [Fizik kaydında](../../reports/astra/live19.approach.csv) 87. adım 4,616853 m/s². [Önceki bırakma testinde](../../reports/astra/physics.csv) 114,6904 m/s³ tepe sürüyor. Bunlar yeni havuzun sonuçları değildir. Tam eşli offline karar kampanyası, kapalı sürüş, güven aralığı ve CVaR sonucu yok.

### 4 · Donanım ve test disiplini

[Altı yük tekrarı](DEEP_RESEARCH_DOSSIER.md#yük-altında-aktarım) · [Topoloji](../../reports/pre_antigravity/topology.txt) · [Birinci temizlik](../../reports/pre_antigravity/cleanup.txt) · [Son temizlik](../../reports/pre_antigravity/cleanup_queue.txt). İki ölçüm sonunda hesap işçisi ve CARLA sunucusu kalmadı. Masaüstü dahil kullanılan bellek 700 / 1635 MiB. 917 kontrol çağrısının tamamı kopya trafiğiyle çakıştı. En yüksek tekrar P95'i 17,845 ms. Model çıkarımı ile canlı sensör trafiğinin paralel olduğu bu ölçümde kontrol girişi sabittir. 25 ms sınırının tam sürüşte doğrulaması açık.

[81 güncel test](../../reports/pre_antigravity/qa_astra.log), [13 altyapı testi](../../reports/pre_antigravity/independent.log), [351 tarihsel test ve 59 alt test](../../reports/pre_antigravity/qa_legacy_host.log) geçti. Tarihsel testte 189 uyarı var. İlk [sandbox koşusunda](../../reports/pre_antigravity/qa_legacy.log) TCP soketi için izin hatası oluştu. İzinli ortamda aynı paket geçti.

## v2b_astra_live_alternatives

[51 satırlık dal haritasında](../../reports/pre_antigravity/checks/branch_map.csv) önerilen dal, taban etiketi ve commit, katman, modül, seviye, durum, kart başına tepe MiB, P95, baz farkı ve ham veri alanları yer alıyor. DDIM seçenekleri, dünya modelleri, yerleşimler ve iki bağlam köprüsü ayrı adlar aldı. **0 deney dalı açıldı, 0 aday çalıştı.** Boş zaman, bellek ve log hücresi ölçüm bulunmadığını belirtir. Tabanın ilk tam eşli koşusu bitmeden bu faza geçiş yok. Terfi, ret ve Antigravity doğrulaması yapılmadı.

## Yeniden denetim

```bash
source scripts/env
D=reports/pre_antigravity
sha256sum -c "$D/scenarios_manifest.sha256"
TMP=$(mktemp -d)
python3 scripts/generate_scenarios.py --roads "$D/roads.csv" --output "$TMP/manifest"
cmp scenarios_manifest.json "$TMP/manifest"
python3 scripts/run_benchmark_suite.py coverage --out "$TMP/coverage"
cmp "$D/coverage.csv" "$TMP/coverage"
"$PY" scripts/benchmark_tests.py
"$PY" scripts/benchmark_audit.py "$TMP/checks"
diff -r "$D/checks" "$TMP/checks"
```

Geometri eşlemesini yeniden kurmak için bağlamasız tarifi `python3 scripts/generate_scenarios.py --output "$TMP/spec"` ile oluşturup `"$CPY" scripts/benchmark_routes.py "$TMP/spec" "$TMP/roads.csv"` çalıştırın. İlk geçiş sonucu değişirse kilidi yeniden yazmayın. 28940 üzerinde yalnız ayrılmış dünyada [başlangıç](../../scripts/benchmark_spawns.py) ve [sensör](../../scripts/benchmark_routes.py) denetimleri çalışır. [Kuyruk yakalama](../../scripts/benchmark_startup.py) çıktıları ayrı yerel dizinde tutulur. [Kuru müdahale](../../scripts/benchmark_replay.py) ham sensör özetleriyle eşleşmezse durur. Ağırlıklar ve ham kareler Git'e eklenmedi.

[Toplu çalıştırıcı](../../scripts/run_benchmark_suite.py) dış değerlendirme işlemini doğrudan argv ile açar. Deney işçisi standart girdiden tek JSON alır. Senaryo ve rota kimliği yalnız hakem sürecinde kalır. Standart çıkış kare başına bir JSON nesnesi olmalıdır. Profil alanları arm, dtype, vlms, segmenters, quantized, encoder_bridge, level, worktree, branch, commit, argv. Ölçümlerin belleğe alınmış model bildirimleri güvenilir adaptör gerektirir. Harici süreçteki her tensör bu kayıttan bağımsız doğrulanamaz. Çıktı yolu çalışma ağacının dışında yeni bir dizin olur. Süre aşımı kısıtlı tek tekrar alır. Kalıntı süreç veya başlangıca göre 64 MiB üzeri kalıntı bellek çalışmayı durdurur. Aday kapısı referans kolun ve sekiz ablasyonun ham dosyalarını, kimliklerini ve özetlerini arar. Bu giriş denetimleri, henüz yazılmamış kalıcı V4 oturumu veya sürüş hakemi yerine geçmez.
