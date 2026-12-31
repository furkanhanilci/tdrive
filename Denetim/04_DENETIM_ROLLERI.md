# 04 | On iki rolün bağımsız inceleme protokolü

[Başlangıç](README.md) · [Terminal ortamı](01_DIZINLER_VE_KAYNAKLAR.md) · [Şablon](07_RAPOR_SABLONU.md)

## Dört ayrı sorumluluğu tek terminalde nasıl korursun?

1. **Denetçi** olarak koddaki ilk iddiayı ve onu çürütecek karşı örneği ölçümü okumadan önce yaz. Kaynak, çalışma tanımı ve test arasında tutarsızlık ara.
2. **Uygulama incelemecisi** olarak şüpheli yolun gerçekten erişilebilir olup olmadığını kontrol et. En küçük yeniden üretim girdisini ve hatayı yakalayacak bir kalıcı test tasarımını yaz. Testi veya yamayı depoya ekleme.
3. **Karşı incelemeci** olarak bulgunun en güçlü alternatif açıklamasını dene. Yanlış ayar, saat farkı, olayın gerçekleşmemesi, örnek seçimi veya kullanılan başka revizyon aynı belirtiyi üretir mi? Bir çelişkiyi ikinci aşamada silme.
4. **Üst hakem** olarak yalnız kanıt gücünü değerlendir. İddia, ölçüm, karşı örnek ve kalan belirsizliği ayır. Bu dört bakış tek kişinin görüşüdür. Bağımsız oy gibi sayma.

**Komut sınırı.** Her kod bloğunu ayrı değerlendir. Özellikle testlerin içeriğini, fixture ve import yan etkilerini önce oku. Canlı bağlantı, dosya değişikliği, denetim dışı rapor erişimi, donmuş örnek okuması veya ağır model gerektiren komutu yürütme. Ön koşulu ve eksik kanıtı yaz. A bölümünde arşiv raporlarının sadece kaynak kodundaki referanslarını izle. Salt ölçüm gerektiren işleri B'ye kaydet. `grep` için 1 eşleşme yok, 2 ve üzeri araç hatasıdır. `pytest` için 5 test toplanmadığını gösterir. Komutun çıkış kodu ile ilgili satırları sakla.

**Önem sırası.** P0 güvenlik veya bilimsel geçerliliği bozan bulgudur. P1 bir zorunlu yeteneği ya da doğrulamayı engeller. P2 düşük etkili bakım sorunudur. Bir şüpheyi doğrulanmış kusur gibi sunma. Dosya ve satır, ihlal edilen kural, yeniden üretim komutu, beklenen ve gözlenen çıktı yoksa “doğrulanacak” kaydı aç. Güvenlik kuşkusunu kanıt eksik diye temiz sayma.

| Rol | Denetlenen sınır | Başlangıç dosyaları |
|---|---|---|
|R-01|Dünya, sensör ve kalibrasyon|[scripts/world_setup.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/world_setup.py) · [scripts/sensors.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/sensors.py) · [scripts/rig.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/rig.py) · [scripts/inertial.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/inertial.py)|
|R-02|Algı, maske, BEV ve zaman telafisi|[src/mask_link.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/mask_link.py) · [src/surround.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/surround.py) · [scripts/trajectory_tracker.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/trajectory_tracker.py)|
|R-03|GRU, artık ve dünya|[src/astra_policy.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/astra_policy.py) · [src/future_world.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/future_world.py)|
|R-04|Semantik ve çatışma|[src/intent_json.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/intent_json.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)|
|R-05|Damıtma, üretim ve havuz|[src/generation.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/generation.py) · [scripts/astra_flow.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_flow.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)|
|R-06|Risk, seçim ve yönlendirme|[src/options_head.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/options_head.py) · [src/scoring.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/scoring.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py)|
|R-07|Fizik, yetki ve VCU|[src/guardian.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/guardian.py) · [src/writer.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/writer.py) · [scripts/m15_bridge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/m15_bridge.py)|
|R-08|Asenkronluk, kartlar ve yaş|[scripts/continuous_runtime.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/continuous_runtime.py) · [scripts/async_pipeline.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/async_pipeline.py)|
|R-09|Matematik ve yükleme|[src/frozen.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/frozen.py) · [src/vcu.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/vcu.py) · [src/dynamics.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/dynamics.py)|
|R-10|Nedensellik ve gizli baypas|[scripts/source_audit.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/source_audit.py) · [scripts/replay_keyframes.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/replay_keyframes.py)|
|R-11|Hakem, kıyas, veri ve istatistik|[scripts/event_judge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/event_judge.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py) · [scripts/eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py)|
|R-12|Git, devam ve tez izi|[scripts/verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) · [scripts/run_antigravity.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/run_antigravity.py) · [sync_pack/traceability_matrix.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/sync_pack/traceability_matrix.csv)|

