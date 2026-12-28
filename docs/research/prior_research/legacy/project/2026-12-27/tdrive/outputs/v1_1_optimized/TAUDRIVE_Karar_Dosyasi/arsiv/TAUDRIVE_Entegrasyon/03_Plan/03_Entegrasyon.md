# Entegrasyon kılavuzu

## 1. Arayüzü önce örnek veriyle kur

Önerilen yerleşimde `src/taudrive` ortak alanı, `workers` ise modelin kendi bağımlılıklarıyla başlayan giriş noktalarını taşır. Etkinlikleri önce tek süreçte sahte girdilerle doğrula. Ardından aynı paketleri süreçler arasında taşı. [Modül dizini](../04_Moduller/README.md) uygulama dosyalarını gösterir.

```text
src/taudrive/contracts/    schema.py, frames.py, clocks.py
workers/                   flow.py, diffusion.py, bev.py, teacher.py, solver.py
configs/                   model/, benchmark/, profile/, experiment/
runs/<run_id>/             manifest.json, events.parquet, metrics.json
tests/                     fixtures/, parity/, integration/, replay/
```

Her paket şema sürümü, koşu, bölüm, gözlem, nesil, kaynak zamanı ve ebeveyn kimlikleri taşır. Her alan için birim, eksen, geçerlilik ve veri kökeni tanımlanır. Büyük tensörü ortak bellekle gönderiyorsan boyut, veri tipi ve tampon neslini kontrol et. Okuyucular bitmeden tamponu başka kare için kullanma.

| Paket | Zorunlu alanlar | Hatalı durumda |
|---|---|---|
| SceneEnvelope | camera_id, frame_ref, capture_ns, K, T_ego_camera, ego_history, route, mask | Eksik dalı belirt |
| ActorEvidence | track_id, class, box, visibility, association_score, measured_ns | Kimliği belirsiz bırak |
| ForecastEvidence | track_id, mode_id, probability, times, xy, uncertainty_kind | Süresi geçen noktayı maskele |
| ClaimSet | claim_id, actor_ref, region, predicate, polarity, horizon_s, source_span | Biçim hatasını ayır |
| GroundedClaim | claim_id, status, support_score, evidence_refs, age_s, is_forecast | Yanlışlık ile yetersizliği ayır |
| NativeTrajectorySet | generator, seed, id, times, frame, xy_yaw | Kaynak örneği karantinaya al |
| CandidateSet | poses, mask, source_ids, native_dt, t0, grid | Gerçek aday sayısını düşür |
| PolicyProposal | j, z, residual, logp, hidden_ref, behavior_version | Örnekleme yapılamadı olayı |
| AcceptedReference | id, parent, poses, support_end, override_reason | Her alternatifi yeniden doğrula |
| ControlResult | generation, reference, status, u, predicted_x, slack, finish_ns | Yetkisiz sonuç olarak sakla |
| Authorization | cycle, token, source, expires_ns, decision | Yazma yolunu kapat |
| AppliedCommand | token, cycle, requested, sent, acknowledgement | Uygulama hatasını kaydet |

## 2. Koordinat ve zaman tutarlılığı

1. Ortak ego çerçevesi için x ileri, y sol ve pozitif açı sola dönüş olsun. Metre, saniye, radyan kullan. CARLA yerel eksen dönüşümünde sağa pozitif y ve derece cinsinden yönü adaptörde dönüştür. Dünya eksenine dönüş önce test edilen matrisle yapılsın.
2. T_A_B matrisi B’deki noktayı A’ya taşır. Eski plan için `p_new = inv(T_world_new) @ T_world_old @ p_old` uygula. Görüntü izdüşümünde optik kamera eksenlerini ayrıca kontrol et.
3. Zamanı karar anına göre yeniden ifade et. Geçmiş noktaları at, kalan kısmı yeni aktör tahminleriyle kontrol et. Açı örneklerini ±π sınırında aç, ara değer aldıktan sonra sar.
4. İlk poz t=0 egosu olabilir. Sonuç tensöründe t=0,1 ile 4,0 arasında 40 gelecek noktası bulunur. B’nin sekiz noktası ortak dizinin 5, 10, …, 40. noktalarına denk gelir. Kısalmış desteği uzatma.
5. Kurgu örneğinde t0=12,00 s ve kullanım 12,30 s ise 4 s planın sonu 16,00 s kalır. Destek 3,70 s olur. Son noktayı tekrar ederek dört saniyeyi doldurma.

## 3. Kaynaklara yapılacak değişiklikler

### B01 · Kamera adaptörü

A için üç kamera geçmişi, B için ön kamera kullanımı başlangıç sözleşmesidir. İndirilen kipin kamera sırası, geçmiş sayısı ve normalizasyonunu yerel işlemci üzerinden doğrula. Modelin kendi işlemcisini çağır. RGB/BGR, tensör sırası, çözünürlük ve kırpma farkını modelden önce saptamak için renk desenli test girdisi kullan. Aynı fiziksel kamera seti farklı tüketim demektir. Etkin görüşü E18 tablosuna yaz.

