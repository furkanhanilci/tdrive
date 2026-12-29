Version: v1_pre_antigravity | Commit: d280f8bd7c40f93fb483775c8996b4dd1e676bc6 | Date: 2026-12-29

# V4-Astra • uzmanların karşılaştırma ve geçiş planı

Üst bilgideki kimlik test edilen ana kodun HEAD değeridir. Raporun kendisini ekleyen commit daha sonradır. [Tam denetim](FULL_MODULE_AUDIT.md) · [Araştırma dosyası](DEEP_RESEARCH_DOSSIER.md) · [Test protokolü](TEST_ENGINEERING_PLAN.md).

## Neyi sabit tutuyoruz?

Altı görüş ve radar → sahne ve niyet → üç üretici ve tek öğrenilmiş seçim → fiziksel denetim → M22/M15. Geometri altı **öneri** üretir. M11 dışındaki hiçbir bileşen kazananı tayin edemez. Bir veto aynı bellekten yeniden seçime gider. Model kaybında kıyas geçersizdir. İkinci sürücü açılmaz. Tek aktif M03, GPU 0 Flow ve M03, GPU 1 DiT, CARLA ve birleşik algı/M26. Kontrol, fizik ve M11 CPU FP32/64. Öğrenilmiş büyük tensörler BF16/FP16. M26 sayısal örnek belleğidir. Donuk modellerde yeniden eğitim bu kesite dahil değildir.

## 68 düğümün kanıt defteri

Tablodaki durum tek simülasyon müdahalesinde görülebilen en ileri aşamadır. **Hiçbir satır sürekli doğrulanmış değildir.** T tüketim yolu, K kısmi veya birleşik, D çevrimdışı, Y yalnız tasarım/eksik. Bağlantılar kaynak ve tüketim veya bağlantı eksikliğinin dayanağını gösterir. D ve Y satırlarında canlı tüketici yoktur. Gözlemsel ilişki bağımsız nedensellik yerine kullanılamaz. Sınama sütunu Faz 2'de saklama ve yeniden değerlendirme nedenidir. Özgün adlar [onay matrisi](../research/current_phase/v4_onay/baglantilar.csv) ile eşlenmiştir.