## Bölüm A · Önce sistemin tamamı

### A.1 Dosya sayımı ve gizli kusur avı

```bash
git ls-files -s -- src scripts configs tests | sort
git grep -nE 'except|pass$|return (None|False|0)|zeros_like|nan_to_num|fallback' -- src scripts
git grep -nE 'load_state_dict|strict[[:space:]]*=[[:space:]]*False|from_pretrained|weights_only|autocast' -- src scripts
git grep -nE 'reshape|transpose|permute|broadcast|squeeze|rad(ians)?|degrees|3\.6|1e[369]|1000' -- src scripts
git grep -nE 'subprocess|publish\(|receive\(|monotonic|perf_counter|time\.time|wait_stream|synchronize|\.result\(' -- src scripts
git grep -nE 'getenv|environ|add_argument|safe_load|map\.json|enabled|legacy|default=' -- src scripts configs
git grep -niE 'stub|mock|dummy|todo|fixme|notimplemented|assert +True|skip|xfail|raises\(Exception' -- src scripts tests
git grep -nE 'get_map|get_waypoint|road_id|lane_id|traffic_light|xodr|ground_truth|Town0[1267]|scenarios_manifest' -- src scripts tests
```

| Av | Bağımsız inceleme ve yanlışlama koşulu |
|---|---|
| Sessiz hata | Her except dalının çağırıcısına git. Eksik alan, yanlış tip, boş girdi ve kayıp dosya ne üretir? Eski plan veya sıfır tensörü geçerli gibi kabul ediyorsa ilk yutan satır ve son tüketiciyi birlikte yaz. |
| Ağırlık | Parametre ve buffer adlarını checkpoint anahtarlarıyla karşılaştır. Sonek silmeyi tek tek izle. Eksik başlık, beklenmeyen anahtar ve rastgele katmanı göster. Tolerans maskesini gerekçesiz kabul etme. |
| Koordinat ve sayılar | Sağdan soldan simetrik örnek, ±π çevrimi, 90° dönüş, tekil batch ve boş aktör kümesi dene. Şekil eşitliği, eksen anlamını garanti etmez. Dönüşümün tersini bağımsız hesapla. |
| Gizli politika | plan, risk, karar, harita ve eski kontrol sınıflarına giden tüm erken dönüşleri izle. Referans veya ablasyon koşulu üstveri kaybında tam kola sızıyor mu? M13 vetosunun aday üretmesine izin verme. |
| Kuyruk ve durum | Aynı nesli iki kez yayınla, gecikmiş, gelecek, kesik ve önceki rota paketlerini ayrı incele. Tekrar kullanım, beklenen bekleme, veri düşmesi ve sonlandırmayı ayrı say. |
| Etkisiz ayar | Her anahtar için tanımlayan → CLI/ortam → alt süreç → son okuma → ölçüm alanını yaz. Biri devre dışı kalırsa kalan gerçek varsayılanı göster. Sabit değerle çevre değişkeni çelişkisini arşivle. |
| Zayıf test | Testi tersine çevirme düşünce deneyi yap. Hatalı imza, eksen değişimi veya sabit çıktı testi hâlâ geçiriyorsa boşluğu yaz. Yetkili onarıcı yeni testi hata varken kırmızı gösterir. Mevcut testi gevşetme. |
| Sızıntı ve yanlılık | Manifest içeriğini ayar için açma. Yükleyiciden örnek, oturum, yol kesiti, öğretmen, istatistik ve eşik kökenlerini takip et. Kalibrasyon ile nihai doğrulamaya aynı görüntü kümesini vermek yasaktır. |

