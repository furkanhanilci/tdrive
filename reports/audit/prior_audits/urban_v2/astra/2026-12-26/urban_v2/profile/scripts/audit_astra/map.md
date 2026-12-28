## B · İddia ile yürütme arasındaki sınır

S = scripts/audit_astra, F = outputs/figures/audit_astra. W = workers/taudrive_carla_server.py, P = src/taudrive/runtime/pipeline.py, N = experiments/e2_score_navsim_hetero_dual.py. F/edges.csv:2–3188 gerçek Python çağrı ve adetlerini içerir. Kapsamı bir C8 sunucu talebi ile her profilin bir ısınma çevrimidir. Tabloda bir işlevin görünmemesi erişilemez olduğu anlamına gelmez. NAVSIM sütunu özellikle N8 skorlama yolunu, ayrı deneyler ise adları belirtilen aşamaları ifade eder.

|Modül|NAVSIM mini|CARLA ve bağımsız doğrulama|Kanıt|
|---|---|---|---|
|M00|N kayıtlı token ve aday okur|Sunucuda gözlem kabulü|P:325–342, W:598–707|
|M01|Dört geçmiş poz, üç kamera|C8 simülatör girdisi, C4 ayrı RGB işçisi|experiments/e2_navsim_real_camera_qwen_drive.py:54–125, P:343–372|
|M02|N8 hazır aday, UniAD çevrimi gösterilmedi|C8 aktör listesi vekili, UniAD-Tiny kontrolü ağırlık düzeyinde|W:740–846, experiments/g0_verify_checkpoints.py:47–59|
|M03|T12 gerekçeli ayrı görev|C8'de canlı gerekçe üretimi gösterilmedi|P:465–529, experiments/e11_t12_qwendrive_vlm.py:190|
|M04|N puanlama yolunda doğrudan bağ yok|Bölge ve iddia eşlemesi|W:422–430,922–963|
|M05|E4 geçmiş özelliklerden ufuk başlığı, ikili Platt|C8 sabit ağırlık, ham kamera kodlayıcı kanıtı yok|S/rl_validated.txt:2–18, W:867–984|
|M06|E4 ayrı kanıt deneyi|C8 simülatör delili, yaş ve görünürlük|W:898–984, F/boundary.csv|
|M07|Qwen Direct Planning K6|C8 rota parametreleme, C4 harici tek aday|W:105–148, S/camera.py:27–43|
|M08|ReCogDrive DiT ayrı üretim ve kayıt|C8 yerel hız/ofset üretimi|experiments/e2_navsim_real_camera_recogdrive.py:151–310, W:149–180|
|M09|6+6 aday|C8 K6, tek dalda K3|N:147–192, F/perturb.csv|
|M10|N8 özellikleri|Kontrol uygunluk puanı|N:81–109, P:689–702, S/control_profile.log|
|M11|N8 sezgisel sıralama, E6 ayrı eğitim|C8 sabit GRU, köken vetosu var|N:81–109, W:1084–1170, S/rl_validated.txt:20|
|M12|E6 artık politika deneyi|C8 refine çağrısı, M14'e aktarım koşullu|P:747–768, W:1310–1355|
|M13|N puanı koridor kabulünü ölçmüyor|Yol denetimi, ret halinde birincil yol kapalı|W:1211–1268, S/runtime.log:3|
|M14|NAVSIM resmî puanlayıcı simülasyonu|C8 acados, ayrı E8 IPOPT ve shooting|N:112–145, P:810–854, F/control_solves.csv|
|M15|Kapalı çevrim uygulama yok|write_once ve harici apply_control farklı yetki sınırları|W:1488–1517, experiments/carla_complete_c01_c24_and_c4.py:490–495|
|M16|E12 maliyet benzetimi|P0–P3 fixture ölçümü, C4 senkron RPC|P:573–657, F/runtime.csv, S/frames.log|
|M17|N skor CSV'si karar DAG'ı içermez|Olay bütünlüğü yerel kontrol, istemci bağlantısı eksik|P:293–302,945, F/C13a.csv:1–2|
|M18|G25 sentetik müdahale|Gerçek kamera müdahalesi ölçülmedi|experiments/g5_runtime_xai_benchmark.py:134–203|
|M19|v1 score ve v2 pdm_score|Özel DS/RC ve başarı|N:112–145, experiments/carla_extended_campaign.py:57–99|
|M20|Token ve ayrım eşleme|Beş yöntemli 46 ortak koşul|S/atlas.py:35–82|
|M21|E14 çok turlu veri seçimi, girdi kilidi|Canlı C8 çevrimi dışında|experiments/e14_real_data_iteration.py:51–54,240–287|
|M22|N8'de araç yetkisi yok|Çözücü zaman ve kanıt denetimi|W:1346–1487|
|M23|N8'de canlı iz yayılımı yok|Aktör yaş ve kinematik yayılımı|W:751–846, P:430–464|