### B02 · ReCogDrive çevrim içi özellikleri

`recogdrive_agent.yaml` ile cache bayraklarını, `recogdrive_agent.py` ile omurganın hangi koşulda oluşturulduğunu izle. `recogdrive_features.py` içinde dosya çözümlemeyi görüntü tensörü hazırlığından ayır. Bir kaydın aynı piksellerini hem disk hem bellek yolundan geçir. Önce boyut ve tip, sonra özellik farkı, son olarak sabit gürültüyle planner çıktısını ölç. Başka sahnenin token’ı aynı özellik dosyasını döndürmemeli. Resmî kapalı çevrim hattına bağımlı olmadan CARLA sarmalayıcısını bu testin üzerine kur.

### B03 · Çoklu aday

Önce tek örneğin doğal çıktısını yeniden üret. A’da modelin çoklu örnekleme arabirimini, B’de difüzyon örnekleyicisinin başlangıç gürültüsünü kullan. Çıkışta tek aday seçen bir katman varsa seçimden önceki örnekleri ayrı kimliklerle dışarı al. Çoklu örnekleme desteklenmiyorsa bağımsız çağrılar yap. Aynı sonucu üç kere çoğaltma. Paylaşılan özellik ve her örnek için geçen süreyi ayrı kaydet.

### B04–B06 · Kanıt ve önerme

`uniad_e2e.py` üzerinde isteğe bağlı dışa aktarma uygula. Değişiklik öncesi ve sonrası yerel sonuçları aynı görüntüde karşılaştır. Kameraya izdüşen iz ile metinsel bölgeyi eşleştir. Hareket sınıfı ve zaman uyuşmuyorsa bağ kurma. Trafik lambası için ROI, renk ve şerit eşleşmesini üç ayrı testle doğrula. Bir iddiayı sınıflandırmadan önce aynı özne, bölge ve zaman aralığında olduğundan emin ol.

### B07–B08 · Plan ve politika

Ortak aday dizisi `[batch,K,40,3]`, geçerlilik `[batch,K,40]` ve seçilebilirlik `[batch,K]` biçiminde tutulabilir. Zaman maskesi ile aday maskesini ayrı sakla. Aynı aday sırasını tüm karşılaştırmalarda koru. Aday seçildikten sonra onun temsiliyle koşullu residual örnekle. M13 değişiklik yaparsa politika eylemi alanlarını değiştirme.

### B09–B12 · Kontrol, kayıt ve skor bağlantısı

```python
# Tasarım sözde kodu. Çağrı adları yeni geliştirilecek arayüzlerdir.
scene = align(read_allowed_observations())
submit_parallel(scene, workers=["bev", "source_or_compact", "flow", "diffusion"])
evidence = propagate(latest_valid_tracks(), decision_time)
claims = ground(valid_semantics(), evidence)
pool = align_paths(valid_native_outputs(), decision_time)
features, mask = evaluate(pool, evidence)
proposal = choose_and_refine(features, claims, previous_feedback) if mask.any() else None
reference = supervise(proposal, pool, evidence)
if reference is not None:
    submit_solver(reference, evidence)
# Ayrı görev, çözücünün dönüşünü beklemeden kendi saatinde yürür.
authorization = guardian.decide(cycle, current_evidence, available_results)
if authorization.valid:
    writer.apply_once(authorization)
trace.commit(cycle)
```

Bu kodda P0 bütün ilgili işlerin tamamlanmasını bekler. P1–P3 yalnız zamanında erişilen verileri alır. Başarısız çevrimde simülatörün eski komutu sürdürüp sürdürmediğini ölç. Yetki yokluğunu güvenli duruş olarak raporlama.

## 4. İlk birleşik test

1. Bir düz yol, bir viraj, bir örtülü geçit ve bir ilgisiz trafik lambası örneğini ayrı fixture olarak kaydet.
2. Her örnekte adaptörleri bağımsız koştur. Tüm çıktılarda aynı scene_id ve aynı zaman tabanını doğrula.
3. M11’i önce sezgisel seçiciyle değiştir ve residual değerini sıfırla. M13 ve M22’yi devrede tut.
4. M15 yazmasından M00’a geriye giderek aktör, önerme, ham aday, kabul edilen referans, solver ve yetki kimliklerini izle.
5. Kontrol sonuçlarını kaydedip aynı girişi tekrar oynat. İlk farkı piksel, özellik, plan, aday, yetki veya zaman olarak sınıflandır. Yalnızca aynı kayıtta kapalı çevrim geri beslemesini yeniden oynatmak yeni çevre sonucu üretmez.

## E18 · Mimari karşılaştırma akışı

AW için harita hizasını, zaman eşlemesini, konumlamayı ve komut işaretlerini düz yol, viraj ve duruşta denetle. Öğrenilmiş ajanlarda aynı girdiyi uyarlamadan önce ve sonra karşılaştır. İlk farkı kaydet. Uyumsuz yöntemi ilgili panelden çıkar.

[E18 • G31–G45](06_Deneyler.md)