### A.2 On iki rol için bağımsız kontrol kayıtları

Her rol için aşağıdaki komutlara ek olarak okunan satır aralığı, beklenen sonuç, gözlenen çıktı, negatif kontrol ve engel zorunludur. Herkes kapsam taramasını yapar. Yama yetkisini kendi protokolün sınırlar. Derece tablosu kanıt varsa mekanik uygulanır. Önce P0 koşuluna bak, sonra P1. P2 yalnız düşük etkili veya araştırılması gereken belirsiz kayıttır. Eksik kanıt bir başarı değildir. Güvenlik şüphesinde çalışma bekletilir.

#### R-01 · Sensör, kalibrasyon ve dünya

İnceleme dosyaları · [scripts/world_setup.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/world_setup.py) · [scripts/sensors.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/sensors.py) · [scripts/rig.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/rig.py) · [scripts/inertial.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/inertial.py)

```bash
grep -nE 'RIG|fov|image_size|frame|repeat_review|inertial|pitch' scripts/{rig,sensors,inertial,continuous_smoke,world_setup}.py src/stream_audit.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_wait_for_map_and_physics tests/test_continuous.py::test_changes_and_stalls tests/test_plan_clock.py::test_hash_and_std_are_pixel_equivalent
```

Dünya adı ve fizik ayarı hazır olmadan ilk actor kimliği tahsis edilmiş mi? Her kamera için boyut, FOV, montaj, sıra, içerik özeti ve frame tutarlılığını denetle. Dünya değişiminden önceki son görüntüyü yeni ilk kareyle aynı sayma. Duran araçta gerçekten aynı görüntü ile donmuş yayın ayrımını radar, IMU ve dönüşle kur. `scripts/continuous_smoke.py::observe` içinde pitch ile r birimlerini ayrı izle. Gerçek GNSS/IMU tüketicisini bul.

- P0 yanlış dünya, hakem görüntüsü veya eski kareyle komut üretilmesi.
- P1 kaybın sayılmaması, yanlış kalibrasyonla konum sapması veya harekette donmanın atlanması.
- P2 davranışa etkisi bulunmayan sayaç adı ya da rapor ayrıntısı.

#### R-02 · Algı, açık sözlük, maske, BEV ve M23

İnceleme dosyaları · [src/mask_link.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/mask_link.py) · [src/surround.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/surround.py) · [scripts/trajectory_tracker.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/trajectory_tracker.py)

```bash
grep -nE 'backproject|align|fuse|support|mask_run|wait_stream|cache|to_body|project_path' src/{surround,evidence,mask_link,vision,vcu}.py scripts/{astra_bench,continuous_worker,trajectory_tracker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_surround_axes tests/test_astra.py::test_six_view tests/test_astra.py::test_depth_scale tests/test_astra.py::test_mask_assignment_unique_and_bev tests/test_plan_clock.py::test_projection_and_expiry
```

Merkez pikselde sabit 10 m eksenel derinliği her kamerada ayrı projekte et. Ön merkez yaklaşık x=10,8 ve arka merkez x=−12 olmalı. Kenarda ters yansıma ve en-boy karışmasını dene. Ön ölçeğin yan yüzeylere kaymasını, radar boşken ölçek varsayımını, düşük güvenli kutunun maskeyle yeni kimlik edinmesini ve aynı maskenin iki nesneye atanmasını izle. Önceki karedeki nesne konumunu güncel kareye hızla taşı, aynı ego hareketini iki kez çıkarma. Açık sözlük çağrısını, maskeyi ve aday desteğini bağımsız sayaçlarla izle.