### [ARBITRATE] Dokuz hipotez için karar defteri

|Soru|Karar ve sınır|Kanıt kartı|
|---|---|---|
|a|Güncel yön eşlemesi doğru. Asıl kanıtlanan hata görünüm adlarıydı.|X01–02|
|b|C13'te iki temas karesi. Eski aktör tipi kaydedilmemiş. Yeni koşum geçmişi doldurmaz.|A61|
|c|11/18 birleşik duraklama. 8 m koşulu var. Engel kalktığında 50/50 dönüş gözlendi. Ofset taşınması koşullu.|A83, SYS05, CTL07, X09|
|d|E6 gerçek hatta GRU ve kuyruk bağlantısı var. Sentetik geçiş kayıtları ve geleceğe erişim düzeltildi.|R42-1–2|
|e|IPOPT giriş kırpması mevcut. 186/225 = %82,67. C19 özelinde 7/45.|CTL04|
|f|C19 acados 8/45. 18 başlangıç reddi, 12 geçersiz aday, 7 çözücü hatası. Canlı 53 bölümde %74,579 ortalama tek kök nedene ayrılamıyor.|CTL05, A83|
|g|Eski 83,127 bölüm yüzdelikleri ortalaması. Güncel C13a geçişlerde 160,788, diğerlerinde 50,235. İvme farkı gözlemsel. Nedensel gürültü yüzdesi çıkarılamaz.|A62, S/frames.log:3,6|
|h|46,154 ile 5,338 farklı yüzdelikler. Ayrı sentetik profilde M13 7,073, solve 5,918, score 5,328, M05 4,305, JSON 0,705 ms P95.|CTL08|
|i|Kamera adayı ile GT aktör vekili ayrı zincirler. C4 durma eğilimi güncel örnekte de var. 10/44 kare bütçe üstünde.|X04–07, X10|

### [GATE] Sürüm defteri

|Gözlem|Original|Audited|Optimized|
|---|---|---|---|
|N8 v1 / v2 ilk aşama|87,6771 / 87,8227 karma 62|Yeni 7 doğrulama örneği 80,923 / 98,302. Doğrudan delta yasak|Ölçülmedi|
|C8 kent DS / RC|69,63 / %74,84|Aynı 24 koşul yeniden sürülmedi|Ölçülmedi|
|C8 tepe yanal ivme|6,575 ortalama maksimum|16,269 m/s² aynı 46 kaydın maksimumu|Ölçülmedi|
|CVaR90 havuz / ilerleme|138,7023 / %85,78|S/rl_validated.txt:29 CPU 136,8177 / %78,447. Aynı eğitim koşulu doğrulanamadı|Ölçülmedi|
|P3 P95|86,105 ms|F/rebuilt/T11_compute_cost.csv:5 96,359 ms, rastgele özellikler|Ölçülmedi|
|Özgün test|174 geçti|Aynı test kimlikleri son ekte|Ölçülmedi|