| Düğüm | Durum | Kod veya tasarım kanıtı | Tüketici veya kanıt sınırı | Kapsam, eksik veya değişim gerekçesi | Faz 2 kontrolü |
|---|---|---|---|---|---|
| CAR · CARLA · MKZ 2020 | T | [scripts/live_tick.py:13](../../scripts/live_tick.py#L13) | M00 [scripts/live_tick.py:26](../../scripts/live_tick.py#L26) | 311→312 fizik geri okuması | Ego komutu yalnız M15’ten gelir |
| RGB · Altı RGB kamera | T | [scripts/live_tick.py:26](../../scripts/live_tick.py#L26) · [scripts/sensors.py:20](../../scripts/sensors.py#L20) | M02 [scripts/astra_bench.py:151](../../scripts/astra_bench.py#L151) | Altı görünüm ve dört geçmiş anı | Her kameraya ayrı kayıp ve donma enjekte et |
| RAD · Ön radar | T | [src/evidence.py:40](../../src/evidence.py#L40) · [src/vision.py:32](../../src/vision.py#L32) | MOT [src/evidence.py:48](../../src/evidence.py#L48) | Ön izde radyal hız −11,80 m/s | Doppler işareti ve gövde hızını sına |
| EGO · Ego telemetrisi | T | [scripts/live_tick.py:33](../../scripts/live_tick.py#L33) | M28 [scripts/policy_replay.py:101](../../scripts/policy_replay.py#L101) | Gerçek hız ve ivme M11 ile M28'e girdi | Birim, eksen ve zaman sırasını sına |
| NAV · Kaba navigasyon | K | [scripts/response_probe.py:26](../../scripts/response_probe.py#L26) | GEO [scripts/response_probe.py:28](../../scripts/response_probe.py#L28) | Düz ileri 50 m sabit deney hedefi, genel navigasyon yok | Sıklaştırılmış rota ve şerit alanını reddet |
| M00 · Girdi ve sağlık | K | [scripts/live_tick.py:26](../../scripts/live_tick.py#L26) · [scripts/sensors.py:20](../../scripts/sensors.py#L20) | M02 [scripts/live_tick.py:55](../../scripts/live_tick.py#L55) | Sekiz akış bariyeri, donmuş piksel denetimi açık | İçerik donması ile duran sahneyi ayır |
| M01 · Koordinat dönüşümü | K | [src/surround.py:8](../../src/surround.py#L8) | BEV [scripts/astra_bench.py:207](../../scripts/astra_bench.py#L207) | Altı kamera dış dönüşümü, eksen testleri var | Sağ-sol, kırpma, yeniden izdüşüm |
| M16 · Zaman ve IPC | T | [scripts/astra_bench.py:115](../../scripts/astra_bench.py#L115) | M26 [scripts/response_probe.py:19](../../scripts/response_probe.py#L19) | Atomik dosya, eski canlı 5 yarış hatası düzeltildi | Eski nesil, geç paket ve yeniden başlatma |
| M23 · Hareket telafisi | K | [src/evidence.py:48](../../src/evidence.py#L48) | SCN [scripts/response_probe.py:20](../../scripts/response_probe.py#L20) | Geçmişte gerçek ego pozu, simülasyon zamanı TTL 50 ms, duvar zamanı telafisi açık | Sabit nokta dönüşte kaymamalı |
| M02 · Görsel kanıt | T | [scripts/astra_bench.py:110](../../scripts/astra_bench.py#L110) | MOT [src/evidence.py:45](../../src/evidence.py#L45) | RT-DETR ve SSD kutuları MOT'a gitti | Her görüşün kaynak özetini doğrula |
| DET · RT-DETR | K | [scripts/astra_bench.py:88](../../scripts/astra_bench.py#L88) | MOT [src/evidence.py:45](../../src/evidence.py#L45) | Altı kamera yüklü, iz girişinde yalnız ön görünüm | Mesafe dilimine göre kesinlik ve duyarlılık |
| SSD · SSDLite320 | K | [scripts/astra_bench.py:50](../../scripts/astra_bench.py#L50) | MOT [src/evidence.py:45](../../src/evidence.py#L45) | Üç ölçek kutuları 384×216'ya çevrildi, ayrı katkı sayılmadı | Uzak küçük hedefte ek doğru tespit |
| TXT · Açık sözlük | K | [scripts/astra_bench.py:192](../../scripts/astra_bench.py#L192) | SAM [scripts/astra_bench.py:205](../../scripts/astra_bench.py#L205) | Grounding DINO ilk olayda SAM 2 kutularını verdi | Bilinmeyen nesne ve yanlış eşleşme |
| SAM · SAM 2 segmentasyonu | K | [src/evidence.py:51](../../src/evidence.py#L51) | MID [src/evidence.py:53](../../src/evidence.py#L53) | İlk olay BEV, ayrıca dört ön kareye ayrı maske çağrısı | Maske IoU, sınır hatası, gecikme ve bellek |
| DEP · Metrik derinlik | T | [scripts/astra_bench.py:204](../../scripts/astra_bench.py#L204) | BEV [scripts/astra_bench.py:207](../../scripts/astra_bench.py#L207) | 6×518×924 derinlik, yalnız önde radar ölçeği | Radar kullanılmayan bölgede ayrı hata |
| FUS · Radar ve derinlik | K | [src/surround.py:16](../../src/surround.py#L16) | PAIR [scripts/astra_bench.py:207](../../scripts/astra_bench.py#L207) | Radar örneği yetersizse ham ölçek riski | Yüzey ve merkez hatalarını ayır |
| MOT · Sınıf tutarlı izler | T | [src/vision.py:49](../../src/vision.py#L49) | M26 [scripts/response_probe.py:29](../../scripts/response_probe.py#L29) | Cins tutarlılığı ve poz telafisi, rgb1 üç gözlem | Radar sırasını değiştir, ID ve sınıfı karşılaştır |
| MID · Maske ve iz kimliği | K | [src/evidence.py:53](../../src/evidence.py#L53) · [src/mask_link.py:27](../../src/mask_link.py#L27) | M05 [src/evidence.py:55](../../src/evidence.py#L55) | 291,301,311 aynı kimlik, iki devam, kameralar arası kanıt yok | Kamera değişimi, örtülme, ayrılma ve birleşme |
| PAIR · Çift kamera füzyonu | K | [src/surround.py:36](../../src/surround.py#L36) | BEV [scripts/astra_bench.py:209](../../scripts/astra_bench.py#L209) | Örtüşme bitleri var, ayrı stereo kestirim yok | Kalibrasyon, paralaks ve geçerli örtüşme |
| BEV · Çevresel BEV | K | [scripts/response_probe.py:31](../../scripts/response_probe.py#L31) · [src/mask_link.py:36](../../src/mask_link.py#L36) | M10 [src/astra_policy.py:158](../../src/astra_policy.py#L158) | Aday ayak izi desteği M10 yan açıklığını etkileyebilir | Her kameranın hücreye ve karara etkisi |
| M31 · Görüş ve örtülme | K | [scripts/response_probe.py:25](../../scripts/response_probe.py#L25) · [src/mapfree.py:65](../../src/mapfree.py#L65) | M06 [scripts/response_probe.py:27](../../scripts/response_probe.py#L27) | Radar ile kısmi kör bölge, tam 3B görünürlük yok | Minibüs ve yaya 2×2 piksel denetimi |
| ROAD · Yol ve kavşak | K | [scripts/policy_replay.py:32](../../scripts/policy_replay.py#L32) · [src/mapfree.py:18](../../src/mapfree.py#L18) | M13 [scripts/policy_replay.py:86](../../scripts/policy_replay.py#L86) | Görsel koridor, desteksiz yolda veto, kavşak kanıtı yok | Çizgi kaybı, dönüş, yanal hata ve kopma |
| LAMP · Uzak ışık ve çizgi | K | [scripts/policy_replay.py:65](../../scripts/policy_replay.py#L65) · [src/heads.py:36](../../src/heads.py#L36) | M14 [scripts/policy_replay.py:66](../../scripts/policy_replay.py#L66) | 17'de unknown, ışıklı kavşak testi yok | 40–60 m, komşu ışık, yanlış duruş ve ihlal |
| M30 · Çoklu aktör geleceği | K | [src/future_world.py:33](../../src/future_world.py#L33) | M26 [src/future_world.py:45](../../src/future_world.py#L45) | M26 içinde komşu gelecekleri, bağımsız yaya çıkışı eksik | minADE, minFDE, kaçırma, olasılık kalitesi |
| SCN · Sahne anlık kaydı | K | [scripts/response_probe.py:20](../../scripts/response_probe.py#L20) | M26 [scripts/response_probe.py:29](../../scripts/response_probe.py#L29) | Aynı kare ve iz bağlama, piksel özeti eksik | Adaylar aynı sahne sürümünü tüketmeli |
| M03 · Asenkron VLM | T | [scripts/astra_intern.py:46](../../scripts/astra_intern.py#L46) · [src/intent_json.py:31](../../src/intent_json.py#L31) | M06 [scripts/policy_replay.py:33](../../scripts/policy_replay.py#L33) | InternVL altı alan, gerçek kuyrukta hatalı clear | Yanlış OPEN, erken niyet, TTFT ve tam yanıt |
| M04 · İddia kaydı | K | [src/astra_policy.py:26](../../src/astra_policy.py#L26) · [src/intent_json.py:14](../../src/intent_json.py#L14) | M06 [src/astra_policy.py:36](../../src/astra_policy.py#L36) | Şema ve çift anahtar denetimi, kalıcı iddia geçmişi yok | Yeni sahneye eski iddia taşınmamalı |
| M05 · Beş ufuklu damıtma | K | [scripts/astra_bench.py:110](../../scripts/astra_bench.py#L110) · [src/evidence.py:6](../../src/evidence.py#L6) | M06 [scripts/response_probe.py:27](../../scripts/response_probe.py#L27) | Beş ufuk riskte, maske devamı güven girişinde | Beş çıkışın ayrı ayrı tüketimini sına |
| M32 · Güven kalibrasyonu | D | [docs/research/current_phase/v4_onay/ENVANTER.md:54](../../docs/research/current_phase/v4_onay/ENVANTER.md#L54) · [scripts/photometry.py:72](../../scripts/photometry.py#L72) | Canlı tüketici yok | Eksik. V4 olasılık kalibrasyonu ve Brier yok | Brier, NLL, ECE ve kapsama |
| M33 · Dağılım dışı girdi | Y | [docs/research/current_phase/v4_onay/ENVANTER.md:55](../../docs/research/current_phase/v4_onay/ENVANTER.md#L55) | Canlı tüketici yok | Eksik. Girdi tutarlılığı dağılım dışı sınıflandırma değildir | AUROC, FPR95, yağmur ve gece |
| M06 · Epistemik doğrulama | T | [src/astra_policy.py:24](../../src/astra_policy.py#L24) | GEO [scripts/response_probe.py:28](../../scripts/response_probe.py#L28) | Duran araç ve hareketli iddiası CONFLICT, risk 1 | Kör bölgeyi OPEN ile temizleme girişimi |
| M34 · Toparlanma | Y | [docs/research/current_phase/v4_onay/ENVANTER.md:56](../../docs/research/current_phase/v4_onay/ENVANTER.md#L56) | Canlı tüketici yok | Eksik. Pedal geçişi davranış toparlanması sayılmadı | Erken serbest bırakma ve gereksiz kilit |
| M24 · Üst RL politikası | K | [src/options_head.py:16](../../src/options_head.py#L16) | M35 [src/options_head.py:18](../../src/options_head.py#L18) | Üç seçenekli taklit başlığı, öğrenilmiş sonlanma ve HRL eksik | Öğrenilmiş seçenek ve bitirme katkısı |
| M35 · Uzman yönlendirme | K | [src/options_head.py:18](../../src/options_head.py#L18) | M11 [src/options_head.py:24](../../src/options_head.py#L24) | M11 aile terimi. Çıkarılınca 18/21 çevrimdışı değişim | Her aileye erişim ve yönlendirme ablasyonu |
| M07 · Qwen-Drive Flow | T | [scripts/response_probe.py:14](../../scripts/response_probe.py#L14) · [scripts/astra_flow.py:47](../../scripts/astra_flow.py#L47) | M09 [scripts/response_probe.py:28](../../scripts/response_probe.py#L28) | Ön üç kamera Qwen-Drive. 17'de 6/6 maskeli | Gerçek model çağrısı ve uygulanan süre |
| M08 · ReCogDrive DiT | T | [scripts/astra_intern.py:66](../../scripts/astra_intern.py#L66) | M09 [scripts/response_probe.py:28](../../scripts/response_probe.py#L28) | ReCogDrive DDIM2, 17'de 6/6 maskeli | Tam yörüngeyi ve örnek çeşitliliğini koru |
| GEO · Geometrik üretici | T | [src/astra_policy.py:47](../../src/astra_policy.py#L47) | M09 [scripts/response_probe.py:28](../../scripts/response_probe.py#L28) | Altı geometrik profil, 2 seçildi | Kaynak etiketini ve zorunlu seçimi denetle |
| M09 · Birleşik havuz | T | [src/astra_policy.py:131](../../src/astra_policy.py#L131) | M10 [src/astra_policy.py:143](../../src/astra_policy.py#L143) | Tüm aileler zorunlu, iki devamlı dallanma açık | Zaman, yön, tekilleştirme ve fren dalı |
| M25 · Ön doğrulama | K | [scripts/policy_replay.py:37](../../scripts/policy_replay.py#L37) | M11 [src/astra_policy.py:146](../../src/astra_policy.py#L146) | İlk dört noktada koridor, tüm ufukta geri gitme denetimi | Aileye göre sahte ret ve boş havuz |
| M26 · Öğrenilmiş dünya | T | [scripts/response_probe.py:30](../../scripts/response_probe.py#L30) · [src/future_world.py:32](../../src/future_world.py#L32) | M11 [src/astra_policy.py:161](../../src/astra_policy.py#L161) | Kapalı karşı olgu Flow 4, açık ilk seçim Geo 2 | Ego adayını değiştir, ortak zeminde sonucu sına |
| GTRS · Öğretmen skorları | D | [docs/research/current_phase/v4_onay/SOZLESME.md:86](../../docs/research/current_phase/v4_onay/SOZLESME.md#L86) | Canlı tüketici yok | Eksik. Çevrimdışı öğretmen kaydı mevcut, canlı puan yok | Hareketli ve durgun seçim kaybını ayır |
| M10 · Aday özellikleri | T | [src/astra_policy.py:143](../../src/astra_policy.py#L143) | M11 [src/astra_policy.py:168](../../src/astra_policy.py#L168) | Ölçek düzeltmesi Geo 4 → 5, BEV ve M26 açıklığı | Eğitimdeki sütun anlamı ve birim uyumu |
| M11 · GRU · CVaR-PPO | T | [src/astra_policy.py:172](../../src/astra_policy.py#L172) | M12 [src/astra_policy.py:173](../../src/astra_policy.py#L173) | Bellek fark aralığı 0,04719, maskeli Geo 5 → Geo 2 | Aday permütasyonu, eşitlik, maske ve katkı |
| M12 · Sınırlı artık | K | [src/astra_policy.py:173](../../src/astra_policy.py#L173) · [src/scoring.py:18](../../src/scoring.py#L18) | M13 [src/astra_policy.py:184](../../src/astra_policy.py#L184) | Sekiz kanal puanı, 17'de öneri reddi ve ham yol tekrarı | Artık reddinde aynı ham adayı doğrula |
| M29 · Çevrimiçi tanılama | K | [src/release.py:56](../../src/release.py#L56) | M28 [src/release.py:82](../../src/release.py#L82) | Yerel pedal kestirimi, çevrimiçi lastik ve kütle tanılama yok | Uyarım yetersizse son doğrulanmış model |
| M27 · Zaman profili | K | [scripts/policy_replay.py:80](../../scripts/policy_replay.py#L80) · [src/longitudinal.py:19](../../src/longitudinal.py#L19) | M13 [scripts/policy_replay.py:85](../../scripts/policy_replay.py#L85) | Seçilmiş yolun yay uzunluğu ve hız referansı | Düzeltme farkı, ilerleme ve fizik |
| M13 · Guardian · ön kontrol | T | [scripts/policy_replay.py:74](../../scripts/policy_replay.py#L74) | M11 [src/astra_policy.py:185](../../src/astra_policy.py#L185) | İlk veto sonrası aynı durumdan ikinci seçim live7, tam QP/CBF yok | Veto ile seçimi ayır, kimliği değiştirme |
| M14 · Takip kolları | T | [scripts/policy_replay.py:80](../../scripts/policy_replay.py#L80) · [src/dynamics.py:48](../../src/dynamics.py#L48) | M28 [scripts/policy_replay.py:87](../../scripts/policy_replay.py#L87) | İki kol ve ortak ilk adım sınırı | İki kolda aynı referans sürümü |
| LAT · M14-A · yanal | T | [scripts/policy_replay.py:81](../../scripts/policy_replay.py#L81) · [src/dynamics.py:48](../../src/dynamics.py#L48) | RTR [scripts/policy_replay.py:102](../../scripts/policy_replay.py#L102) | Derlenmiş CasADi yanal örnek tarama, tam TUM NMPC kanıtı yok | Yanal sapma, yön hatası ve direksiyon hızı |
| LON · M14-B · boyuna | T | [scripts/policy_replay.py:80](../../scripts/policy_replay.py#L80) · [src/longitudinal.py:19](../../src/longitudinal.py#L19) | M28 [scripts/policy_replay.py:101](../../scripts/policy_replay.py#L101) | live17 ilk istek +2,663 m/s² | Kalkış, vites ve düşük hız freni |
| JOINT · M14-C · ortak zarf | T | [scripts/policy_replay.py:85](../../scripts/policy_replay.py#L85) | M28 [scripts/policy_replay.py:87](../../scripts/policy_replay.py#L87) | İlk adımda boyuna ve yanal birlikte, tahmin ufku tamamı eksik | Düşük tutunmalı virajda frenleme |
| M28 · Aktüatör dönüşümü | T | [scripts/policy_replay.py:101](../../scripts/policy_replay.py#L101) · [src/release.py:134](../../src/release.py#L134) | RTR [scripts/live_tick.py:66](../../scripts/live_tick.py#L66) | Gerçek pedal ve ivme ile devralma, E tepe 114,69 | Gaz ve fren aynı anda uygulanmamalı |
| CHECK · M13 · çıkış kontrolü | K | [src/control.py:51](../../src/control.py#L51) | M15 [scripts/live_tick.py:67](../../scripts/live_tick.py#L67) | Tek işaretli pedal ve çıkış doğrulaması | Artık ve doygunluk sonrası zarfı yeniden sına |
| BRK · Bağımsız fren | K | [scripts/policy_replay.py:56](../../scripts/policy_replay.py#L56) | M28 [scripts/policy_replay.py:101](../../scripts/policy_replay.py#L101) | E tezgâhında 10/10 anında, canlı 17'de tetik yok | VLM, QP ve pedal filtresini beklememeli |
| RTR · Komut yönlendiricisi | T | [scripts/live_tick.py:66](../../scripts/live_tick.py#L66) | M22 [src/control.py:50](../../src/control.py#L50) | Yetkili ana yol ve bağımsız fren talebi | Sadece fren üstünlüğü, gizli rota yok |
| M22 · Son yetki | T | [src/control.py:50](../../src/control.py#L50) · [src/guardian.py:138](../../src/guardian.py#L138) | M15 [src/control.py:51](../../src/control.py#L51) | Tek çevrim yetkisi, izole istemci | Bayatlık, ikinci yetki ve sahte kaynak |
| M15 · Tek yazıcı | T | [src/control.py:51](../../src/control.py#L51) · [src/writer.py:246](../../src/writer.py#L246) | CAR [scripts/live_tick.py:77](../../scripts/live_tick.py#L77) | Tek onay ve sonraki karede 3/3 bileşen eşleşmesi | İkinci süreç, tekrar ve yetkisiz yazım |
| HW · İki GPU ve CPU | T | [scripts/resident_probe.py:12](../../scripts/resident_probe.py#L12) | M16 [scripts/live_tick.py:58](../../scripts/live_tick.py#L58) | 79 eşzamanlı örnek, kapanışta işçi kalmadı | GPU başına eşzamanlı tepe ve OOM |
| M17 · Karar ve aday izi | D | [scripts/policy_replay.py:104](../../scripts/policy_replay.py#L104) | Canlı tüketici yok | Ham aday ve karşı olgu dökümü | Eksik kayıt, gecikme, saat ve ret nedeni |
| M36 · Senaryo üretimi | K | [scripts/live_tick.py:15](../../scripts/live_tick.py#L15) · [scripts/stimulus.py:19](../../scripts/stimulus.py#L19) | CAR [scripts/live_tick.py:25](../../scripts/live_tick.py#L25) | Sadece kuyruk müdahalesi ve iki tezgâh olayı | Kesme, örtü, ışık ve gerçek duruş geçerliliği |
| M20 · Eşli rakipler | D | [docs/research/current_phase/v4_onay/ENVANTER.md:42](../../docs/research/current_phase/v4_onay/ENVANTER.md#L42) · [scripts/matrix.py:7](../../scripts/matrix.py#L7) | Canlı tüketici yok | Eksik. Eski kıyas betiği V4 dört kol kanıtı sağlamıyor | Aynı sensör, MAP_FREE, hız ve bütçe |
| GT · Yalıtılmış hakem | D | [docs/research/current_phase/v4_onay/SOZLESME.md:111](../../docs/research/current_phase/v4_onay/SOZLESME.md#L111) · [scripts/stimulus_metrics.py:29](../../scripts/stimulus_metrics.py#L29) | Canlı tüketici yok | Eksik. Kamera örneği ayrı, canlı puan kampanyası yok | İzinli girdiye sızma ve karşı olgu testi |
| M18 · Replay ve XAI | D | [scripts/policy_replay.py:126](../../scripts/policy_replay.py#L126) · [src/scoring.py:37](../../src/scoring.py#L37) | Canlı tüketici yok | Aynı girişte çıkarma farkı, XAI sadakati açık | Tam komut, niyet, seçilen ve uygulanan farkı |
| M19 · Ölçüm | D | [scripts/release_metrics.py:6](../../scripts/release_metrics.py#L6) | Canlı tüketici yok | Ham ve hareketli kırılım, tam konfor puanı açık | Kesintiler dahil ham ve işlenmiş tutarlılık |
| M21 · Damıtma ve veri | D | [scripts/adapt_options.py:13](../../scripts/adapt_options.py#L13) | Canlı tüketici yok | Çevrimdışı taklit verisi, canlı sürekli damıtma yok | Test grupları eğitimden ayrı tutulmalı |
| M37 · Pareto seçimi | Y | [docs/research/current_phase/v4_onay/ENVANTER.md:59](../../docs/research/current_phase/v4_onay/ENVANTER.md#L59) | Canlı tüketici yok | Eksik. Çok amaçlı seçim deneyi yok | Güvenlik zarfını gevşetmeden kıyasla |
| M38 · Regresyon | D | [docs/research/current_phase/v4_onay/ENVANTER.md:60](../../docs/research/current_phase/v4_onay/ENVANTER.md#L60) · [scripts/legacy_tests:8](../../scripts/legacy_tests#L8) | Canlı tüketici yok | Regresyon kopyası ve yeni dal birim sınamaları | Açık kapıda sürüm dondurulmaz |
| SPEC · Deney protokolü | D | [docs/research/current_phase/v4_onay/PROTOKOL.md:1](../../docs/research/current_phase/v4_onay/PROTOKOL.md#L1) | Canlı tüketici yok | Beş kapı, sürüm dondurulmadı | Sonuç görüldükten sonra eşik oynatma |

## Model ve değişim kaydı

İnceleme sınırı [d280f8b](https://github.com/furkanhanilci/tdrive/tree/d280f8bd7c40f93fb483775c8996b4dd1e676bc6) çalışma ağacı, 11 commit, yerel model bildirimi ve onay belgeleridir. Makinenin başka projelerindeki dosyalar bu depoda model kanıtı sayılmaz. İlk dört sürüşteki açıkların ve yanlış hipotezlerin kayıtları [burada](../../reports/astra/INTEGRATION.md).

| Aile | Bulgu ve tüketim | Geçiş gerekçesi ve sonraki karar |
|---|---|---|
| Gemma 2, Gemma 3, PaliGemma 2 | [src/residency.py:6](../../src/residency.py#L6) kayıt kümesinde hiçbiri yok. Bu ağaçta eşlenmiş çıkarım arka ucu ve ağırlık bildirimi bulunmadı | Gemma 2 metin girişi nedeniyle doğrudan M03 için elendi. Gemma 3 4B ile PaliGemma 2 3B farklı deneylerdir |
| Gemma 4 E2B ve E4B | [Tasarım:75](../research/current_phase/v4_onay/README.md#L75) ve [profil adları:6](../../src/residency.py#L6) var. [Fiili profil:12](../../scripts/resident_probe.py#L12) ikisini de çağırmıyor | Kötü skor gerekçesi yok. E2B bellek sınırına yakın, E4B ayrı deney. E2B önce |
| Qwen2.5-VL, Qwen3-VL, Qwen3.5 | [Geçmiş öğretmen:5](../../history/urban_v2/profile/workers/teacher.py#L5) bir hizmet örneğidir. Yürütme [işçi listesinde:20](../../scripts/resident_probe.py#L20) bu genel VLM'ler bulunmuyor | 2.5-VL 3B ayrı karşılaştırma, 3-VL 2B yedek. Qwen3.5 adına dayanarak ağırlık veya entegrasyon varsayılmadı |
| Qwen-Drive 1.0 4B | [Flow:12](../../scripts/astra_flow.py#L12) ve [çıktı:47](../../scripts/astra_flow.py#L47) M07 için kullanılır. M03 VQA profili ayrı | Eski yanlış OPEN kararları genellenemez. Aynı ağırlık için iki kopya yüklemek yerine tek hizmette yetenek ayrımı araştırılacak |
| InternVL/ReCogDrive 2B | [VLM yolu:15](../../src/frozen.py#L15), [JSON:46](../../scripts/astra_intern.py#L46), [DiT:66](../../scripts/astra_intern.py#L66). Tek etkin anlamsal model | Aynı işçi görsel bağlamı da üretiyor. M03 değişince M08 girdisi eşit tutulamıyorsa basit değişim geçersiz. İkinci VLM açma yasak |
| Grounding DINO Tiny, SAM 2.1 Hiera Tiny | [Sabit sürümler:16–17](../../scripts/astra_models#L16) ve [maske:205](../../scripts/astra_bench.py#L205) | İlk anahtar kare çalıştı. Arada gerçek bellek bankası kanıtı eksik. FastSAM / EfficientTAM [alternatif:48](../research/current_phase/v4_onay/SOZLESME.md#L48) ve [profil:8](../../src/residency.py#L8), yüklenmiş değiller |
| RT-DETR, Depth V2, SSDLite | [Algı:12](../../scripts/astra_bench.py#L12) ve [yükleme:34](../../scripts/astra_bench.py#L34). SSD omurgası MobileNet **V3 Large** | MobileNetV2 önceki yöntem ailesi. Bir modelin diğerini tamamen değiştirdiği sonucuna varılmadı. Birleşimin katkısı ayrı ölçülecek |
| GTRS, WoTE, M26 | [Tasarım:86](../research/current_phase/v4_onay/SOZLESME.md#L86). [Gerçek bellek:33](../../src/future_world.py#L33) aktör koşullu 32 komşu | Öğretmen ve WoTE canlı değil. Kayıtlı gelecek hatasıyla ayarlanmış bellek az veride test edilebilir. Görüntü dünyası, karşılıklı ajan tepkisi ve nedensel üstünlük henüz açık |
| Classic, IDM, V1.1, V2, eski QP | [Eski ayrım:7](../../scripts/matrix.py#L7), [gerçek seçim:93](../../scripts/policy_replay.py#L93) | Referans ve tarihsel hata teşhisi. M11 yerine geçirilmez. QRQP yalnız seçilen yolun izlenmesine hizmet eder |
| AutoE2E, UniAD, VAD, SimLingo, PDM, DiffusionDrive | [Etkin roller:12](../../scripts/resident_probe.py#L12) içinde yok. AutoE2E kardeş dizindeki model arşividir | Karşılaştırma adayları. Farklı algı, harita, ayrıcalıklı giriş veya bilgi ufku varsa ayrı literatür tablosu. Entegrasyon veya yenilgi iddiası yok |

## Dokuz alanlı aday kartları

Her satırdaki ilk iki alan hedef ve kaynaktır. **R** eski kod veya tasarım, **A** bağımsız araştırma. Kaynak, parametre, lisans ve harici deneyler [dosyada](DEEP_RESEARCH_DOSSIER.md). L1 ana sözleşme korunabilirse konfigürasyonla değişimdir. Gösterilen adlar gelecekteki bayraklardır. L2, tam olarak `exp/<satırdaki-ad>` dalıdır. Hiçbir bayrak veya aday bu sürümde çalıştırılmadı.

Bellek hücresindeki G0/G1 sayıları MiB cinsinden **planlama payı**, alt sınır yazıyorsa yalnız iki baytlık ağırlık hesabıdır. C, CPU üzerinde sıfır ek VRAM anlamına gelir. Hızlı yol ek maliyet hedefi tüm GPU adaylarında sıfır bloklama, C adaylarında belirtilen ms. Kart başına en yüksek kullanım, kullanım süresi, CPU çekişmesi ve uçtan uca yaş yeniden ölçülecek. Maliyet S bir dönüştürücü ve kalibrasyon, M iki veya üç arayüz ve hedefli uyarlama, L çoklu işçi/değişen temsil ve ayrıca eğitim doğrulamasıdır.

**Tüm satırlar için ek terfi şartı** aynı manifest ve eşli küme güven aralığında birincil farkın %95 aralığı yararlı yönde sıfırı dışlamalı, çoklu denemede Holm düzeltmesi geçmeli, güvenlik ve genel dağılım gerilememelidir. OOM, kuantizasyon, ikili M03, sızıntı, tek yazıcı ihlali, fizik ihlali, gereksiz pasiflik veya hızlı P95 >25 ms doğrudan ret. Eşleşmemiş örnekler eksik raporlanır. R1 önceki kayıtlı profil ve ağırlık özetine geri dönüp tek işçiyi temiz başlatır. R2 deneme ağacını ayırır, temel commit ve aynı girdide tekrar doğrular. Bellek veya veri eksikliği başarı hanesine yazılmaz.

### 1 · Algı, takip ve geometri

Öncelik yan kamera kimliklerini doğru zamana taşımak. Görüş sayısı kendi başına süreklilik sağlamıyor. Aynı 3B yüzeye bakan görüşler görüntü ve radar zamanında ayrı değerlendirilir. Saha başarısı erken yaya algısı ile yanlış frenin birlikte değişimine bağlıdır.

| Hedef ve aday | Köken | Beklenen kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| TXT YOLO-World | A | Metin önbelleğiyle daha erken ince nesne | L1 ov_backend, astra_bench.py sınıf→etiket ve özgün kutu | G1 2048 MiB | Eşit FP'de 35 m geri çağırma ↑ | Sözlük kayması R1 | M | P1 |
| TXT YOLOE | A | Görsel ipucu ile sıra dışı engel | L2 perception-yoloe, referans maskesi yalnız geçmiş kareden | G1 3072 MiB | Yeni cisim ilk tespit süresi ↓ | Referans sızıntısı R2 | M | P2 |
| SAM EfficientTAM | R | Maske yenileme ve süreklilik | L1 mask_backend, mask_link.py track→hafıza, süre aşımında sil | G1 2048 MiB | AssA ↑ ve olay P95 ↓ | Kimlik kirlenmesi R1 | M | P0 |
| SAM FastSAM | R | Düşük gecikmeli kutu→maske | L1 mask_backend, görüntü ölçeğini tersle ve aynı ROI | G1 2048 MiB | Mask IoU ↑ veya aynı IoU'da yaş ↓ | İnce sınır kaybı R1 | S | P2 |
| DET RT-DETR + SSDLite eşleme | R | Uzak küçük nesne ve yinelenen kutu kontrolü | L1 det_join, evidence.py aynı sınıfta ölçüm kovaryansı ile ağırlık öğren | G1 2048 MiB | 35–60 m yaya AP ↑ | Yanlış birleşme R1 | M | P0 |
| FUS TacoDepth | A | Ölçek ötesinde piksel düzeltmesi | L2 depth-taco, surround.py radar zaman/kamera matrisi ve geçersiz dönüş maskesi | G1 3072 MiB | Ayrı kare medyan ve P95 MAE ↓ | Radar yoğunluğu kayması R2 | L | P1 |
| PAIR FoundationStereo | R | Örtüşen görüşlerde bağımsız menzil | L2 depth-stereo, epipolar doğrultma ve ileri geri fark | G1 5120 MiB | 20–60 m menzil P95 ↓ | Ortak taban yoksa elenir R2 | L | P2 |
| MOT OC-SORT + görünüm | A | Kayıp sonrası kimlik | L1 association, vision.py poz telafisinden sonra geçmiş gözlem, görünüm vektörü | C 1 ms | IDSW/km ↓, HOTA ↑ | Uzun kayıp R1 | M | P0 |
| BEV StreamPETR | R | Zamanlar arası 3B hafıza | L2 bev-stream, ego SE(3), altı kamera K ve maskeler → iz sorguları | G1 5120 MiB | Kameralar arası IDF1 ↑ | Eğitim rig farkı R2 | L | P1 |
| BEV SparseDrive | A | Seyrek sahne ve etkileşim | L2 bev-sparse, iz tokenlarını M10 için distile et, planlayıcıyı alma | G1 5120 MiB | Örtülü yaya ilk tespit mesafesi ↑ | Ortak eğitim bağımlılığı R2 | L | P2 |

### 2 · Anlam ve çelişki

Mevcut M03 sorgusu tek ön görüntü ile kuyrukta yanıldı. M06'ya kaynak, yön, hareket iddiası, zaman ve ilgili track kimliği eklemek gerek. M08'in aynı görsel kodlayıcıya bağımlılığı yüzünden bağımsız çevrimdışı L1 testi başarılsa bile canlı eşdeğerlik için L2 gerekebilir.

| Hedef ve aday | Köken | Beklenen kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| M03 InternVL zamanlı | R | Gözlenen hareketi kullan | L1 prompt_history, astra_intern.py t−0,5 ve t, aynı token sınırı | G0 5120 MiB | Yanlış açık ↓ | İstem sapması R1 | S | P0 |
| M03 Gemma 4 E2B | R | Görsel muhakeme ve kısa çıktı | L2 vlm-e2b, tek kodlayıcıdan M08 gizli durumuna öğrenilmiş projeksiyon | G0 10872 MiB alt tahmin | Makro F1 ↑ | Flow ile alan az R2 | L | P1 |
| M03 Gemma 4 E4B | R | Muhakeme tavanı | L2 vlm-e4b, önce yalnız çevrimdışı ölç | G0 17071 MiB tahmin | Kritik hata ↓ | Birlikte yerleşim hesabı geçmiyor R2 | L | P2 |
| M03 Gemma 3 4B | A | Daha küçük görsel bağlam | L2 vlm-g3, çözünürlük→token ve M08 damıtma | G0 ≥7630 MiB nominal | Kategori dengeli isabet ↑ | İşlemci uyumsuzluğu R2 | L | P1 |
| M03 PaliGemma 2 3B | A | Küçük uzman sınıflandırıcı | L2 vlm-pali, altı alan etiketli uyarlama | G0 ≥5722 MiB nominal | Park/kuyruk F1 ↑ | Sıfır atış sohbet beklenmez R2 | L | P2 |
| M03 Qwen2.5-VL 3B | R | Görsel konum ve niyet | L2 vlm-q25, ROI→track ve resampler | G0 ≥5722 MiB nominal | Tehlikeli OPEN ↓ | Lisans ve token sayısı R2 | L | P1 |
| M03 Qwen3-VL 2B | R | Bağlam maliyeti | L2 vlm-q3, aynı altı alan ve görsel projeksiyon | G0 ≥3815 MiB nominal | Aynı F1'de P95 ↓ | Küçük nesne kaybı R2 | M | P2 |
| M03 LLaVA-OneVision 0.5B | A | Çoklu görüntü tabanı | L1 offline_vlm, intent_json.parse ve aynı alan maskesi | G0 ≥954 MiB nominal | Şema geçerliliği ve TTFT | Küçük dil kapasitesi R1 | M | P2 |
| M03 Qwen-Drive VQA | R | Flow ile kodlayıcı paylaşımı | L2 vlm-qdrive, tek hizmette ayrı sorgu başları, DiT temsil testi | G0 13312 MiB toplam hedef | F1 ↑ ve kart tepesi ↓ | M07 kuyruk çekişmesi R2 | L | P1 |
| M06 kalibre iddia doğrulama | A | Yanlış olumlu OPEN ve gereksiz veto ↓ | L1 grounding_head, astra_policy.py eş zamanlı iz, örtü ve sınıf skorlarından kalibre edilmiş çelişki | C 0,5 ms | Brier ve yanlış OPEN ↓ | Kaymış doğrulama R1 | M | P0 |

### 3 · Aday üretimi

Birinci ayrım adayın havuza hiç girmemesi, fiziksel olarak reddedilmesi ve geçerli iken düşük puan alması arasındadır. Önce sınıf ve üretici bazında maskeden önce ve sonra sayı, top-K tavanı, seçici kaybı ve düzeltilmiş yol tutulur. Kaynak kotası yok. Altı farklı sayı dizisi aynı manevra olabilir. Konum, yön ve fren/şerit geçişi birlikte kümelenecek.

| Hedef ve aday | Köken | Kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| M07 sabit görsel önbellek | R | Ortak ön eki altı örnekte bir kez hesapla | L1 flow_cache, astra_flow.py kare, K ve istem özeti anahtarı | G0 13312 MiB | Aynı koordinatta P95 ↓ | Geçmiş karışırsa R1 | M | P0 |
| M07 FeasibleFlow yaklaşımı | A | Tek geçiş ve fizibilite çeşitliliği | L2 planner-feasible, hız koşullu çapa ve altı başlangıç, 8 zaman düğümü | G0 10240 MiB | Geçerli farklı manevra ↑ | Hazır ağırlık yoksa beklet R2 | L | P2 |
| M08 DDIM2/5 ve DPM-Solver | R+A | Az adımda daha dengeli örnekleme | L1 dit_sampler, frozen.py parametrelemesi ve FP32 zaman cetveli | G1 1024 MiB başlık | Sabit gürültüde ADE ↓ | Beta ve tahmin türü yanlışsa R1 | S | P0 |
| M08 DiffusionDrive | R | Kısaltılmış gürültü ve mod çöküşü kontrolü | L2 planner-dd, çapaları M09 X,Y,yaw ve zamanına uyarla | G1 4096 MiB | 6 aday oracle ve P95 | Farklı omurga R2 | L | P1 |
| M08 DiffusionDriveV2 | A | Ödül ile uç durum örnekleri | L2 planner-ddv2, koşullu çapa ve altı bağımsız örnek | G1 5120 MiB | En kötü %10 seçim kaybı ↓ | Ödül sızıntısı R2 | L | P2 |
| M09/M10 Hydra-MDP + CoPlanner | A | Çeşitlilik ve ortak ön ekli iki gelecek | L2 planner-branches, öğretmen çıktılarını normalize et, her adayda iki devam aynı M11 indeksi | G1 3072 MiB | Geçerli dallanma ↑ | Sonradan seçim sızıntısı R2 | L | P1 |
| M10 ölçek hizalama | R | Aile farkını fiziksel kaliteye bağla | L1 feature_scale, astra_policy.features eğrilik ve hız farklarını SI cinsinde eğitim bölümüyle ölçekle | C 0,3 ms | Koşullu oracle pişmanlığı ↓ | Teste göre istatistik R1 | M | P0 |

### 4 · Dünya, hafıza ve risk

En büyük belirsizlik yönlendiricinin tek kaynağı ezberlemesidir. Aynı sürüşte üç tohum üç bağımsız olay sayılmaz. Yeni başlıkların ilk ölçüsü oturum başına eşli hata, ikincisi güvenli hareketli ilerlemedir.

| Hedef ve aday | Köken | Kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| M26 oturum ağırlıklı komşular | R | Ezberi ve yoğun log baskısını azalt | L1 world_knn, future_world.py komşuları oturum içinde grupla, hız ve yanal belirsizlik üret | G1 1536 MiB | FDE P95 ve Brier ↓ | Seyrek komşu R1 | M | P0 |
| M26 WoTE / Auto-JEPA | R+A | Aktör kutuları ötesinde gelecek | L2 world-latent, donuk BEV'den aday koşullu latent sapma ve 8 zamanlı risk | G1 4096 MiB | Kuyruk çarpışması ↓ | Veri ihtiyacı R2 | L | P2 |
| M11 kuantil başlığı | A | Katastrofik maliyet kuyruklarını öğren | L2 selection-quantile, options_head.py 32 maliyet kuantili ve kalibrasyon, M11 tek aktör | C 1 ms | CVaR90 ↓ | Nadir olay azlığı R2 | M | P1 |
| M11 DRAMA/SSM | A | Uzun süreli bağlam, sabit durum | L2 selection-ssm, iz zaman farkı ve reset maskeli durum, adayla çarpım | C 2 ms | Geçerli karar salınımı ↓ | CPU çekirdeği gecikirse R2 | L | P2 |
| M11 kısa nedensel Transformer | A | İz kimlikleri ile geçmişi eşle | L2 selection-attn, 8 adımlı maske, gelecek tokenı yok | C 2 ms | Dur-kalk pişmanlığı ↓ | 28 logda aşırı uyum R2 | L | P2 |
| M24/M35 öğrenilmiş sonlanma | A | Erken manevra ve daha az kararsızlık | L2 options-stop, değer ve sonlanma başlığını ayır, aynı maskede M11 seçimi | C 1 ms | Uygun manevraya süre ↓ | Seçenek kilidi R2 | L | P0 |
| M32/M33 oturum kalibrasyonu | A | Hatalı güveni düşür | L1 scene_cal, gruplu conformal skor ve OOD ayrımını M06'ya geçir | C 0,5 ms | Kapsama ve seçici risk | Değişen dağılım R1 | M | P0 |

### 5 · Komut, fizik ve yetki

Hedefin 0,2 m/s² adım sınırı ölçülen ivmeyi garanti etmez. Önceki viteste motor torku ve gerçek fren gecikmesi eğimde ayrı tanılanmalıdır. Geçişteki konfor cezası gerçek BRK emrini değiştiremez.

| Hedef ve aday | Köken | Kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| M12 artık projeksiyonu | R | Ham adayın geometrisini koru | L1 residual_project, 4×2 düzeltmeyi hız ve yön zarfına izdüşür, özgün alındıyı koru | C 0,5 ms | Gerçekleşen takip RMS ↓ | Veto sayısı artarsa R1 | M | P1 |
| M13 örneklemeli CBF filtre | A | Sert vetoya yaklaşırken küçük fizik düzeltmesi | L2 safety-sdcbf, tek referans çevresinde robust marj, çözümsüzse M11 | C 2 ms | Güvenli veto sonrası jerk ↓ | Gecikme hatası R2 | L | P1 |
| M14-B + M28 duruş NMPC | A | Sürünme ve bırakma darbesini azalt | L2 control-stop, longitudinal.py ölçülen ivme ve terminal hız erişilebilir kümesi | C 5 ms | Nominal ve bırakma tepe ↓ | Fren mesafesi uzarsa R2 | L | P0 |
| M29 vites koşullu aktüatör artığı | A | Kavrama dürtüsünü önceden tahmin et | L2 control-shift, release.py vites, pedal ve eğim geçmişi, küçük GP artığı | C 1 ms | 1→2 ivme taşması ↓ | Model dışı sıcaklık R2 | L | P0 |
| M14-A/B ortak zamanlama | R | Sıcak başlatmada süreklilik | L1 tracking_seed, dynamics.py ve longitudinal.py zaman kaydır, ilk adım zarfını doğrula | C 1 ms ek | 0,5/1/2 s RMS ve P95 ↓ | Veto sonrası çift durum ilerlemesi R1 | M | P1 |
| M15 geri okuma bağı | R | Eksik teslimi daha hızlı yakala | L1 receipt_trace, writer.py ve live_tick.py tek alındı, fizik karesi ve komut özeti | C 0,2 ms | Eksik teslim tespit süresi ↓ | Yinelenen yazım R1 | S | P0 |

### 6 · Zaman ve veri hareketi

| Hedef ve aday | Köken | Kazanç | Yol ve arayüz | Pay | Birincil A/B | Risk ve dönüş | İş | Öncelik |
|---|---|---|---|---|---|---|---|---|
| M16/M23 paylaşımlı halka | A | Yarım paket ve dosya gecikmesi ↓ | L2 ipc-ring, response_probe.py boyut, salt okunur dilim, iki kez sıra denetimi | C 0,4 ms, RAM 256 MiB | IPC P99 ↓ | ABA sorunu R2 | M | P0 |
| M23 hareket telafisi | R | Taze paketi güncel gövdeye getir | L1 pose_bridge, evidence.py sensör zamanı→dünya→gövde ve ufuk kırpma | C 0,5 ms | Piksel ve yanal hata ↓ | TTL aşımı daima ret R1 | M | P0 |
| M22 monoton saat zinciri | A | Üretimden gönderime görünürlük | L1 timing_trace, M11 başı, Guardian açılışı, IPC dönüş ve fizik geri okuması | C 0,1 ms | Negatif yaş ve çift kabul sıfır | Saat alanı hatası R1 | S | P0 |
| HW tüm uzmanlar için yerleşim | A | GPU çekişmesi ve kuyruk yaşı ↓ | L2 placement-graph, resident_probe.py ve residency.py işlem-sınırı aktarım tablosu | Her GPU <24564 MiB | RTF ↑, yaş P95 ↓ | Alan taşarsa R2 | M | P0 |

## Yerleşim ve seri ölçüm

Yalnız M03 için değil tüm GPU ve CPU uzmanları için aynı kural. Önce tekil çevrimdışı ölçüm, sonra ortak çalışma, sonra kilitli A/B. Deney değişince ikame edilen işçi çıkar, CUDA bağlamı ve alt süreçlerinin bitişi doğrulanır. Yeni yerleşim ancak başlangıçtaki boş süreç envanteri doğrulandıktan sonra açılır. Masaüstü belleği sıfır sayılmaz. GPU reset veya yabancı işçi öldürme yok.

1. **P0** canlı 19 düzeni. **P1** M03+M08 bağlamını aynı kartta tutup M07'yi karşı karta, gerekirse algının tamamını karşı yönde taşı. CARLA GPU'su süreç ve fiziksel UUID ile ayrıca teyit edilir. **P2** DINO+SAM olay işçisi veya M26 karşı karta taşınır. M26 sayısal FP32 CPU sürümü ayrı eşdeğerlik deneyidir. İlk ısınmadan sonra her kombinasyon en az üç ayrı temiz başlangıç ve iki yönlü trafikle ölçülür.
2. **P3** tek model katman bölümü yalnız tekil model bir karta sığmadığında denenir. Katman sınırı başına KV devri ve senkron kaybı ölçülür. Sırf toplam 49128 MiB diye tek arabellek varsayılmaz. Görüntü, maske, aday ve bağlam ayrı transfer sınıflarıdır. İlk BF16 [aktarım deneyi](DEEP_RESEARCH_DOSSIER.md) her yönde doğrudan kopyanın üstün olmadığını gösterdi.
3. M03 değişiminin M08 bağımlılığını çözmeden eski InternVL modelini bellekte tutarak Gemma yanına eklemek yasak. Gerekirse DiT'nin kullandığı görüntü temsili için yeni modelin görsel gizli durumundan tek projeksiyon eğitilir. Eski öğretmen özellikleri yalnız izinli eğitim oturumlarında önceden diske yazılır. Projeksiyon aynı girişte DiT'nin çıkışını değiştirirse birleşik deney olarak etiketlenir, M03'e tekil kazanç atfedilmez.

### M03 değişiminin M08 maliyeti ve aktarım kararı

[Gerçek kod](../../scripts/astra_intern.py#L19) planlama istemini, üç görüntüyü ve dil modelinin son gizli durumunu birlikte kullanıyor. [M08 girişi](../../scripts/astra_intern.py#L54) bu bağlamı karta bir defa taşıyıp altı adaya genişletiyor. Sadece eski görüntü kodlayıcısını saklamak bu temsili geri vermez.

| Deney | Tek M03 | M08 girdisi | Kart başına maliyet hesabı | Karar |
|---|---|---|---|---|
| P0 mevcut | InternVL | Ortak modelin ayrı bağlam çağrısı | G0 ortak ağırlığı bir kez say, iki çağrının geçici belleğini zaman serisinde ölç. G1 DiT ve aday açılımını dahil et | [Ölçüm](DEEP_RESEARCH_DOSSIER.md#yük-altında-aktarım) |
| L2 exp/m08-vision-retained | Gemma veya Qwen | Yalnız eski görsel gövde ve yeni modelle uyumlu öğrenilmiş izdüşüm | G0 veya G1 toplamına kalan gövde, aktivasyon, ara tampon, izdüşüm ve bağımsız CUDA bağlamı dahil. Kodlayıcı ve köprü P50/P95/P99/tepe ve kare yaşı zorunlu | Ölçülmedi. Toplam bütçe açık, terfi kapalı |
| L2 exp/m08-context-bridge | Tek yeni VLM | Yeni gizli durumu maskeyle birlikte DiT koşul uzayına eşle | G0 yeni model ve projeksiyon, G1 giriş kopyası, altı aday, DiT. Dondurulmuş öğretmenden eğitim oturumunda eşleştir | Bağlam uzunluğunu sabite kesme. Aynı gürültüde ADE, fizibilite ve M11 kaybı ölç |
| İki tam VLM | Yeni + eski dil modeli | Eski bağlam | Yasak profil | Başlatma |

Her kart için eşzamanlı toplam, tüm süreçler açıkken gözlenen fiziksel kullanım tepesidir. Bileşen tepelerinin toplamı ayrı bir üst tahmindir. Üçüncü satırda köprü ile VLM etkisini ayırmak için aynı yeni VLM altında iki köprü kıyaslanır. Bilinmeyen bellek veya süre sıfırla kapatılmaz. İlk denemede 0→1 tekil bağlam doğrudan taşınır. 1→0 mümkün olduğunca karar kimliği, 6×8×3 çıktı veya seyrek kanıt taşır. Büyük dönüş kaçınılmazsa çift sabitlenmiş CPU tamponu ayrı deneydir. Kopya bekleme olayı yalnız alıcı GPU işçisine aittir. Hızlı hat taze, tamamlanmış paket okur. Eksik veya bayat sonucu yeniden etiketlemez.

### v2b_astra_live_alternatives · dal kuralı

L1 / L2 ayrımı uyarlamanın kapsamıdır. İki seviyede de **her adayın kendi dalı** vardır. L1 bayrağı da adayın dalında uygulanır. [Dal haritası](../../reports/pre_antigravity/checks/branch_map.csv) planlanmış adları ve çalıştırılabilirlik durumunu gösterir. Başlangıç etiketi `v4-astra-baseline-frozen` ve üst bilgideki SHA birlikte doğrulanır. Plan 2 tamamlanmadan muadil yüklenmez. Aday önce küçük odak alt kümesinde, sonra dört ölçekte eşli sınanır. Başarısız ve yarıda kalan dallar korunur. Kendiliğinden birleştirme veya dal geçmişini değiştirme yapılmaz.