- P0 ters izdüşüm ya da bayat maskenin tehlikeli nesneyi serbest koridor göstermesi.
- P1 sürekli ID kaybı, bir uzmanın kullanılmaması, yanlış kırpma, geçerli radar dönüşünün kaybı.
- P2 belirsiz ama ölçülmüş etkisi olmayan tanı sayacı farkı.

#### R-03 · GRU, M12 ve M26

İnceleme dosyaları · [src/astra_policy.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/astra_policy.py) · [src/future_world.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/future_world.py)

```bash
grep -nE 'hidden|action|refine|fingerprint|world_veto|topk|step|receipt' src/{astra_policy,future_world}.py scripts/{continuous_policy,continuous_worker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_veto_same_memory tests/test_astra.py::test_eight_knot_scoring tests/test_astra.py::test_raw_recheck tests/test_astra.py::test_world_binding_and_no_geometry_bypass
```

Rota başı sıfır durumunu ve veto sonrası tek ilerlemeyi iki farklı rotanın ilk geçerli seçiminde karşılaştır. `Selection.digest` içine aile, indeks ve sekiz bileşen girdiğini kontrol et. Her artığı tek tek değiştirirken yan işaretini, integral örneklerini ve 0,4 m sınırını izle. Retten sonra ham adayın da aynı güvenlik kontrolünden geçtiğini göster. M26 parmak izinde kareyi sabit tutup iki adayın yerini değiştirince doğrulama düşmelidir. Boş aktör ile sıfır risk üzerine kalıcı katkı sonucu çıkarma.

- P0 yetkisiz ham yol kabulü, yanlış aday riskinin kullanımı veya doğrulama verisiyle bellek eğitimi.
- P1 veto başına GRU ilerlemesi, eksik artık tüketimi veya etkin olmayan dünya puanı.
- P2 işlevsel talebi değiştirmeyen seri gösterim farkı.

#### R-04 · M03, M06 ve altı alanlı semantik

İnceleme dosyaları · [src/intent_json.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/intent_json.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)

```bash
grep -nE 'SCHEMA|parse\(|decode\(|event|CONFLICT|stationary|blind|risk|ttft' src/{intent_json,astra_policy}.py scripts/{astra_intern,experiment_arms}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_intent_json_conflict_and_schema tests/test_astra.py::test_semantics tests/test_smoke_evidence.py::test_one_latency_observation_per_m03_call
```

Bozuk tırnak, yinelenen anahtar, yanlış enum, sonda ikinci nesne ve skor ile event uyuşmazlığını ayrı dene. Her birinin karar üretip üretmediğini yaz. Örtü açık/kapalı ve yaya var/yok 2×2 karşı olguda risk doygunluğu öncesi ve sonrası M05 etkisini karşılaştır. Duran ego ile hareketli egoyu ayır. `M03` semantik kapalıyken M08'in görüntü bağımlılığına ne olduğunu incele. Ham metni, ayrıştırılmış alanları ve son kullanıldığı kareyi eşleştir. Yanlış yorumun algıdan mı ayrıştırmadan mı geldiğine erken karar verme.

- P0 iki VLM, yasak hassasiyet, bozuk metnin sessiz olarak geçiş kararı üretmesi.
- P1 kanıtlı çatışmanın kaybı, sürekli doygunluk, eski bağlamın güncel sayılması veya zamanın tekrar sayılması.
- P2 karar ve telemetriyi etkilemeyen ifade farkı.

#### R-05 · M05, Flow, DiT, Geo ve havuz

İnceleme dosyaları · [src/generation.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/generation.py) · [scripts/astra_flow.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_flow.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)

```bash
grep -nE 'driving_command|navigation|planner|latents|4:40:5|horizon|permutation|screen|token' scripts/{astra_flow,astra_intern,astra_bench,continuous_policy}.py src/{generation,evidence,astra_policy}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_nav_schema_and_producer_conventions tests/test_continuous.py::test_context_no_valid_token_is_truncated tests/test_astra.py::test_alignment tests/test_astra.py::test_no_selection
```

Aynı kamera ve geçmiş üzerinde sol/düz/sağ değişimini üç tüketicide izle. Geçmişin sırasını bozup sessiz kabul arayarak 0/10/20/30 kare kuralını sına. Beş ufkun son ikisini ayrıca boz. 1258/1263/1264 token örneklerinde geçerli son token kesiliyor mu, dolgu gerçekten maskeleniyor mu? Altı adayın aynı eğrinin kopyaları olma olasılığını uç nokta ve eğrilik dağılımıyla değerlendir. Kaynak etiketi, zaman, ilk geçerli düğüm, M25 reddi ve M11 erişimini kaydet.

- P0 kayıp üreticinin sessizce Geo ile doldurulması veya yanlış yönle sürüş.
- P1 kullanılmayan ufuk, geçerli token kaybı, sabit komut ya da aile bazlı yanlış ölçekleme.
- P2 doğru çalışan bir eşlemenin açıklama veya görselleştirme açığı.

#### R-06 · Seçici, kuyruk riski, M32, M24 ve M35

İnceleme dosyaları · [src/options_head.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/options_head.py) · [src/scoring.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/scoring.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py)

```bash
grep -nE 'manager|router|family|bilinear|trust|features|mask|act\(|legacy' src/{options_head,astra_policy,scoring}.py scripts/experiment_arms.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_recurrent_interaction_is_not_uniform tests/test_vcu.py::test_hook_shapes tests/test_astra.py::test_regimes
```

Aynı girdide gizli durum değişince logit farklarının adaylar arasında varyansı sıfır mı? Herkese aynı sabiti eklemek softmax seçimini değiştirmez. Durum, güven ve aday etkileşim terimlerini ayrı incele. Uniform yönetici müdahalesi ile yönlendirici kancasının gerçek çıktısını karşılaştır. Maskeden önce ve sonra geçerli n, aile başına ilk seçim, veto ve onayı ayrı hesapla. CVaR90 için kayıp yönünü ve kesirli kuyruk ağırlığını belirt. 300 altında kuyruk üstünlüğü iddia etme. M32 için 8 bağımsız birim 19 gereğini karşılamıyor. Kalibrasyonu çerçeve sayısıyla şişirme.

- P0 M11 dışı seçici, maske dışı sürüş veya yasak veriden kalibrasyon.
- P1 tekdüze GRU, etkisiz müdahale, kaynaktan kaynaklanan puan kayması ya da kanıtsız kalibrasyon.
- P2 ölçüm yuvarlaması ve sınırlı keşifsel sinyal.

#### R-07 · Guardian, M14-B, M28, M29, M22 ve M15

İnceleme dosyaları · [src/guardian.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/guardian.py) · [src/writer.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/writer.py) · [scripts/m15_bridge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/m15_bridge.py)

```bash
grep -nE 'apply_control|apply_ackermann|authority|writer|expires|BRK|jerk|delta|prev|release' scripts/{m15_bridge,trajectory_tracker,continuous_policy,vcu_fixture}.py src/{guardian,writer,control,vcu,longitudinal,release}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_vcu.py tests/test_plan_clock.py tests/test_smoke_evidence.py
```

En son tehlike ölçümü ile BRK yazımı arasındaki her beklemeyi sırala. Acil tehlike halinde plan teslimini bekleyen bir başlangıç yolu var mı? Gönderim öncesi dünya nesli, M22 referansı, tek kullanımlık token, 50 ms geçerliliği ve tick sonrası geri okumayı tek satıra bağla. Aynı tetiklemeyi iki kez üret. İkinci yeni tanıtıcının aynı actor id'ye gittiğini gör. Durma, eğim, düşük hız, direksiyon hızı, geçiş, fren bırakma ve çözücü olanaksızlığında ivme yönünü kontrol et. `self.lon.prev` temizliği ile VCU'nun iç durumunu aynı değişken sayma. Eski M29 yolunda tanım bulunması güncel tüketim kanıtı olamaz.

- P0 eksik veya gecikmiş 0,95, eşzamanlı gaz ve fren, ikinci yazıcı, sıra ihlali veya fizik baypası.
- P1 istenmeyen tam fren, kavrama dışında aşım, geçersiz zarf ve yanlış SI dönüşümü. Doğrudan tehlike kanıtlanırsa P0.
- P2 sınır içinde kalan tanı sapması. Belgelenmiş kavrama penceresini yeni PID bileti yapma.

#### R-08 · Eşzamanlama, plan yaşı, GPU ve bellek

İnceleme dosyaları · [scripts/continuous_runtime.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/continuous_runtime.py) · [scripts/async_pipeline.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/async_pipeline.py)

```bash
grep -nE 'pending|ready_ns|capture_ns|age|wait\(|killpg|device|allocated|reserved|STALE_DROP' scripts/{async_pipeline,continuous_runtime,continuous_worker,trajectory_tracker,smoke_evidence}.py src/generation.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_publication_exclusive_and_bound_to_capture tests/test_astra.py::test_process_cleanup tests/test_plan_clock.py::test_projection_and_expiry
nvidia-smi --query-gpu=index,memory.total,memory.used --format=csv
nvidia-smi topo -m
ps -eo pid,ppid,stat,comm | grep -E 'Carla|python| Z' || test "$?" = 1
```

Plan yaşı ve duvar gecikmesini farklı eksenlerde yeniden hesapla. İlk bekleme, normal geçiş, arşiv kuyruğu ve kuyruk boşaltmasını ayır. Tek bekleyen iş yokken eski paket işaretçisinin tekrar tüketilmediğini sına. Süre aşımında alt süreçler ve bitiş dosyaları kime ait? GPU bazında temel, seri tepe, süreç tepesi ve kapanışı ölç. Başka kullanıcının sürecini durdurma. Çalışma sırasındaki monoton eğim ile önbellek platosunu ayır. M03/M08 ortak gövdeyi ikinci kez sayma veya gizleme.

- P0 OOM, ikinci VLM, geçersiz nesil kullanımı, kalıntı >+64 MiB, kilitlenme veya hızlı P95>25 ms.
- P1 sıcak hedef altı, ölçülmeyen kaynak yaşı, bekleme paydasının gizlenmesi veya kaçak eğilimi. RTF<0,25 durdurur.
- P2 zararsız örnekleme farkı, zaman damgası çözünürlüğü notu.

#### R-09 · Matematik, veri tipi ve yükleyici

İnceleme dosyaları · [src/frozen.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/frozen.py) · [src/vcu.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/vcu.py) · [src/dynamics.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/dynamics.py)

```bash
grep -nE 'load_state_dict|strict|dtype|shape|scale|float32|bfloat16|2\.86|sign|clip' src/{frozen,astra_policy,future_world,surround,dynamics}.py scripts/{astra_intern,astra_flow,continuous_policy,trajectory_tracker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_drive.py::Boundary::test_camera_sign tests/test_astra.py::test_precision tests/test_astra.py::test_token
```

Başlık anahtarlarını beklenen ağ ile karşılaştır. Gerçek inferans öncesi ve sonrası dtype, cihaz, aralık, şekil ve sonlu değer sayısını ölç. Çok küçük katsayılarda önceden yuvarlama, sıfır varyans, maske sonrası tüm skorların kapanması ve tek örnek broadcast'i için negatif kontroller oluştur. Gövde→dünya→gövde ve hız vektörü için ayrı ters dönüşüm yap. Normalleştirilmiş direksiyon ile radyan ve 2,86/2,86047 m sabitlerini doğru katmanda karşılaştır.

- P0 rasgele bırakılmış etkin katman, NaN/Inf ile kabul veya yasak hassasiyet.
- P1 uyumsuz normalizasyon, rad/deg kayması, sabit çelişkisi veya sessiz kırpma.
- P2 belgeli sayısal tolerans içinde, davranışa yansımayan fark.

#### R-10 · Sıfır etkisiz bileşen ve saldırgan karşı olgu

İnceleme dosyaları · [scripts/source_audit.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/source_audit.py) · [scripts/replay_keyframes.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/replay_keyframes.py)

```bash
grep -nE 'intervention|delta_|changed_choice|reference|no_m|fingerprint|assert' scripts/{replay_keyframes,experiment_arms,continuous_policy,source_audit}.py tests/test_audit_evidence.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_audit_evidence.py::test_counterfactual_command_attribution tests/test_astra.py::test_world_binding_and_no_geometry_bypass
```

Aynı sensör baytları, RNG, önceki GRU ve poz dondurulur. Tek değişkeni oynatıp tüm bağımlı tüketicileri yeniden hesapla. Aynı girdiyi iki kez oynatarak sayısal gürültü tabanını ölç. M26 yokken BEV, BEV yokken M26 bağımsız kalmalı. Sinyal doğmuş ama veto ile bastırılmışsa bastırma noktasını belirt. Sessiz bağlantı kopması, beklenen sıfır ve karşıt müdahalelerin iptalini ayır. Yazıcısız tekrar pedal değişimi kanıtı olamaz. Gerçek aktör ve negatif kontrolleri ayrıca iste.

- P0 sahte modül, gizli sürücü, sahte ölçüm veya hakem gerçeğinin özellik olarak kullanımı.
- P1 gerekli uyaran varken kalıcı etkisizlik, yeniden hesaplanmayan ara durum veya hatayı maskeleyen test.
- P2 örneklem yetersizliğine dair keşifsel hipotez. Açık kapıyı geçti sayma.

#### R-11 · Hakemler, 11 kol, veri ve düşük bütçe

İnceleme dosyaları · [scripts/event_judge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/event_judge.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py) · [scripts/eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py)

```bash
grep -nE 'visibility|cut_in|bumper_crossing|lead_resume|ARMS|Reference|section|beta|draws|active_lower_bound|tier' scripts/{event_judge,judge_fixture,experiment_arms,run_antigravity,eval_stats}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_eval_stats.py tests/test_continuous.py::test_evaluator_footprints_and_line_crossing tests/test_continuous.py::test_factorial_uses_paired_target_pixels tests/test_audit_evidence.py::test_session_split_keeps_holdouts_and_rejects_content_duplicates
```

Başlangıçta kutu kesişimi, gerçek koridor girişi ve tampon işaret değişimini iki yönde sına. Yeşil geçişte ihlal, payda sıfırken “tam gizli”, önleyici duruşta “uyaran yok” gibi hataları ara. RB-1 ayrıcalığı yalnız bu kola ait olmalı. Sekiz müdahaleyi tek tek tüketiciden ölç. Eşli rotayı analiz birimi al. `pi=0`, `pi=1` fakat sonuç yok, yinelenen id, tek kesit, tüm hızlar sıfır ve mükemmel vekil için beklenen sonucu önce elle çıkar. HT, oran tahmini ve sabit β fark tahmincisini karıştırma. GST için ara bakış, harcanan hata payı, yararsızlık ve durma kararlarını önceden yaz. 6–8 saate yükleme ve soğuk geçişleri dahil et.

- P0 veri sızıntısı, gizli ayrıcalık, test sonrası eşik değiştirme veya sahte yansızlık kanıtı.
- P1 hatalı olay, eşleşmeyen müdahale, kesit kümelenmesi kaybı, belirsizlik veya bütçe hesabı kusuru.
- P2 keşifsel alt grubun biçimsel rapor sorunu.

#### R-12 · Yeniden üretim, kaldığı yerden devam ve tez

İnceleme dosyaları · [scripts/verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) · [scripts/run_antigravity.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/run_antigravity.py) · [sync_pack/traceability_matrix.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/sync_pack/traceability_matrix.csv)

```bash
grep -nE 'complete.json|sha256|flock|resume|steps|ticks|tier|proof' scripts/{run_antigravity,verify_prefix,run_benchmark_suite}.py
git ls-files -- reports/pre_antigravity/ready sync_pack/traceability_matrix.csv
head -1 sync_pack/traceability_matrix.csv
git ls-files -- reports/pre_antigravity/checks/branch_map.csv
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_vcu.py::test_schedule tests/test_audit_evidence.py::test_reject_corrupt_evidence tests/test_smoke_evidence.py
```

Takvim, çalışma anahtarı, sonuç ve SHA bağını yeniden kur. Kopuk son satır, eksik komut CSV'si, doğru tick özeti fakat yanlış metadata, eksik video ve yarım klasör senaryolarını ayrı sına. Özeti aynı diye bütün çıktıları sağlam kabul etme. Eşzamanlı iki başlatmada ikinci yazımın reddini incele. Etiket çözümü ile imza doğrulamasını ayrı yaz. B bölümünde 61 arşiv kaydını CSV ayrıştırıcısıyla başlık hariç say. Tezde her sayıya dosya, satır, koşu ve tam commit karşılığı gerekir. Boş şablon henüz izlenebilirlik kanıtı değildir.

- P0 değişen manifest veya taban, ezilen kanıt, başarısız koşunun başarı olarak yeniden kullanılması.
- P1 kimlik/özet eksikliği, yinelenen sayım, eksik çıktı veya yeniden başlatılamayan iş.
- P2 sunum düzeyindeki tarih, birim etiketi ya da bağlantı kusuru.

## Yatay kontrol matrisi

| Roller | İki noktada aranacak aynı iz | Yanlış pozitif kontrolü |
|---|---|---|
| R-01 → R-02 → R-09 | Aynı fiziksel ışının kamera pikseli, radar ilişkisi ve BEV hücresi | Aynalanmış hedef ve geçersiz derinlik. Yalnız merkezde doğru projeksiyon yeterli olmaz. |
| R-04 → R-05 → R-06 | Aynı nesil, geçerli JSON, nav işareti, üretici kimliği ve M11 etkin aday maskesi | Bağlamı değişen ama veto edilen adayı saptayıp değişmeyen aktüasyonu açıklamak gerekir. |
| R-03 → R-06 → R-10 | Aynı GRU ön durumu, M26 maliyeti, veto öncesi ve sonrası sıralama | Tüm logitlere aynı sabit eklenmesi olasılık oranlarını değiştirmez. Yalnız logit farkına dayanma. |
| R-07 → R-08 | Tek komut nesli, üretim ve tüketim zamanı, imza, fizik adımı ve geri okuma | Aynı komutun tekrarıyla yeni karede otorite kazanımını ayır. |
| R-10 → R-11 → R-12 | Karşı olgu kimliği, örnekleme olasılığı, ihlal, çalıştırma kaydı ve tez satırı | Olayı önceden önleyen sürüşü geçersiz uyaranla karıştırma. Başarısız veya eksik koşuların da paydasını ver. |

## A bölümünü kapatmadan önce

Dosya listesindeki her etkin dosyayı bir role bağla. Kapsanmayan eklenti, geç yüklenen kütüphane veya yeni modül varsa R-12 altında ek satır aç. 68 satırı evrenin üst sınırı olarak kullanma. Her rolün temiz sonucunu en az bir olumsuz kontrol ve gözlenmiş komut çıktısına bağla. Kapsam dışı dosyalarda nedenini belirt. İlk rapor ve CSV'leri kilitlemek için 07 belgesine geç.
