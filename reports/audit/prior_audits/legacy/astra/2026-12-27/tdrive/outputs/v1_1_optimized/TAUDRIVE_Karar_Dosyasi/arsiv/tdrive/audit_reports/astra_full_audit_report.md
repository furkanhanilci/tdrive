# τDRIVE V1.1 · Astra teknik denetimi

## A · Sayısal karne ve kapsam

**[VETO] Terfi reddedildi.** Kentsel 23/24 özel başarıya karşılık tamamlama 0/24. C13'te 107 ret karesinde istemci fren uyguladı. M13 zorlaması giderildi, uçtan uca yetki ve saat kapsamı açık. Eski eğitim ve test kümelerinin üç kayıt kökeni ortak. Bu bulguların dayanakları X08, X10, SYS05 ve D32-1.

**[TEST]** Başlangıçta 769 dosya ve sayım yapılabilen 314.821 satır envantere alındı. Bunlar tek tek uzman incelemesi sayısı değildir. Harici sembolik bağlantı hedefleri ana sayıya dahil edilmedi. İlk görüntüden 117 Python kaynağı AST ve derleme kontrolünden geçti. 299 artefakt kaydı, 46 yeni PNG ve 50 CSV çiftinde 22.264 konum denetlendi. 174 özgün test kimliği son başarılı listede var. Yeni 69 vaka, toplam 243 geçti, 59 alt test ayrıca geçti. 108 uyarı var. Ekler ve S/verified.log, S/complete.log, S/manifest.log bu sayıların kaynağıdır.

**[ARBITRATE]** 70 kayıt içinde CTL01→SYS05, CTL02→SYS06, CTL03→X10, A62→SYS18, A65→D32-4 ve A66→U63-3 aynı olaya farklı aşamadan kanıttır. Bu altı kart aşağıdaki toplamda ikinci kez sayılmadı. 64 birincil kayıt içinde 25 doğrudan düzeltme veya düzenleme kartı var. Bu sayı 25 bağımsız hata ya da 25 dosya anlamına gelmez. Bir kartın tamamlanması tarihî skorları onarmaz. Test sınıfı ölçüm olarak sayıldı. Ekip 10 devirleri bu defterdeki tanılardır, 24 reçete kendi raporunda sayılır.

|Sınıf|Birincil|Uygulandı|Ölçüm|Devir|Açık veya yargı|Kartlar|
|---|---:|---:|---:|---:|---:|---|
|[FIX]|11|11|0|0|0|SYS05, SYS10, SYS12, SYS14, D32-1, D32-2, R42-1, R42-2, CTL04, X02, X03|
|[TEST]|7|0|7|0|0|A63, A64, A94, A95, X09, X11, X16|
|[METRIC]|14|7|0|0|7|SYS01, SYS04, SYS18, R42-5, U63-1, U63-2, U63-5, CTL08, A61, A83, A93, X08, X14, X15|
|[INFRA]|6|5|0|0|1|SYS02, SYS07, SYS09, SYS19, D32-3, R42-3|
|[REFACTOR]|3|2|0|0|1|SYS15, SYS17, X17|
|[OPT]|3|0|0|3|0|SYS03, CTL05, CTL06|
|[METHOD]|2|0|0|2|0|R42-6, X05|
|[SAFETY]|4|0|0|4|0|SYS06, CTL07, X07, X10|
|[REVIEW]|10|0|0|0|10|SYS08, SYS11, SYS13, SYS16, R42-4, U63-4, X01, X06, X12, X13|
|[ARBITRATE]|2|0|0|0|2|U63-3, X04|
|[VETO]|2|0|0|0|2|D32-4, U63-6|
|[ARCH]|0|0|0|0|0||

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


## C · Uzman incelemeleri

## Sistem, altyapı ve artefakt kanıt defteri

Kök `tdrive/`. Bu bölümde S = `scripts/audit_astra/`, F = `outputs/figures/audit_astra/`, U = `tests/audit_astra/test_gates.py`, P = `scripts/audit_astra/before_resume.patch`. P satırları önceki oturumun başlangıç görüntüsüne göre farkı gösterir. Alt başlıklarda kullanılan komutlar aşağıdaki aynı kabukta çalışır. S/final.log son satırı birleşik doğrulama sonucudur. Tek bir düzeltmeye nedensel performans kazancı atamıyorum.

```bash
export PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=/tmp/astra_atlas
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
S=scripts/audit_astra
py=.venv/bin/python
bash "$S/check.sh" tests/audit_astra
```

### 1.1 arch_trace_auditor

**Araştırma.** [DriveVLM](https://arxiv.org/abs/2402.12289) iki sistemin birlikte kullanımını tartışıyor. Bu nedenle her çıkarım iddiasını üretici çağrısı ve çıktıyı tüketen karar düğümü olarak ikiye ayırdım.

**[TEST]** `$py "$S/runtime.py"` ile S/runtime.py:8–24,34–48 profil kancaları ana iş parçacığını ve sonradan oluşturulan Python iş parçacıklarını izler. F/edges.csv çağıran, çağrılan ve adet içerir. C8 tek kararında `decide → read_batch → align` sırasına ek olarak iki `forward_test`, bir `compare_outputs`, birer `generate_flow`, `generate_diffusion`, `canonicalize` ve `score` çağrısı görülür. S/runtime.log:1–2 M05 ve M11 yüklemesini doğrular. C düzeyi, bağımsız servis ve denenmeyen dal için yokluk kanıtı üretmez.

**SYS01 [METRIC] HIGH · Proje özeli.** P:473–497 önceki E12 tanımını içerir. `experiments/e12_real_runtime_profiles.py:111–124,179–189` içindeki `time.sleep(real_vlm_ms / 1000.0)` çıktı tensörü üretmiyor. Ayrı fixture çağrısı karar veriyor. Ölçümü gerçek kamera çıkarımı olarak kullanmak maliyet ile yararı hatalı eşler. Kaynak türü sütunu ve şekil rozeti düzeltildi. `$py "$S/render.py" --profiles` sonucunda F/rebuilt/T11_compute_cost.csv:2–5 P0/P1 için `replayed_latency`, P2/P3 için `random_features` yazıyor.

### 1.2 arch_contract_checker

**Araştırma.** [PEP 562](https://peps.python.org/pep-0562/) uyarınca paket düzeyinde ertelenmiş erişimin sınıf kimliğini koruması sınandı.

**[TEST]** `bash "$S/check.sh" tests/audit_astra/test_gates.py -k lazy_schema_exports` ile U son fonksiyonu `PacketHeader` ve `SceneEnvelopePacket` nesnelerini doğrudan şema nesneleriyle karşılaştırır. S/final.log içinde `test_lazy_schema_exports` geçti.

**SYS02 [INFRA] MEDIUM · Proje özeli.** P:2053–2107 tüm şemayı import anında yükleme yerine TYPE_CHECKING ve `__getattr__` ile ilk erişimde yükleme yapar. Ortam yollarını isteyen işçi böylece şema çalışma zamanı yükünden ayrılır. Bilinmeyen simge AttributeError üretir. Test iki dışa aktarımı kapsar. Tüm tensörlerin dtype/device eşliğini belgelemez.

### 1.3 arch_concurrency_eng

**Araştırma.** [Python Future](https://docs.python.org/3/library/concurrent.futures.html#future-objects) çalışmakta olan görev ile henüz başlamayan görevin iptalini ayırır. Hiç dönmeyen çalışanla hem kuyruğu hem kayıt tutmayı sınadım.

**[TEST]** `bash "$S/check.sh" tests/audit_astra/test_gates.py -k stalled_queue` U:55–71 her 50 ms'de simülasyon gözlemi, derinlik 2, azami yaş 100 ms ve geri zaman sıçraması kullanır. Test geçti. Genişletilmiş deneyi kaynak dosyasını değiştirmeden tekrarlamak için aşağıdaki komut kullanılır.

```bash
$py - <<'PY'
from concurrent.futures import Future
from taudrive.runtime.scheduler import Scheduler,Profile,Observation,Service
class Blocked:
 def submit(self,name,fn):
  f=Future()
  f.set_running_or_notify_cancel()
  return f
s=Scheduler(Blocked(),{'a':lambda r:None},run_id='load',split='validation',source_version='1',tolerances={})
p=Profile('P1',(Service('a',depth=2,period=0,max_age=.1),))
for i in range(5000):
 r=s.schedule(Observation(i*.05),p)
 if i in [499,4999]:print(i+1,r.pending,len(s.timeline),len(s.dropped))
PY
```

**SYS03 [OPT] HIGH · SOTA testi.** S/queue_growth.log:1–2 çıktısı `500 {'a': 2} 1502 500` ve `5000 {'a': 2} 15002 5000`. `src/taudrive/runtime/scheduler.py:169–171,226–236,328–346,414` iş sayısını sınırlarken olay listelerine ekler. Düşürme sayısı tekil istek kaybı gibi yorumlanmamalı. Uzun oturumda saklama büyüyor. Ekip 10.5, iz bütünlüğünü koruyan kalıcı yazma ve sınırlı bellek deneyi yapmalı. Bu sonuç CUDA sızıntısı ölçmez.

**SYS04 [METRIC] HIGH · Proje özeli.** P:530–620 E12 yaş başlangıcını bitişten gönderime taşıdı. İlk sonuç gelmeden yaş tanımsız kalıyor. F/rebuilt/T11_compute_cost.csv:3 P1'de sekiz eksik ve boş maliyet var. P3 satırında 24 çevrim, iki eksik, yaş P95 414,99 ms ve gecikme P95 96,359 ms ölçüldü. Yaş sensör pozlama anına kadar geri gitmiyor. `queue_ms_list.append(q_ms if is_sync else 0.0)` asenkron sıfırı kritik yol muhasebesinde kullanıyor. Gerçek kuyruk gecikmesinin sıfır olduğu sonucu çıkmaz.

### 1.4 arch_state_fallback

**Araştırma.** [CARLA zaman modeli](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) simülasyon zamanı ile gözlenen duvar süresini ayırır. Kabul zincirinde ayrıca öneri, uygunluk, yetki ve fiziksel gönderimi ayırdım.

**[TEST]** `$py "$S/runtime.py"` ve `bash "$S/check.sh" tests/audit_astra/test_gates.py -k m13_reject`. U:17–23 ret gerekçesi, kontrol sonucu, token, M15 ve yazma listesini denetler.

**SYS05 [FIX] CRITICAL · Proje özeli.** P:2257–2300 iki ayrı zorlamayı gösteriyor. Reddedilen bağımsız fren tekrar `accepted=True` ile kuruluyor ve M14 için kabul tekrar sabitleniyordu. S/control_after.log:29 önceki ara sürümde `true_m13=False` ile `primary_acados` beraber. Düzeltme kabulü M13'ten aktarır ve reddedilen C4 referansını engeller. S/runtime.log:3 sonrasında 5 m engelde 50 kez ret → m22_none → M15 ret → gaz 0, engel kalktığında 50 kez kabul → primary_acados → M15 kabul → gaz 0,533. Tek durum geçişinde toparlanma doğrulandı. Dinamik trafik için donma giderildi denemez.

**SYS06 [SAFETY] CRITICAL · Proje özeli.** `workers/taudrive_carla_server.py:1346–1358,1375–1379` süreyi `time.perf_counter() - t_solve` ile başlatıyor. S/frames.log:2,5,8 istemci tarafında 50 ms üstü birincil kararları ayrı sayıyor. C13a 83, C13b 109 ve C4 10. Bunlar M22 iç sözleşmesi açısından 202 yanlış kabul olarak etiketlenemez. Ekip 10.3/10.5 için gözlemden aktüasyona ortak saat ve geciken her komutta ayrı veto testi gerekir. Eşik korunmuştur.

### 2.1 infra_env_deps

**Araştırma.** [NeurIPS kontrol listesi](https://neurips.cc/public/guides/PaperChecklist) tekrarlanabilirlik ölçütüyle paket envanterini ve gerçek import sonucunu ayrı kaydettim.

**[TEST]** `$py "$S/health.py"` S/health.log:1–27 ortam yolları ve yedi yorumlayıcıyı raporlar. Ana ortamda torch 2.14.1+cu130, CUDA 13.0, cuDNN 92400, iki GPU, CasADi 3.8.1 ve acados_template görüldü. Qwen 1.0.0, ReCog ortamında transformers 5.20.2 ve diffusers 0.41.0, iki NAVSIM ortamında navsim/nuplan, Bench2Drive'da carla içe aktarıldı.

**SYS07 [INFRA] MEDIUM · Evrensel standart.** P:1–12 CasADi üst sınırını 3.8.1 yaptı ve Cython 3.x gereksinimini ekledi. S/health.py:7–23 istisnayı metne çeviriyor. Sadece alt süreç çıkış kodu kabul ölçütü olamaz. S/*.lock dosyaları kurulu sürümlerin listesi. Temiz makinede derleme ve UniAD operatör uyumu kanıtı eksik.

### 2.2 infra_sim_determinism

**Araştırma.** [CARLA fizik determinizmi](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/#physics-determinism) sabit adım ve tekrar başına dünya yükleme koşullarını ayırır.

**[TEST]** Önceki canlı çağrı `$py "$S/live.py"`, kayıt çözümlemesi `$py "$S/frames.py"`. S/live.py:35–46 seed 42 ve 0,05 s ile aynı dünyada iki C13 koşar. S/frames.log:1–6 ortalama hızlar 3,318 ve 3,412 m/s, M15 retleri 56 ve 51, DS 24,73 ve 25,84.

**SYS08 [REVIEW] HIGH · Proje özeli.** İkinci koşu öncesi dünya sıfırlanmıyor. Bu tekrarlar bit düzeyinde determinizm testi sayılmaz. `experiments/carla_complete_c01_c24_and_c4.py:618–630,654–657,751–759` üretim betiğinde TM ayarı dünya yüklemeden önce, seed hatası uyarı düzeyinde. Aynı dosya :423 istek tohumunu `42 + step` ile yazıyor. CLI tohumunun her katmana aktığı doğrulanmadı. S/live.py:25–31 yalnız başlattığı süreç gruplarını sonlandırıyor. Kopma sonrası yeniden bağlanma deneyi açık.

### 2.3 infra_fs_locks

**Araştırma.** NeurIPS kurulumu yeni kullanıcı dizininde tekrarlama ölçütüyle çalıştırılabilir kaynak ve makine konfigürasyonunu ayırdım.

**[TEST]** `$py "$S/verify.py"` S/verify.py:10–25 AST üzerinde /home/ ve /media/ ile başlayan sabitleri tarar. S/static_before.csv içinde 41 eşleşme vardı. S/verify.log:3 güncel taramada bu sınıf yok.

**SYS09 [INFRA] MEDIUM · Proje özeli.** P:2042–2052 acados varsayılanı `vendor/acados`, P:2249–2256 sunucu kökü dosyaya göre hesaplanıyor. `src/taudrive/contracts/env_config.py:15–34` kök, veri, sensör ve önbellek değişkenlerini okuyor. Makineye ait environment.json taşınırken yeniden bağlanmalı. Tarama biçimlendirilmiş yolları, kilit yarışlarını veya .maplocks salt okunur davranışını doğrulamıyor.

### 2.4 infra_gpu_ipc_scheduler

**Araştırma.** [PyTorch synchronize](https://docs.pytorch.org/docs/2.9/generated/torch.cuda.synchronize.html) cihaz belirtilmezse o anda seçili GPU'yu bekler. Zamanlanan işin cihazını açık vermek gerekiyor.

**[TEST]** S/live.py:18–24 beş portu önceden bağlayıp bırakır, simülatöre adaptör 0 ve Qwen'e görünür aygıt 1 verir. `$py "$S/health.py"` S/health.log:28–29 /dev/shm kullanımını 356462592 / 135056314368 bayt ve aynı süreçte 1000 adet 4096 baytlık Unix soket aktarımını P95 8,666 µs ölçtü.

**SYS10 [FIX] HIGH · Evrensel standart.** P:508–550 ısınma, kompakt ölçüm ve işçi çağrısında `synchronize(device)` kullanıyor. F/rebuilt/T11_compute_cost.csv:2 M05 medyanı 2,2586 ms. Önceki ölçüm hatasının yönü bilinmiyor. Soket çifti maliyeti CARLA TCP maliyetine taşınamaz. Ön kontrol ile servis başlangıcı arasında port rezerve kalmıyor.

### 5.1 sw_memory_vram

**Araştırma.** [PyTorch CUDA bellek yönetimi](https://docs.pytorch.org/docs/stable/notes/cuda.html#memory-management) açısından işlem RSS, etkin tensör belleği ve ayırıcı rezervi ayrı sayaçlar gerektirir.

**[TEST]** `$py "$S/control.py"` S/control_after.log:27 ve F/control_soak.csv ilk 250 sabit girişte RSS 802,32 → 811,30 MiB. Dört yüz çevrimlik bu kayıt M13 düzeltmesi öncesine aittir.

**SYS11 [REVIEW] MEDIUM · SOTA testi.** S/control_after.log:33 toplam 4325 M17 olayını doğruluyor. Aynı anda tutulan izler ve SYS03'te kanıtlanan kayıt büyümesi nedeniyle 8,98 MiB fark doğrudan nesne sızıntısına atanamaz. `experiments/e12_real_runtime_profiles.py:111–119` kompakt işçide no_grad kullanıyor. İşçi bellek tepesinin 258 bölüm boyunca sabit kaldığına ilişkin kayıt yok. Ekip 10.7 için bölüm sonlarında aktif ve ayrılmış GPU belleği, iz aktarımı öncesi/sonrası RSS ve dosya tanıtıcı sayıları eşleştirilmeli.

### 5.2 sw_error_logging

**Araştırma.** [Python logging](https://docs.python.org/3/library/logging.html) hata yolunun kendi bağımlılıklarının da test edilmesini gerektiren ayrı bir çalışma yolu sunduğu için yapay temsil hatası enjekte edildi.

**[TEST]** `bash "$S/check.sh" tests/audit_astra/test_gates.py -k teacher_shared_error` U:84–94 `RuntimeError('synthetic missing embedding')` sonrası tam bir istek bekliyor. S/final.log içinde geçti.

**SYS12 [FIX] HIGH · Proje özeli.** `src/taudrive/semantics/teacher.py:243–258` temsil çıkarımı hata verdiğinde logging çağırıyordu. Modül adı tanımsızken hata yönetimi de çöker. P:2144–2153 eksik importu ekledi. Temsil None ile devam ediyor. DEBUG düzeyindeki olayın varsayılan konsolda görüleceği garanti edilmez.

**SYS13 [REVIEW] MEDIUM · Evrensel standart.** S/static.csv:7–8,30–33,42–43 pickle ve checkpoint yükleme sınırlarını gösterir. Sunucu :341 ve :362 açıkça `weights_only=False` kullanıyor. Listedeki 20 eşleşme 20 kanıtlanmış açık anlamına gelmez. Örneğin S/static.csv:33 sınırlı yükleme yapıyor. Kaynağı bilinmeyen girişle doğrulama yapılmadı. Yapı uyumunu korumak için otomatik biçim dönüşümü uygulanmadı.

### 5.3 sw_quality_repro

**Araştırma.** [Ruff denetim ilkeleri](https://docs.astral.sh/ruff/linter/) güvensiz otomatik dönüşümleri ayrı tutar. Deney kaynaklarının kimliğini de [NeurIPS](https://neurips.cc/public/guides/PaperChecklist) kapsamında sınadım.

**[TEST]** `bash "$S/lint.sh"` F,B,E9 kurallarını Python 3.10 hedefiyle envanterdeki özgün dosyalara uygular. S/lint.txt:155 ve S/lint_after.txt:153–154 sayıları 154 → 151. 26 otomatik ve 119 güvensiz düzeltme adayı raporlandı. Bu kontrol başarısız. `bash "$S/check.sh" tests/audit_astra/test_gates.py -k repro_pins` geçti.

**SYS14 [FIX] HIGH · Proje özeli.** P:2108–2132 `07_Paket_Kurulumu` yerine `05_Sablonlar` dizinini ve doğrudan sözlük biçimini okuyor. Geçersiz dosya ValueError üretir. U:25–26 Qwen kaydının varlığını denetler. S/manifest.log:1–19 ayrıca 19 harici HEAD kimliğini eşledi. Bu bulgu yerel kaynak ağacının sürüm kontrollü olduğunu göstermez.

**SYS15 [REFACTOR] LOW · Evrensel standart.** S/verify.log:3 ve S/static.csv:2–6 150 satır sınırını aşan 22 fonksiyonun ilk örneklerini içerir. Sunucu ve deney akışlarını bölmek sıralama ve zaman ölçümünü değiştirebileceği için kapsamlı yeniden yazım yapılmadı. Her öğe için tam konum S/static.csv içinde.

### 5.4 sw_config_schema_auditor

**Araştırma.** [Python AST](https://docs.python.org/3/library/ast.html) üzerinden anahtar kullanımı ile çalıştırma anındaki erişimi ayırdım.

**[TEST]** `$py "$S/verify.py"` ardından `grep -c ',0' "$S/config.csv"` sonucu 64. S/config.csv:2–197 içinde 196 dosya-anahtar çifti var.

**SYS16 [REVIEW] MEDIUM · Proje özeli.** S/verify.py:55–63 tırnaklı dizgileri sayıyor. S/config.csv `benchmark_envs` için sıfır verirken S/live.py:24 anahtarı kullanır. Denetim araçları üretim taramasının dışındadır. Dinamik erişimler de kaçabilir. Bu sonuçlara dayanarak anahtar silinmedi. `src/taudrive/contracts/env_config.py:19–23` eksik JSON durumunda boş sözlük döndürür. Zorunlu anahtarın gerçekten eksik olacağı bir uçtan uca deney kurulmadan bütün varsayılanları kaldırmak uyumluluk riski taşır.

### 13.1 art_repo_table_sync

**Araştırma.** NeurIPS tekrar üretim ölçütüne her sayı için kaynağın hesaplandığı sürüm eklendi.

**[TEST]** `$py "$S/manifest.py"` S/manifest.log:20 Town06 ve Town07 dosyalarını listeliyor. `$py "$S/verify.py"` S/verify.log:5 özgün T11 ile G23 CSV eşitliğini doğruluyor. U:39–46 G25 ve T09'u karşıolgusal çalıştırmadan gelen tüm satırlarla karşılaştırıyor.

**SYS17 [REFACTOR] MEDIUM · Proje özeli.** P:13–39 ilk kurulumdaki altı harita beyanı tarihsel bölüme alındı. Güncel durum, mevcut iki ek harita ve çalıştırma kayıtları `docs/INTEGRATION_STATUS.md:1–14` içinde bağlandı. Harita dosyası varlığı 220 rotanın çalıştırıldığı anlamına gelmez. T11/G23 içerik eşitliği de SYS01'deki protokol sorununu ortadan kaldırmaz.

### 13.2 art_notation_schema

**Araştırma.** [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html) örneklem eksenine bağlı olduğundan zaman yüzdeliği ve bölümler arası özet ayrı sembollerle okunmalıdır.

**[METRIC]** `$py "$S/render.py"` ve `$py "$S/verify.py"` sonrasında F/rebuilt/T06_carla.csv:6 C8 için 46 ortak bölümde 16,269 m/s², 83,127 m/s³ ve 46,154 ms kaydeder.

**SYS18 [METRIC] CRITICAL · Proje özeli.** P:1827–1828,1845–1846,1863,1888–1889 tepe yanal ivmede bölüm maksimumlarının ortalamasını maksimumla değiştirdi. İkinci ve üçüncü sayıların işlemi `mean_episode(P95_time)`. Havuzlanmış P95 veri yokluğundan hesaplanmadı. Eksik tepe bilgisi P:1796–1798 ile sıfır yerine NaN oldu. S/verify.py sonundaki C8 eşitlik denetimi 16,269 değerini kilitler. Önceki A62 ile aynı metrik olayının şema kaydıdır.

### 13.3 art_repro_packager

**Araştırma.** NeurIPS tekrarlanabilirlik ölçütü için girdi kimliği, kurulu sürüm, hesaplama ve yalnız kopyalanan dosyalar ayrı incelendi.

**[TEST]** `$py "$S/weights.py" && $py "$S/manifest.py"` S/manifest.log:21–24 61 dosyada içerik özeti, 463 dosyada yalnız boyut eşleşmesi, protokol ve split özeti eşleşmesi buldu. S/weights.py:8–15 kapsamı belirler.

**SYS19 [INFRA] HIGH · Proje özeli.** `bash scripts/audit_astra/recheck.sh` testleri, frames, core, render ve verify sırasını çalıştırır. S/core.py:6–10 G02_coverage, G19_e7_residual, G20_age, G22_faults ve T09 dosyalarını kopyalar. S/render.py:9–13 iki hazır sonuç kullanır. E12 için ayrıca `$py "$S/render.py" --profiles` gerekir. S/verify.log:4 önceki koşuda 295 artefakt denetimi, 45 yeni PNG ve sıfır düşük DPI kaydetti. Bu zincir ham veriden bütün T/G paketini tek komutla üretmez. Boyut eşleşmesi içerik eşitliği sağlamaz. Üretim öncesi tam ağırlık manifesti ve bağımsız temiz ortam koşusu açık kalır.


## 3.2 · Kayıt kökeni ve kilitli veri

### Araştırma ve kapsam

[TEST] Bağlayıcı yerel kural `configs/protocol.json:1` kayıt kökenini grup sayıyor. [TorchRL ardışık veri sözleşmesi](https://docs.pytorch.org/rl/stable/reference/data_layout.html) bölüm başını açık işaretliyor. Bu iki ayrımı ayrı sınadım. Bir logun farklı klipleri, birbirinden farklı örnek kimlikleri taşıyabilir.

### Araçlar ve sonuçlar

[TEST] Aşağıdaki üç bölümün ortak tekrarı tdrive kökünde çalışır. CPU değerlendirmesinde ağırlıklar sabittir. Yeniden eğitim, seçim, kalibrasyon uyarlaması yapılmaz.

```bash
PYTHONPATH=src:. OMP_NUM_THREADS=2 .venv/bin/python -u scripts/audit_astra/rl_verify.py
bash scripts/audit_astra/check.sh tests/audit_astra/test_rl_replay.py
```

İlk grup `scripts/audit_astra/rl_tests.txt` son satırında 185 geçti. İkinci grup `scripts/audit_astra/rl_suite.txt` son satırında 187 geçti, 54 uyarı ve 59 geçen alt test var. 174 eski test ve 13 yeni parametreli vaka. Tam değişiklikler `scripts/audit_astra/rl.patch` içinde. Aşağıda E4 = `experiments/e4_e5_real_navsim_semantics.py`, E6 = `experiments/e6_real_navsim_cvar_ppo.py`, S = `experiments/e6_cvar_ppo_training.py`, R = `scripts/audit_astra/rl_validated.txt`, U = `tests/audit_astra/test_rl_replay.py`.

### Kanıt kartları

* D32-1 · CRITICAL [FIX] Proje özeli. R:1, `experiments/faz0_lock_protocol.py:81–116`. 62 SHA-256 dosya özeti eşleşti. 50.895 farklı kare tokeni içinde ayrımlar arası kesişim 0. Buna karşılık eğitim ile test arasında 2021.05.12.23.36.44_veh-35, 2021.06.09.17.23.18_veh-38 ve 2021.07.16.18.06.21_veh-38 ortak. Eğitim ile doğrulama arasında 2021.06.09.14.58.55_veh-35 ve 2021.10.11.02.57.41_veh-50, kalibrasyon ile eğitim arasında 2021.06.28.16.29.11_veh-38 ortak. Grup üretimindeki güncel varsayılan, mevcut kilitli dosyanın doğruluğunu kanıtlamıyor. E4:280–289 ve E6:349–358 artık ortak oturumda eğitimi reddediyor. U:89–98 iki girişte de bunu doğruladı. Eski skorlar bağımsız dış doğrulama sayılamaz. Dondurulmuş veriye dokunulmadı. Yeni geliştirme protokolünde test kökenleri geliştirmeden çıkarılmalı. Harita/rota bağımsızlığı ayrıca gösterilmeli.
* D32-2 · HIGH [FIX] Evrensel standart. E4:158–176 ve E6:79–106. Eksik logda sessiz devam ve sabit payda yerine protokol kilidi, dosya özeti, tekrarlı ad ve içerik kontrolü yapılıyor. U:73–85 eksik dosya ve değiştirilmiş manifesti reddediyor. Bu kontroller kilit dosyasının kendisini güven kökü alıyor.
* D32-3 · HIGH [INFRA] Proje özeli. E4:35–37,360–364 ve E6:42–43. Mutlak proje ve veri dizinleri modül kökü ve yapılandırmaya taşındı. Varsayılan CUDA aygıtını bekleyen süre ölçümü seçilen aygıtı bekliyor. CPU tekrarı tamamlandı. Tek toplu çağrı süresinin sahneye bölünmesi canlı gecikme kanıtı sağlamaz. GPU zamanlama düzeltmesinin sayısal farkı ölçülmedi.
* D32-4 · CRITICAL [VETO] Proje özeli. R:19–20 ile `outputs/figures/G12.csv:11–13`. Diskteki M11 dosyasında best_seed_idx=0, seed_cvar_90=[88.8481,134.6338,166.9667]. Bunlar test sütunuyla birebir aynı. E6:447–473 artık doğrulamadan seçim yapıp val_seed_cvar_90 ve selection_split kaydediyor. Eski dosyada ikisi de yok. Hangi programın seçtiğini bu eşleşmeden kesinleştiremeyiz. Testten bağımsız seçim kanıtı eksik. `workers/taudrive_carla_server.py:359–367` bu ağırlıkları yüklediğinden özgünlük ve yayıma uygunluk onayı verilmedi.

## 4.2 · Risk politikası ve zamansal nedensellik

### Araştırma ve kapsam

[TorchRL dizi eğitimi](https://docs.pytorch.org/rl/main/tutorials/recurrent_sequence_training.html) örneğindeki bölüm sınırı testi genişletildi. Karar öncesi gizli durumla önem oranı, gelecekteki maliyetin görünür olduğu ilk kare ve geri yayılım ayrıca sınandı.

### Araçlar ve sonuçlar

[TEST] U:15–51 iki bölümde GRU sıfırlama, bölüm içinde bellek, eylemin tekrar log olasılığı, sonlu ve sıfırdan farklı tekrarlayan ağırlık gradyanı ve kuyruk hedefini sınar. R:21–29 ve `outputs/figures/audit_astra/rl_replay.csv` 797 bölüm × 3 ağırlık × 2 geri bildirim zamanı içerir. Tekrarlanan bölümler bağımsız yeni yolculuk sayılmadı.

### Kanıt kartları

* R42-1 · CRITICAL [FIX] Proje özeli. Önceki `scripts/audit_astra/rl_e6_real_navsim_cvar_ppo.before:103,162–170,244,267` içinde gelecekteki uzman hızı t+4 maliyetine girip `prev_c = min(1.0, c / 5.0)` üzerinden t+1 kararına taşınıyordu. 2 Hz'de 1,5 saniye erken bilgi. E6:112,144,171–179,254–279 maliyeti t+4 anında görünür yapıyor. Çarpışma vekili sadece mevcut gözleme dayandığından önceki adım geri bildirimi korunuyor. U:15–27 maliyet müdahalesinde ilk dört girdinin aynı kaldığını ve 5. girdinin 0,8 olduğunu doğruladı. Sabit modellerde toplu tekrar eski zamanlama ile CVaR90 136,8165, düzeltilmiş zamanlama ile 136,8177. İkisinde ilerleme %78,4467. Bu küçük fark yeniden eğitim etkisini ölçmüyor.
* R42-2 · HIGH [FIX] Evrensel standart. E6:254–261,330,405–419 ve `src/taudrive/policy/ppo_cvar.py:294–308` gizli durumu ve eşik üstü kuyruk hedefini gerçekten bağlıyor. Sentetik S yolunda gizli durum, bölüm bayrağı ve tail_values eksikti. S:80,125–127,189–191,250 üç değeri de saklıyor. U:30–50 aynı politika tekrarında iki kaynağı doğruladı. GRU adım öncesi durumları detach edildiği için zaman boyunca birden fazla adımın gradyanı yayılmıyor. [METHOD] Çok adımlı geri yayılım ayrı deney gerektirir.
* R42-3 · HIGH [INFRA] Proje özeli. S:44–45 ile E6:44–45 aynı T08 ve G10/G12/G24/G29 hedeflerini kullanıyordu. Sentetik üretimi outputs/synthetic altına ayırdım. Tarihsel dosyaların üzerine yazılmadı.
* R42-4 · HIGH [REVIEW] Proje özeli. E6:90–98,154–204,206–212,265–271. Sabit altı hız/ofset şablonu, aktör etiketlerinden türetilen iki özellik dizisi ve statik ileri izdüşüm kullanılıyor. Gelecek aktör hareketi izlenmiyor. Sekiz boyutlu artığın yalnız ilk bileşeni ödül ve maliyete giriyor. Fren etkisi vekil maliyeti doğrudan azaltıyor, çarpışma etiketini aynı adımda değiştirmiyor. G29'daki M12 kazancı fiziksel çarpışma önleme kanıtı olamaz. Yeni ortam ve ödül tanımı Ekip 10'a devredildi.
* R42-5 · HIGH [METRIC] Proje özeli. `outputs/figures/G29.csv:2–4` GRU çıkarma farkı −0,1794, iddia çıkarma +1,1393, artık çıkarma +8,434. 2.391 eşleşme içinde aynı 797 bölüm üç kez sayılıyor. E6:609–628 artık önce seed, sonra oturum ortalaması alıp oturumu 2.000 tekrarla örnekliyor. Eski güven aralıkları korunmuş tarihsel kayıtlardır. Yeni eğitim ve ablasyon yürütülmedi.
* R42-6 · HIGH [METHOD] Proje özeli. E6:374–380,405–411 ve `outputs/figures/G10.csv:254–337` ile gerçek 28 iterasyon × 48 bölüm × 12 adım, 3 güncelleme, Adam 0,0025. λ üst sınırı 2,0 bütün 84 kayıtta aktif. Son ortalama maliyetler 15,091 / 8,4088 / 8,308, bütçe 2,5. Öğrenilmiş çarpanın riske uyarlanabildiği ileri sürülemez. Geliştirmede η, kuyruk örnek sayısı, kısıt ihlali ve doygunluk süresi kaydedilmeli. Ağırlık değiştirilmedi.

## 6.3 · Belirsizlik, kuyruk ve negatif kontrol

### Araştırma ve kapsam

[Rockafellar ve Uryasev](https://sites.math.washington.edu/~rtr/papers/rtr187-CVaR2.pdf) ayrık olasılık kütlesinde kuyruk hesabı, [2024 ECE analizi](https://arxiv.org/abs/2405.15709) eşit genişlik ve eşit kütle duyarlılığı için kullanıldı.

### Araçlar ve sonuçlar

[METRIC] R:2–18, `outputs/figures/audit_astra/rl_calibration.csv` ve `rl_calibration.png` beş ufku ayrı verir. PNG fiziksel çözünürlük etiketi 299,9994 DPI, 300 DPI dışa aktarımın piksel/metre yuvarlaması. 12 kayıt, 1.610 sahne, 8.050 üst sınıf doğruluğu gözlemi. NLL ve Brier ikili doğruluk olayı içindir. ACE10 burada aynı olay için eşit sayıda örnekli 10 kümenin ağırlıklı mutlak farkıdır.

### Kanıt kartları

* U63-1 · HIGH [METRIC] Evrensel standart. E6:66–74 ve S:210–214. [0,10] için doğrusal %90 kantili 9 alınırsa amaç 59, ampirik minimum 10. Ters ampirik CDF kullanıldı. U:53–61 kesirli kuyruk, boş, NaN ve sonsuz örnekleri doğrular. R:30–32 birim üstel maliyette 1.000 tekrarda örnek büyüklüğü 48 / 797 / 2.391 için sapma −0,0702 / −0,00016 / −0,00062 ve standart sapma 0,6200 / 0,1534 / 0,0915. Bu dağılım duyarlılık örneğidir.
* U63-2 · HIGH [METRIC] Proje özeli. `outputs/figures/G24.csv:2–6` aynı sıfır eşiğine beş farklı olasılık veriyor. E6:573–580 ve S:377 sağdan arama ile eşit maliyetleri birleştiriyor. E6 her ham maliyeti kaydediyor. Eski eğri yeniden eğitilmedi.
* U63-3 · HIGH [ARBITRATE] Proje özeli. G12:11–13 seed CVaR ortalaması 130,1495, `outputs/tables/T08_risk.csv:5` havuzlanmış 138,7023 ve ilerleme %85,78. E6:482–486 dağılımları önce birleştiriyor. R:21–29 güncel CPU toplu değerlendirmesi ikisini de üretmedi. Güncel aday oluşturma ve sabit ağırlıklarla geçmiş deney eşdeğerliği kanıtlanamadı. 130,1 eşiğini havuzlanmış skorla karşılaştırmak geçersiz.
* U63-4 · HIGH [REVIEW] Proje özeli. E4:108–153,179–182,303–305,344–349,380–396. Girdi mevcut ve geçmiş GT kutuları ile ego hareketi. Ölçekleme eğitim, seçim doğrulama, Platt kalibrasyon ayrımında. Ham makro F1 ufuklarda 0,5649 / 0,5578 / 0,5413 / 0,5114 / 0,4897. Sadece ufku kaydırınca ortalama 0,5281. T07:4'te 0,1586 sonucunun nedeni hem sahneyi hem ufku karıştıran kontrol. E4:463,616,621 açıklaması düzeltildi. Zaman özgüllüğü kanıtlanmadı.
* U63-5 · MEDIUM [METRIC] SOTA testi. R:7–18 ham → Platt ECE10 0,092225 → 0,034962, Brier 0,202404 → 0,194516, NLL 0,595615 → 0,567206, ACE10 0,092225 → 0,035585. Platt ECE30 0,039626. 0 s → 4 s Brier 0,186105 → 0,209451. Bu kalibrasyon doğru sınıfı tahmin etme olayıyla sınırlı. Çarpışma riskine aktarılamaz.
* U63-6 · CRITICAL [VETO] Proje özeli. R:5 ve `outputs/figures/G18.csv:7,12,17,22`. CONTRADICTED → SUPPORTED 43/506 yani %8,50. UNKNOWN, STALE ve CONFLICT için ayrı ayrı 0/322. E4:251–269 bir alt grupta model, diğerinde doğru sınıfı doğrudan kanıt yapıyor. Bu oran doğal sürüşte yanlış kabul olasılığı veya M22 yetki sayacı değildir.


**Sürüm uyarısı.** CTL01 ara ölçümdür. Kabul zorlaması daha sonra SYS05 ile kaldırıldı. S/runtime.log:3 güncel 50/50 ret ve 50/50 toparlanmayı gösteriyor. CTL02 ve CTL03 için istemci tarafı riski sürüyor.

### 1.4 · Yetki ve yedek geçişleri

**Araştırma ve ölçüm.** Entegrasyon planı `../TAUDRIVE_Entegrasyon/03_Plan/05_Kontrol_Runtime.md:29–40` geç kalan çözümün reddini, alternatifin doğrulanmasını ve yetkisiz çevrim için simülasyon hata prosedürünü ayırıyor. [AS-RTI](https://arxiv.org/abs/2403.07101) hazırlık ve geri besleme maliyetlerinin ayrı izlenmesini gerektiren bir örnek sunuyor. [TEST] `scripts/audit_astra/control.py:62–94` M13 dönüşünü sunucunun nihai beyanından önce yakalar. `control_probe.py` M05'e 65 ms gerçek bekleme ekler. Gecikme enjeksiyonu ile sayaç üzerine eklenen sanal gecikme farklı deneylerdir.

**CTL01 [SAFETY] CRITICAL · Proje özeli.** `src/taudrive/control/supervisor.py:353–380` tüm seçenekler elenince M22_NO_FEASIBLE_REFERENCE döndürüyor. `workers/taudrive_carla_server.py:1256–1267,1474–1479` bunu yeni bağımsız yol ile `accepted=True` yapıyor. Yol ikinci bir fiziksel kontrolden geçmeden M22 kanıtına giriyor. `outputs/figures/audit_astra/control_soak.csv:252–301` durgun ego, 5 m öndeki engel, 50/50 gerçek M13 reddi, 50/50 primary_acados yetkisi, gaz ve fren sıfır. Bu durum bir yetki zinciri açığıdır. Bu örnekte çarpışma ölçülmedi. Engel kaldırıldığında 50/50 yeniden gaz 0,533 (302–351). Mutlak kalıcı kilit iddiası bu örnekte yanlış. C8 durdurma koşulu sunucu 1287–1293'te CONTRADICTED ve mesafe <8 m veya kırmızı ışıktır. Ekip 10.3 bağımsız yol için tekrar doğrulama ve ayrı hata protokolü denemeli. Mevcut fren davranışı korunmuştur.

**CTL02 [SAFETY] CRITICAL · Proje özeli.** Sunucu 1357–1369 ve 1390, M22 saatini M14 başlangıcına bağlıyor. Alternatif tamamlanmasını 1460'ta en çok 2 ms olarak belirtiyor. `scripts/audit_astra/control_probe.log:4–7` toplam 145,313 ve 103,178 ms, M14 11,118 ve 5,528 ms. 50 ms isteklerinde ikisi de primary_acados kabulü aldı. Yalnız çözücü bütçesi uygulanabiliyor. Çevrim bütçesi için açılış, hazırlık, çözücü, gerçek yedek bitişi ve istemci gönderimini tek monoton eksende doğrulamadan sıfır gecikmiş kabul iddiasına veto.

**CTL03 [SAFETY] HIGH · Proje özeli.** `control_soak.csv:352–376` üç kamera kaybı ve +85 ms enjeksiyonunda 25/25 UNKNOWN, late, alternative, fren 0,65. Satır 377–401, +300 ms ile 25/25 expired, M15 ret, dönen fren 0,5. Sunucu 1525–1538 ve `experiments/carla_complete_c01_c24_and_c4.py:456–478` M15 reddinde de istemcinin komutu uygulayacağını gösteriyor. Simülasyon hata freni ayrı bir sınıf olarak kayda geçirilmeli. M17 bütünlüğü tek başına yetki zincirini ispatlamaz. `control_after.log:33` 4325 olay, 375 yazım, 25 ret ve geçerli iz. Komut davranışına dokunulmadı.

### 4.3 · Gerçek acados ve kinematik MPC

**Araştırma ve araç.** [acados Python API](https://docs.acados.org/python_interface/) ve [çözücü teşhisi](https://docs.acados.org/troubleshooting/index.html) doğrultusunda başlangıç doğrulaması, NLP durumu, QP durumu, adayın dinamik yeniden oynatılması ve yetki ayrı kaydedildi. [TEST] `control.py:22–55` E8'i orijinal doğrulama senaryolarında 45'er adım çalıştırır. İlk çağrıdaki hatayı gizlememek için Python istisnasını tekrar yükseltir. E8 214–245 sabit saat kullanır. Bunlar gerçek zaman garantisi ölçümleri değildir.

**CTL04 [FIX] HIGH · Proje özeli.** Önceki `workers/solver.py:363–378` erişimi `solver.get(k,"t")` kurulu API'de geçersiz. `scripts/audit_astra/control.log:1–4` ve `control_probe.log:3` lam boyutları 20, dokuz kez 10 ve 0. Yeni satırlar 363–377 yalnız desteklenen alanları taşır, eş yapılı iç kısıtların çarpanlarını kaydırır. Sınır aşamalarını kendi yerinde bırakır. `scripts/audit_astra/control.diff` tam yama. Çözücü katsayısı, iterasyon ve eşik aynı. Sunucu 1387 her adımda warm_start=None verdiği için bu değişiklik canlı C8 hızlandırması olarak sunulamaz.

|E8 · 45 adım|T10 acados|Yama öncesi|Yama sonrası|Kinematik yeniden koşum|
|---|---:|---:|---:|---:|
|C01|32|7|27|45|
|C02|37|2|45|45|
|C03|45|7|45|44|
|C04|45|13|45|45|
|C19|9|2|8|7|

Kanıt `outputs/tables/T10_nmpc.csv:2–21`, `outputs/figures/audit_astra/control_solves_before.csv`, `control_solves.csv:2–451`. T10 orijinali korunmuştur. Kinematik 186/225. `experiments/e8_control_benchmark.py:118–122` iki girişte sınır kırpması zaten mevcut. Kinematik C19 16 başlangıç, 13 geçersiz aday, 9 solver hatası. C01 ve C19 acados sonuçları tarihî tabloyu yakalamadı. Birebir tekrar iddiası reddedilir.

**CTL05 [OPT] HIGH · Evrensel standart.** C19 45 adımın 8'i kabul edildi. `control_solves.csv:190–207` 18 ret çözücüye ulaşmadı. İlk ret 9,0504 m/s², tepe 11,4646 m/s², model sınırı 8. E8 204,233,246,356–363 düşük tutunmayı bitki lastik katsayılarında uyguluyor. Kontrol modeli nominal, yedek direksiyon hızı sıfır. `src/taudrive/control/nmpc.py:256–266,402–427` başlangıcı ve adayları ayrıca eliyor. 12 sıfır durum kodlu aday geçersiz. Yedi acados status 4 ve yedi QP MINSTEP mesajı var (`control_after.log:5–19`). MINSTEP tek neden sayılamaz. C03 dur-kalk 45/45. Canlı C19 için aynı dağılım çıkarılamaz. Sunucu 1552, ham durum yerine uygunluğu ikili kodluyor.

**CTL06 [OPT] HIGH · Proje özeli.** `workers/solver.py:269–312,391–409` girişi sıfıra göre cezalandırıyor ve beş RTI çağrısına izin veriyor. IPOPT 128–140 ve M14 282–311 giriş farkı ve gevşeme cezası kullanıyor. acados doğrudan aynı problemi çözmüyor. [Çok aşamalı NMPC](https://arxiv.org/abs/2408.07382) ışığında Ekip 10.2 eş maliyet ve eş hesap bütçesi deneylerini ayrı raporlamalı.

### 4.6 · Koridor ve yanal iletim

**Araştırma ve test.** [Sağlam MPC](https://arxiv.org/abs/2402.13183) model ve izleme sapmasını ayrı incelemeyi destekliyor. [TEST] `tests/audit_astra/test_control.py:26–35` OBB ayırıcı eksen için dört dönüşte 5 cm örtüşme, temas ve 5 cm açıklığı ve argüman değişimini sınar. `src/taudrive/control/supervisor.py:155–163` ayrım ekseni aralığı Öklid uzaklığı için alt sınırdır.

**CTL07 [SAFETY] HIGH · Proje özeli.** Sunucu 1211–1227 rotaya göre 5,5 m tüp kullanıyor. Fiziksel bordür geometrisi kanıtı yok. Satırlar 1322–1355 varsayılan `track_accepted_ref=False` iken sıfır ofsetle yeniden rota üretip aynı referans kimliğini taşıyor. İstemci 439–455 bayrağı göndermiyor. `control_probe.log:4–7` aynı sahnede kapalı ve açık için M14 azami mutlak y değeri 0 ve 0,00029259 m. Bu, kaybın mekanizmasını gösterir. Kaçınma kazancı veya C13 nedenini ölçmez. Ölçek 0,999 altındayken açık bayrak da devre dışı. Ekip 10.3 yeniden doğrulama yapmadan açmamalı.

### 7.2 · Uzun koşum ve işlev maliyeti

**Araştırma ve deney.** [AS-RTI](https://arxiv.org/abs/2403.07101) hazırlık bütçesinden hareketle iki ayrı koşum yapıldı. [METRIC] `control_after.log:27–33` 400 sentetik karar, gerçek CPU ağırlıkları ve C çözücü. İlk 250 sabit durum için duvar P50/P95/P99/maksimum 34,277/38,160/41,971/42,837 ms, 50 ms aşımı 0. Önceki koşumda 1 aşım var. RSS 802,32→811,30 MiB. İz bellekte kaldığından bu fark sızıntı ispatı sayılmaz. `outputs/figures/audit_astra/control_soak.png` 3000×1140, 300 DPI. CARLA fizik, TCP ve GPU maliyeti hariçtir.

**CTL08 [METRIC] HIGH · Proje özeli.** Sunucu 867–868 ve 984 M05'i M06 süresine katıyor. `scripts/audit_astra/control_profile.log:4–22` 100 ek hareketli girişte P95 ms cinsinden M13 7,073, solve 5,918, score 5,328, M05 4,305, refine 4,010, generate_flow 2,797, generate_diffusion 1,941, canonicalize 1,731, json.dumps 0,705, M06 ground 0,110. İç içe ölçümler toplanamaz. Serileştirmenin baskın olduğu iddiası bu örnekle desteklenmiyor. [TEST] Çalıştırma komutları aşağıdadır.

```bash
export PYTHONPATH=. OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/astra_ctl_mpl
export LD_LIBRARY_PATH=/media/otonom/DATADRIVE1/taudrive_cache/acados/lib
.venv/bin/python scripts/audit_astra/control.py
.venv/bin/python -m scripts.audit_astra.control_probe
.venv/bin/python -m scripts.audit_astra.control_profile
mapfile -t suite < <(awk -F, '$1 ~ /^tests\/(.*\/)?test_.*\.py$/ {print $1}' scripts/audit_astra/inventory.csv)
.venv/bin/python -m pytest -q "${suite[@]}" tests/audit_astra/test_control.py -p no:cacheprovider --disable-warnings
```

[TEST] Envanterden seçilen taban ve 19 yeni vaka için `scripts/audit_astra/control_tests.log:3` sonucu 193 passed, 108 warnings, 59 subtests passed in 33.62s. `tests/audit_astra/test_control.py:11–24` gerçek ikinci çözümde kaydırılmış tohumu, 38–44 beş hata durumunda komut ve yeni tohum yokluğunu, 46–58 birleşik arıza ve süre aşımında yazma sayısını doğrular.


## Ek kanıt defteri • Ekip 6, 8.3, 9.3–9.5

Üç komut da tdrive kökünde yalnızca ölçüm yapar. Çıktı kısaltmaları bu bölümde `outputs/figures/audit_astra/atlas_` önekini kullanır.

```bash
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas.py
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas_m05.py
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas_tail.py
```

### 6.1 • [METRIC] A61 • HIGH • Proje özeli

[CARLA collision sensor](https://carla.readthedocs.io/en/0.9.15/ref_sensors/#collision-detector) dokümantasyonu kare, aktör ve olay ayrımını gerektirir. `experiments/carla_complete_c01_c24_and_c4.py:517` benzersiz kareleri sayıyor. Bir temasın kaç kare sürdüğü bilinmiyor. `outputs/carla_extended_eval.json:3739-3774,10302-10348` C8 için Town02 6 ve C13 2 kare veriyor. C13'te minimum açıklık 11.25 m, DS 5.55, M06 SUPPORTED 200/200. Bu açıklık çarpılan nesnenin uzaklığı olarak yorumlanamaz. 258 satırın hiçbirinde collision_actor_types dolu değil. `outputs/carla_complete_logs/carla_c13_town03.log:1-3` yalnız çıkış bilgisi içeriyor. Mevcut kaydedici :134,550 aktör tipini toplasa da eski kayıt için bordür veya araç hükmü verilemez. Çözüm, yeni koşuda olay başına frame, aktör tipi, kimlik ve impuls kaydıdır.

[METRIC] A62 • CRITICAL • `experiments/render_atlas_carla_and_master_pdf.py:146-150` maksimumları ve yüzdelikleri ortalıyor. T06:6 kayıtlı 6.575 m/s² değeri yerine 46 ortak bölümün küresel tepe değeri **16.269** (JSON:3756). Jerk 83.12661 m/s³ ve 46.15413 ms döngü, bölüm P95 ortalamaları. 5.33828 ms çözücü ise bölüm P50 ortalaması. Bunlar çıkarılarak Python süresi türetilemez. 10/46 bölümün P95'i 50 ms üstünde. 52/52 RMS bulunan kayıtta RMS ve P95 birebir aynı, C13'te 86.973. Güncel :495,533,558-559 ivme farkı, yüzdelik ve RMS'yi ayrı hesaplıyor. JSON'daki ardışık kararların 2665/2665 aralığı 20 kare. 1 Hz örnekten 20 Hz jerk, anahtarlama anı veya gürültü payı çıkarılamaz. 20 Hz ham hız, ivme, kontrol kaynağı ve yol koordinatı eşzamanlı toplanmalı.

### 6.2 • [TEST] A63 • HIGH • SOTA testi

[RLiable](https://github.com/google-research/rliable) yaklaşımından IQM ve katmanlı bootstrap alındı. `atlas.py:21-46,77-82` bağımlı ölçümler için uyarlama kullanıyor. Aynı token ve log, CARLA için şehir/rota/senaryo/hava eşlendi. 20 bin tekrar split veya şehir içinde örnekleniyor. 50 bin iki yönlü işaret permütasyonu ve Wilcoxon için ayrı ayrı 12 karşılaştırmada Holm düzeltmesi uygulandı. PI eşli kazanım oranına yarım beraberlik ekliyor. d_z ortalama farkın fark standart sapmasına oranı. Şehir dışı genelleme ve eğitim rastgeleliği bu aralıklara dahil değil. stats.csv:2–13 tüm testleri içeriyor.

* v1.1 N8 87.6771, Oracle 93.7643, IQM 97.555. Test 12'de N8 88.1464 ve N1 88.1062. Karma 62'de N8−N1 permütasyon p=0.06814.
* v2.1.2 N8 ilk aşama 87.8227, N1 87.5132. Fark +0.3095 puan, %95 aralık [−7.477,8.277], d_z 0.00962, 14 galibiyet, 34 beraberlik, 14 kayıp, PI 0.5, p=0.94172, düzeltilmiş p=1. Test 12'de 89.2545 ve 89.0927. [NAVSIM v2](https://vveicao.github.io/projects/NavsimV2/Cao2025_supp.pdf) tam protokolüyle mini token ortalaması eşlenemez.
* Kentsel C8−C1 DS −1.86208 [−10.27833,6.84211], PI 0.3333. C8−C6 +1.28625 [0.17623,2.41919], permütasyon p=0.07838, Holm 0.70541. Bootstrap aralığının sıfırı dışlaması çoklu sınamada üstünlük sağlamıyor.

### 6.3 • [TEST] A64 • MEDIUM • SOTA testi

[NeurIPS 2024 ECE](https://arxiv.org/abs/2405.15709) eşit genişlik ve eşit kütle yanlılığı nedeniyle 5/10/15/20/30 kutu sınandı. `atlas_m05.py:14-60` kayıtlı ağırlıkla 12 test logundan 1610×5 ufku CPU'da tekrar çıkardı. calibration.csv:2–61 ve calibration.png. ECE10 0.092225→0.034962, ACE10 0.092225→0.035585, Brier 0.202404→0.194516, ikili NLL 0.595615→0.567206. Platt ECE30 0.039626. 0–4 s F1 sırasıyla 0.564897, 0.557834, 0.541310, 0.511440, 0.489733. `experiments/e4_e5_real_navsim_semantics.py:357-378` doğru sınıfı tahmin etme güvenini kalibre eder. Bunlar çarpışma olasılığı veya altı sınıflı Brier ölçümü değildir.

[ARBITRATE] A65 • CRITICAL • `outputs/checkpoints/m11_cvar_ppo_navsim.pt` metadata alanları best_seed_idx=0, seed_cvar_90=[88.8481,134.6338,166.9667]. Bunlar `outputs/figures/G12.csv:11-13` test değerleriyle aynı ve seçilen indeks minimumda. `experiments/e6_real_navsim_cvar_ppo.py:437-465` güncel üreticideki val_seed_cvar_90 ve selection_split kayıtlı ağırlıkta yok. Özgün seçim işlemi kesinleşmiyor, doğrulama kaydı bulunana kadar bu ağırlıkla bağımsız test iddiası veto edilmeli.

[METRIC] A66 • HIGH • `atlas_tail.py:5-23` üç kayıtlı ağırlığı sabit seed 999, deterministic=True ve CPU ile yeniden değerlendirdi. tail.csv:2–2392, satır başına aynı bölüm ve tohumun maliyet, ilerleme ve çarpışma kaydı. Kayıtlı T08:5 ile sonuç ayrışması ölçüldü. Yeniden eğitim veya seçim yapılmadı.

| Tohum | n | VaR90 | CVaR90 | İlerleme % | Çarpışma % |
|---|---:|---:|---:|---:|---:|
|0|797|27.500|90.014|59.535|9.787|
|1|797|82.632|133.423|88.394|23.965|
|2|797|99.336|164.726|87.411|22.961|
|Havuz|2391|65.150|136.818|78.447|18.904|
|T08 kaydı|2391|69.093|138.702|85.780|19.200|

`experiments/e6_real_navsim_cvar_ppo.py:66-74` q + ortalama(max(C−q,0))/0.1 formülünü kullanıyor. Havuz için 240 örneğin koşullu ortalaması 136.549, kesirli kuyruk 136.818. Eski G12 üç CVaR değerinin aritmetik ortalaması 130.1495, havuzdaki T08 değeri ile eşdeğer değil. Aynı bölüm indeksleri üç tohumda ortak yeniden örneklenerek 2000 bootstrap tekrarında ortalama 135.898, standart sapma 8.369, yüzdelikler [119.707,151.837] bulundu. Aynı log içi bağımlılık hesaba katılmadığından bu aralık yalnız duyarlılık ölçümüdür. Kod ve eski ağırlığı üreten tam koşu eşleşmediğinden değişimin tek bir sebebe atfedilmesi reddedilir.

### 8.3 • [METRIC] A83 • HIGH • Proje özeli

`atlas.py:51-77` ve carla.csv:2–259. 258 bölüm, 8 şehir, 26 senaryo adı ve 22 kod var. C02 ve C03 bu canlı sette yok. `experiments/carla_extended_campaign.py:57-99` safe_stop koşulu sadece çarpışma yokluğu, route_completed güncel koşulu RC≥100, genel başarı eşiği RC≥60. C8 kentselde 23/24 başarı, DS 69.630, RC %74.841, RC≥99 oranı 0/24. Ortak 46 koşulda 28 başarı, 18 başarısızlık, DS 52.416, RC %55.498. Bunlardan 1 donma ve 10 toparlanma duraklaması 11/18=%61.11, 2 çarpışmalı bölüm ve 5 zaman aşımı. Tüm 53 C8 bölümünde zaman aşımı 12'ye, başarısızlık 25'e çıkıyor. Bu sınıflar sonuç etiketleridir. Aktör veya solver kök nedenini belirtmez. Town02 sp9 C0/C1/C3/C6/C8 sırasıyla 7/10/10/5/6 çarpışma karesi. C4 7 bölümün hız ortalaması 0.08757 m/s. C8 M14 ortalaması 46 ortakta %75.48, 53 toplamda %74.579. C19 canlı C8 %72.5 (JSON:2290–2328), T10 düşük tutunmalı S eğrisinde acados 9/45. `experiments/e8_control_benchmark.py:356-360` Cf, Cr değişimi ile `experiments/carla_extended_campaign.py:224,808-814` lastik sürtünmesi farklı koşullardır.

### 9.3 • [METRIC] A93 • HIGH • Proje özeli

nav.csv:2–125 Oracle açığı >0.20 v1 için 7, v2 için 4 kayıt. Tümü N1 kayıtlarında N01_straight etiketi taşıyor. Kavşak atfı için bağımsız harita geometrisi gerek. v1 Flow K6 ayrımı 0.08547 m, benzersiz mod 1.09677, Diffusion 0.32108 m ve 2.69355, K12 1.01452 m ve 3.79032. `atlas.py:35-50` ayrım ve tavanı birlikte gösteriyor. Dahili kıyas şemasında token, split, sürüm, tohum, aday indeksi, eşli fark ve payda birlikte tutulmalı. Henüz Optimized ölçümü yok.

### 9.4 • [TEST] A94 • MEDIUM • SOTA testi

`atlas.py:16-20,79-101` ve `atlas_m05.py` çıktı çözünürlüğünü PIL ile doğruladı. oracle.png, failure.png, runtime.png, risk.png, calibration.png 300 DPI. runtime.png eşit koşullardaki bölüm P95 dağılımını ve G23:2–5 kayıtlı P0–P3 yüzdeliklerini ayrı gösterir. P3 24 çevrim, P95 86.105 ms, semantik yaş P95 325.38 ms. Bu üç yüzdelikten çevrim CDF'si türetilemez. risk.png geçmiş T08'i gösterir, yeni CPU tekrarı tail.csv'dedir.

### 9.5 • [TEST] A95 • MEDIUM • Proje özeli

`atlas.py:102-126` G17.csv:2–5 karelerinden g17.png ve v1'de N8−Flow A₀ farkı en büyük sahnenin gerçek üç kamera görüntüsünden nav_bev.png üretti. İkisi de 300 DPI. Örnek seçimi uç durum gösterimi içindir. G17 ilk iki örnek UNKNOWN ve CONTRADICTED, fren ikisinde de 0. Sonraki örnekte 0.102. Çekim anları arasında nedensellik kurulamaz. C13/C19 için aynı nitelikte ham RGB dizisi mevcut envanterde bulunmadığından üretilmedi.


## Devam oturumu · bağımsız sınamalar

S = scripts/audit_astra, F = outputs/figures/audit_astra, U = tests/audit_astra, W = workers/taudrive_carla_server.py, C = experiments/carla_complete_c01_c24_and_c4.py. Komutların çalışma dizini tdrive. Bu bölümün yeni sınamaları ve ortak hazırlığı aşağıdadır. Ölçülen çıktılar eklerde satır kaybı olmadan verilmiştir. GPU ve simülatör komutları önceki oturumun tekrar tarifidir. live.py sabit adlı kayıtları yeniden oluşturur. Deney tekrarı için önce kayıtların ayrı kopyası gereklidir.

```bash
export PYTHONPATH=.:src OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MPLCONFIGDIR=/tmp/astra_atlas PYTHONDONTWRITEBYTECODE=1
export LD_LIBRARY_PATH="$(.venv/bin/python -c 'import taudrive._acados_init as a;print(a._LIB_DIR)'):${LD_LIBRARY_PATH:-}"
S=scripts/audit_astra
p=.venv/bin/python
$p $S/manifest.py
$p $S/boundary.py
$p $S/frames.py
$p $S/resume.py
$p $S/verify.py
bash $S/check.sh tests/audit_astra
```

### 3.1 · data_geometry_coord

**Araştırma.** [CARLA dönüşümleri](https://carla.readthedocs.io/en/0.9.15/python_api/#carlarotation) ve yerel vendor/Qwen-Drive-1.0/src/qwen_drive/scene.py:48 için iki ayrı kodlama testi gerekir. Açı işareti ile komut sırası birbirinden bağımsızdır.

**[TEST]** U/test_gates.py:11–16 yedi açıda y aynalama ve geri dönüşü, S/camera.py:8–11 sentetik üç komutu sınar. Önceki GPU ortamı için `CUDA_VISIBLE_DEVICES=0 envs/qwen_drive/bin/python scripts/audit_astra/camera.py --gpu`. S/camera7_gpu0.log:1–7 gerçek kayıtların görüntü kimliklerini verir.

**X01 [REVIEW] MEDIUM · Proje özeli.** C:408–415 pozitif saat yönünü 2, negatif yönü 1 yapıyor. experiments/e2_navsim_real_camera_qwen_drive.py:90–99 bir-sıcak dizinlerini {0:1,1:0,2:2} ile çeviriyor. workers/qwen_drive_carla_worker.py:100–113 aynı skaler sözlüğü kullanıyor. İncelenen güncel yollarda terslik yok. Eşik civarında açı sarılması, sensör montajının fiziksel doğruluğunu kanıtlamaz. Tam 3B kalibrasyon açık.

### 3.3 · data_cache_integrity

**Araştırma.** [Qwen giriş sözleşmesi](https://github.com/QwenLM/Qwen-Drive-1.0/blob/main/docs/model.md) için yalnız görüntü sayısını saymak aynı girdinin kopyalarını gizler.

**[TEST]** S/camera.py:12–26 her görünümün son RGB tamponunu özetler. İki adaptör için yedi doğrulama kaydında üç farklı özet koşulu geçti. S/manifest.log son dört satırında 61 özet ve 463 boyut kontrolü var. Boyut eşliği içerik bütünlüğünü sağlamaz.

**X02 [FIX] CRITICAL · Proje özeli.** S/before_resume.patch:468–469,765–766 varsayılan CAM_F0 dönüşü yerine açı parantezli adları normalize edip sözlükten zorunlu okur. Yan görüntü bilinmediğinde ön kareyle sessiz tamamlama kaldırıldı. Eski önbellekteki adaylar yenilenmedi. S/score.log son satırları tekrarlı ön kolunun da arşivle birebir eşleşmediğini gösteriyor. Geçmiş puanlara yeni kamera kökeni atfedilemez.

### 3.4 · data_temporal_label_auditor

**Araştırma.** [CARLA senkronizasyonu](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) GPU kamera tesliminde kare gecikmesini ayrı ölçmeyi gerektirir.

**[TEST]** S/frames.py:7–12 ve U/test_resume.py her satırın simülasyon farkını denetledi. 200+200+44 karede 50 ms adım var. Aradan tek satır silindiğinde üç kayıt da reddediliyor.

**X03 [FIX] HIGH · Proje özeli.** C:391–423 artık 31 örneklik 20 Hz kuyruktan 30,20,10,0 gecikmeleriyle kamera, ikişer adımla odometri alıyor. Worker:68–78 biçimi ve sonluluğu tam geçmişi eklemeden denetliyor. İlk 1,5 saniyede en eski kare yineleniyor. cam_latest.copy() sensör kare kimliklerini eşlemiyor. Odometri düzenli olsa da görüntülerin eşzamanlılığı açık kalıyor.

### 4.1 · alg_vlm_generative

**Araştırma.** [Qwen model kartı](https://github.com/QwenLM/Qwen-Drive-1.0) üzerinden planlama ve gerekçe üretimi ayrıldı. experiments/e2_navsim_real_camera_qwen_drive.py:173–181 eval ve DIRECT_PLANNING kullanırken experiments/e11_t12_qwendrive_vlm.py:162–190 REASONING_PLANNING çağırıyor. Birinin başarısı diğerinin başarısını ispatlamaz.

**[TEST]** S/camera.py:27–43 sabit seed 42 ile 14 gerçek çıkarımda (6,50,3) sonlu çıktı sınar. `.venv/bin/python scripts/audit_astra/score.py` N8'i iki puanlayıcıyla eşler. S/resume.py:11–22 tam 128 işaret atamasını sayar. F/paired.png 300 DPI, ham eşler F/paired_1.1.csv ve F/paired_2.1.2.csv.

**X04 [ARBITRATE] HIGH · SOTA testi.** S/resume.log:1–2 v1 ortalamaları 94,578 ve 80,923. Tek kayıt çıkarılınca değişim −16,474 ile +0,736 arasında. v2 değişimi +0,400. Her iki iki yönlü p=1. Dört v1 farkı sıfır. 28d60c4ce7af52cb tokeninde S/navsim_v1.1.json:1464–1750 seçilen A5→A0, FDE4 0,7394→0,4248 m iyileştiği halde sürülebilir alan 1→0, skor 1→0. S/navsim_v2.1.2.json aynı tokende iki skor da 1. Geometrik yakınlık uygunluk testini ikame edemez. İki puanlayıcının alan kararındaki farkın hangi ara kareden kaynaklandığı saptanmadı.

**X05 [METHOD] HIGH · Proje özeli.** C:418–438,464–466 dört adımda bir çıkarılan yerel yörüngeyi yeniden kullanıyor. W:1297–1309 ilk saniye son noktasının normundan hız çıkarıyor. S/frames.log:7–9 ortalama hız 0,001 m/s, hedef medyanı 0,068 m/s, 44 karede 10 çağrı. Düşük hedef komut zincirine giriyor. Hız dengesi, başlangıç dolgusu, yörüngeyi yeni ego çerçevesine taşımama ve planner-rl koşullandırması birbirinden ayrılmadı. 10.1/10.4 için sabit sahnede başlangıç hızı ve çıkarım modu çaprazlanmalı.

### 4.4 · alg_xai_causal

**Araştırma.** [NAVSIM](https://github.com/autonomousvision/navsim) düzeyinde plan sonucunu ölçmekle ara olasılık değişimini ayırdım. M17 zincir denetimi, iddianın dünyada doğru olduğunu göstermez.

**[TEST]** U/test_gates.py test_xai_export çağrısı experiments/g5_runtime_xai_benchmark.py:134–203 sonuçlarını T09 ve G25 ile bütün hücrelerde karşılaştırdı. S/runtime.py:37–45 dört profilde 400 kez m17_ok sınadı.

**X06 [REVIEW] HIGH · Proje özeli.** outputs/tables/T09_xai.csv:2–5 null, ilgisiz silme, nedensel silme ve tersleme için ortalama mutlak değişimler 0, 0,01013, 0,1008, 0,18283. Anahtar değişimleri %0, %0, %30, %53,33. Kod 30 sentetik iddia kümesi üretiyor. İlgisiz silme olasılığı değiştiriyor. Canlı sürüşte fiziksel müdahaleye nedensellik atfetmek için yeterli kanıt yok.

### 4.5 · alg_sim2real_gap

**Araştırma.** [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust) bozulmalarını ayrı gruplamak için görüntü, nesne listesi ve yetki uçlarını ayırdım.

**[TEST]** `.venv/bin/python scripts/audit_astra/perturb.py` tek adımlık 20 mesafe × 12 varyant üretir. F/perturb.csv:2–241. U/test_resume.py son test eşli durumları okuyor.

**X07 [SAFETY] CRITICAL · SOTA testi.** W:898–939 görünür engel yoksa lane_clear doğrulanabiliyor. F/perturb.csv clean 20/20 CONTRADICTED, miss 20/20 SUPPORTED, hidden 20/20 UNKNOWN. S/perturb.log miss ortalama gaz 0,269 ve hedef 8 m/s. Boş liste ile algı kaybını ayıramamak koşullu bir risk. Kayıp işareti için 10.3'te bağımsız doğrulama gerekir. Bu sonuç görüntü gürültüsü altında DS kaybı ölçümü değildir.

### 7.1 · qa_unit_metric_audit

**Araştırma.** [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) rota protokolünden hareketle tamamlanma, çarpışmasızlık ve özel başarı etiketlerini ayırdım.

**[TEST]** S/check.sh envanterdeki testleri tek tek seçer. U/test_resume.py 0 m ilerleme, 24,99 ve 25 m kurtarma sınırı ve %100'de çarpışmayı sınar. S/closure.log son satırında 240 geçti.

**X08 [METRIC] HIGH · Proje özeli.** experiments/carla_extended_campaign.py:76–99 route_completed artık %100. Genel başarı eşiği %60, tehlike alt durumunda %35 ve 25 m. safe_stop yalnız çarpışmasızlığı sayıyor. S/atlas.py:56 bağımsız CSV'de bu alanları collision_free ve route_completed olarak adlandırdı. S/resume.log:7–8 kentte 0/24 tamamlama var. %95,83 özel başarıyı tamamlama diye sunmak yanlış.

### 7.3 · qa_robustness_ood

**Araştırma.** [CARLA sabit adım](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) ilk çevrimde yaş enjeksiyonunun başlangıç zamanına kırpılabileceğini gösteren kontrolü motive etti.

**[TEST]** S/boundary.py 2 s zamanında 5 yaş × 7 mesafeyi sınar. S/boundary.log:4–8 ve F/boundary.csv:2–36.

**X09 [TEST] HIGH · SOTA testi.** S/perturb.py ilk karede 800 ms vermişti. W:751–752 max(0, sim_ns−age_ns) yüzünden etkin yaş 50 ms. Yeni deneyde W:428–430 sınırı dahil 0/499/500 ms için 21 CONTRADICTED, 501/800 ms için 14 STALE. Tümü M13 reddi, M22 boş ve fren 0,5. Önceki age kolundan yaş duyarsızlığı sonucu çıkarılamaz.

### 7.4 · qa_adversarial_redteam

**Araştırma.** [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust) yaklaşımına ek olarak saat bütçesiyle yetki kaynağını çaprazladım.

**[TEST]** S/resume.py:23–33 kare başlangıcı ile komut öncesini eşliyor. S/live.py:16–46 önceki canlı kaydı üretmişti. Yeniden analiz S/resume.log:3–5. U/test_resume.py her ret ve geç kararı yeniden sayar.

**X10 [SAFETY] CRITICAL · Proje özeli.** W:1488–1517 M15 reddinde (0,0,0.5) döndürüyor. C:466–496 bunu yine apply_control ile gönderiyor. C13a 56 ve C13b 51 ret, tamamında fren 0,5. C13'te 83+109 birincil komutun tamamı, C4'te 44 komutun 10'u ana makine ölçümünde 50 ms üzerinde. W:1346–1379 çözücü saatini kullanıyor. M22'nin kendi kuralını ihlal sayacıyla uçtan uca süre aşımını karıştırmayın. Yetkisiz kareyi boş bırakmak önceki gazı sürdürebileceğinden fren davranışına dokunulmadı. Bağımsız acil durum yetkisi ve çevrim iptali Ekip 10.3'e devredildi.

### 7.5 · qa_metamorphic_replay

**Araştırma.** [DeepTest](https://arxiv.org/abs/1708.08559) yaklaşımıyla aynı girdiye yeniden oynatma ve olumsuz kontrol uygulandı.

**[TEST]** U/test_gates.py test_golden dört profilde aynı karar izini iki kez üretir, yanlış nesil ve 90 ms gecikmeyle birincil yetkiyi sınar. S/closure.log her profilin adını içeriyor.

**X11 [TEST] MEDIUM · Evrensel standart.** Yerel iki tekrar eşit. İki çalıştırmada aynı hatanın oluşması mümkündür. S/frames.log:1–6 gerçek C13 tekrarlarında birincil sayısı 83 ve 109. Donmuş harici altın iz ve canlı bit eşliği açık.

### 8.1 · abl_fair_baseline

**Araştırma.** [RLiable](https://github.com/google-research/rliable) örnekleme birimini eşlemek için S/atlas.py:59–82 şehir, rota, senaryo ve hava anahtarlarını denetler.

**[TEST]** S/refresh.log son dört satırında 24 eşli rota, F/atlas_stats.csv içinde düzeltilmiş sınamalar var.

**X12 [REVIEW] HIGH · Proje özeli.** C:444–450 yerel ajan süresiyle C:470–477 sunucu süresi farklı aralıklar ölçüyor. S/frames.log:7–8 istemci C4 P95 1363,66 ms. C4 için yedi ayrı bölüm beşli 46 ortak koşula katılamaz. C8−C1 kent DS −1,862, düzeltilmiş p=1. Eşit süre bütçesinde üstünlük iddiası açık.

### 8.2 · abl_toggle_verifier

**Araştırma.** [Bench2Drive](https://github.com/Thinklab-SJTU/Bench2Drive) için bileşen değişiminin karar yoluna ulaştığını ayrı doğrulamak gerekir.

**[TEST]** S/perturb.py:17–25 ve S/perturb.log:5–16. Tek dal kapatıldığında K=3, iki dal kapatıldığında K=1, olağan K=6.

**X13 [REVIEW] MEDIUM · Proje özeli.** W:105–172 canlı C8 iki rota üreticisiyle çalışıyor. C3, C6 ve wired kollarında M15 kabul ortalaması sıfır. Bu 20 koşulda M13 reddi sonraki etkileri gizliyor. Her modülün bağımsız açılıp kapandığı gösterilmedi.

### 8.4 · abl_interaction_sensitivity

**Araştırma.** Tekli çıkarma ile ortak kaybı ayırmak için dört hücreli farkların farkını kullandım. Uç nokta yetki kabulü, sürüş kalitesi değil.

**[TEST]** S/resume.log:6. E[M15(A,B)−M15(0,B)−M15(A,0)+M15(0,0)] = 0,4. S/boundary.py mesafe girişini 8 m çevresinde ±%10 ve ±%20 değiştiriyor. Eşikler sabit.

**X14 [METRIC] MEDIUM · SOTA testi.** Çift kayıpta 8/20 kabul var. W:1291–1297 çift kayıp halinde hız sıfırlıyor. Kabul sayısını ilerleme kazancı olarak yorumlamak geçersiz. Mesafe taramasında 35/35 ret önceki kapının baskınlığını gösteriyor.

### 9.1 · vis_data_fidelity

**Araştırma.** [Matplotlib veri dışa aktarımı](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html) grafiğin görsel değerlerine ayrı izleme gerektiğini gösterir.

**[TEST]** S/resume.py son döngü yeniden üretilen 50 CSV'yi satır ve sütun konumunda karşılaştırdı. S/cells.csv tüm 22.264 karşılaştırmayı kaynak, koordinat, iki değer ve eşitlik ile saklar.

**X15 [METRIC] HIGH · Proje özeli.** S/resume.log:11–28 tam eşit 20.599, farklı 1.665 konum. Eksik sütunlar, farklı yazım, satır sırası ve değişen süreler de fark sayılır. Bunlar 1.665 sayısal hata değildir. S/core.py:6–8 kopyalanan kaynakları bağımsız kanıt saymak yanlış. T06 maksimumu ham satırlarla ayrıca sınandı. Diğer tüm barların piksel doğrulaması açık.

### 9.2 · vis_pub_aesthetics

**Araştırma.** [Matplotlib renk erişimi](https://matplotlib.org/stable/users/explain/colors/colormaps.html) doğrultusunda eşli değişimin yönü sıfır çizgisi ve işaretle kodlandı.

**[TEST]** S/verify.py:25–37 PNG bütünlüğü ve DPI, PDF sayfa bilgisi, CSV genişliği denetimi yapar. S/verified.log:3–5 299 kayıt, 46 yeni PNG, 299,9 altı DPI sıfır. S/resume.py paired.png için gömülü DPI'ı ayrıca sınar.

**X16 [TEST] LOW · Evrensel standart.** F/paired.png v1 ve v2 ortak ölçektedir. Küçük değişimler için F/paired_2.1.2.csv sayıları okunmalı. PDF sayfa bilgisi vektör içeriği ve yazı erişilebilirliğinin kanıtı sayılamaz.


### 13.2 · Ek notasyon doğrulaması

**X17 [REFACTOR] LOW · Proje özeli.** experiments/e14_real_data_iteration.py:274–275 önceki açıklama 2 kat, çalışan ifade 1+1,5=2,5 kattı. Yorum formülle eşlendi. Katsayı ve örnek seçimi değişmedi. S/production.patch:689–697 ve S/complete.log. U/test_resume.py son üç vaka E14 ortak kayıt reddini ve M06 yaş sınırını doğrudan çalıştırır.


## D · Açık doğrulama sınırları

- [GATE] Yetki kapsamı açık. M15 reddi, yerel fren, gerçek uygulama ve zaman aşımı aynı çevrim kimliğinde doğrulanmadan kapalı çevrim onayı verilemez. M22 yanlış kabul göstergesinin tek başına sıfır olması yetersiz.
- [VETO] Tarihî C13 aktör kimliği, her 20 Hz karardaki eski jerk ve checkpoint seçiminin kökeni mevcut kayıtlarla geri getirilemiyor. Tarihî veriyi değiştirmek yerine yeni deney serisi gerekli. C13 ve C19 özgün RGB film şeritleri eksik.
- [METHOD] Kilitli ayrım değiştirilmedi. S/split_diagnostic.json etkin olmayan, yedi klibi dışlayan inceleme seçeneğidir. Test gruplarını korur. Yeni geliştirme protokolü ve bağımsız doğrulama olmadan eski checkpoint'lerle üstünlük savunulamaz.
- [REVIEW] 42 alt rolün kayıtları kapsam işaretidir. Her kaynak satırının elle incelendiği, her rol için ayrı sistematik literatür taraması, her PNG üzerinde her nokta, tüm harici vendor kodları, her modül anahtarı, 258 bölümlük yeni GPU koşumu, resmî 220 rota ve tüm T/G setinin sıfırdan tek komutla üretildiği iddia edilmiyor. Yeni canlı koşumlar önceki Astra oturumundandır. Bu devamda kayıtları yeniden işledim.
- [INFRA] Kök Git deposu değil. Aşağıda gerçek hata ve doğrulanmış ilk kopyaya karşı dosya bazlı git diff --no-index --stat yer alıyor. İkili dosyalar ve özeti olmayan girdiler için değişmezlik ispatı yok. Kaynak farkı önceki oturumu da içerir. S/before_resume.patch ile son fark arasındaki kaynak değişikliği yalnız E14 yorumudur. Doğrudan satır farkı ve mevcut test dosyaları ekte denetlenebilir.


### Dosya durumu ve değişiklik istatistiği

````text
$ git status --short
fatal: not a git repository (or any of the parent directories): .git
$ git diff --stat
warning: Not a git repository. Use --no-index to compare two paths outside a working tree
/tmp/astra-orig-td/pyproject.toml => pyproject.toml | 3 ++-
 1 file changed, 2 insertions(+), 1 deletion(-)
{/tmp/astra-orig-td/docs => docs}/INTEGRATION_STATUS.md | 14 ++++++++++++--
 1 file changed, 12 insertions(+), 2 deletions(-)
.../experiments => experiments}/carla_balance_all_methods.py            | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../carla_complete_c01_c24_and_c4.py               | 73 +++++++++++++++-------
 1 file changed, 49 insertions(+), 24 deletions(-)
.../carla_extended_campaign.py                     | 58 +++++++++++++---------
 1 file changed, 34 insertions(+), 24 deletions(-)
.../experiments => experiments}/carla_real_closed_loop.py           | 6 +++++-
 1 file changed, 5 insertions(+), 1 deletion(-)
.../experiments => experiments}/carla_refresh_criticals.py              | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../astra-orig-td/experiments => experiments}/download_models.py  | 8 ++++++--
 1 file changed, 6 insertions(+), 2 deletions(-)
.../experiments => experiments}/e11_t12_internvl2b.py          | 10 +++++++---
 1 file changed, 7 insertions(+), 3 deletions(-)
.../experiments => experiments}/e11_t12_qwendrive_vlm.py     | 12 +++++++-----
 1 file changed, 7 insertions(+), 5 deletions(-)
.../e12_real_runtime_profiles.py                   | 63 ++++++++++------------
 1 file changed, 29 insertions(+), 34 deletions(-)
.../experiments => experiments}/e14_real_data_iteration.py | 14 ++++++++++----
 1 file changed, 10 insertions(+), 4 deletions(-)
.../experiments => experiments}/e1_navsim_n1_egostatus.py      | 10 ++++++++--
 1 file changed, 8 insertions(+), 2 deletions(-)
.../e2_navsim_real_camera_qwen_drive.py               | 19 ++++++++++++-------
 1 file changed, 12 insertions(+), 7 deletions(-)
.../e2_navsim_real_camera_recogdrive.py                        | 10 +++++++---
 1 file changed, 7 insertions(+), 3 deletions(-)
.../e2_score_navsim_hetero_dual.py                   | 20 +++++++++++++++-----
 1 file changed, 15 insertions(+), 5 deletions(-)
.../experiments => experiments}/e2_score_navsim_real_camera.py    | 8 ++++++--
 1 file changed, 6 insertions(+), 2 deletions(-)
.../experiments => experiments}/e2_score_navsim_v2_parallel.py    | 8 ++++++--
 1 file changed, 6 insertions(+), 2 deletions(-)
.../e4_e5_real_navsim_semantics.py                 | 63 ++++++++++++++--------
 1 file changed, 41 insertions(+), 22 deletions(-)
.../e6_cvar_ppo_training.py                        | 31 +++++++++++++---------
 1 file changed, 19 insertions(+), 12 deletions(-)
.../e6_real_navsim_cvar_ppo.py                     | 86 ++++++++++++++--------
 1 file changed, 56 insertions(+), 30 deletions(-)
{/tmp/astra-orig-td/experiments => experiments}/e8_control_benchmark.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../faz0_lock_protocol.py                          | 23 +++++++++++++++-------
 1 file changed, 16 insertions(+), 7 deletions(-)
.../experiments => experiments}/g0_carla_live_eval.py        | 12 ++++++++----
 1 file changed, 8 insertions(+), 4 deletions(-)
.../experiments => experiments}/g0_navsim_multi_eval.py        | 10 +++++++---
 1 file changed, 7 insertions(+), 3 deletions(-)
.../experiments => experiments}/g0_navsim_render_tables_figs.py         | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../astra-orig-td/experiments => experiments}/g0_verify_checkpoints.py  | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../astra-orig-td/experiments => experiments}/g0_verify_qwen_drive.py | 4 ++--
 1 file changed, 2 insertions(+), 2 deletions(-)
{/tmp/astra-orig-td/experiments => experiments}/g2_proposer_eval.py | 4 ++--
 1 file changed, 2 insertions(+), 2 deletions(-)
.../experiments => experiments}/g2_recogdrive_b02_probe.py        | 8 ++++++--
 1 file changed, 6 insertions(+), 2 deletions(-)
.../experiments => experiments}/g2_render_proposer_figs.py            | 4 ++--
 1 file changed, 2 insertions(+), 2 deletions(-)
.../astra-orig-td/experiments => experiments}/g3_semantics_benchmark.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../g5_runtime_xai_benchmark.py                      | 20 ++++++++++----------
 1 file changed, 10 insertions(+), 10 deletions(-)
.../render_atlas_carla_and_master_pdf.py           | 33 +++++++++++-----------
 1 file changed, 17 insertions(+), 16 deletions(-)
.../render_atlas_core.py                           | 42 ++++++++++++----------
 1 file changed, 23 insertions(+), 19 deletions(-)
{/tmp/astra-orig-td/src => src}/taudrive/_acados_init.py | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
.../src => src}/taudrive/contracts/__init__.py     | 46 ++++++++++++++--------
 1 file changed, 30 insertions(+), 16 deletions(-)
.../src => src}/taudrive/contracts/env_config.py       | 18 ++++++++++++++----
 1 file changed, 14 insertions(+), 4 deletions(-)
{/tmp/astra-orig-td/src => src}/taudrive/semantics/teacher.py | 1 +
 1 file changed, 1 insertion(+)
.../workers => workers}/qwen_drive_carla_worker.py | 36 ++++++++++------------
 1 file changed, 16 insertions(+), 20 deletions(-)
{/tmp/astra-orig-td/workers => workers}/solver.py | 11 +++++------
 1 file changed, 5 insertions(+), 6 deletions(-)
.../workers => workers}/taudrive_carla_server.py   | 26 +++++++++-------------
 1 file changed, 10 insertions(+), 16 deletions(-)
42 files changed, 507 insertions, 321 deletions
````

### Başlangıç envanteri

````csv
path,bytes,lines,sha256
g0_navsim_reference_grid.json,9729,602,bcc5348f1108386f7d6231fa1041cab850f98849269339a3a41e5c854e39d81c
project.json,770,1,14e3326a7d30233b014f4c34db9cf9fad5618ee16d71708c28ac13822181934f
pyproject.toml,1066,48,517febe42e24cde36649ab618e54d4cb9c4533a4ba05724cbe1a9d31030efdd2
configs/environment.json,2192,30,22f4e838066bd968f0ef52b6cd0522c89935d76756b048552e1d15e9574474bf
configs/izleme.csv,35766,150,2adb05c8bd101955c2729036cab27acadc6ba3be15406c12c7218f6f034cbf2f
configs/modules.json,5672,1,29fb87f295c8e2d620d61b632e4d5e11dde83d951aad85b71ce3612aeb97f44f
configs/protocol.json,2702,1,f8eed4f8b5bf787e12be3b29a2852da4a678bc44fb1636628e200677a07799fb
configs/protocol_lock.json,776,35,65a0d34aa56efc0ef200930a608e9235611789d5ec5f8c754494e4502bca7977
configs/split_manifest.json,19435,604,c42264917104349b45217d83fe7bca963a4858b13bdec85833a311794f8d9ac5
configs/benchmark/benchmarks.json,672,25,34fee76275f3669519af30bde0aa039268f294a770a1820a79365c35ed9ba608
configs/experiment/defaults.json,488,21,0752764c42845efb941203f34cf02493f472e6b849947dc60ed23847523803aa
configs/model/models.json,1217,41,92b9f6781b6359ee56c0f61035dcf5f7775efa2e98f43ea266be31ad17f6d918
configs/profile/P0.json,750,16,5358afabdad32aeb591648f82d48226e19b83113b6e2e64b885a093dce8a5748
configs/profile/P1.json,718,16,52aaa00174e7a9ed424d28bfd1f85b6d7eacf3cecb3588848e870c7d696336f7
configs/profile/P2.json,727,16,c4686d3d7844490d9113b4e8406f36e8320d1c49d63f2124d243f05f4c33b235
configs/profile/P3.json,724,16,3b8e263947ab509719d120f2cf8a9325199bd1efc31c020f922ba44cada4236e
docs/INTEGRATION_STATUS.md,6301,68,e8ed23051889a052a4441499edac178259a4103adb7b3d7be25d919525ff0cbe
experiments/carla_balance_all_methods.py,6696,157,8527a930c511d3b118f2dc7e07c3e5ecddd0e228e6153309c7fe3690fa46d71c
experiments/carla_complete_c01_c24_and_c4.py,34489,750,71b39b3836fb2c4f05fb36461d1caa63799fbf3171e9297e8ff941ef1e6e1dd6
experiments/carla_extended_campaign.py,38132,863,1116ed5d316e9ba9cc6cd93c329f8d23993c62090d9e1e819bdb4c32a1be2868
experiments/carla_real_closed_loop.py,22291,546,086a08ea2d13cff6fc3ad5d0981db94bae65d8a9009a1e8a6a48c79563aa607e
experiments/carla_refresh_criticals.py,3698,103,b7191a84475b4157927fa9127ba2915860fd89a67c7d791acd82056038253309
experiments/download_models.py,4340,113,7ae408a8d940880fc931acc5aba5df3dc17c3459a74cd5b3a2448e792ea48f01
experiments/e11_t12_internvl2b.py,8552,208,4cda6a0994aca9c5b40ded8a82e12e1ea370ee049cef5246253933146d562447
experiments/e11_t12_qwendrive_vlm.py,10004,220,302877b285de16d5486fb760cf9d294e80a870fb4c2c443c79b5d2d149284eba
experiments/e12_real_runtime_profiles.py,13729,321,7ed232b7ae72d9a7640d418b18b3ee438535744d56b847d07aaad43423462ecd
experiments/e14_real_data_iteration.py,16360,355,12a00a4ab48725c99215eb28f9b933c9a515ea91a8eda8ba6a1657569392c4d8
experiments/e1_navsim_n1_egostatus.py,11925,274,1cded36a0ac69f71997ebf3ec75e0e4fc066288e53cf05a30aae17d7e4d77fe2
experiments/e2_navsim_real_camera_qwen_drive.py,9552,207,bca04554078fa05c8f9d4a1727854d76bda8775143271d804ada62b12bb4e83b
experiments/e2_navsim_real_camera_recogdrive.py,15071,316,eba3cb87e9f564ababb08abd1da87dd5517225f7ffbabe785d8ab7b0dee5c6ef
experiments/e2_score_navsim_hetero_dual.py,12787,266,af12b163451d8c1993cd86669776ce9e090b277d41ec24859525ce181f5a3cb6
experiments/e2_score_navsim_real_camera.py,12077,257,312603c8099b22f1c7e07e41909db322eeca49315049e2b4e377168ab3ca528a
experiments/e2_score_navsim_v2_parallel.py,9580,202,473446861a92fbc8ccbbd5d5008c3563b1ac357887f457e71d79dee5aa157082
experiments/e4_e5_real_navsim_semantics.py,29389,627,97dce8aed699c2ac9f890151ad997561be55d371b7f2fab781afcb68472fad58
experiments/e6_cvar_ppo_training.py,20514,436,65a2927a83af5ea7d0e7a21eb8f9297e3e49631c4f9a37285cfe774969db4d7a
experiments/e6_real_navsim_cvar_ppo.py,30013,635,77cd1c26cb943a9f4dd4601cea34108c788b8ab396b62da3c117f4b149e80fa7
experiments/e8_control_benchmark.py,20733,481,0700312a1ffa503aaac91ce714ff67d7554bf4bf2e4236b0ab02910eea023eae
experiments/faz0_lock_protocol.py,22036,396,1aa7e8397d9637dbdf8b931cadba8bc662ef3f8b464cc7e64167b0fcc9acc6c0
experiments/g0_carla_live_eval.py,8457,222,f75a94fd0663ce113c1965aae16e51db4eab97d0ee65003c1e53895fbc2573d9
experiments/g0_navsim_measure.py,5477,101,46a593f5ceff456ac379a8b953143ef69bee189d1fecebe11db1a8d9ff80878e
experiments/g0_navsim_multi_eval.py,9885,210,e16b0476a022eeb97fb28e2158040555e1c9e88f02a61de52f446fdd3d46385d
experiments/g0_navsim_render_tables_figs.py,9546,203,96f5de75e2ebd24313c271fbed6af72d5f755d167f5876a6161f8619d7aed9d5
experiments/g0_prepare.py,4964,95,f412959b6763910db34eae6134946f398f50f2b881e2580d58ab7ac0574ba86e
experiments/g0_verify_checkpoints.py,3822,92,04b4c6659413a67ec05d1a134f20202755c02c9178210817aedc0d4e46f830f2
experiments/g0_verify_qwen_drive.py,4294,113,7a59ab733f1ca55bd3289fee78d0e7060faef90e2d2a1c619a1dd879b36dc8a2
experiments/g2_proposer_eval.py,7961,199,ca7f4f7eab6990ed69750ce99314801c8629b9dbd11d925a715fed830b92e931
experiments/g2_recogdrive_b02_probe.py,6543,138,350e19c0011cf9cf3fdce7acc54d3a57029573a0fa0f2c8f6567850afef51ca7
experiments/g2_render_proposer_figs.py,4854,111,f3c3bc64b2960863795dbf478659a6e1fbedc319f1319441b1c6e7504263a468
experiments/g3_semantics_benchmark.py,15154,304,4f42ab1f61a839e920b672ff6caa50428d500760e03ef8c122e78968ec04b18d
experiments/g5_runtime_xai_benchmark.py,21038,455,7b12508f7c5229971e85d30f6860fb0b8f0f6c5f7854eca6225d8081bb29d57d
experiments/render_atlas_carla_and_master_pdf.py,41889,682,6fff7588c702dd03e456cce9afaede38895f982d0bed57c117195c7175817fe7
experiments/render_atlas_core.py,43246,790,1d0c2c189480a56e161b314243a4bed1e5b2dbc231f83f38e5bf7398de8b7050
experiments/repolish_saved_atlas_figs.py,14196,238,2d101b5f4949f7310f843b6975e7796478fe90e84d2a51764fc4939fef248872
experiments/run_carla_8towns_clean.sh,1749,55,98b4ef91f465980c8d1471e05c01da016d21a5da07a17d03587436921d253908
experiments/run_carla_balance.sh,1963,51,3475c51e8d62433697b81bb4b3d6c0a5d74443d08bb83c60cdaf4324d559a277
experiments/run_carla_c4_live.sh,2287,53,3da3a2661920c0ccaa8052ce4233609158ad582c8004f5de8a609d9898bc9aac
experiments/run_carla_complete_c01_c24.sh,2640,67,de2ac9957558c28687d2851926b5bc141aa5430e0a795ff1666b6e4eedda4046
experiments/run_carla_extended.sh,2520,74,c91c6eaef3fba3c8311a0d801ab0cd855b950fe31530f6ed3ec3797f7034899a
experiments/run_carla_refresh_criticals.sh,1622,43,34d9152d58ea8547ad319af527cb17b285424e9a6a49c3fc1de23efa96ae117d
experiments/run_carla_remaining5.sh,1621,49,2a7d967969c6bae162b9576b40252b6114c3733cacd0a8f43c7c503e47e3af6e
experiments/mpl/fontlist-v390.json,119986,4514,2d9f14a3012fbafd8ec5bdc792bf5b0d8874edd5ed35b5a5637abd55ba2e2e22
models/weights_manifest.json,73145,1734,81b1dbbf682c9ce7498ab7c5ebb0737e918b6559d24a1e5923232dcc99e29c1b
outputs/TAUDRIVE_Measured_Atlas.pdf,2272852,,
outputs/carla_extended_eval.json,1229289,45767,f62227b29b7b985dfdc6b175a715c4a6fefdc7fc758ea88c349379bd64d4c906
outputs/carla_live_full_eval.json,48383,1773,f0e5d0ad0741d2b8b3bd7dc2a1583f1bc96f3e1df46b8b41883997ff6c8d88a1
outputs/g0_bench_import_20261223T211622164423.json,2995,28,3ac4adcf59912a2cd3f31e1749eebebaffe71d02637ef1292f5c83bb2ea1c744
outputs/g0_checkpoints_probe.json,2561,77,2d294b6c8d6ca6269dc97154e5f905d1920d78cafd5a17f76381e4e60878dd40
outputs/g0_maps_20261223_210351_690901.json,2237,37,356a6c45dd809287e194a3da22f50f804580db5a9e4b1d8a9945c530aa85b3bf
outputs/g0_navsim_consistency.json,2120,111,ab588ea5538ddcd1801a04a03b1b32134074d749753f48f41fcc7ffcd1e67018
outputs/g0_prepare_01.json,10920,324,5e6c45727a52b690ce0bad25463b0214c1d8afc54c460d4db6d210373d4d0627
outputs/g0_prepare_02.json,16272,650,94c2a367b2a76a09142d02511cfefb09451299a71d930178eb5b31569e34e1be
outputs/g0_prepare_verified.json,16025,644,c9f0595170bac0a596f5b71303f6713ed910b844d24341ba6282f7061542879e
outputs/g0_qwen_drive_probe.json,1137,48,8bcc6e339797b687d6a3e3d5918eb75dcb1461fa194b2eedbc2ec8502048e6c7
outputs/g2_qwen_drive_proposer_eval.json,275051,19721,064ddd327f2ccf7c77de2d3b9658e8e6d9d1db8c2fde2c777a61ede49b935daf
outputs/g2_recogdrive_b02_probe.json,3153,93,3099868b6ed03242cd9dc9c0d941a3052f39ae1b05955875dd1eeea154decd5f
outputs/g7_reproducibility_check.json,943,50,2d06affc4c7377dc7e408add70e15ef460c4c3e9f64cadaaaf656d726fbde186
outputs/n1_egostatus_mlp.pt,299945,,
outputs/navsim_real_camera_qwen_drive_proposals.json,1294153,63496,d09aa3dd516b78df86c23d9000ad2ba82b486521b50e59167715d442cd02cac4
outputs/navsim_real_camera_recogdrive_proposals.json,387377,16128,9419c13b15392a908529eb3d4b1dfed2e253e2409198063ad1b71fa63114e4e8
outputs/t12_internvl2b_real.json,12644,375,3a6cb052a0f1ad8b7dd2bb52d181245517dc6318639ab9a261e43a828b7041bf
outputs/t12_qwendrive_vlm_real.json,11256,338,f9fece77184c1d565ff2cf12e3041144c5879b142c9710f5749ecccd4a7e03a0
outputs/_quarantine_prototype_drafts/figures/G07_qwen_drive_proposer.csv,2001,17,4f421e715f2e19dfe6c23e860215bdc572abba1f06325e9ca5a5f95eecbd1723
outputs/_quarantine_prototype_drafts/figures/G07_qwen_drive_proposer.pdf,72799,,
outputs/_quarantine_prototype_drafts/figures/G07_qwen_drive_proposer.png,730691,,
outputs/_quarantine_prototype_drafts/figures/G07_qwen_drive_proposer.svg,263960,9352,31d7365b404b7faaea820f5e93ad543508efd5f55a7fd3968a43d6fbd976bb4c
outputs/_quarantine_prototype_drafts/figures/G08_proposer_diversity_latency.csv,2001,17,4f421e715f2e19dfe6c23e860215bdc572abba1f06325e9ca5a5f95eecbd1723
outputs/_quarantine_prototype_drafts/figures/G08_proposer_diversity_latency.pdf,31860,,
outputs/_quarantine_prototype_drafts/figures/G08_proposer_diversity_latency.png,136187,,
outputs/_quarantine_prototype_drafts/figures/G08_proposer_diversity_latency.svg,87926,2846,a366c002be8c2d88e802741d26abd47c7eeab59e3bf0b3640fa4a7d0b2ee09d0
outputs/_quarantine_prototype_drafts/figures/G09.pdf,16599,,
outputs/_quarantine_prototype_drafts/figures/G09.png,176443,,
outputs/_quarantine_prototype_drafts/figures/G09.svg,44616,1413,7cf20499c0341e6c5d2a8a103a7414aee2285f715f015a6462ecf5f91d2db04f
outputs/_quarantine_prototype_drafts/figures/G10.pdf,27507,,
outputs/_quarantine_prototype_drafts/figures/G10.png,710321,,
outputs/_quarantine_prototype_drafts/figures/G10.svg,94513,3116,df4628b5628704b9a8158e6787c55bd85a53bbc08f68ffdec0b225facbed894d
outputs/_quarantine_prototype_drafts/figures/G12.pdf,21502,,
outputs/_quarantine_prototype_drafts/figures/G12.png,170316,,
outputs/_quarantine_prototype_drafts/figures/G12.svg,59891,1897,e4fbedef147b7b88a0cc47de91940b110d9627e2587551e85838fa5aa4c4d8fe
outputs/_quarantine_prototype_drafts/figures/G18.pdf,21989,,
outputs/_quarantine_prototype_drafts/figures/G18.png,205639,,
outputs/_quarantine_prototype_drafts/figures/G18.svg,71626,1850,e6d7b2f189359c75edb741a4afac73ceb6d1bd43ed4afe55bd66ea5660211bc6
outputs/_quarantine_prototype_drafts/figures/G23.pdf,19170,,
outputs/_quarantine_prototype_drafts/figures/G23.png,134415,,
outputs/_quarantine_prototype_drafts/figures/G23.svg,48989,1588,f5d2e253b123b2d6a18cfee3572bb33de4d2de29b417a10200c7e21a06964899
outputs/_quarantine_prototype_drafts/figures/G24.pdf,24422,,
outputs/_quarantine_prototype_drafts/figures/G24.png,176337,,
outputs/_quarantine_prototype_drafts/figures/G24.svg,68927,2332,2682c538f8b095dd707cd967df95fbaf4af7736b65d8c70d0e46fc8657b35fc3
outputs/_quarantine_prototype_drafts/figures/G26.pdf,17643,,
outputs/_quarantine_prototype_drafts/figures/G26.png,136172,,
outputs/_quarantine_prototype_drafts/figures/G26.svg,43624,1451,a08a0705d2d2584a483f58bdb2cdc713b67bd8b80250a02367c808e85fe085e3
outputs/_quarantine_prototype_drafts/figures/G29.pdf,19243,,
outputs/_quarantine_prototype_drafts/figures/G29.png,108281,,
outputs/_quarantine_prototype_drafts/figures/G29.svg,44776,1488,930a756cf798818760cf5473ad9cea0286e346dcf6cd594bf6bcbfd3db95f321
outputs/_quarantine_prototype_drafts/figures/G30.pdf,15903,,
outputs/_quarantine_prototype_drafts/figures/G30.png,92504,,
outputs/_quarantine_prototype_drafts/figures/G30.svg,43438,1547,196bb83981a542452627f0ee07eb6ef36ef407fd7c9eba83ba0ec628ca6a12be
outputs/_quarantine_prototype_drafts/tables/T07_semantics_selection.csv,345,4,5b7ca4ae98e5e2eab2bd2ed88424e4ff694ca35ea91e8aa4ae581b538c63dc1b
outputs/_quarantine_prototype_drafts/tables/T08_risk.csv,413,5,6b79cb5e60eeae87dee57bc1a2af6970d58bfb79ab4b0b309502158d9ff9791f
outputs/_quarantine_prototype_drafts/tables/T11_compute_cost.csv,375,5,020d7f44d6572c73dba7e0f516a507ea901ec2a4a9b7d0edde6a3f15b1ba88ae
outputs/_quarantine_prototype_drafts/tables/T12_vlm_comparison.csv,360,4,46bda781aebe163b764d48e7b578730592b50c0b0b1f793837e52a4ce7c12623
outputs/c4_live_camera/Town01_C01_UrbanRoute_step024_3cam.png,262538,,
outputs/c4_live_camera/Town02_C01_UrbanRoute_step024_3cam.png,216157,,
outputs/c4_live_camera/Town04_C01_UrbanRoute_step024_3cam.png,261207,,
outputs/c4_live_camera/Town04_C04_LeadBrake_25m_step024_3cam.png,261698,,
outputs/c4_live_camera/Town04_C08_OccludedPed_step024_3cam.png,262024,,
outputs/c4_live_camera/Town05_C01_UrbanRoute_step024_3cam.png,218311,,
outputs/c4_live_camera/Town07_C24_UnseenTown_step024_3cam.png,263914,,
outputs/carla_complete_logs/bridge.log,53454,1373,d5a160734d576f133455727bb2288a9ff6584fc532b38d254938cdf4b0eb5202
outputs/carla_complete_logs/bridge_c4.log,4302,111,dcad643cd51122f22a465af8ec9b631c441647ece81591c8e464f3cf51a7cd5e
outputs/carla_complete_logs/carla.log,216,1,05b8908d3b4c72ea65fa40326b243d00baa0c490ebdf36aadc76f64a505eb455
outputs/carla_complete_logs/carla_c01_c24_town04.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c13_town03.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_Town01.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_Town02.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_Town04.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_Town05.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_Town07.log,106,4,474ceec1b66b27da610cb86de617f714febc093494ff8a92a4af43861e658da7
outputs/carla_complete_logs/carla_c4_live.log,374,9,1289dce9f942c45a005caac7f0bc6efbf0f2587d95da60e707977551e95b8cd7
outputs/carla_complete_logs/qwen_c4.log,431,4,a931504432dd3cc4c7347f8edc0024739517580b2a313171e906ffc9b6a9085f
outputs/carla_complete_logs/qwen_worker.log,520,4,e86915c36114d52a16861c9c89740e8f5c1ad019a10cabebffee8e66f4e259e2
outputs/carla_g17_frames/C8_tauDRIVE_Full_step020.png,346630,,
outputs/carla_g17_frames/C8_tauDRIVE_Full_step042.png,350074,,
outputs/carla_g17_frames/C8_tauDRIVE_Full_step065.png,341986,,
outputs/carla_g17_frames/C8_tauDRIVE_Full_step095.png,340165,,
outputs/carla_tables/E18_decisions.csv,299093,2924,e2a3b40dbbb0be580294f30c579c3e4789e29995f400d1adb94f351c58bad576
outputs/carla_tables/E18_runs.csv,60441,259,404cfa881b71308e72dfc73c3fdf91c3d6e30968cb8e3cb47a5d4a3f2eafaa8b
outputs/carla_tables/episodes.csv,55824,259,d7d5bea7e0afc1122825ebc7f0ef721389e2d23018feba845c65df1445357d1d
outputs/checkpoints/m05_autoe2e_navsim.pt,9783973,,
outputs/checkpoints/m11_cvar_ppo_navsim.pt,824879,,
outputs/figures/G01.pdf,28656,,
outputs/figures/G01.png,267540,,
outputs/figures/G01.svg,13265,315,fc611e3b434db8ed14188cd156b46b610e9af05e88f9d31f8ac8120bb3d5b66e
outputs/figures/G02.csv,392,10,7175a7c9c69188210967bf44835b70e0cb38a221e691a82af1ae764eeb8732a2
outputs/figures/G02.pdf,25002,,
outputs/figures/G02.png,307158,,
outputs/figures/G02.svg,27589,678,bafede3c3156cb2ac21de54c8d7cd8d8fee80595ea22a80560f212af56bab88d
outputs/figures/G02_coverage.csv,402,10,ce01adf06b6280a391c8e3d8170331817c38141efec3632417d10c584ec9a086
outputs/figures/G03.csv,1310,12,a8aee0cf8df984c6a0257ac5f8ecc6719fbb966c246109230f8bf1e901c92eb4
outputs/figures/G03.pdf,27343,,
outputs/figures/G03.png,246758,,
outputs/figures/G03.svg,23288,576,7a563e01ae2854aaf7a91ddbb7f8bd4a4dc5f6d530deeb48f4e94c0e7f994f92
outputs/figures/G04.csv,907,8,05bec20b4283e01b741ced799b146d9886eba2a16708486600199aef9e198538
outputs/figures/G04.pdf,55023,,
outputs/figures/G04.png,370339,,
outputs/figures/G04.svg,42362,437,6f1b053e0803c0bab974e4b93acc40551c94a6f11d2afa310fbcea7e354a42cf
outputs/figures/G05.csv,999,25,f562fdb833d2bd5b4db8279e21c0f73bd5cbf7bdd9b6e31df1a3f486002c2b2d
outputs/figures/G05.pdf,30487,,
outputs/figures/G05.png,428974,,
outputs/figures/G05.svg,35196,791,4ff6a5b9983698ced41182ae04658380861a6837475914f6eddc3832563bd0e2
outputs/figures/G06.csv,2787,34,2acccc0eeddf6abb898e7cfb52eff3df038e4e4520d16df32ff1e92843e8d4c1
outputs/figures/G06.pdf,26487,,
outputs/figures/G06.png,236320,,
outputs/figures/G06.svg,29238,653,bf3feba11b4c2019e70850141378222ca271916289faf5e3915b1ddae1b8649a
outputs/figures/G07.csv,230,8,053dcce2c3536ec74d67ef374a4df556744384f746188312ec5c5ca1225b1653
outputs/figures/G07.pdf,28488,,
outputs/figures/G07.png,306924,,
outputs/figures/G07.svg,25749,609,12343af36f6c5ee7adce0e8e9bfca18cfc70d5271d7826aeaf0e28bf9f763c20
outputs/figures/G08.csv,4157,63,77089d33687b5f5611f5eecdf9c895e1608693fdc3bc22e4f041ae72aabe0630
outputs/figures/G08.pdf,29035,,
outputs/figures/G08.png,303466,,
outputs/figures/G08.svg,42812,568,754cb272cc5778901ba6fd0c8f41a8ea0b9fbcac3c09296b79307f05636eafd0
outputs/figures/G09.csv,1244,18,74b94b598e59ee470880746f2fe57d36ee3e2ccef3a3a4c6356071687f72553a
outputs/figures/G09.pdf,25305,,
outputs/figures/G09.png,288853,,
outputs/figures/G09.svg,16622,375,3415d34f26f5a20f2b489b0480ffd08a0789a1365faf9e2fe79585d9c741ea8e
outputs/figures/G10.csv,13852,337,a9748510a04e2ed6a27a87935e1f9c4fdddb069a159e09690cfca55ba4e3d083
outputs/figures/G10.pdf,29828,,
outputs/figures/G10.png,833104,,
outputs/figures/G10.svg,45473,1350,989a79cedcd45ea480e2464d2cad04dd0e424b705d4dacafac82ee5c6c91f6d3
outputs/figures/G11.csv,40433,126,3b185fbd9c8c9fa0acbad64429a3b8b133d2355ba34a830baa640e28b9560d4f
outputs/figures/G11.pdf,31981,,
outputs/figures/G11.png,326851,,
outputs/figures/G11.svg,53769,986,afbc22fea60047b2fe9e93fee3f82300a251e45258b2305131d4abafff053cbe
outputs/figures/G12.csv,372,13,7f7f4d8a26c3be287d1eef42e13e2b2c4bb811c35a1d506f6133f6978e904d74
outputs/figures/G12.pdf,31478,,
outputs/figures/G12.png,303753,,
outputs/figures/G12.svg,21147,468,778d260896418c98d3cd96f19a45972db2a194a9a2ac5ddd7c8ca893d9c29312
outputs/figures/G13.csv,8756,51,0bf5d23ee988dcfdeeec47e34248addcbd7e735303a12f4089aec74462b114cc
outputs/figures/G13.pdf,24078,,
outputs/figures/G13.png,281047,,
outputs/figures/G13.svg,22793,600,81e63a0efe671f2dadd413a71326b26f14364139c44234b2e21d8dfb7b4c46b3
outputs/figures/G14.csv,19287,101,85a37223b9612c6fe6e00d8d55986c7e4712f98c6cd31a653ed9f56ad780fc78
outputs/figures/G14.pdf,24968,,
outputs/figures/G14.png,322645,,
outputs/figures/G14.svg,24367,656,86ebba822c9c67810c3cdfe5fddbe64cea6c39ae4ab56536dd90953d3deefba0
outputs/figures/G15.csv,8098,51,b3ff42eae5e0b93a2624c5985f8fd6d5d8bff720abac30a8159f254150c5277a
outputs/figures/G15.pdf,25846,,
outputs/figures/G15.png,271465,,
outputs/figures/G15.svg,26390,684,dfed8f0832c21d49b967796531fe9c54f80ce04216999389c3e0eee1c5c35614
outputs/figures/G16.csv,59814,961,2faa7c5d4e869f239fbda6d29bfda4c7817a26d8cc5bc99bb6b0c82d787931af
outputs/figures/G16.pdf,38385,,
outputs/figures/G16.png,393248,,
outputs/figures/G16.svg,71348,2024,7535ad6e2e64bccfacf782c28fe4aa1b8f84b5c332e71afa0cbd385c38b911fd
outputs/figures/G17.csv,898,5,700abd739703b6c031647969a6bca37bff769f1a7624c20706dc2019fd509ddb
outputs/figures/G17.pdf,1105099,,
outputs/figures/G17.png,1516903,,
outputs/figures/G17.svg,1657991,997,2ef4fc5a3fecbce2d76f95de6540e12af430900a68881ce617ba47ebece6ff2e
outputs/figures/G18.csv,665,26,7ee2026bca7955df4d5b8b84a9057c2b8e927842205eba4faa92708b5821c02a
outputs/figures/G18.pdf,29256,,
outputs/figures/G18.png,291870,,
outputs/figures/G18.svg,33778,294,74b461b93807fb741abed755dba781f669326fbb7924b56ee75b48b33e86a513
outputs/figures/G19.csv,221,5,4a15b140a09473f48a308108e0dd975ac18f6fc80e28565b10821c785f96238d
outputs/figures/G19.pdf,24483,,
outputs/figures/G19.png,212567,,
outputs/figures/G19.svg,23089,537,f34a0d76c9c33cd879bdb8cf21345d1c46845310406263c9878effa1a0cdcc3f
outputs/figures/G19_e7_residual.csv,226,5,79dc39a8eae5cc91d23c9d8d0db36de28eddadf33248acff704d91b903387d27
outputs/figures/G20.csv,280,8,6921e8564a08eeab5ce88a2cd3106c6aedf5b01e899e5286bf709e39673e6502
outputs/figures/G20.pdf,27098,,
outputs/figures/G20.png,297104,,
outputs/figures/G20.svg,30795,710,eebfc625b5761a38e1708115e4276e2e4fd92b6f27fdd4da398933a3a76b45a1
outputs/figures/G20_age.csv,288,8,54fe05277feae90ddfd81f9d663d0827307a59887f2007ed64fadbb4ad181d22
outputs/figures/G21.csv,576,17,8455713e7ec6f6b3fa22b4d38aebca30637aeb0ac6128eb5dfdb44188cd7553a
outputs/figures/G21.pdf,28628,,
outputs/figures/G21.png,197313,,
outputs/figures/G21.svg,25614,216,133e2a7fa838628616e2a7e6a7f0aa2f9650beae769b73c6c120a0d124670699
outputs/figures/G22.csv,280,8,516f4ac565244dffe00e18855d79279b7f38b4bb121bee66ca85682e25d1d9aa
outputs/figures/G22.pdf,24092,,
outputs/figures/G22.png,219217,,
outputs/figures/G22.svg,15118,367,f31404159aaaa8005d22d7b4898f09f33932167a888881c5803e6e91ef0d451b
outputs/figures/G22_faults.csv,288,8,80b1a39d3aa3902883ab7727e7911fb33f10426fc09eb87cacca69592d5a794d
outputs/figures/G23.csv,626,5,3cb1b63c4a6a050cb43bc9da7eadacd613bc009f87691eb868caadb5028b19c3
outputs/figures/G23.pdf,27070,,
outputs/figures/G23.png,293774,,
outputs/figures/G23.svg,20752,513,8a5aa465aa076f9b87b466df4b6604ed3b4b0a263e73fecc91c94715fcd0e297
outputs/figures/G24.csv,35134,1438,4335d62043b01840a8e72ca1c3dc3007d984e05f69cd1b5bf8ffdc90300641fe
outputs/figures/G24.pdf,31964,,
outputs/figures/G24.png,269648,,
outputs/figures/G24.svg,42634,1418,6c2429daf26d0885edfc1f9fd72967f10342c5336f884117e126a69fa76420fd
outputs/figures/G25.csv,250,5,0dd5a355502b93e505f760c6a2c0a6e4b404b1b3adae985422bf8ab637ef2b08
outputs/figures/G25.pdf,26421,,
outputs/figures/G25.png,256217,,
outputs/figures/G25.svg,21751,514,c92aa3d9abd04ea465c4fe8630b6b63d923118adf3c1a18c343fb7c1031e674a
outputs/figures/G26.csv,148,6,61b705c40015298de7831e4e24466f5a4cd7fc67103bdcbee98fd69a9101a6fd
outputs/figures/G26.pdf,26123,,
outputs/figures/G26.png,255491,,
outputs/figures/G26.svg,17609,392,aec29954666487d72668d0cf617082762d7009722339b515b91a62e1df3fe01e
outputs/figures/G27.csv,1841,37,7b3de2ed1937f446582b30b4d68b2189cb70041b5c7cfce259d1c90c82e96a2d
outputs/figures/G27.pdf,27139,,
outputs/figures/G27.png,504181,,
outputs/figures/G27.svg,30096,692,31ac68822a564c1370f331e3245ef769b4c207e890c6499feba4066505f99aa3
outputs/figures/G29.csv,228,4,7850a1e16a7ee075fc65da0ee0f13e39530f128fe4f4aca3e54a0df089e3f0c5
outputs/figures/G29.pdf,25365,,
outputs/figures/G29.png,211063,,
outputs/figures/G29.svg,13878,316,afa38bfa3f4d861528bd85675b89d93bdb89f6285cbceb5630b0baad0948ab65
outputs/figures/G30.csv,626,5,3cb1b63c4a6a050cb43bc9da7eadacd613bc009f87691eb868caadb5028b19c3
outputs/figures/G30.pdf,25833,,
outputs/figures/G30.png,269545,,
outputs/figures/G30.svg,15290,398,2009d534f30692e3fc347222b91da6cc0eec38894042c11a11e72560c0155fe3
outputs/figures/G31.csv,200,6,17b4ae91905ad53c6592a2bd081f2a760782458d37e37b6fd076cd32f0dd206d
outputs/figures/G31.pdf,27419,,
outputs/figures/G31.png,257690,,
outputs/figures/G31.svg,12830,307,034304b6d3e483fe74dcfc03c4c3cc55f3a570607cffb9887ad1d809b212704a
outputs/figures/G34.csv,128,4,53ae72876d74ce59a40de33ca6e5c12437149a454fbdb9f6d9da7a131eeab331
outputs/figures/G34.pdf,25407,,
outputs/figures/G34.png,224120,,
outputs/figures/G34.svg,10648,255,fba52d7c57dc9a04105cb54793cb1753abf452d7ee6eac33425482371191324b
outputs/figures/G35.csv,237,6,11c0e5a7d09abbf1fa451921fbed617b6a28e7c28666fc4d258ccead1038dc86
outputs/figures/G35.pdf,24914,,
outputs/figures/G35.png,231254,,
outputs/figures/G35.svg,14645,352,8e214ac0c1c8384fe9520a349415c61b803a73fb5942eadae0163885963b4879
outputs/figures/G36.csv,142,6,610493d49cef7526820806060a5af8482058a2e3c80d8295f34760b69d71bfde
outputs/figures/G36.pdf,24283,,
outputs/figures/G36.png,177643,,
outputs/figures/G36.svg,12534,306,427365819f93a1e8fe56d6a93f6623f7b96ae11cbb478a5f055b50f528973570
outputs/figures/G37.csv,230,6,5ba71c271e6015b077320b50015759ec0ef612c37557822c1110a1d62c9cc95e
outputs/figures/G37.pdf,26427,,
outputs/figures/G37.png,254322,,
outputs/figures/G37.svg,34498,837,9a85a67e2f1d060c559a8a9e3068bc7cec7c2d1f22570e338c1e64bd80c9036f
outputs/figures/G38.csv,1403,28,9f7b6e604cd62627574e11871fe329649877ec65ea924c2e96fd33c9170872db
outputs/figures/G38.pdf,27813,,
outputs/figures/G38.png,230660,,
outputs/figures/G38.svg,30790,868,f6edfbeb7a3686cd89a934185c591ac292c305160fabf16f7ef7e37a271b612b
outputs/figures/G39.csv,732,21,d711ca048cbd3326a0a3771896bc477f562322f87ca59d7c0b70caa6890bf319
outputs/figures/G39.pdf,28376,,
outputs/figures/G39.png,211783,,
outputs/figures/G39.svg,27302,238,848a995237c6fb7e215a3c363da3951420a5640955d1fea4c90037a3bc0990db
outputs/figures/G40.csv,219,6,8e68b2dd7d3ac35ea2fef155c7982e087a2141ccf288e02644c67f8a913f4824
outputs/figures/G40.pdf,26524,,
outputs/figures/G40.png,247629,,
outputs/figures/G40.svg,14018,374,b867e2d44a935be559b23e1a675cf592db9875bdc2e4fb33e8277a9483a1abde
outputs/figures/G41.csv,196,6,daab7a7185acd99f65514599b7e2d38d29ddfaa1164bf64f12d6d0050158cce7
outputs/figures/G41.pdf,27088,,
outputs/figures/G41.png,205461,,
outputs/figures/G41.svg,19378,445,5bbc2a244ff9fd636965da718fe2c4295215da2a81482df02b64bbafd359cf38
outputs/figures/G42.csv,505,11,bb0cad931bdde8f6ea5b6fbb96144415b65d93493cb96850775b7c1a769255f9
outputs/figures/G42.pdf,26347,,
outputs/figures/G42.png,225403,,
outputs/figures/G42.svg,12581,344,b80ef80ee8c6e5a1143a922f6bed7510a2c7a6ef28a73ded106eba917e8c77d4
outputs/figures/G43.csv,300,6,aa20fa0cbb1af28efce528272f8f2dffb16de792488640731f9fe6c499661e6c
outputs/figures/G43.pdf,25654,,
outputs/figures/G43.png,238715,,
outputs/figures/G43.svg,17882,488,745549b051c26cc8b6e80244d764aecad95651368d0c8021991c2550787dd2cc
outputs/figures/G44.csv,229,5,4d346fc7b1ee573384c46e9793701800015b9ab6785d7bc997de95b066903b4c
outputs/figures/G44.pdf,26156,,
outputs/figures/G44.png,203954,,
outputs/figures/G44.svg,12038,285,ab06957bd4612b731b4bf9e3d008cea06133c15857899bd29d5102f6f3f97b9e
outputs/figures/G45.csv,4548,109,f28eb66e0e513cb2d047d937a4dd0f23bd0e105812c1db9d550fb00770e362d4
outputs/figures/G45.pdf,54339,,
outputs/figures/G45.png,582997,,
outputs/figures/G45.svg,72633,722,3bfa6c0b5db345faebf21affa02fbdd3e1ce0d06548ed0c588f0c4a8b1d32da5
outputs/g0_measure_navsim_v1.1/b214f8e744075e96_20261223T210500478409.json,6235,75,94ceb24ca25c2acf8bd1abec15370d9758bba892b0313477a7a465c9846266ea
outputs/g0_measure_navsim_v1.1/b214f8e744075e96_20261225T072941412281.json,4923,129,24d1480ca71c0229eecaaca81d828243f6a04cfb4462bc854655f6598110e915
outputs/g0_measure_navsim_v1.1/metric_cache/2021.05.12.22.00.38_veh-35_01008_01518/unknown/b214f8e744075e96/metric_cache.pkl,428732,,
outputs/g0_measure_navsim_v2.1.2/b214f8e744075e96_20261223T210500484314.json,7715,112,c485a326fe889507ec2695228237b37e9576748625bcb9c7acf0613f4a648ed4
outputs/g0_measure_navsim_v2.1.2/b214f8e744075e96_20261225T072950997265.json,6814,186,27c19205ee833b52f1b9633efce2b8a81cc15f2c3d4446a17c1d2768d64e9739
outputs/g0_measure_navsim_v2.1.2/metric_cache/2021.05.12.22.00.38_veh-35_01008_01518/unknown/b214f8e744075e96/metric_cache.pkl,506604,,
outputs/ilk_deney_verified/birlikte/G16.csv,19809,237,dc9127036fd7c309b0d176d5cbbf89aaa3a78cab9dd8dd1c1de2bf0684d5c043
outputs/ilk_deney_verified/birlikte/aday.csv,140,7,3843841451d990a79af8bef4fa431eb9a568b1da1078cea75fc82dc17db00ecb
outputs/ilk_deney_verified/birlikte/ham.csv,4210,180,8fbc451da132e382661ba2e770a407fd376804d0bc21a7670e98192b937d76b6
outputs/ilk_deney_verified/birlikte/karar.csv,94,2,97c9d7a0520c93feb95831fda4396d05398defeea3c7ab779f554122e02e3ba9
outputs/ilk_deney_verified/birlikte/poz.csv,6600,241,5d43d8d74cb91b3838fb543f1a3d2278ff3f2e740866fa0eacc8834f445a17d4
outputs/ilk_deney_verified/gec/G16.csv,20219,242,e5a3635d10fdd0d2ceeeb0b84c054266ad37776033b1c56e181e3cbad474f1b0
outputs/ilk_deney_verified/gec/aday.csv,140,7,732a7e84e8ae5f648a7a741fdc7f4001ffe49349d4ad8d88c3442a1e889aaac5
outputs/ilk_deney_verified/gec/ham.csv,4228,181,021d6a2276421d42178ff3971d95eb4378f0c4f831aa29f3f9ab2df62f743b33
outputs/ilk_deney_verified/gec/karar.csv,94,2,3549df4b19ea04996b68d8b53ac72692406ffafc5837503fdc681325d461c22e
outputs/ilk_deney_verified/gec/poz.csv,6665,241,3fabc67dbe9b9da0c22b771fb613c3863aff25468b4231a74ab01ab952f6007b
outputs/ilk_deney_verified/kisa/G16.csv,19809,237,dc9127036fd7c309b0d176d5cbbf89aaa3a78cab9dd8dd1c1de2bf0684d5c043
outputs/ilk_deney_verified/kisa/G16.pdf,18793,,
outputs/ilk_deney_verified/kisa/G16.png,158657,,
outputs/ilk_deney_verified/kisa/G16.svg,70043,1775,25ad70cf1196fefbe825c5b18af108d48d3e37a156b8af2113041b494fe836b4
outputs/ilk_deney_verified/kisa/aday.csv,140,7,3843841451d990a79af8bef4fa431eb9a568b1da1078cea75fc82dc17db00ecb
outputs/ilk_deney_verified/kisa/ham.csv,4210,180,8fbc451da132e382661ba2e770a407fd376804d0bc21a7670e98192b937d76b6
outputs/ilk_deney_verified/kisa/karar.csv,87,2,e8006c4f1d7e7933b69bc94b0a2e605cf5d69a084d30c47eb56f8762792a8312
outputs/ilk_deney_verified/kisa/poz.csv,6600,241,5d43d8d74cb91b3838fb543f1a3d2278ff3f2e740866fa0eacc8834f445a17d4
outputs/ilk_deney_verified/temel/G16.csv,20219,242,e5a3635d10fdd0d2ceeeb0b84c054266ad37776033b1c56e181e3cbad474f1b0
outputs/ilk_deney_verified/temel/G16.pdf,18831,,
outputs/ilk_deney_verified/temel/G16.png,160399,,
outputs/ilk_deney_verified/temel/G16.svg,70824,1785,8a48171d29e7f49dba0585470552daa641112cba76f5eba11df8374fca118e48
outputs/ilk_deney_verified/temel/aday.csv,140,7,732a7e84e8ae5f648a7a741fdc7f4001ffe49349d4ad8d88c3442a1e889aaac5
outputs/ilk_deney_verified/temel/ham.csv,4228,181,021d6a2276421d42178ff3971d95eb4378f0c4f831aa29f3f9ab2df62f743b33
outputs/ilk_deney_verified/temel/karar.csv,87,2,e6deb0ce04d6a46a5b8c3f75572e94671c5d6dfdd8400f85c261e341da2b74b5
outputs/ilk_deney_verified/temel/poz.csv,6665,241,3fabc67dbe9b9da0c22b771fb613c3863aff25468b4231a74ab01ab952f6007b
outputs/navsim_hetero_dual_navsim_v1.1/results.json,249693,8955,a7b76bc6ce0ee7bf962241ee1f9b97e2ec1dfd2b380f0955f24d6083713ede39
outputs/navsim_hetero_dual_navsim_v2.1.2/results.json,296998,10071,df91f67196926e7d969f23cdb54d7940bafaf9ee481e9a48a1d29b0580a03a37
outputs/navsim_multi_navsim_v1.1/results.json,44631,1502,014cb99f387bc49fa5a679d55ee6cbe46637336bb788e38ef42f82717229b4ae
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.12.22.00.38_veh-35_01008_01518/unknown/b214f8e744075e96/metric_cache.pkl,428724,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.12.22.28.35_veh-35_00620_01164/unknown/000afad751a95adb/metric_cache.pkl,560608,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.12.23.36.44_veh-35_00152_00504/unknown/47f300be059c5734/metric_cache.pkl,384544,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.12.23.36.44_veh-35_01133_01535/unknown/0920187661745605/metric_cache.pkl,392792,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.12.23.36.44_veh-35_02035_02387/unknown/68dda03f5db252d3/metric_cache.pkl,627968,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.05.25.14.16.10_veh-35_01690_02183/unknown/a9f16cb917ea5768/metric_cache.pkl,706376,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.03.12.02.06_veh-35_00233_00609/unknown/218eaff976ba56bb/metric_cache.pkl,333904,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.03.13.55.17_veh-35_00073_00426/unknown/d7056b0bf5435640/metric_cache.pkl,411616,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.07.12.54.00_veh-35_01843_02314/unknown/d5038031788a5b94/metric_cache.pkl,494576,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.07.18.53.26_veh-26_00005_00427/unknown/e6171decbf2d5f07/metric_cache.pkl,742276,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.08.12.54.54_veh-26_04262_04732/unknown/3f7f0d53b2f3598c/metric_cache.pkl,338792,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.08.14.35.24_veh-26_02555_03004/unknown/4f5596aa65515841/metric_cache.pkl,446980,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.08.16.31.33_veh-38_01589_02072/unknown/4e5a8f5cdfa55600/metric_cache.pkl,311028,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.11.54.15_veh-12_04366_04810/unknown/257733ae4d565371/metric_cache.pkl,474776,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.12.39.51_veh-26_01943_02303/unknown/6f2b6de8c128596c/metric_cache.pkl,528692,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.12.39.51_veh-26_05620_06003/unknown/89323587403a59e6/metric_cache.pkl,792256,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.14.03.17_veh-12_02584_02970/unknown/7f9c25b701115f66/metric_cache.pkl,400056,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.14.58.55_veh-35_01095_01484/unknown/956de486251c54d5/metric_cache.pkl,369768,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.14.58.55_veh-35_01894_02311/unknown/c82e3ccb51965d6a/metric_cache.pkl,330496,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.17.23.18_veh-38_00773_01140/unknown/46008e65949e5343/metric_cache.pkl,526932,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.17.23.18_veh-38_02526_03027/unknown/9fd0bccf54215014/metric_cache.pkl,291108,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.09.17.37.09_veh-12_00404_00864/unknown/7e4cf06f72045994/metric_cache.pkl,317256,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.16.32.09_veh-35_05038_05402/unknown/0e4087b9e7495da6/metric_cache.pkl,663492,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.16.48.02_veh-12_04057_04438/unknown/66677a2ed2f155c7/metric_cache.pkl,250484,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.16.48.02_veh-12_04978_05337/unknown/d9f43ba8df8151cb/metric_cache.pkl,590432,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.17.26.26_veh-38_04544_04920/unknown/725f43e99e68524b/metric_cache.pkl,628256,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.18.33.41_veh-35_03901_04264/unknown/0ac8e7379a575bb6/metric_cache.pkl,519748,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.18.42.45_veh-12_03445_03902/unknown/98d3fed8b0a15172/metric_cache.pkl,418244,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.14.19.22.11_veh-38_01480_01860/unknown/ea582d733c455f3a/metric_cache.pkl,398568,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.23.15.56.12_veh-16_00839_01285/unknown/88852be81512532d/metric_cache.pkl,463356,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.23.16.54.19_veh-35_00808_01256/unknown/25b870ba71555577/metric_cache.pkl,350788,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.23.17.31.36_veh-16_00016_00377/unknown/6339f2317047535d/metric_cache.pkl,332368,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.28.15.02.02_veh-38_02398_02848/unknown/c66d30a7588a5dd8/metric_cache.pkl,588596,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.28.16.29.11_veh-38_01415_01821/unknown/1906410e9fea5257/metric_cache.pkl,476268,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.28.16.29.11_veh-38_03263_03766/unknown/7cdcc814be255d9f/metric_cache.pkl,493308,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.06.28.16.57.59_veh-26_00016_00484/unknown/a8c385a65b8b55fb/metric_cache.pkl,385016,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.09.17.06.37_veh-35_00258_00748/unknown/f7dd8d168f355172/metric_cache.pkl,345488,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.09.20.59.12_veh-38_01208_01692/unknown/beeec45ff0525209/metric_cache.pkl,598240,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.00.51.05_veh-17_01352_01901/unknown/b2b559fa62ae5fc6/metric_cache.pkl,488132,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.18.06.21_veh-38_03231_03712/unknown/938bd7c6424f5d35/metric_cache.pkl,726260,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.18.06.21_veh-38_04471_04922/unknown/532dde90dde9579d/metric_cache.pkl,370220,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.18.06.21_veh-38_04933_05307/unknown/eccbfbbadd645dd7/metric_cache.pkl,904420,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.18.19.22_veh-35_00440_00858/unknown/04c0b35ab71654df/metric_cache.pkl,584364,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.20.45.29_veh-35_00600_01084/unknown/288a10825dbd57ec/metric_cache.pkl,590360,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.16.20.45.29_veh-35_01095_01486/unknown/c4e9bb51cc205be5/metric_cache.pkl,537664,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.24.20.37.45_veh-17_00015_00375/unknown/5ee3295e24b257b8/metric_cache.pkl,407116,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.07.24.23.50.16_veh-17_01696_02071/unknown/1398a6b6e38c5df1/metric_cache.pkl,493504,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.08.09.17.55.59_veh-28_00021_00307/unknown/e0d8d14e517f5491/metric_cache.pkl,161664,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.08.17.16.57.11_veh-08_01200_01636/unknown/7e2975b326a55b82/metric_cache.pkl,167912,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.08.17.17.17.01_veh-45_02314_02798/unknown/7b2d768bf14b5767/metric_cache.pkl,158924,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.08.17.18.54.02_veh-45_00665_01065/unknown/a3e2bedf732b5cc6/metric_cache.pkl,207364,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.08.30.14.54.34_veh-40_00439_00835/unknown/2b18807eb18b5b7a/metric_cache.pkl,232504,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.09.16.15.12.03_veh-42_01037_01434/unknown/70ee383e3b335c16/metric_cache.pkl,150272,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.01.19.16.42_veh-28_02011_02410/unknown/5fac4f8c23b0547c/metric_cache.pkl,379016,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.01.19.16.42_veh-28_03307_03808/unknown/a96b948a81445305/metric_cache.pkl,236232,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.05.07.10.04_veh-52_01442_01802/unknown/8bc34517e08758ff/metric_cache.pkl,146100,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.06.07.26.10_veh-52_00006_00398/unknown/7888ad803a0757cc/metric_cache.pkl,186788,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.06.17.43.07_veh-28_00508_00877/unknown/36dd0d0bb6f45f01/metric_cache.pkl,165908,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.11.02.57.41_veh-50_00352_00535/unknown/f1adbcbb33e557de/metric_cache.pkl,123752,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.11.02.57.41_veh-50_01522_02088/unknown/28d60c4ce7af52cb/metric_cache.pkl,178660,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.11.07.12.18_veh-50_00211_00304/unknown/bb137ceaa889594b/metric_cache.pkl,121920,,
outputs/navsim_multi_navsim_v1.1/metric_cache/2021.10.11.08.31.07_veh-50_01750_01948/unknown/91568034cbf659a1/metric_cache.pkl,147608,,
outputs/navsim_multi_navsim_v2.1.2/results.json,49191,1626,1829e1698825641fcc73119a6e5faf8c70fa39696fd89cd649f769964cfc6c24
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.12.22.00.38_veh-35_01008_01518/unknown/b214f8e744075e96/metric_cache.pkl,506596,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.12.22.28.35_veh-35_00620_01164/unknown/000afad751a95adb/metric_cache.pkl,682916,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.12.23.36.44_veh-35_00152_00504/unknown/47f300be059c5734/metric_cache.pkl,445624,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.12.23.36.44_veh-35_01133_01535/unknown/0920187661745605/metric_cache.pkl,512000,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.12.23.36.44_veh-35_02035_02387/unknown/68dda03f5db252d3/metric_cache.pkl,775652,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.05.25.14.16.10_veh-35_01690_02183/unknown/a9f16cb917ea5768/metric_cache.pkl,901600,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.03.12.02.06_veh-35_00233_00609/unknown/218eaff976ba56bb/metric_cache.pkl,430552,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.03.13.55.17_veh-35_00073_00426/unknown/d7056b0bf5435640/metric_cache.pkl,466824,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.07.12.54.00_veh-35_01843_02314/unknown/d5038031788a5b94/metric_cache.pkl,604988,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.07.18.53.26_veh-26_00005_00427/unknown/e6171decbf2d5f07/metric_cache.pkl,905196,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.08.12.54.54_veh-26_04262_04732/unknown/3f7f0d53b2f3598c/metric_cache.pkl,408980,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.08.14.35.24_veh-26_02555_03004/unknown/4f5596aa65515841/metric_cache.pkl,569668,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.08.16.31.33_veh-38_01589_02072/unknown/4e5a8f5cdfa55600/metric_cache.pkl,407848,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.11.54.15_veh-12_04366_04810/unknown/257733ae4d565371/metric_cache.pkl,530572,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.12.39.51_veh-26_01943_02303/unknown/6f2b6de8c128596c/metric_cache.pkl,662172,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.12.39.51_veh-26_05620_06003/unknown/89323587403a59e6/metric_cache.pkl,1036336,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.14.03.17_veh-12_02584_02970/unknown/7f9c25b701115f66/metric_cache.pkl,469380,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.14.58.55_veh-35_01095_01484/unknown/956de486251c54d5/metric_cache.pkl,430932,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.14.58.55_veh-35_01894_02311/unknown/c82e3ccb51965d6a/metric_cache.pkl,397608,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.17.23.18_veh-38_00773_01140/unknown/46008e65949e5343/metric_cache.pkl,667448,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.17.23.18_veh-38_02526_03027/unknown/9fd0bccf54215014/metric_cache.pkl,363784,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.09.17.37.09_veh-12_00404_00864/unknown/7e4cf06f72045994/metric_cache.pkl,413624,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.16.32.09_veh-35_05038_05402/unknown/0e4087b9e7495da6/metric_cache.pkl,899728,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.16.48.02_veh-12_04057_04438/unknown/66677a2ed2f155c7/metric_cache.pkl,314236,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.16.48.02_veh-12_04978_05337/unknown/d9f43ba8df8151cb/metric_cache.pkl,707640,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.17.26.26_veh-38_04544_04920/unknown/725f43e99e68524b/metric_cache.pkl,767992,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.18.33.41_veh-35_03901_04264/unknown/0ac8e7379a575bb6/metric_cache.pkl,657036,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.18.42.45_veh-12_03445_03902/unknown/98d3fed8b0a15172/metric_cache.pkl,499088,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.14.19.22.11_veh-38_01480_01860/unknown/ea582d733c455f3a/metric_cache.pkl,496772,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.23.15.56.12_veh-16_00839_01285/unknown/88852be81512532d/metric_cache.pkl,593984,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.23.16.54.19_veh-35_00808_01256/unknown/25b870ba71555577/metric_cache.pkl,396132,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.23.17.31.36_veh-16_00016_00377/unknown/6339f2317047535d/metric_cache.pkl,376544,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.28.15.02.02_veh-38_02398_02848/unknown/c66d30a7588a5dd8/metric_cache.pkl,737460,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.28.16.29.11_veh-38_01415_01821/unknown/1906410e9fea5257/metric_cache.pkl,577212,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.28.16.29.11_veh-38_03263_03766/unknown/7cdcc814be255d9f/metric_cache.pkl,668608,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.06.28.16.57.59_veh-26_00016_00484/unknown/a8c385a65b8b55fb/metric_cache.pkl,468356,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.09.17.06.37_veh-35_00258_00748/unknown/f7dd8d168f355172/metric_cache.pkl,387532,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.09.20.59.12_veh-38_01208_01692/unknown/beeec45ff0525209/metric_cache.pkl,754348,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.00.51.05_veh-17_01352_01901/unknown/b2b559fa62ae5fc6/metric_cache.pkl,559248,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.18.06.21_veh-38_03231_03712/unknown/938bd7c6424f5d35/metric_cache.pkl,867836,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.18.06.21_veh-38_04471_04922/unknown/532dde90dde9579d/metric_cache.pkl,410384,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.18.06.21_veh-38_04933_05307/unknown/eccbfbbadd645dd7/metric_cache.pkl,1258988,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.18.19.22_veh-35_00440_00858/unknown/04c0b35ab71654df/metric_cache.pkl,725876,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.20.45.29_veh-35_00600_01084/unknown/288a10825dbd57ec/metric_cache.pkl,729928,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.16.20.45.29_veh-35_01095_01486/unknown/c4e9bb51cc205be5/metric_cache.pkl,685848,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.24.20.37.45_veh-17_00015_00375/unknown/5ee3295e24b257b8/metric_cache.pkl,486396,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.07.24.23.50.16_veh-17_01696_02071/unknown/1398a6b6e38c5df1/metric_cache.pkl,578216,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.08.09.17.55.59_veh-28_00021_00307/unknown/e0d8d14e517f5491/metric_cache.pkl,193760,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.08.17.16.57.11_veh-08_01200_01636/unknown/7e2975b326a55b82/metric_cache.pkl,189028,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.08.17.17.17.01_veh-45_02314_02798/unknown/7b2d768bf14b5767/metric_cache.pkl,180996,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.08.17.18.54.02_veh-45_00665_01065/unknown/a3e2bedf732b5cc6/metric_cache.pkl,251840,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.08.30.14.54.34_veh-40_00439_00835/unknown/2b18807eb18b5b7a/metric_cache.pkl,283424,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.09.16.15.12.03_veh-42_01037_01434/unknown/70ee383e3b335c16/metric_cache.pkl,167824,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.01.19.16.42_veh-28_02011_02410/unknown/5fac4f8c23b0547c/metric_cache.pkl,508068,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.01.19.16.42_veh-28_03307_03808/unknown/a96b948a81445305/metric_cache.pkl,272284,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.05.07.10.04_veh-52_01442_01802/unknown/8bc34517e08758ff/metric_cache.pkl,153616,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.06.07.26.10_veh-52_00006_00398/unknown/7888ad803a0757cc/metric_cache.pkl,214020,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.06.17.43.07_veh-28_00508_00877/unknown/36dd0d0bb6f45f01/metric_cache.pkl,199292,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.11.02.57.41_veh-50_00352_00535/unknown/f1adbcbb33e557de/metric_cache.pkl,134720,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.11.02.57.41_veh-50_01522_02088/unknown/28d60c4ce7af52cb/metric_cache.pkl,193904,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.11.07.12.18_veh-50_00211_00304/unknown/bb137ceaa889594b/metric_cache.pkl,125440,,
outputs/navsim_multi_navsim_v2.1.2/metric_cache/2021.10.11.08.31.07_veh-50_01750_01948/unknown/91568034cbf659a1/metric_cache.pkl,169252,,
outputs/navsim_n1_navsim_v1.1/results.json,46641,1695,4a1d2d043f66db4b48a47e2151205bea87d6197eb262f8a56a29da17e74b77e8
outputs/navsim_n1_navsim_v2.1.2/results.json,51386,1819,0b471c9f5e384cdf79488ba417141068192ddfcddd4f2f8802498ae9d5b49a19
outputs/navsim_qwendrive_navsim_v1.1/results.json,216980,7640,b705cbea0195bf9802f39f5b04f48647e1f01ef967d53cd35362d88aa423bef1
outputs/navsim_qwendrive_navsim_v2.1.2/results.json,241826,8260,e7b389f5087da63c19994e72d9a4f744f8e2f67f9e04cf6586fe696b21a90aa1
outputs/tables/T01_models.csv,2689,7,289dbdf75f4643ccaa7654d1fdf41fdde83bd4919eabf223a9c1e405afe446c7
outputs/tables/T02_methods.csv,2285,18,e020df2523eec8d1aa2d86c4732c7e8e754b09b82b034edd472270b0e5f46e45
outputs/tables/T03_navsim_v1_1.csv,1310,12,a8aee0cf8df984c6a0257ac5f8ecc6719fbb966c246109230f8bf1e901c92eb4
outputs/tables/T04_navsim_v2_1_2.csv,907,8,05bec20b4283e01b741ced799b146d9886eba2a16708486600199aef9e198538
outputs/tables/T05_kitscenes.csv,315,3,47f0837f4490d79daca94f5c2379b849f8eee46f330f11931104e66048e557e8
outputs/tables/T06_carla.csv,1790,10,9edac6b38674c657e560b2e90d32d1136cd34a1676ad3c3dd8a63cc91d15eb0e
outputs/tables/T07_semantics_selection.csv,652,4,b42d6e2b999205af944159c1045c967134960afd6b3627faedf3e82992f9ae92
outputs/tables/T08_risk.csv,539,5,105756e8cfd6d720abf00b1fc015ff9e58babf8212be0fbd20269718d0869eb4
outputs/tables/T09_xai.csv,255,5,6d32abfe0992261370bf67ab468c2b6500077ac0ae5dd234d39e88cad8bfa227
outputs/tables/T10_nmpc.csv,2084,21,0ddabddb2dba535678423c6bdb4cc715492e9db0373aefdd6101bf724f6c8cfa
outputs/tables/T11_compute_cost.csv,626,5,3cb1b63c4a6a050cb43bc9da7eadacd613bc009f87691eb868caadb5028b19c3
outputs/tables/T12_vlm_comparison.csv,624,5,3d97b00f7aeed9bca01ef8fc2e6a65af66bb0b83f8f6bfd59763daa4e9e85212
outputs/tables/T13_data_iteration.csv,1417,13,0d188be1bb88176f3421d7c8f2806973965d46ac17d21ad01f91a31196057b70
outputs/tables/T13_representation_data_loop.csv,690,7,aa3849f65279451a004b9c21c817b0b1c24355b523a8c9a3b52fab65ca79fffc
outputs/tables/T14_human_eval.csv,234,4,5285c054549633327bb3ab02bf2234d14709f0a6133f026a8ff8b23256c0d304
outputs/tables/T15_system_scores.csv,652,6,4bfb05600e1dfe65eeba5af8d605fda3c8b96284e593f861d9141537a764e913
outputs/tables/T16_safety_comfort.csv,621,6,2ba5626eb3aa8d1782284f04fd63f8fe6eda46759afb9209329c3d8726746c58
outputs/tables/T17_efficiency_generalization.csv,531,6,7dea0de9c4c4e946cdff44a9ac229fc02f8269c735041275853e1b45ea60c0b2
outputs/tables/T18_errors_traceability.csv,229,5,4d346fc7b1ee573384c46e9793701800015b9ab6785d7bc997de95b066903b4c
runs/842efa05408943c0bcd21f8457c6a7a1/Bench2Drive/baseline.json,707,1,ece6c53b6442f0eaac990fb7fa1c5ed85106572cbc50b1616e487f2255741dfe
runs/842efa05408943c0bcd21f8457c6a7a1/M00/checks.json,102,1,edfa66ed77545b4c2ead5cb6108b56578748460587e354f5bc55821ddec7bda2
runs/842efa05408943c0bcd21f8457c6a7a1/M01/checks.json,102,1,8a8748c8d6db4633ef89e308f2f51859b268beb5e5360370f331bbad0cd25371
runs/842efa05408943c0bcd21f8457c6a7a1/M02/checks.json,102,1,14b722afa6fef41322c6c83819ed7df79b4060be80cb9da92d8e1d7537e9b611
runs/842efa05408943c0bcd21f8457c6a7a1/M03/checks.json,103,1,a405c28aa6c1c888b86b3a16579ba7fc54e3c90ba958579e82a807d872a4b68e
runs/842efa05408943c0bcd21f8457c6a7a1/M04/checks.json,103,1,817497fd8e0f0b736d9959d5625da514ff7785c08859e1ae3d37a2759c3eba66
runs/842efa05408943c0bcd21f8457c6a7a1/M05/checks.json,103,1,7337db181ea8df35e6e310337faae92fdd0d50991b334badd028806468bc7a34
runs/842efa05408943c0bcd21f8457c6a7a1/M06/checks.json,103,1,942d2621422752ee830df3f3cd297682589bfdd0d2ae58c07c2016ae44183afb
runs/842efa05408943c0bcd21f8457c6a7a1/M07/checks.json,102,1,04665264b1a3bbcde0114000e89a115f552379bb377a0f2632fd0a7a8bab9cac
runs/842efa05408943c0bcd21f8457c6a7a1/M08/checks.json,102,1,e911d1eb753027d075a6e5c34fd436d1a10e2ccc862d68c51f1f5d7e59b4f570
runs/842efa05408943c0bcd21f8457c6a7a1/M09/checks.json,102,1,437dae9338ac691c5b384fce339cc199498b1a599e77b7d1ce7bda014afdf3df
runs/842efa05408943c0bcd21f8457c6a7a1/M10/checks.json,102,1,a5581960559fd5a1ec791335739de51c0161eb7de0873e56a5e46c560f0fb282
runs/842efa05408943c0bcd21f8457c6a7a1/M11/checks.json,103,1,c093010d26aae54945b1ece5025f0a3e7c90aa8cb494f09249b30ca19b6422e0
runs/842efa05408943c0bcd21f8457c6a7a1/M12/checks.json,103,1,e406b02943f6fc56d0209f7bf03ebd3b1b040e1a97c4aefe8038ae586d085db1
runs/842efa05408943c0bcd21f8457c6a7a1/M13/checks.json,102,1,e6205d26327b91da75bbeb7695af6c3a4aa472120ec1dc46bbcfafc216713e11
runs/842efa05408943c0bcd21f8457c6a7a1/M14/checks.json,102,1,afb2460c5d1f5b7bbc3819f78e136e82e7c62ebfecc9489b5243cac029684f51
runs/842efa05408943c0bcd21f8457c6a7a1/M15/checks.json,103,1,3c4d1b213c17c527f0a5c939a49bbf7900688c3a225f8083fd568a214557434c
runs/842efa05408943c0bcd21f8457c6a7a1/M16/checks.json,102,1,c0b74fdfa63954cb333f2cd092ccfa2c43b3131d55d4fe6710a9e5712540c70a
runs/842efa05408943c0bcd21f8457c6a7a1/M17/checks.json,102,1,3430bca0f9e7d53782b83445fd8d10cfcb6d7f8b2cc70d4b7f60900079e0cd6d
runs/842efa05408943c0bcd21f8457c6a7a1/M18/checks.json,103,1,c16621b6ff250944a20331d2daccf0f282601eab25180d11f7f6484236e95cc7
runs/842efa05408943c0bcd21f8457c6a7a1/M19/checks.json,103,1,0b2c7564e2921d66ecf7bd00b16e75077923787277f253d0a947c3e57a1d5be1
runs/842efa05408943c0bcd21f8457c6a7a1/M20/checks.json,103,1,a348a5f85c1b56bc48aa39e7e256d4fa2f764c53daf51410d69bbfe315306487
runs/842efa05408943c0bcd21f8457c6a7a1/M21/checks.json,103,1,319ea6b8c1c873bc8299faacc36229d7867f965d02d951d280518e78185e09bb
runs/842efa05408943c0bcd21f8457c6a7a1/M22/checks.json,102,1,d239ac6a10c79280ddf93ce48c1e364be90eec87d425ad1d8eaa000d119cf85b
runs/842efa05408943c0bcd21f8457c6a7a1/M23/checks.json,102,1,b62287b058366cc8e560b7011ac353a9900834841544532f16a5050cce20aad6
runs/842efa05408943c0bcd21f8457c6a7a1/navsim_v1.1/baseline.json,26154,1,71bf3a10fa1b07f137e2e1f016735bf67c3f37807ed68acd315f60f2dfdcd752
runs/842efa05408943c0bcd21f8457c6a7a1/navsim_v1.1/sample_score.json,9870,1,51c82053151b677fa929c8db7f89b81e3eaae6c0fdc79f02f4ae91c70ccd2ca5
runs/842efa05408943c0bcd21f8457c6a7a1/navsim_v2.1.2/baseline.json,26156,1,20c12b6761179361a7ff29b71cf4107798643047b6ccea84db357bf94d05c14f
runs/842efa05408943c0bcd21f8457c6a7a1/navsim_v2.1.2/sample_score.json,9985,1,f63dd80e715c7d1901f51d4d42a5385df9569f5e37ff750a0647ac17ffa54096
runs/e2e_fixtures_p0_acados/curve/G16.csv,11776,241,22636a8aced772be9a651fbf0734109a7dc6abdde7d102445f6521c478c96f49
runs/e2e_fixtures_p0_acados/curve/G16.pdf,17893,,
runs/e2e_fixtures_p0_acados/curve/G16.png,149296,,
runs/e2e_fixtures_p0_acados/curve/G16.svg,63713,1483,bfd89ebc9b38fedf45c2c42d5b944c7e2540b71f9186ac00d0548b982f73f50d
runs/e2e_fixtures_p0_acados/curve/events.csv,2261,12,965c4f176a342dc7e9a9b52b635d78fbda46dda31a629f393604e79dbad60f8d
runs/e2e_fixtures_p0_acados/curve/events.parquet,4700,7,8d41823922ca50c4916fcb93f7883d51188c4438bf325e472fd9f0cb369503dd
runs/e2e_fixtures_p0_acados/curve/manifest.json,454,18,0c34e64880c1b0e8a78fc7f8dfcc04ca546d439918b6ab1f44e27cde3c485b25
runs/e2e_fixtures_p0_acados/curve/metrics.json,1002,45,2078ee3486f7a9fd41ac156978346c6b784d0f66a12293ba63205fb30b8f26d4
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/G16.csv,11665,241,d15cda44c5fe5f7eaa6063b1f13940bfe23ec45d4e622e8e6736b95da35c727b
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/G16.pdf,16828,,
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/G16.png,106744,,
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/G16.svg,63953,1491,8d9c6286112f00f0c60bd1e8cbdd316806b66b3fb5cb17cac9a3a461fdae36ab
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/events.csv,2508,12,e18944999d99dbb3fec887b7636d1197ed5d849170840d41efb01198dfeee682
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/events.parquet,4828,7,3f4d1a02171ebb2334d04d1d8c4c09715fc3a96ab968d708d32f8889f333888f
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/manifest.json,473,18,9f68ba3eaef2a6cf084323a06981c421f574bd54ba42fe34f773976032182d3b
runs/e2e_fixtures_p0_acados/irrelevant_traffic_light/metrics.json,1025,45,bc1b62ed2abfaf360e28c8e637b7a556c257f15b850f7961f1721ffecdb45322
runs/e2e_fixtures_p0_acados/occluded_crosswalk/G16.csv,11619,241,2487a63cde498e56b8249468d21f986d7c1367038e34c9bf6fdb2d386a805e66
runs/e2e_fixtures_p0_acados/occluded_crosswalk/G16.pdf,17064,,
runs/e2e_fixtures_p0_acados/occluded_crosswalk/G16.png,117541,,
runs/e2e_fixtures_p0_acados/occluded_crosswalk/G16.svg,68055,1590,8fe3538cc2db182ddd2bf129455f46ee53533c38b8f3b30f7aec5f4aa647211d
runs/e2e_fixtures_p0_acados/occluded_crosswalk/events.csv,2430,12,bb96f110a3a25dd2b73ec0854e80349d2a49e7a7be50243750452305e0ac62ba
runs/e2e_fixtures_p0_acados/occluded_crosswalk/events.parquet,4788,7,7b6e59c220204e9616dd8b3ce1ba3727129aa60c98af73056da323637c28c0de
runs/e2e_fixtures_p0_acados/occluded_crosswalk/manifest.json,467,18,ce7f7f70378573b66ee1f56dccf8d7dc3165bac6360747dbd90a8578116c4fb4
runs/e2e_fixtures_p0_acados/occluded_crosswalk/metrics.json,1007,45,cde9b5643403397c8bd7457200875072f2f4513c3fcc05872e00cf29a2975630
runs/e2e_fixtures_p0_acados/straight/G16.csv,11706,241,3bf0cddcff6e12108bbd3d90da160085b09d7d915af02908d3fb9fb9d42d988d
runs/e2e_fixtures_p0_acados/straight/G16.pdf,16867,,
runs/e2e_fixtures_p0_acados/straight/G16.png,107873,,
runs/e2e_fixtures_p0_acados/straight/G16.svg,65348,1531,44a8d377e2738c5eb8f69b803a659c3ee81d5d6a7063a3031feed60649d192ff
runs/e2e_fixtures_p0_acados/straight/events.csv,2300,12,e8acba2bf414d41752c468d3964eaecfbd425f71c1419d31d24620b01938dcf7
runs/e2e_fixtures_p0_acados/straight/events.parquet,4716,7,068830ebfa996e0ad8a07e70f00c62ae69932f77ea6a843abd0f7621aa6dce36
runs/e2e_fixtures_p0_acados/straight/manifest.json,457,18,3814cae2a97b19d97d32039a7c0a2516d23ec41961521d552d738c9bfd28cbc6
runs/e2e_fixtures_p0_acados/straight/metrics.json,990,45,c406a6f91328651e22bd487ed9762e607204aea1b7bb93cbf31fb7b55710b54a
runs/e2e_fixtures_p0_casadi/curve/G16.csv,11776,241,22636a8aced772be9a651fbf0734109a7dc6abdde7d102445f6521c478c96f49
runs/e2e_fixtures_p0_casadi/curve/events.csv,2261,12,7067a3273c74d9f6fda021cb842b85d49efca8f015d225806101931dde8e6019
runs/e2e_fixtures_p0_casadi/curve/events.parquet,4700,7,8005d04ec1c186040da407eadc29e28c735de3ea97b2ae4bacdfda9107dfb826
runs/e2e_fixtures_p0_casadi/curve/manifest.json,454,18,1096716278323f83d0a869544bde3b31f5cdfb82f38ff58b3ab32e80f142fabc
runs/e2e_fixtures_p0_casadi/curve/metrics.json,1003,45,4987f4573e57860e267b278f0b3871e0627facca2c39842fb613c812eec382e4
runs/e2e_fixtures_p0_casadi/irrelevant_traffic_light/G16.csv,11665,241,d15cda44c5fe5f7eaa6063b1f13940bfe23ec45d4e622e8e6736b95da35c727b
runs/e2e_fixtures_p0_casadi/irrelevant_traffic_light/events.csv,2508,12,7f12752ca3998308d007ac994334c659e65e3db9edaafcfea2b51b091aed5a79
runs/e2e_fixtures_p0_casadi/irrelevant_traffic_light/events.parquet,4827,7,e92b3f98af99fe85a03098b3f72731c021cf7c3c8af2fd1bd2a6207fba35cb83
runs/e2e_fixtures_p0_casadi/irrelevant_traffic_light/manifest.json,473,18,d88e82c5827c0b841dafdda24c03a57033b343207564e961bfe9184ca08c3591
runs/e2e_fixtures_p0_casadi/irrelevant_traffic_light/metrics.json,1020,45,14053d1a7a55b4cb7bde365cdfcb9444fffa548206d22846990c73ab5eb81a1a
runs/e2e_fixtures_p0_casadi/occluded_crosswalk/G16.csv,11619,241,2487a63cde498e56b8249468d21f986d7c1367038e34c9bf6fdb2d386a805e66
runs/e2e_fixtures_p0_casadi/occluded_crosswalk/events.csv,2430,12,f4feac11168a9fdc6c2b9d02b08e7b3403fa177dfed2600ccd3c928649ae06f3
runs/e2e_fixtures_p0_casadi/occluded_crosswalk/events.parquet,4788,7,1aa41d018dff49513fc33540521c1d6100622b8a69637bb868f96cfa43677571
runs/e2e_fixtures_p0_casadi/occluded_crosswalk/manifest.json,467,18,52051f55311d08d93da72882a2d6a16a33b382977c31002968ea98bbde3b0207
runs/e2e_fixtures_p0_casadi/occluded_crosswalk/metrics.json,1009,45,822071b86820cb9f5326aa41f25672bcac253598b967ba2ace70617a494df740
runs/e2e_fixtures_p0_casadi/straight/G16.csv,11706,241,3bf0cddcff6e12108bbd3d90da160085b09d7d915af02908d3fb9fb9d42d988d
runs/e2e_fixtures_p0_casadi/straight/events.csv,2300,12,b04a5a4eab81eaecb943e092cc838e0791e8fb25ea374eea3b5a8fb57a74fb53
runs/e2e_fixtures_p0_casadi/straight/events.parquet,4715,7,d05a91906c8aa3cc6498d8348e7cd080d050265d9558c68646938da8df94ef8f
runs/e2e_fixtures_p0_casadi/straight/manifest.json,457,18,7cab8758c214fc4617f61306a24585c132fab5b6b8c7ed49c10abeb29bc0347f
runs/e2e_fixtures_p0_casadi/straight/metrics.json,991,45,d522434d8ddc3d2a544c4b558bc8ece728fb561d299be9fba834bac36ee5442b
runs/g7_clean_repro_check/curve/G16.csv,11776,241,22636a8aced772be9a651fbf0734109a7dc6abdde7d102445f6521c478c96f49
runs/g7_clean_repro_check/curve/events.csv,2261,12,965c4f176a342dc7e9a9b52b635d78fbda46dda31a629f393604e79dbad60f8d
runs/g7_clean_repro_check/curve/events.parquet,4700,7,8d41823922ca50c4916fcb93f7883d51188c4438bf325e472fd9f0cb369503dd
runs/g7_clean_repro_check/curve/manifest.json,454,18,8d5aa904bee4b6205146b52dfc7dfffa2d84821f5924b3159cd715b84696124c
runs/g7_clean_repro_check/curve/metrics.json,1002,45,85c344002611d09919a4af26960e134932bddb2bc890b4a3f3319fe805c5afd9
runs/g7_clean_repro_check/irrelevant_traffic_light/G16.csv,11665,241,d15cda44c5fe5f7eaa6063b1f13940bfe23ec45d4e622e8e6736b95da35c727b
runs/g7_clean_repro_check/irrelevant_traffic_light/events.csv,2508,12,e18944999d99dbb3fec887b7636d1197ed5d849170840d41efb01198dfeee682
runs/g7_clean_repro_check/irrelevant_traffic_light/events.parquet,4828,7,3f4d1a02171ebb2334d04d1d8c4c09715fc3a96ab968d708d32f8889f333888f
runs/g7_clean_repro_check/irrelevant_traffic_light/manifest.json,473,18,4e24f3e069d927085035aa989b26f0e23a7a60086b3663e2ece4aae8207cbe35
runs/g7_clean_repro_check/irrelevant_traffic_light/metrics.json,1025,45,df41a0dc0bcddff19a3d15d781c0a1feba31c59c333c620ea8137339cecb064e
runs/g7_clean_repro_check/occluded_crosswalk/G16.csv,11619,241,2487a63cde498e56b8249468d21f986d7c1367038e34c9bf6fdb2d386a805e66
runs/g7_clean_repro_check/occluded_crosswalk/events.csv,2430,12,bb96f110a3a25dd2b73ec0854e80349d2a49e7a7be50243750452305e0ac62ba
runs/g7_clean_repro_check/occluded_crosswalk/events.parquet,4788,7,7b6e59c220204e9616dd8b3ce1ba3727129aa60c98af73056da323637c28c0de
runs/g7_clean_repro_check/occluded_crosswalk/manifest.json,467,18,23d6e857c8c7aa90b1cee341d5aaa452050396bccf28c43e3c7103fbd51451a5
runs/g7_clean_repro_check/occluded_crosswalk/metrics.json,1008,45,d79902f9dba36766fc01e0775931fb7bc9026322e7b6fd598f837e61856a9119
runs/g7_clean_repro_check/straight/G16.csv,11706,241,3bf0cddcff6e12108bbd3d90da160085b09d7d915af02908d3fb9fb9d42d988d
runs/g7_clean_repro_check/straight/events.csv,2300,12,e8acba2bf414d41752c468d3964eaecfbd425f71c1419d31d24620b01938dcf7
runs/g7_clean_repro_check/straight/events.parquet,4716,7,068830ebfa996e0ad8a07e70f00c62ae69932f77ea6a843abd0f7621aa6dce36
runs/g7_clean_repro_check/straight/manifest.json,457,18,59fe16dbb57241fa0cd612a5afe9f82e396ca42ffb7d0b64aefb7634023f13c9
runs/g7_clean_repro_check/straight/metrics.json,990,45,005b4be3f0beed9f6d89d2591dae8adc7fd8e33c409bd0919c49d5e15b4e84c5
src/taudrive/__init__.py,91,3,4768381d1c52eddcfe84ea44cba2f2503775b77f07b8fbae4d4ac25484363df7
src/taudrive/_acados_init.py,1475,38,ee95e478f51581be1cf73d347ca3f79b6e44977a895741a859c54ed0f03e705b
src/taudrive/cli.py,3476,89,c760b2339c089f345ac522937756d5521c35e053cd6d8e7556a2568567116e19
src/taudrive/baselines/registry.py,7243,173,1cf46753e784dda8a4a2d45557e29e99a573ca454787e667981d457305036377
src/taudrive/contracts/__init__.py,1450,63,6ef3a1848f2ea8c964f0d5ff76e234f666d9767480a0b5d1ca866d6420e1d13a
src/taudrive/contracts/clocks.py,3536,109,8c3be8de03963577b04d4137b039737f9c6c4543246ba15f44a0ef315debd01d
src/taudrive/contracts/env_config.py,5547,151,5d6eb829cab94c5a35304da2e156f88d3e70b3c570af76127389c23c1ddcd988
src/taudrive/contracts/frames.py,3416,108,b70f0799eee38181b42e9120ba74ee852a029e606622033333b121daf5d79409
src/taudrive/contracts/schema.py,5408,187,3472d8da89827c8a1899bca53267c0b83095b6b067f9df6db09bee0a99081a8b
src/taudrive/control/nmpc.py,17358,456,d84830211e4e38c52ee1d995aec475b71b40e92dc7fcff499e5219e60b0c5678
src/taudrive/control/supervisor.py,14332,380,ad1acde69ae476a5db85f36184c130530d9edb2ead0fd2c596acc89bbead7a64
src/taudrive/data/iteration.py,6263,169,140785805bdda3d3e552565f4169302eebe4e7c8441aab3dd895cc39281df278
src/taudrive/evaluation/metrics.py,9946,240,67760fcf6c86b9370d08262861f38c4f3bc4455fa7169e36d08c13b122f2ffe0
src/taudrive/explain/replay.py,8289,213,ffcb0a09b0b5a22eac2cfbdafa14874c50e742278456ddf7cf9751f6931ec68e
src/taudrive/grounding/verify.py,10049,279,2d1b2564642f39ea7324aac0e86daa7bdac184110cdd7b52c03351f00c66992b
src/taudrive/io/observations.py,3634,94,a90dc3c7f672c1a62af7c898569cd2380e60fb4f12c6818812e7c8912d089d39
src/taudrive/io/scene.py,10087,233,e5c4070940100ed2fe9e39a326a610ff977c7aaf5fb82668fbc1b96926de1a3e
src/taudrive/perception/export.py,13401,353,e95b9a58198eda73ef422e3887f7f504d36e2ab97194c4e9841b8e30a1ad5219
src/taudrive/perception/propagate.py,13222,347,aceef27a4c211d042e7f31a5ba0f87a80743c2ec71e917cb31d9d09483f4e914
src/taudrive/planners/diffusion.py,10011,268,612758209a5cf2c62c756b41af7c246578413e7e3b6cb86b5783f960b8cc1b6c
src/taudrive/planners/flow.py,9060,236,674546cfcdbb37a0ad5947066cc918c66256eb44274f14c74addff6093acfa15
src/taudrive/planning/canonical.py,11880,313,d87a55e140af6a3a14d79e9aa5bf5ae936b41ea9f1932ce057b46384a4030868
src/taudrive/planning/features.py,20309,522,7bbbc0b16de30741316f11cb4222c72572811ff28098b52ddf441d1a20507da0
src/taudrive/policy/ppo_cvar.py,13632,336,4a0708aa1aa37d599a6859e1678a043517b20f42f7b057f4ee7ea7235df620a6
src/taudrive/policy/residual.py,13244,355,f9c593775bfc18c64fe25ca8326682cd26a80dfcb3e8693a800240fb941604f8
src/taudrive/policy/selector.py,15588,378,e0b062035007e506756e34f31407d607f7f22d5923d01fc1b9220327b586d78f
src/taudrive/runtime/guardian.py,6334,148,251e6f09a7756dbe56d72b61c366f5edd05071d75510a81474942df2a26f4c82
src/taudrive/runtime/pipeline.py,43431,1111,5b623ecddf12e062b7adabae05c6b58043136a4a2ec430c48d692c0af547b6d1
src/taudrive/runtime/scheduler.py,20556,502,add64eda9e685925fc7da7651140eaa7115b505a8c829f4493aa587e19a26d26
src/taudrive/semantics/claims.py,6328,165,1489533e7dd8ab172f982ba8ef703ddde6bdded36e161c38d0c802bf8a4e4250
src/taudrive/semantics/compact.py,14493,363,d4ae507f8c5ba2d06f13042815dcdfa8836138af660ebbdf4e8dea6d41b21b41
src/taudrive/semantics/teacher.py,11643,302,332d8727ea0fa53f711e31da38670ef1220e1a8022f395e06ff3ec7bd5d76abb
src/taudrive/trace/events.py,13327,323,3c7c2c77fdd7c9679fa64d71322bb38ea08f001a856055f8abdb3b5f15118b5d
src/taudrive/vehicle/writer.py,14936,357,e26b72325cfde29882f813571933d0808ff4a26f923e0354ff542976aff4a137
src/taudrive/viz/__init__.py,261,9,2034625cc5953725a4bc8e7b0edb7f38c67f8ebff50d9fba623e8e343caf3520
src/taudrive/viz/atlas_style.py,4728,176,a34ee18a13ada21f048c02897b4b09c714306b67a457dc64280ee2ff8d5631a9
src/taudrive.egg-info/PKG-INFO,1072,35,c7a3481666a474c9758ad30e7cbc6966346d66d0be5b63c7a7d1cab710aab222
src/taudrive.egg-info/SOURCES.txt,1472,56,0620d48692b354b47837b2471c710f245214183e8c4c361cc22def7f399ef6b8
src/taudrive.egg-info/dependency_links.txt,1,1,01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b
src/taudrive.egg-info/entry_points.txt,47,2,95e59719800657446dd823bdd8ce865779e499c13bf0ca273518aeb156a23986
src/taudrive.egg-info/requires.txt,471,30,bfd0b78449c4925b315d0c1331cb929b6897f13aba788f7d5ec439e02e9f136c
src/taudrive.egg-info/top_level.txt,9,1,d007ff7c681afc0a6fcfbaa6ba032e99b5f480ebc2a49a0d7f721ca6ba58560d
tests/test_carla_server_full_m00_m23.py,4277,110,00576edad8b4600d075f65638b188d5950e72e91569632d682b01286a5d73f44
tests/test_m00.py,6065,144,6761e4b8af32c922953e3f9c60f071330db775854b71445bef1ca749e65c5587
tests/test_m01.py,7093,141,0e3cb6522964a8ab2c85d2f5d6d8507dbaeea1ece1262916cab47394d64e73d1
tests/test_m02.py,8297,173,00ede28c90632900aa3e6679b5acf0af1d77b661a206dead2e39157e79818483
tests/test_m03.py,7685,172,620d7e4b344f6c9c51e1e31120661b76495d244eb796fd5de1c331dccce56ddb
tests/test_m04.py,3135,66,2efb1650c1cdd7179caebd117764677824fa6ec3fc8a0b80da6f6b850e1f598f
tests/test_m05.py,6174,123,18529cad7b64ef74d433fa40a76b5f88da578f03de0c532b8d618cda18ccfae2
tests/test_m06.py,3948,79,4e3e4d6d7437b7138f572e19be5f2183cf1887c127c112a6437e62fc3b43c17e
tests/test_m07.py,6799,148,0a7505063f322fff9e6de340e0091381570ff90b4c29a6cbed365004a76af59b
tests/test_m08.py,6830,139,a6094a671569a8637817ebbbd7a981576d567c36fbe0d2df0fb6aa0c80d9470e
tests/test_m09.py,5164,113,f1e14c3f430854bb70ecf3ba8284846336224649c931cf81c3d5c315376b2f21
tests/test_m10.py,7307,152,51f5df9b6f4e34c49a8e3c14976a83f9860b49205b64dc0be8715c453afac1f7
tests/test_m11.py,8691,157,b7df32a8e13806b053063b0929765082761806fb22bc29f05b614c01c0e393b8
tests/test_m12.py,5125,114,999a9d1e0ed1fc53a45e1f1079d367e320d1225691ad05dc19e8e165ac3d5e0d
tests/test_m13.py,6302,133,2481543bacf092bb1644d86f28f5eb89413601758c8cbfe1032a5b18be0b7a5b
tests/test_m14.py,8246,180,0316120526491f26fb95c8e45c6e91eed09b192e55f88aee691132d65263e3d8
tests/test_m15.py,8204,181,9013bef0d7626211767c803b0eeecbc3a0059121fdb63611aa64196469c06ff3
tests/test_m16.py,10297,245,8adba64cb5d7b79e14a1ea2932f7fb46526fd99b395312995d6aa67150706de3
tests/test_m17.py,6086,121,13e4fbd471e270ae46005d23e5a7fe355eb279db7e36741b3f76b301c61fa0e1
tests/test_m18.py,4099,87,ae07dafe5583e11aab6638111f3cc5577185500107172fc30c425ce1670a6e7b
tests/test_m19.py,3104,66,a9649416d225fbf2b67d5766687dbbd2ca8505cf018b86d933230a41b70a45d4
tests/test_m20.py,3722,77,a36227151c668e03e473955505fee7021ce505e65f3a1e8803c3854a0f362fcd
tests/test_m21.py,3226,60,0a2bfc0e57307434f5f107c097a0ef1276ba571f4d2671750ae5760149f137ff
tests/test_m22.py,5536,115,0a1dde5ed4ac21db5c4be09e5f0b59d5bc75ef09e839116055b46f9fab704712
tests/test_m23.py,7295,147,c186618cb304dde76de1b556069c6e783c81be0e6bb9fb648b7ae3ea22852bc5
tests/fixtures/scenarios.py,10220,299,af3018421ffb305c533da8f4012e919e3ae931ca8e17e14dff4b585ca81e68b4
tests/integration/test_acados_nmpc.py,3470,86,dc4be4a2daa84b9f3dda1405dceef15ad71930479d8c91511209f9909809fd72
tests/integration/test_e2e_pipeline.py,4563,110,1c32154000e2ddc103e166e11d983502daa80dfa66aec2121d5e399b9167a259
tests/integration/test_ppo_cvar.py,3754,91,b6359f63321409b9ccda766c42bfda0298f61a466ffe8eeb5ebbe9b1c6c6521c
tests/parity/test_fixtures_parity.py,2652,70,17ee12d184a71644058ffd2963c3a782bbf925253c90805b4775746435597c3e
tests/replay/test_deterministic_replay.py,1977,51,d2ba8d169ae6e857a629f57d78df4dd6294e399884c6613c937f3767cd303d47
workers/__init__.py,69,1,ccdae503cf162835dd16632624e6b1669198c7324a92c3146113086ebc7084f3
workers/auto_e2e_bridge.py,2585,66,e772ca6378cbe3ed78c2a7476e46614ee8e74cb77f733624024c90ddd1e2642b
workers/bev.py,2141,57,45cd94b88b727e76610458258011116c56b10a5274f6394dfe79f16560b9ee4b
workers/diffusion.py,3726,89,63e41bf087a96c38afe7b5d94e74fd88a2e831de0b28cbf915e3f5556ef09ac2
workers/flow.py,4074,104,bb247f7f958d7ab50b91e428055a8faab16746d880ccb2388e2dbc1265468b55
workers/qwen_drive_carla_worker.py,8405,206,df32646612cb0ff1821410337e8f5e3c1752b4ad8b349330a74680bbb2b8e4ef
workers/solver.py,16200,422,760965ca844934eb814261d6c63534e61f51ee65ec791f4d64cfd8274584639c
workers/taudrive_carla_server.py,77181,1632,18f6fbc3fb7c843bd778148b7d421282083ed0ebab1be146ffb86042f4cfcaf4
workers/teacher.py,2817,84,ff97fc54c611907c6ca43252aad5607ad24f113259a369150fa6fddd92f940c2
../TAUDRIVE_Entegrasyon/README.md,3896,49,73c1204aca82f77ccc78f4750030f44d2235d98e81f2a7cd91158be22cd562d1
../TAUDRIVE_Entegrasyon/SHA256SUMS,7623,82,a4d9039bf097759fc2c6a1f7a49a92fd4e11156d1c8ce8eac61ed0f1b299709e
../TAUDRIVE_Entegrasyon/TAUDRIVE_Atlas.pdf,267478,,
../TAUDRIVE_Entegrasyon/01_Dokuman/TAUDRIVE_Mimari_ve_Entegrasyon_TR.html,4015795,136,b4f44ae3d0e741b1aaaeb4063081d087d8f42cceb1e4e7b8800d46c5e20e199c
../TAUDRIVE_Entegrasyon/01_Dokuman/TAUDRIVE_Mimari_ve_Entegrasyon_TR.pdf,3943008,,
../TAUDRIVE_Entegrasyon/02_Mimari/TAUDRIVE_Sistem_Mimarisi.pdf,13307669,,
../TAUDRIVE_Entegrasyon/02_Mimari/TAUDRIVE_Sistem_Mimarisi.png,8602044,,
../TAUDRIVE_Entegrasyon/03_Plan/01_Yol_Haritasi.md,6177,66,189f6512220269a6ec81335f9c63ff6f368a89051764ff346df8b5939c9db042
../TAUDRIVE_Entegrasyon/03_Plan/02_Kaynaklar.md,14009,158,009685d1c9a6be879fad9d07d52fb48e2233c029dbc3eee1ab74837bcc828663
../TAUDRIVE_Entegrasyon/03_Plan/03_Entegrasyon.md,8312,97,5fedabefaca239002cfea488ff76b1aae66049db67ee60365515fdb626c14f32
../TAUDRIVE_Entegrasyon/03_Plan/04_Ogrenme.md,7323,70,0a3dc05f2662e01472af0d4c26435236472f2799677ef6929bc4d8055ff62340
../TAUDRIVE_Entegrasyon/03_Plan/05_Kontrol_Runtime.md,5958,61,57265574019846dd6e8d21e4881142b4b5d6cbce7eab97018d91037b9e660aa4
../TAUDRIVE_Entegrasyon/03_Plan/06_Deneyler.md,14684,159,a0acd9a1ed6e8da1a68ca7c79e30b809fe013f2819e9180ecbe4925dcea880e2
../TAUDRIVE_Entegrasyon/03_Plan/07_Karar_Analizi.md,6697,84,3205d89a3c28157b2e7177896f117c94ba30816f6f1d5466dd0d63912211445e
../TAUDRIVE_Entegrasyon/04_Moduller/M00.md,2713,55,0c2d40688e9e462a6eef50e373a905eeb7fe566de4ca5895aa60e1f00d680a4e
../TAUDRIVE_Entegrasyon/04_Moduller/M01.md,2915,56,702c8f9b37f6a73366d584707385c4bceed20980ecfd42f7f11963ff84d632f5
../TAUDRIVE_Entegrasyon/04_Moduller/M02.md,4020,60,98cdeb1ea87356a3530d006e18bd980e01cfc42f9f716c4ab9e9351e40c8443e
../TAUDRIVE_Entegrasyon/04_Moduller/M03.md,2761,56,2bff951b8bf1cf7eba6c478d1102de38b36894cd3552661d5d951dab3ed12c8c
../TAUDRIVE_Entegrasyon/04_Moduller/M04.md,3164,55,88ac072833d1c12090c769ded7378746b438408872fcccb9f9e94a8063547fd7
../TAUDRIVE_Entegrasyon/04_Moduller/M05.md,3493,56,8c5478cbbdfd127bf1054a026516f5394f70eadd13266ff260f12ab390548c9f
../TAUDRIVE_Entegrasyon/04_Moduller/M06.md,3019,56,3ba5adac57699549eee32ee206959824dc7539e6d6236c700da25a775c2fe3e1
../TAUDRIVE_Entegrasyon/04_Moduller/M07.md,2992,57,b3d98a788b13d537fabb23344cc833fab3a1d8c8fc4a49a4faf8ae608ad9212e
../TAUDRIVE_Entegrasyon/04_Moduller/M08.md,4211,60,e9dd0ce9eec39a88fc9cfe3056ace46e072ba3af5e6d24ed4554ab4e7cc57f01
../TAUDRIVE_Entegrasyon/04_Moduller/M09.md,2842,55,e91c4dd6dc13dcb24726d3b86ef8f1a2fff0794264a7c8db24e2dc881d65fa26
../TAUDRIVE_Entegrasyon/04_Moduller/M10.md,2961,55,ecbc4cb8e0bf2f9a7b9cda3f4c984a7cd7c4d7f43495a741bf5af0d8cf62677e
../TAUDRIVE_Entegrasyon/04_Moduller/M11.md,2918,57,ef486c0730541322a45e5482648bebd070ed2a64c735eefa290ae71f5912a389
../TAUDRIVE_Entegrasyon/04_Moduller/M12.md,2541,55,cd949f093a703deaa30fc44478f6f6afda4e7aab05a3795e11c5d02b32ef4084
../TAUDRIVE_Entegrasyon/04_Moduller/M13.md,2999,55,b63abb003be51c2324c3eaf956a212cb867a6bdd09471ae12367f7ea796ed7e1
../TAUDRIVE_Entegrasyon/04_Moduller/M14.md,3342,57,9a528b9cbf7ce377c1debb362964a62194184710ccac2407464ed0a0b57f48d1
../TAUDRIVE_Entegrasyon/04_Moduller/M15.md,2681,55,da548d1ab431af0936ce5dc71bde390a54f1925f3ca75bd9b21050d8bf1b3d3d
../TAUDRIVE_Entegrasyon/04_Moduller/M16.md,3420,64,152fb260aa437755c73dbc5fd84a0bc134b1338782336253adc8cc9d5a5ffed1
../TAUDRIVE_Entegrasyon/04_Moduller/M17.md,2924,62,bfada9d896604a24eaef786f1fafba45a5375389f08f28a338a2d237cf6e82ac
../TAUDRIVE_Entegrasyon/04_Moduller/M18.md,3084,63,dc319152e736f1bcbcc2dbe8006a321fc454dd094ca05c197ca648318f50dfd0
../TAUDRIVE_Entegrasyon/04_Moduller/M19.md,3821,67,7479f7686add7483a2761825b5a3f9828239cc7da53b76427c071300ffd5b510
../TAUDRIVE_Entegrasyon/04_Moduller/M20.md,3766,68,074d56548aa3d7bf8d9c8cf3a50d47e2d6f92a55ad6dca4d97fe77f2743080ec
../TAUDRIVE_Entegrasyon/04_Moduller/M21.md,3151,58,48521baf5000818678c83bfbef09ce03a1d12e4fcadd7311ebc961a0f286b396
../TAUDRIVE_Entegrasyon/04_Moduller/M22.md,2893,55,090d6c61a1da34afb20edde457e85eed7ef20989ee4fd4757c8a72b260496d5a
../TAUDRIVE_Entegrasyon/04_Moduller/M23.md,2976,55,26c646425004f9f52de06237431a8220a6e8898f8e01352e4c90a57bf8571b08
../TAUDRIVE_Entegrasyon/04_Moduller/README.md,2573,30,00ca3e198ccc1f885b49aee89015903db90d2849fdd3d705194cd02aabd4521f
../TAUDRIVE_Entegrasyon/05_Sablonlar/checkout.py,1003,27,f5d201e90e007a2c663587b2e0e5a88aaff9b856b7bfc82e79123192caaab362
../TAUDRIVE_Entegrasyon/05_Sablonlar/contract_tests.py,3033,77,624b85f31fe1cc22bc3325060c28861ba11d2b809db00837baccc00cfed1a535
../TAUDRIVE_Entegrasyon/05_Sablonlar/example_run.json,963,73,537702c61e10866cc36e1c069a6e6403eca89025ff917d9727c27027ded4f73e
../TAUDRIVE_Entegrasyon/05_Sablonlar/experiments.csv,4652,23,bb9c78a4c48212b538b4355b374a2e5db68fd3cc809674a513a917230bce7a56
../TAUDRIVE_Entegrasyon/05_Sablonlar/izleme.csv,18272,150,d253dbeed40b8ad6958d0e7f2b9cc563fbd21215cc53670cda2c45ab81225bb2
../TAUDRIVE_Entegrasyon/05_Sablonlar/kaynak_dosyalari.csv,14542,68,1b4e470625adb28e96356afab9eb45e38765dc6297fa5f707d429fb3bba878d7
../TAUDRIVE_Entegrasyon/05_Sablonlar/source_pins.json,5303,154,f64d1b8a8b6fc29d6cc1a9c049888d67487e2688145847b4397b2524635abfc1
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/C_CARLA.csv,4106,25,c5583500fade0d121dea53e70e3241bc667c8caf1f5d48cf8f43942b8f65fb78
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/C_CARLA.md,7431,172,6fe0637275255ae94574998ec43095e18c268b6679cc98c025dd8f4a2a8ce89d
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/E18_decisions.csv,107,1,43bee440c80a6ac91165ecc43a7d126ef40e5f14ab610342ebae4db79bdc8640
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/E18_figures.csv,1406,16,f689536bc31bedbc79c53d105c588d5f4344841ea112f0b3ee28dfb17b3cd263
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/E18_methods.csv,2519,31,ff709605e7028e99a264a9aaea65e6292a7b813f0a1651873ee3e4da48c8ed7e
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/E18_runs.csv,186,1,1ba171833c7b4e15c6e839619194cc9ffee6e9bf62b6ac9743f0deb2db1cc89e
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/G_Grafikler.csv,4557,46,5dddff3692f0dbc9ddb40b47d6c1befc2d5bd80480b8ec0b71134ede194c5671
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/G_Grafikler.md,8625,319,81f2a1ac76b2cdbf7bb1d3986385e29f0bcb3099c103d5767b5bd71c8a17ef78
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/N_NAVSIM.csv,2423,17,761552b4736d8ca0fb36a7d5b18aaf9802f245f238b4316dab499ecbbb071461
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/N_NAVSIM.md,4437,116,a0ed53385a0ef3a57650ad3b7d99146b6a83714f04977839a1f6d762910b1b47
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/README.md,12890,130,26318517a1335e335220b3baaa69d878af05610684aa2544c3a4e2e3618da55a
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/episodes.csv,151,1,863a6344bcd8b9282d42459faf87c92dab3a692c9719d9ca991660167333bb64
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/events.csv,167,1,0098b967acad34b0b5f8f859569c836f057856cabb003e7d5684dceecca0478b
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/plot.py,1651,34,56d6e92aa4a9531e13de42ebf8e27e49c1a73259fe30079b7437353fb7d43fe9
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/plot_input.csv,61,1,5e0336a63501d76fa2658cc6f5ae09a1b3560950e82689e7014c38e8843c3a61
../TAUDRIVE_Entegrasyon/06_Deney_Tasarimi/tasarim.py,12058,109,454d7ccc11145220a8d5933191376025f581170c6e2a7d6a5de8c7d2ed1cb364
../TAUDRIVE_Entegrasyon/07_Uygulama/README.md,4517,59,c8c207d01b484b0ba96c369c8d546c1f82784309f44ec348ba5db8ef225f7d4a
../TAUDRIVE_Entegrasyon/07_Uygulama/ilk_deney.py,3101,67,198117a1e732e683cbfc6d991a824a4b95abdb67dd52925e3a9b2432fc4e1b20
../TAUDRIVE_Entegrasyon/07_Uygulama/requirements.txt,28,2,640f7cf95d4eddc3d7aa4e638aeb57bc2fbe77d702c64f5c7378680a53fce0c7
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/gec/G16.csv,19977,242,954985d939aa9a6939fc92cf79a0e83c935987a4dac6bd07775bf4e3d7f63fd6
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/gec/aday.csv,133,7,073fda670b4720d1e7f07ea048acd56d2db287c07208e06147dde6b50c09c833
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/gec/ham.csv,4047,181,72a1f0772bad8b1f83977151456add06c37fede5f41ac1efc18a05c6a13de0dd
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/gec/karar.csv,92,2,5742e8745a5136edd4b285251d010cd672031b40955d3a1009fea6fde43b59ab
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/gec/poz.csv,6424,241,6859bef073044e6305b8fc77fe2a44bfc799a5e5aa508ce26e8cce1d75f99e0b
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/kisa/G16.csv,19572,237,2305cb4a3c9e4c6057958eb2a0a941a97f84c353c8239a1f7b5a8cfd8ea621e2
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/kisa/aday.csv,133,7,5ee195b8b4aec753ddb19ea936047a56db672eaab625c5ee40a85c61576cf7b4
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/kisa/ham.csv,4030,180,570c8bd3a938e91971b254a2bbb0debada10093fa7f1dda3a60b7f4bd7362428
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/kisa/karar.csv,85,2,41976d3a9bf09a9ebd52c6b37faa458cdc1e4750b74406769cf72bef4bf9c133
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/kisa/poz.csv,6359,241,e5c9de3cff56d466e769a035737e03eae80c64a16ed0999426bf0ebc9ab47063
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/G16.csv,19977,242,954985d939aa9a6939fc92cf79a0e83c935987a4dac6bd07775bf4e3d7f63fd6
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/G16.pdf,18831,,
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/G16.png,160399,,
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/G16.svg,70824,1785,a828f17817d33766f5a2e61a00f9cd18530e020ef36ec3b7a319bece323ba4ed
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/aday.csv,133,7,073fda670b4720d1e7f07ea048acd56d2db287c07208e06147dde6b50c09c833
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/ham.csv,4047,181,72a1f0772bad8b1f83977151456add06c37fede5f41ac1efc18a05c6a13de0dd
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/karar.csv,85,2,48ea841fbcf44b2b13323d651c4ad0c759de1ac6896a649f5b38c4d0d6109f1a
../TAUDRIVE_Entegrasyon/07_Uygulama/ornek/temel/poz.csv,6424,241,6859bef073044e6305b8fc77fe2a44bfc799a5e5aa508ce26e8cce1d75f99e0b
````

### Astra araç, test ve görsel listesi

````text
scripts/audit_astra/Bench2Drive.lock
scripts/audit_astra/C13a.json
scripts/audit_astra/C13b.json
scripts/audit_astra/C4.json
scripts/audit_astra/artifacts.csv
scripts/audit_astra/atlas.md
scripts/audit_astra/atlas.py
scripts/audit_astra/atlas_m05.py
scripts/audit_astra/atlas_tail.py
scripts/audit_astra/auto_e2e.lock
scripts/audit_astra/base.log
scripts/audit_astra/before_resume.patch
scripts/audit_astra/boundary.log
scripts/audit_astra/boundary.py
scripts/audit_astra/bridge.log
scripts/audit_astra/camera.log
scripts/audit_astra/camera.py
scripts/audit_astra/camera7.log
scripts/audit_astra/camera7_gpu0.log
scripts/audit_astra/candidates.json
scripts/audit_astra/cells.csv
scripts/audit_astra/check.sh
scripts/audit_astra/close.py
scripts/audit_astra/closure.log
scripts/audit_astra/combined.log
scripts/audit_astra/complete.log
scripts/audit_astra/config.csv
scripts/audit_astra/continuation.md
scripts/audit_astra/control.diff
scripts/audit_astra/control.log
scripts/audit_astra/control.md
scripts/audit_astra/control.py
scripts/audit_astra/control_after.log
scripts/audit_astra/control_probe.log
scripts/audit_astra/control_probe.py
scripts/audit_astra/control_profile.log
scripts/audit_astra/control_profile.py
scripts/audit_astra/control_tests.log
scripts/audit_astra/core.log
scripts/audit_astra/core.py
scripts/audit_astra/final.log
scripts/audit_astra/frames.log
scripts/audit_astra/frames.py
scripts/audit_astra/gates.log
scripts/audit_astra/health.log
scripts/audit_astra/health.py
scripts/audit_astra/infra.log
scripts/audit_astra/inventory.csv
scripts/audit_astra/inventory.py
scripts/audit_astra/lint.sh
scripts/audit_astra/lint.txt
scripts/audit_astra/lint_after.txt
scripts/audit_astra/live.log
scripts/audit_astra/live.py
scripts/audit_astra/live_frames/C13a.json
scripts/audit_astra/live_frames/C13b.json
scripts/audit_astra/live_frames/C4.json
scripts/audit_astra/live_frames/bridge.log
scripts/audit_astra/live_frames/qwen.log
scripts/audit_astra/live_frames/sim.log
scripts/audit_astra/live_frames.log
scripts/audit_astra/main.lock
scripts/audit_astra/manifest.log
scripts/audit_astra/manifest.py
scripts/audit_astra/map.md
scripts/audit_astra/navsim_v1.1.json
scripts/audit_astra/navsim_v1.1.lock
scripts/audit_astra/navsim_v2.1.2.json
scripts/audit_astra/navsim_v2.1.2.lock
scripts/audit_astra/original.log
scripts/audit_astra/paths.log
scripts/audit_astra/perturb.log
scripts/audit_astra/perturb.py
scripts/audit_astra/production.patch
scripts/audit_astra/profiles.log
scripts/audit_astra/queue_growth.log
scripts/audit_astra/qwen.log
scripts/audit_astra/qwen_drive.lock
scripts/audit_astra/recheck.sh
scripts/audit_astra/recogdrive.lock
scripts/audit_astra/refresh.log
scripts/audit_astra/render.log
scripts/audit_astra/render.py
scripts/audit_astra/resume.log
scripts/audit_astra/resume.py
scripts/audit_astra/rl.md
scripts/audit_astra/rl.patch
scripts/audit_astra/rl_e4_e5_real_navsim_semantics.before
scripts/audit_astra/rl_e6_cvar_ppo_training.before
scripts/audit_astra/rl_e6_real_navsim_cvar_ppo.before
scripts/audit_astra/rl_results.txt
scripts/audit_astra/rl_suite.txt
scripts/audit_astra/rl_tests.txt
scripts/audit_astra/rl_validated.txt
scripts/audit_astra/rl_verify.py
scripts/audit_astra/runtime.log
scripts/audit_astra/runtime.py
scripts/audit_astra/score.log
scripts/audit_astra/score.py
scripts/audit_astra/score_first.log
scripts/audit_astra/sim.log
scripts/audit_astra/split_diagnostic.json
scripts/audit_astra/static.csv
scripts/audit_astra/static_before.csv
scripts/audit_astra/status.log
scripts/audit_astra/system.md
scripts/audit_astra/verified.log
scripts/audit_astra/verify.log
scripts/audit_astra/verify.py
scripts/audit_astra/weights.csv
scripts/audit_astra/weights.py
tests/audit_astra/test_control.py
tests/audit_astra/test_gates.py
tests/audit_astra/test_resume.py
tests/audit_astra/test_rl_replay.py
outputs/figures/audit_astra/C13a.csv
outputs/figures/audit_astra/C13b.csv
outputs/figures/audit_astra/C4.csv
outputs/figures/audit_astra/atlas_calibration.csv
outputs/figures/audit_astra/atlas_calibration.png
outputs/figures/audit_astra/atlas_carla.csv
outputs/figures/audit_astra/atlas_failure.png
outputs/figures/audit_astra/atlas_g17.png
outputs/figures/audit_astra/atlas_nav.csv
outputs/figures/audit_astra/atlas_nav_bev.png
outputs/figures/audit_astra/atlas_oracle.png
outputs/figures/audit_astra/atlas_risk.png
outputs/figures/audit_astra/atlas_runtime.png
outputs/figures/audit_astra/atlas_stats.csv
outputs/figures/audit_astra/atlas_tail.csv
outputs/figures/audit_astra/boundary.csv
outputs/figures/audit_astra/control_profile.csv
outputs/figures/audit_astra/control_soak.csv
outputs/figures/audit_astra/control_soak.png
outputs/figures/audit_astra/control_solves.csv
outputs/figures/audit_astra/control_solves_before.csv
outputs/figures/audit_astra/core/G01.pdf
outputs/figures/audit_astra/core/G01.png
outputs/figures/audit_astra/core/G01.svg
outputs/figures/audit_astra/core/G02.csv
outputs/figures/audit_astra/core/G02.pdf
outputs/figures/audit_astra/core/G02.png
outputs/figures/audit_astra/core/G02.svg
outputs/figures/audit_astra/core/G02_coverage.csv
outputs/figures/audit_astra/core/G03.csv
outputs/figures/audit_astra/core/G03.pdf
outputs/figures/audit_astra/core/G03.png
outputs/figures/audit_astra/core/G03.svg
outputs/figures/audit_astra/core/G04.csv
outputs/figures/audit_astra/core/G04.pdf
outputs/figures/audit_astra/core/G04.png
outputs/figures/audit_astra/core/G04.svg
outputs/figures/audit_astra/core/G05.csv
outputs/figures/audit_astra/core/G05.pdf
outputs/figures/audit_astra/core/G05.png
outputs/figures/audit_astra/core/G05.svg
outputs/figures/audit_astra/core/G06.csv
outputs/figures/audit_astra/core/G06.pdf
outputs/figures/audit_astra/core/G06.png
outputs/figures/audit_astra/core/G06.svg
outputs/figures/audit_astra/core/G07.csv
outputs/figures/audit_astra/core/G07.pdf
outputs/figures/audit_astra/core/G07.png
outputs/figures/audit_astra/core/G07.svg
outputs/figures/audit_astra/core/G08.csv
outputs/figures/audit_astra/core/G08.pdf
outputs/figures/audit_astra/core/G08.png
outputs/figures/audit_astra/core/G08.svg
outputs/figures/audit_astra/core/G13.csv
outputs/figures/audit_astra/core/G13.pdf
outputs/figures/audit_astra/core/G13.png
outputs/figures/audit_astra/core/G13.svg
outputs/figures/audit_astra/core/G14.csv
outputs/figures/audit_astra/core/G14.pdf
outputs/figures/audit_astra/core/G14.png
outputs/figures/audit_astra/core/G14.svg
outputs/figures/audit_astra/core/G15.csv
outputs/figures/audit_astra/core/G15.pdf
outputs/figures/audit_astra/core/G15.png
outputs/figures/audit_astra/core/G15.svg
outputs/figures/audit_astra/core/G16.csv
outputs/figures/audit_astra/core/G16.pdf
outputs/figures/audit_astra/core/G16.png
outputs/figures/audit_astra/core/G16.svg
outputs/figures/audit_astra/core/G19.csv
outputs/figures/audit_astra/core/G19.pdf
outputs/figures/audit_astra/core/G19.png
outputs/figures/audit_astra/core/G19.svg
outputs/figures/audit_astra/core/G19_e7_residual.csv
outputs/figures/audit_astra/core/G20.csv
outputs/figures/audit_astra/core/G20.pdf
outputs/figures/audit_astra/core/G20.png
outputs/figures/audit_astra/core/G20.svg
outputs/figures/audit_astra/core/G20_age.csv
outputs/figures/audit_astra/core/G22.csv
outputs/figures/audit_astra/core/G22.pdf
outputs/figures/audit_astra/core/G22.png
outputs/figures/audit_astra/core/G22.svg
outputs/figures/audit_astra/core/G22_faults.csv
outputs/figures/audit_astra/core/G25.csv
outputs/figures/audit_astra/core/G25.pdf
outputs/figures/audit_astra/core/G25.png
outputs/figures/audit_astra/core/G25.svg
outputs/figures/audit_astra/core/G44.csv
outputs/figures/audit_astra/core/G44.pdf
outputs/figures/audit_astra/core/G44.png
outputs/figures/audit_astra/core/G44.svg
outputs/figures/audit_astra/core/T03_navsim_v1_1.csv
outputs/figures/audit_astra/core/T04_navsim_v2_1_2.csv
outputs/figures/audit_astra/core/T09_xai.csv
outputs/figures/audit_astra/core/T18_errors_traceability.csv
outputs/figures/audit_astra/edges.csv
outputs/figures/audit_astra/frames.png
outputs/figures/audit_astra/paired.png
outputs/figures/audit_astra/paired_1.1.csv
outputs/figures/audit_astra/paired_2.1.2.csv
outputs/figures/audit_astra/perturb.csv
outputs/figures/audit_astra/rebuilt/G11.csv
outputs/figures/audit_astra/rebuilt/G11.pdf
outputs/figures/audit_astra/rebuilt/G11.png
outputs/figures/audit_astra/rebuilt/G11.svg
outputs/figures/audit_astra/rebuilt/G17.csv
outputs/figures/audit_astra/rebuilt/G17.pdf
outputs/figures/audit_astra/rebuilt/G17.png
outputs/figures/audit_astra/rebuilt/G17.svg
outputs/figures/audit_astra/rebuilt/G21.csv
outputs/figures/audit_astra/rebuilt/G21.pdf
outputs/figures/audit_astra/rebuilt/G21.png
outputs/figures/audit_astra/rebuilt/G21.svg
outputs/figures/audit_astra/rebuilt/G23.csv
outputs/figures/audit_astra/rebuilt/G23.pdf
outputs/figures/audit_astra/rebuilt/G23.png
outputs/figures/audit_astra/rebuilt/G23.svg
outputs/figures/audit_astra/rebuilt/G30.csv
outputs/figures/audit_astra/rebuilt/G30.pdf
outputs/figures/audit_astra/rebuilt/G30.png
outputs/figures/audit_astra/rebuilt/G30.svg
outputs/figures/audit_astra/rebuilt/G31.csv
outputs/figures/audit_astra/rebuilt/G31.pdf
outputs/figures/audit_astra/rebuilt/G31.png
outputs/figures/audit_astra/rebuilt/G31.svg
outputs/figures/audit_astra/rebuilt/G34.csv
outputs/figures/audit_astra/rebuilt/G34.pdf
outputs/figures/audit_astra/rebuilt/G34.png
outputs/figures/audit_astra/rebuilt/G34.svg
outputs/figures/audit_astra/rebuilt/G35.csv
outputs/figures/audit_astra/rebuilt/G35.pdf
outputs/figures/audit_astra/rebuilt/G35.png
outputs/figures/audit_astra/rebuilt/G35.svg
outputs/figures/audit_astra/rebuilt/G36.csv
outputs/figures/audit_astra/rebuilt/G36.pdf
outputs/figures/audit_astra/rebuilt/G36.png
outputs/figures/audit_astra/rebuilt/G36.svg
outputs/figures/audit_astra/rebuilt/G37.csv
outputs/figures/audit_astra/rebuilt/G37.pdf
outputs/figures/audit_astra/rebuilt/G37.png
outputs/figures/audit_astra/rebuilt/G37.svg
outputs/figures/audit_astra/rebuilt/G38.csv
outputs/figures/audit_astra/rebuilt/G38.pdf
outputs/figures/audit_astra/rebuilt/G38.png
outputs/figures/audit_astra/rebuilt/G38.svg
outputs/figures/audit_astra/rebuilt/G39.csv
outputs/figures/audit_astra/rebuilt/G39.pdf
outputs/figures/audit_astra/rebuilt/G39.png
outputs/figures/audit_astra/rebuilt/G39.svg
outputs/figures/audit_astra/rebuilt/G40.csv
outputs/figures/audit_astra/rebuilt/G40.pdf
outputs/figures/audit_astra/rebuilt/G40.png
outputs/figures/audit_astra/rebuilt/G40.svg
outputs/figures/audit_astra/rebuilt/G41.csv
outputs/figures/audit_astra/rebuilt/G41.pdf
outputs/figures/audit_astra/rebuilt/G41.png
outputs/figures/audit_astra/rebuilt/G41.svg
outputs/figures/audit_astra/rebuilt/G42.csv
outputs/figures/audit_astra/rebuilt/G42.pdf
outputs/figures/audit_astra/rebuilt/G42.png
outputs/figures/audit_astra/rebuilt/G42.svg
outputs/figures/audit_astra/rebuilt/G43.csv
outputs/figures/audit_astra/rebuilt/G43.pdf
outputs/figures/audit_astra/rebuilt/G43.png
outputs/figures/audit_astra/rebuilt/G43.svg
outputs/figures/audit_astra/rebuilt/G45.csv
outputs/figures/audit_astra/rebuilt/G45.pdf
outputs/figures/audit_astra/rebuilt/G45.png
outputs/figures/audit_astra/rebuilt/G45.svg
outputs/figures/audit_astra/rebuilt/T05_kitscenes.csv
outputs/figures/audit_astra/rebuilt/T06_carla.csv
outputs/figures/audit_astra/rebuilt/T11_compute_cost.csv
outputs/figures/audit_astra/rebuilt/T13_data_iteration.csv
outputs/figures/audit_astra/rebuilt/T13_representation_data_loop.csv
outputs/figures/audit_astra/rebuilt/T14_human_eval.csv
outputs/figures/audit_astra/rebuilt/T15_system_scores.csv
outputs/figures/audit_astra/rebuilt/T16_safety_comfort.csv
outputs/figures/audit_astra/rebuilt/T17_efficiency_generalization.csv
outputs/figures/audit_astra/rebuilt/TAUDRIVE_Measured_Atlas.pdf
outputs/figures/audit_astra/rebuilt/g2_qwen_drive_proposer_eval.json
outputs/figures/audit_astra/rl_calibration.csv
outputs/figures/audit_astra/rl_calibration.png
outputs/figures/audit_astra/rl_replay.csv
outputs/figures/audit_astra/runtime.csv
outputs/figures/audit_astra/runtime.png
````

### scripts/audit_astra/complete.log

````text
============================= test session starts ==============================
platform linux -- Python 3.10.12, pytest-9.2.0, pluggy-1.7.0 -- /home/otonom/Desktop/FH/Academic/Thesis/tdrive/.venv/bin/python
rootdir: /home/otonom/Desktop/FH/Academic/Thesis/tdrive
configfile: pyproject.toml
plugins: anyio-4.16.0, hydra-core-1.3.8
collecting ... collected 243 items

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace PASSED [  0%]
tests/test_carla_server_full_m00_m23.py::test_m00_leakage_rejection_live_server PASSED [  0%]
tests/test_carla_server_full_m00_m23.py::test_m06_grounding_visible_occluded_stale_and_irrelevant_light PASSED [  1%]
tests/test_carla_server_full_m00_m23.py::test_m22_guardian_rejects_late_solve_and_wrong_generation PASSED [  1%]
tests/test_m00.py::ObservationTests::test_boolean_timestamp_is_rejected PASSED [  2%]
tests/test_m00.py::ObservationTests::test_duplicate_sequence_is_rejected PASSED [  2%]
tests/test_m00.py::ObservationTests::test_empty_camera_history_is_rejected PASSED [  2%]
tests/test_m00.py::ObservationTests::test_equal_capture_times_with_distinct_sequences_are_valid PASSED [  3%]
tests/test_m00.py::ObservationTests::test_equal_capture_times_without_sequence_are_rejected PASSED [  3%]
tests/test_m00.py::ObservationTests::test_future_camera_is_rejected_without_substitution PASSED [  4%]
tests/test_m00.py::ObservationTests::test_future_ego_position_is_rejected PASSED [  4%]
tests/test_m00.py::ObservationTests::test_future_pedestrian_position_blocks_model_and_logs_one_violation PASSED [  4%]
tests/test_m00.py::ObservationTests::test_missing_provenance_is_rejected PASSED [  5%]
tests/test_m00.py::ObservationTests::test_nested_future_label_is_rejected PASSED [  5%]
tests/test_m00.py::ObservationTests::test_nonfinite_route_is_rejected PASSED [  6%]
tests/test_m00.py::ObservationTests::test_reference_metadata_must_match PASSED [  6%]
tests/test_m00.py::ObservationTests::test_rejected_decision_survives_later_success PASSED [  6%]
tests/test_m00.py::ObservationTests::test_unknown_reference_is_rejected PASSED [  7%]
tests/test_m00.py::ObservationTests::test_valid_snapshot_is_sorted_immutable_and_audited PASSED [  7%]
tests/test_m01.py::SceneTests::test_age_boundary_sequence_and_input_order PASSED [  8%]
tests/test_m01.py::SceneTests::test_interpolation_is_bounded_and_causal PASSED [  8%]
tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration 
tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration PASSED [  9%]
tests/test_m01.py::SceneTests::test_missing_front_disables_b_and_skips_reader PASSED [  9%]
tests/test_m01.py::SceneTests::test_round_trip_tolerance_axes_and_double_transform PASSED [  9%]
tests/test_m01.py::SceneTests::test_shared_image_rgb_crop_scale_and_intrinsics PASSED [ 10%]
tests/test_m01.py::SceneTests::test_shift_and_drop_do_not_select_future PASSED [ 10%]
tests/test_m02.py::TestIndependentEvidence::test_dataset_checks_are_injected_separately PASSED [ 11%]
tests/test_m02.py::TestIndependentEvidence::test_flag_preserves_primary_and_captures_before_cleanup PASSED [ 11%]
tests/test_m02.py::TestIndependentEvidence::test_future_source_is_rejected PASSED [ 11%]
tests/test_m02.py::TestIndependentEvidence::test_green_for_another_lane_is_not_ego_green PASSED [ 12%]
tests/test_m02.py::TestIndependentEvidence::test_missing_motion_and_c10_plan PASSED [ 12%]
tests/test_m02.py::TestIndependentEvidence::test_occluded_actor_is_retained_with_false_visibility PASSED [ 13%]
tests/test_m02.py::TestIndependentEvidence::test_reused_identity_rejects_stale_motion PASSED [ 13%]
tests/test_m02.py::TestIndependentEvidence::test_track_id_change_is_explicit PASSED [ 13%]
tests/test_m03.py::TeacherTests::test_command_fields_are_never_exposed_as_claims PASSED [ 14%]
tests/test_m03.py::TeacherTests::test_disallowed_camera_and_backend_failure_are_unavailable PASSED [ 14%]
tests/test_m03.py::TeacherTests::test_late_and_malformed_responses_are_distinct_and_audited PASSED [ 15%]
tests/test_m03.py::TeacherTests::test_missing_reply_does_not_block_physical_evidence PASSED [ 15%]
tests/test_m03.py::TeacherTests::test_old_generation_reply_cannot_join_new_decision PASSED [ 16%]
tests/test_m03.py::TeacherTests::test_one_word_change_invalidates_cached_response PASSED [ 16%]
tests/test_m03.py::TeacherTests::test_sharing_requires_all_three_matching_inputs PASSED [ 16%]
tests/test_m03.py::TeacherTests::test_time_model_processor_and_settings_invalidate_key PASSED [ 17%]
tests/test_m04.py::ParseClaimsTests::test_ambiguity_and_source_spans PASSED [ 17%]
tests/test_m04.py::ParseClaimsTests::test_horizons_distinguish_predictions PASSED [ 18%]
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected 
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected PASSED [ 18%]
tests/test_m04.py::ParseClaimsTests::test_only_actor_proposition_id_changes PASSED [ 18%]
tests/test_m04.py::ParseClaimsTests::test_visibility_to_absence_mapping_is_rejected PASSED [ 19%]
tests/test_m05.py::CompactTests::test_calibration_requires_training_and_reports_each_horizon PASSED [ 19%]
tests/test_m05.py::CompactTests::test_future_payload_is_never_read PASSED [ 20%]
tests/test_m05.py::CompactTests::test_horizon_shuffle_negative_control PASSED [ 20%]
tests/test_m05.py::CompactTests::test_masked_target_changes_neither_loss_nor_gradients PASSED [ 20%]
tests/test_m05.py::CompactTests::test_provenance_scene_split_and_claim_adapter PASSED [ 21%]
tests/test_m06.py::GroundingTests::test_compact_future_requires_matching_forecast_and_groups_families PASSED [ 21%]
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses 
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses PASSED [ 22%]
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs 
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs PASSED [ 22%]
tests/test_m07.py::FlowTests::test_modes_and_shared_cost PASSED          [ 23%]
tests/test_m07.py::FlowTests::test_repeat_diversity_horizon_and_batch_equivalence PASSED [ 23%]
tests/test_m07.py::FlowTests::test_single_candidate_synthetic_reference_deviation PASSED [ 23%]
tests/test_m08.py::DiffusionTests::test_carla_and_aligned_views_use_live_pixels PASSED [ 24%]
tests/test_m08.py::DiffusionTests::test_changed_camera_changes_features_and_fails_parity PASSED [ 24%]
tests/test_m08.py::DiffusionTests::test_first_divergence_and_tolerance PASSED [ 25%]
tests/test_m08.py::DiffusionTests::test_recorded_memory_parity_and_three_candidates PASSED [ 25%]
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape 
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape PASSED [ 25%]
tests/test_m09.py::CanonicalTests::test_circle_common_knots_and_unwrapped_heading PASSED [ 26%]
tests/test_m09.py::CanonicalTests::test_decision_frame_and_remaining_support PASSED [ 26%]
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected 
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected PASSED     [ 27%]
tests/test_m09.py::CanonicalTests::test_missing_duplicate_and_late PASSED [ 27%]
tests/test_m09.py::CanonicalTests::test_short_candidate_has_no_extrapolation PASSED [ 27%]
tests/test_m10.py::FeatureTests::test_aligned_modes_collision_and_clearance PASSED [ 28%]
tests/test_m10.py::FeatureTests::test_paired_ablation_reuses_solver_results_and_preserves_mask PASSED [ 28%]
tests/test_m10.py::FeatureTests::test_physical_rejection_survives_ablation_and_scales_are_checked PASSED [ 29%]
tests/test_m10.py::FeatureTests::test_solver_failure_is_distinct_from_missing_measurement PASSED [ 29%]
tests/test_m10.py::FeatureTests::test_unsupported_motion_and_invalid_candidate_fail_closed PASSED [ 30%]
tests/test_m11.py::SelectorTests::test_all_masked_skips_normalization_and_sampling_and_preserves_cost PASSED [ 30%]
tests/test_m11.py::SelectorTests::test_attention_and_separate_value_heads PASSED [ 30%]
tests/test_m11.py::SelectorTests::test_episode_boundary_resets_memory_and_previous_feedback PASSED [ 31%]
tests/test_m11.py::SelectorTests::test_invalid_candidates_never_receive_mass PASSED [ 31%]
tests/test_m11.py::SelectorTests::test_ppo_clipping_and_replay_support_guard PASSED [ 32%]
tests/test_m11.py::SelectorTests::test_report_includes_failed_cycle_in_upper_tail PASSED [ 32%]
tests/test_m11.py::SelectorTests::test_supervised_ranking_improves_expert_probability PASSED [ 32%]
tests/test_m11.py::SelectorTests::test_unchanged_joint_policy_ratio_is_one_without_resampling PASSED [ 33%]
tests/test_m12.py::ResidualTests::test_interior_speed_violation_reaches_m13 PASSED [ 33%]
tests/test_m12.py::ResidualTests::test_invalid_inputs_are_rejected PASSED [ 34%]
tests/test_m12.py::ResidualTests::test_saturated_draw_has_finite_log_probability PASSED [ 34%]
tests/test_m12.py::ResidualTests::test_speed_integration_and_local_normal PASSED [ 34%]
tests/test_m12.py::ResidualTests::test_zero_preserves_raw_path_and_joint_density PASSED [ 35%]
tests/test_m13.py::SupervisorTests::test_body_road_boundary_and_stale_evidence PASSED [ 35%]
tests/test_m13.py::SupervisorTests::test_clear_endpoints_midpoint_collision_and_invalid_original PASSED [ 36%]
tests/test_m13.py::SupervisorTests::test_dynamic_crossing_between_grid_samples PASSED [ 36%]
tests/test_m13.py::SupervisorTests::test_dynamic_limits_and_discontinuity PASSED [ 37%]
tests/test_m13.py::SupervisorTests::test_empty_pool_independent_and_fresh_identity PASSED [ 37%]
tests/test_m13.py::SupervisorTests::test_invalid_original_never_returned_when_all_fail PASSED [ 37%]
tests/test_m13.py::SupervisorTests::test_time_alignment_and_prediction_support PASSED [ 38%]
tests/test_m14.py::TestM14::test_dynamic_turn_has_correct_force_and_moment_sign PASSED [ 38%]
tests/test_m14.py::TestM14::test_late_success_is_auditable_but_has_no_command PASSED [ 39%]
tests/test_m14.py::TestM14::test_nonfinite_and_hard_limit_candidates_are_rejected 
tests/test_m14.py::TestM14::test_nonfinite_and_hard_limit_candidates_are_rejected PASSED [ 39%]
tests/test_m14.py::TestM14::test_rejected_reference_does_not_invoke_solver PASSED [ 39%]
tests/test_m14.py::TestM14::test_shift_and_reset_on_episode_or_reference_discontinuity PASSED [ 40%]
tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference 
tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference PASSED [ 40%]
tests/test_m14.py::TestM14::test_tracking_slack_is_bounded_and_logged PASSED [ 41%]
tests/test_m15.py::WriterTests::test_braking_sign_and_calibration_curves PASSED [ 41%]
tests/test_m15.py::WriterTests::test_concurrent_replay_has_one_delivery PASSED [ 41%]
tests/test_m15.py::WriterTests::test_delivery_exception_does_not_allow_retry PASSED [ 42%]
tests/test_m15.py::WriterTests::test_expiry_during_construction_prevents_delivery PASSED [ 42%]
tests/test_m15.py::WriterTests::test_expiry_is_exclusive PASSED          [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected 
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected PASSED [ 43%]
tests/test_m15.py::WriterTests::test_inactive_cycle_is_rejected PASSED   [ 44%]
tests/test_m15.py::WriterTests::test_physical_integration_and_observation PASSED [ 44%]
tests/test_m15.py::WriterTests::test_return_mode_never_calls_simulator PASSED [ 44%]
tests/test_m15.py::WriterTests::test_same_authorization_is_delivered_once PASSED [ 45%]
tests/test_m15.py::WriterTests::test_unauthorized_cycle_never_writes 
tests/test_m15.py::WriterTests::test_unauthorized_cycle_never_writes PASSED [ 45%]
tests/test_m16.py::SchedulerTests::test_bounded_queue_replaces_waiting_work_and_rejects_overflow PASSED [ 46%]
tests/test_m16.py::SchedulerTests::test_conditional_plan_and_injected_interfaces PASSED [ 46%]
tests/test_m16.py::SchedulerTests::test_expiration_and_worker_failure_are_explicit PASSED [ 46%]
tests/test_m16.py::SchedulerTests::test_p0_timeout_marks_missing_and_records_wait PASSED [ 47%]
tests/test_m16.py::SchedulerTests::test_p0_wait_is_wall_time_only PASSED [ 47%]
tests/test_m16.py::SchedulerTests::test_reject_backwards_simulation_clock PASSED [ 48%]
tests/test_m16.py::SchedulerTests::test_reordered_responses_cannot_replace_newer_generation PASSED [ 48%]
tests/test_m16.py::SchedulerTests::test_same_history_for_all_policies PASSED [ 48%]
tests/test_m16.py::SchedulerTests::test_stopped_worker_is_missing_even_after_late_completion PASSED [ 49%]
tests/test_m17.py::DecisionTraceTests::test_alternative_has_exactly_one_authorization 
tests/test_m17.py::DecisionTraceTests::test_alternative_has_exactly_one_authorization PASSED [ 49%]
tests/test_m17.py::DecisionTraceTests::test_checkpoint_snapshot_and_injected_export PASSED [ 50%]
tests/test_m17.py::DecisionTraceTests::test_distinct_integrity_failures PASSED [ 50%]
tests/test_m17.py::DecisionTraceTests::test_first_divergence_and_prefix PASSED [ 51%]
tests/test_m17.py::DecisionTraceTests::test_invalid_lineage_and_canonical_metadata PASSED [ 51%]
tests/test_m17.py::DecisionTraceTests::test_rejected_path_and_selected_unwritten_candidate PASSED [ 51%]
tests/test_m18.py::ReplayTests::test_changed_proposal_rejection_and_fallback_with_same_command PASSED [ 52%]
tests/test_m18.py::ReplayTests::test_unrelated_claim_and_ineffective_status_are_negative_controls 
tests/test_m18.py::ReplayTests::test_unrelated_claim_and_ineffective_status_are_negative_controls PASSED [ 52%]
tests/test_m18.py::ReplayTests::test_unreproducible_case_is_excluded_before_intervention PASSED [ 53%]
tests/test_m19.py::EvaluationTests::test_missing_crashed_and_unsupported_runs PASSED [ 53%]
tests/test_m19.py::EvaluationTests::test_versioned_caches_and_clustered_pairs PASSED [ 53%]
tests/test_m20.py::BaselineAdapterTests::test_control_only_privileged_agent_has_native_panel PASSED [ 54%]
tests/test_m20.py::BaselineAdapterTests::test_missing_sensor_blocks_native_and_shared_evaluation PASSED [ 54%]
tests/test_m20.py::BaselineAdapterTests::test_native_and_adapter_agree_on_same_fixture PASSED [ 55%]
tests/test_m20.py::BaselineAdapterTests::test_unsupported_horizon_preserves_native_metrics PASSED [ 55%]
tests/test_m21.py::DatasetTests::test_missing_nurec_asset_names_the_asset PASSED [ 55%]
tests/test_m21.py::DatasetTests::test_reencoded_log_copy_in_test_aborts_build PASSED [ 56%]
tests/test_m21.py::DatasetTests::test_training_batch_deduplicates_and_matches_baseline_budget PASSED [ 56%]
tests/test_m21.py::DatasetTests::test_transfer_table_records_frozen_and_separate_retrained_runs PASSED [ 57%]
tests/test_m22.py::GuardianTests::test_authorize_alternative_is_final PASSED [ 57%]
tests/test_m22.py::GuardianTests::test_authorize_missing_evidence PASSED [ 58%]
tests/test_m22.py::GuardianTests::test_authorize_rejects_wrong_generation PASSED [ 58%]
tests/test_m22.py::GuardianTests::test_clock_regression_and_stale_cycle PASSED [ 58%]
tests/test_m22.py::GuardianTests::test_concurrent_finalization PASSED    [ 59%]
tests/test_m22.py::GuardianTests::test_fail_closed 
tests/test_m22.py::GuardianTests::test_fail_closed PASSED                [ 59%]
tests/test_m22.py::GuardianTests::test_invalid_commands 
tests/test_m22.py::GuardianTests::test_invalid_commands PASSED           [ 60%]
tests/test_m22.py::GuardianTests::test_late_primary PASSED               [ 60%]
tests/test_m22.py::GuardianTests::test_primary_and_expiration PASSED     [ 60%]
tests/test_m22.py::GuardianTests::test_repeated_finalization PASSED      [ 61%]
tests/test_m22.py::GuardianTests::test_stalled_solver_and_late_success PASSED [ 61%]
tests/test_m22.py::GuardianTests::test_wrong_generation PASSED           [ 62%]
tests/test_m23.py::PropagationTests::test_age_support_and_no_double_motion PASSED [ 62%]
tests/test_m23.py::PropagationTests::test_alignment_and_variable_step_fallback PASSED [ 62%]
tests/test_m23.py::PropagationTests::test_error_curve_and_immutable_evidence PASSED [ 63%]
tests/test_m23.py::PropagationTests::test_exhaustion_drop_and_identity_are_separate PASSED [ 63%]
tests/test_m23.py::PropagationTests::test_m02_rejects_motion_for_reused_id PASSED [ 64%]
tests/test_m23.py::PropagationTests::test_native_alignment_and_distinct_forecast_start PASSED [ 64%]
tests/test_m23.py::PropagationTests::test_rejects_future_measurement_and_unsorted_samples PASSED [ 65%]
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve PASSED [ 65%]
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_casadi_tracks_straight_and_curve_better_or_equal_shooting PASSED [ 65%]
tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_compact_semantic_profile_p2_and_learned_selector PASSED [ 66%]
tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_fault_injection_late_solve_rejected_by_m22 PASSED [ 66%]
tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_fault_injection_wrong_generation_rejected_by_m22 PASSED [ 67%]
tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_four_canonical_fixtures_p0_casadi PASSED [ 67%]
tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_all_masked_cycle_produces_no_nan_and_excluded_from_actor PASSED [ 67%]
tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_cvar_lagrangian_update_increases_lambda_on_tail_violation PASSED [ 68%]
tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_squashed_gaussian_saturation_remains_finite_and_bounded PASSED [ 68%]
tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_unchanged_policy_importance_ratio_is_unity PASSED [ 69%]
tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_angle_unwrap_across_pi_boundary PASSED [ 69%]
tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_carla_ego_round_trip PASSED [ 69%]
tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_clock_domain_isolation PASSED [ 70%]
tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_reexpress_old_plan_into_new_ego PASSED [ 70%]
tests/replay/test_deterministic_replay.py::TestDeterministicReplay::test_identical_inputs_produce_zero_trace_divergence PASSED [ 71%]
tests/replay/test_deterministic_replay.py::TestDeterministicReplay::test_injected_delay_triggers_exact_first_divergence_at_solve PASSED [ 71%]
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed PASSED [ 72%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-0.0] PASSED [ 72%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-0.7853981633974483] PASSED [ 72%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-1.5707963267948966] PASSED [ 73%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05--3.141592653589793] PASSED [ 73%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-0.0] PASSED [ 74%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-0.7853981633974483] PASSED [ 74%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-1.5707963267948966] PASSED [ 74%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0--3.141592653589793] PASSED [ 75%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-0.0] PASSED [ 75%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-0.7853981633974483] PASSED [ 76%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-1.5707963267948966] PASSED [ 76%]
tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05--3.141592653589793] PASSED [ 76%]
tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[1] PASSED [ 77%]
tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[2] PASSED [ 77%]
tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[3] PASSED [ 78%]
tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[4] PASSED [ 78%]
tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[-1] PASSED [ 79%]
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary PASSED [ 79%]
tests/audit_astra/test_gates.py::test_mirror[-540] PASSED                [ 79%]
tests/audit_astra/test_gates.py::test_mirror[-180] PASSED                [ 80%]
tests/audit_astra/test_gates.py::test_mirror[-179.999] PASSED            [ 80%]
tests/audit_astra/test_gates.py::test_mirror[0] PASSED                   [ 81%]
tests/audit_astra/test_gates.py::test_mirror[179.999] PASSED             [ 81%]
tests/audit_astra/test_gates.py::test_mirror[180] PASSED                 [ 81%]
tests/audit_astra/test_gates.py::test_mirror[540] PASSED                 [ 82%]
tests/audit_astra/test_gates.py::test_m13_reject_cannot_be_promoted PASSED [ 82%]
tests/audit_astra/test_gates.py::test_repro_pins PASSED                  [ 83%]
tests/audit_astra/test_gates.py::test_golden[P0] PASSED                  [ 83%]
tests/audit_astra/test_gates.py::test_golden[P1] PASSED                  [ 83%]
tests/audit_astra/test_gates.py::test_golden[P2] PASSED                  [ 84%]
tests/audit_astra/test_gates.py::test_golden[P3] PASSED                  [ 84%]
tests/audit_astra/test_gates.py::test_xai_export PASSED                  [ 85%]
tests/audit_astra/test_gates.py::test_completion[0] PASSED               [ 85%]
tests/audit_astra/test_gates.py::test_completion[35] PASSED              [ 86%]
tests/audit_astra/test_gates.py::test_completion[60] PASSED              [ 86%]
tests/audit_astra/test_gates.py::test_completion[99] PASSED              [ 86%]
tests/audit_astra/test_gates.py::test_completion[100] PASSED             [ 87%]
tests/audit_astra/test_gates.py::test_stalled_queue PASSED               [ 87%]
tests/audit_astra/test_gates.py::test_session_disjoint PASSED            [ 88%]
tests/audit_astra/test_gates.py::test_locked_protocol_cannot_be_recreated PASSED [ 88%]
tests/audit_astra/test_gates.py::test_teacher_shared_error_falls_back PASSED [ 88%]
tests/audit_astra/test_gates.py::test_lazy_schema_exports PASSED         [ 89%]
tests/audit_astra/test_resume.py::test_blind_pairing[1.1] PASSED         [ 89%]
tests/audit_astra/test_resume.py::test_blind_pairing[2.1.2] PASSED       [ 90%]
tests/audit_astra/test_resume.py::test_recorded_authority[C13a-56-83] PASSED [ 90%]
tests/audit_astra/test_resume.py::test_recorded_authority[C13b-51-109] PASSED [ 90%]
tests/audit_astra/test_resume.py::test_recorded_authority[C4-0-10] PASSED [ 91%]
tests/audit_astra/test_resume.py::test_distinct_outcomes[0-0-0-0] PASSED [ 91%]
tests/audit_astra/test_resume.py::test_distinct_outcomes[35-24.99-0-0] PASSED [ 92%]
tests/audit_astra/test_resume.py::test_distinct_outcomes[35-25-0-1] PASSED [ 92%]
tests/audit_astra/test_resume.py::test_distinct_outcomes[100-95-1-0] PASSED [ 93%]
tests/audit_astra/test_resume.py::test_missing_actor_is_not_a_camera_experiment PASSED [ 93%]
tests/audit_astra/test_resume.py::test_iteration_refuses_shared_session PASSED [ 93%]
tests/audit_astra/test_resume.py::test_staleness_at_nonzero_origin[500-CONTRADICTED] PASSED [ 94%]
tests/audit_astra/test_resume.py::test_staleness_at_nonzero_origin[501-STALE] PASSED [ 94%]
tests/audit_astra/test_rl_replay.py::test_delayed_expert_cost_causality PASSED [ 95%]
tests/audit_astra/test_rl_replay.py::test_recurrent_batch[True] PASSED   [ 95%]
tests/audit_astra/test_rl_replay.py::test_recurrent_batch[False] PASSED  [ 95%]
tests/audit_astra/test_rl_replay.py::test_cvar_fractional_tail[_cvar] PASSED [ 96%]
tests/audit_astra/test_rl_replay.py::test_cvar_fractional_tail[empirical_cvar] PASSED [ 96%]
tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs0] PASSED    [ 97%]
tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs1] PASSED    [ 97%]
tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs2] PASSED    [ 97%]
tests/audit_astra/test_rl_replay.py::test_m05_input_causality PASSED     [ 98%]
tests/audit_astra/test_rl_replay.py::test_no_missing_log_skipped PASSED  [ 98%]
tests/audit_astra/test_rl_replay.py::test_split_lock PASSED              [ 99%]
tests/audit_astra/test_rl_replay.py::test_training_refuses_shared_origin[experiments.e4_e5_real_navsim_semantics] PASSED [ 99%]
tests/audit_astra/test_rl_replay.py::test_training_refuses_shared_origin[experiments.e6_real_navsim_cvar_ppo] PASSED [100%]

=============================== warnings summary ===============================
tests/test_carla_server_full_m00_m23.py: 3 warnings
tests/integration/test_acados_nmpc.py: 3 warnings
tests/audit_astra/test_control.py: 6 warnings
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1145: DeprecationWarning: Call to deprecated function (or staticmethod) N. (Use `ocp.solver_options.N` instead.) -- Deprecated since version 0.4.0.
    elif opts.N_horizon is not None and dims.N is not None and opts.N_horizon != dims.N:

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) ext_fun_compile_flags. (Use AcadosOcp.code_gen_options.ext_fun_compile_flags instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) ext_fun_expand_constr. (Use AcadosOcp.code_gen_options.ext_fun_expand_constr instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) ext_fun_expand_cost. (Use AcadosOcp.code_gen_options.ext_fun_expand_cost instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) ext_fun_expand_precompute. (Use AcadosOcp.code_gen_options.ext_fun_expand_precompute instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) ext_fun_expand_dyn. (Use AcadosOcp.code_gen_options.ext_fun_expand_dyn instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) model_external_shared_lib_dir. (Use AcadosOcp.code_gen_options.model_external_shared_lib_dir instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) model_external_shared_lib_name. (Use AcadosOcp.code_gen_options.model_external_shared_lib_name instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) with_solution_sens_wrt_params. (Use AcadosOcp.code_gen_options.with_solution_sens_wrt_params instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) with_value_sens_wrt_params. (Use AcadosOcp.code_gen_options.with_value_sens_wrt_params instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1173: DeprecationWarning: Call to deprecated function (or staticmethod) sens_forw_p. (Use AcadosOcp.code_gen_options.sens_forw_p instead.) -- Deprecated since version 0.5.4.
    old_val = getattr(self.solver_options, field)

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1318: DeprecationWarning: Call to deprecated function (or staticmethod) with_solution_sens_wrt_params. (Use AcadosOcp.code_gen_options.with_solution_sens_wrt_params instead.) -- Deprecated since version 0.5.4.
    if opts.with_solution_sens_wrt_params:

tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
  /media/otonom/DATADRIVE1/taudrive_cache/acados/interfaces/acados_template/acados_template/acados_ocp.py:1331: DeprecationWarning: Call to deprecated function (or staticmethod) with_value_sens_wrt_params. (Use AcadosOcp.code_gen_options.with_value_sens_wrt_params instead.) -- Deprecated since version 0.5.4.
    if opts.with_value_sens_wrt_params:

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
==================================== PASSES ====================================
_____________ test_full_m00_m23_carla_engine_checkpoints_and_trace _____________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
____________________ test_m00_leakage_rejection_live_server ____________________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
________ test_m06_grounding_visible_occluded_stale_and_irrelevant_light ________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
__________ test_m22_guardian_rejects_late_solve_and_wrong_generation ___________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
___________ SceneTests.test_invalid_decision_time_and_configuration ____________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(t=-1) [  9%]
tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration SUBPASSED(t=121) [  9%]
tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration SUBPASSED(t=True) [  9%]
tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration SUBPASSED(t=100.0) [  9%]
______________ ParseClaimsTests.test_malformed_times_are_rejected ______________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(value='soon') [ 18%]
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected SUBPASSED(value='2 ms') [ 18%]
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected SUBPASSED(value='++2 s') [ 18%]
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected SUBPASSED(value='+2. s') [ 18%]
tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected SUBPASSED(value='NaN s') [ 18%]
_________ GroundingTests.test_same_empty_lane_claim_has_five_statuses __________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(status=<Status.SUPPORTED: 'SUPPORTED'>) [ 22%]
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses SUBPASSED(status=<Status.CONTRADICTED: 'CONTRADICTED'>) [ 22%]
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses SUBPASSED(status=<Status.UNKNOWN: 'UNKNOWN'>) [ 22%]
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses SUBPASSED(status=<Status.CONFLICT: 'CONFLICT'>) [ 22%]
tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses SUBPASSED(status=<Status.STALE: 'STALE'>) [ 22%]
___________ FlowTests.test_duplicate_diagnostics_and_invalid_outputs ___________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(length=1, end=5.1) [ 22%]
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs SUBPASSED(length=1, end=4.9) [ 22%]
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs SUBPASSED(length=1, end=5.0) [ 22%]
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs SUBPASSED(length=2, end=5.0) [ 22%]
tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs SUBPASSED(length=1, end=5.0) [ 22%]
_____________ DiffusionTests.test_sampling_guards_and_output_shape _____________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(k=0, noise=()) [ 25%]
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape SUBPASSED(k=True, noise=((0.1, -0.2),)) [ 25%]
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape SUBPASSED(k=2, noise=((0.1, -0.2),)) [ 25%]
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape SUBPASSED(k=2, noise=((0.1, -0.2), (0.1, -0.2))) [ 25%]
tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape SUBPASSED(k=1, noise=((nan, 0),)) [ 25%]
__________________ CanonicalTests.test_invalid_data_rejected ___________________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(times=(0.5, 0.5)) [ 27%]
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected SUBPASSED(times=(1.0, 0.5)) [ 27%]
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected SUBPASSED(times=(0.0, 1.0)) [ 27%]
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected SUBPASSED(times=(0.5, nan)) [ 27%]
tests/test_m09.py::CanonicalTests::test_invalid_data_rejected SUBPASSED(times=(0.5, inf)) [ 27%]
________ TestM14.test_nonfinite_and_hard_limit_candidates_are_rejected _________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(control=Input(steering_rate=nan, jerk=0)) [ 39%]
tests/test_m14.py::TestM14::test_nonfinite_and_hard_limit_candidates_are_rejected SUBPASSED(control=Input(steering_rate=0, jerk=9)) [ 39%]
tests/test_m14.py::TestM14::test_nonfinite_and_hard_limit_candidates_are_rejected SUBPASSED(control=Input(steering_rate=0.7, jerk=0)) [ 39%]
___ TestM14.test_straight_curve_stop_and_restart_against_kinematic_reference ___
----------------------------- Captured stdout call -----------------------------
SUBPASSED(scenario='straight') [ 40%]
tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference SUBPASSED(scenario='curve') [ 40%]
tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference SUBPASSED(scenario='stop') [ 40%]
tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference SUBPASSED(scenario='restart') [ 40%]
____ WriterTests.test_forged_token_wrong_identity_and_command_are_rejected _____
----------------------------- Captured stdout call -----------------------------
SUBPASSED(args=(Authorization(cycle=7, generation=3, token='forged', source='primary', command=(0.25, -0.5, 0.0), issued_ns=120, expi...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected SUBPASSED(args=(Authorization(cycle=7, generation=4, token='5f191f9b42f5783813b87b7c7bd311a92c51510a5e8416a45ee255f1b8c5596b', source...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected SUBPASSED(args=(Authorization(cycle=7, generation=3, token='5f191f9b42f5783813b87b7c7bd311a92c51510a5e8416a45ee255f1b8c5596b', source...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected SUBPASSED(args=(Authorization(cycle=7, generation=3, token='5f191f9b42f5783813b87b7c7bd311a92c51510a5e8416a45ee255f1b8c5596b', source...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected SUBPASSED(args=(Authorization(cycle=7, generation=3, token='5f191f9b42f5783813b87b7c7bd311a92c51510a5e8416a45ee255f1b8c5596b', source...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected SUBPASSED(args=(Authorization(cycle=7, generation=3, token='5f191f9b42f5783813b87b7c7bd311a92c51510a5e8416a45ee255f1b8c5596b', source...er=7, generation=3, opened_ns=100, deadline_ns=150, expires_ns=200, reference='ref', alternative_reference='fallback'))) [ 43%]
_______________ WriterTests.test_unauthorized_cycle_never_writes _______________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(auth=None) [ 45%]
tests/test_m15.py::WriterTests::test_unauthorized_cycle_never_writes SUBPASSED(auth=Authorization(cycle=7, generation=3, token=None, source='none', command=None, issued_ns=120, expires_ns=200, reason='invalid_evidence', reference=None)) [ 45%]
tests/test_m15.py::WriterTests::test_unauthorized_cycle_never_writes SUBPASSED(auth=Authorization(cycle=7, generation=3, token='invented', source='none', command=None, issued_ns=120, expires_ns=200, reason='invalid_evidence', reference=None)) [ 45%]
______ DecisionTraceTests.test_alternative_has_exactly_one_authorization _______
----------------------------- Captured stdout call -----------------------------
SUBPASSED(parents=[]) [ 49%]
tests/test_m17.py::DecisionTraceTests::test_alternative_has_exactly_one_authorization SUBPASSED(parents=['alt']) [ 49%]
tests/test_m17.py::DecisionTraceTests::test_alternative_has_exactly_one_authorization SUBPASSED(parents=['auth', 'second']) [ 49%]
_ ReplayTests.test_unrelated_claim_and_ineffective_status_are_negative_controls _
----------------------------- Captured stdout call -----------------------------
SUBPASSED(intervention=Intervention(claim_id='unrelated', status=None)) [ 52%]
tests/test_m18.py::ReplayTests::test_unrelated_claim_and_ineffective_status_are_negative_controls SUBPASSED(intervention=Intervention(claim_id='relevant', status='active')) [ 52%]
________________________ GuardianTests.test_fail_closed ________________________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(changes={'evidence_valid': False}) [ 59%]
tests/test_m22.py::GuardianTests::test_fail_closed SUBPASSED(changes={'now_ns': 200}) [ 59%]
tests/test_m22.py::GuardianTests::test_fail_closed SUBPASSED(changes={'primary': None, 'alternative': None}) [ 59%]
_____________________ GuardianTests.test_invalid_commands ______________________
----------------------------- Captured stdout call -----------------------------
SUBPASSED(command=(0.2, 0, 0.2)) [ 60%]
tests/test_m22.py::GuardianTests::test_invalid_commands SUBPASSED(command=(0, nan, 0)) [ 60%]
tests/test_m22.py::GuardianTests::test_invalid_commands SUBPASSED(command=(0, 1.1, 0)) [ 60%]
tests/test_m22.py::GuardianTests::test_invalid_commands SUBPASSED(command=(-0.1, 0, 0)) [ 60%]
tests/test_m22.py::GuardianTests::test_invalid_commands SUBPASSED(command=(True, 0, 0)) [ 60%]
tests/test_m22.py::GuardianTests::test_invalid_commands SUBPASSED(command=(0, 0)) [ 60%]
___________ test_sensor_loss_and_late_solution_do_not_issue_primary ____________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
______________________ test_m13_reject_cannot_be_promoted ______________________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
______________ test_staleness_at_nonzero_origin[500-CONTRADICTED] ______________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
_________________ test_staleness_at_nonzero_origin[501-STALE] __________________
----------------------------- Captured stdout call -----------------------------
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
=========================== short test summary info ============================
PASSED tests/test_carla_server_full_m00_m23.py::test_full_m00_m23_carla_engine_checkpoints_and_trace
PASSED tests/test_carla_server_full_m00_m23.py::test_m00_leakage_rejection_live_server
PASSED tests/test_carla_server_full_m00_m23.py::test_m06_grounding_visible_occluded_stale_and_irrelevant_light
PASSED tests/test_carla_server_full_m00_m23.py::test_m22_guardian_rejects_late_solve_and_wrong_generation
PASSED tests/test_m00.py::ObservationTests::test_boolean_timestamp_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_duplicate_sequence_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_empty_camera_history_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_equal_capture_times_with_distinct_sequences_are_valid
PASSED tests/test_m00.py::ObservationTests::test_equal_capture_times_without_sequence_are_rejected
PASSED tests/test_m00.py::ObservationTests::test_future_camera_is_rejected_without_substitution
PASSED tests/test_m00.py::ObservationTests::test_future_ego_position_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_future_pedestrian_position_blocks_model_and_logs_one_violation
PASSED tests/test_m00.py::ObservationTests::test_missing_provenance_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_nested_future_label_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_nonfinite_route_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_reference_metadata_must_match
PASSED tests/test_m00.py::ObservationTests::test_rejected_decision_survives_later_success
PASSED tests/test_m00.py::ObservationTests::test_unknown_reference_is_rejected
PASSED tests/test_m00.py::ObservationTests::test_valid_snapshot_is_sorted_immutable_and_audited
PASSED tests/test_m01.py::SceneTests::test_age_boundary_sequence_and_input_order
PASSED tests/test_m01.py::SceneTests::test_interpolation_is_bounded_and_causal
PASSED tests/test_m01.py::SceneTests::test_invalid_decision_time_and_configuration
PASSED tests/test_m01.py::SceneTests::test_missing_front_disables_b_and_skips_reader
PASSED tests/test_m01.py::SceneTests::test_round_trip_tolerance_axes_and_double_transform
PASSED tests/test_m01.py::SceneTests::test_shared_image_rgb_crop_scale_and_intrinsics
PASSED tests/test_m01.py::SceneTests::test_shift_and_drop_do_not_select_future
PASSED tests/test_m02.py::TestIndependentEvidence::test_dataset_checks_are_injected_separately
PASSED tests/test_m02.py::TestIndependentEvidence::test_flag_preserves_primary_and_captures_before_cleanup
PASSED tests/test_m02.py::TestIndependentEvidence::test_future_source_is_rejected
PASSED tests/test_m02.py::TestIndependentEvidence::test_green_for_another_lane_is_not_ego_green
PASSED tests/test_m02.py::TestIndependentEvidence::test_missing_motion_and_c10_plan
PASSED tests/test_m02.py::TestIndependentEvidence::test_occluded_actor_is_retained_with_false_visibility
PASSED tests/test_m02.py::TestIndependentEvidence::test_reused_identity_rejects_stale_motion
PASSED tests/test_m02.py::TestIndependentEvidence::test_track_id_change_is_explicit
PASSED tests/test_m03.py::TeacherTests::test_command_fields_are_never_exposed_as_claims
PASSED tests/test_m03.py::TeacherTests::test_disallowed_camera_and_backend_failure_are_unavailable
PASSED tests/test_m03.py::TeacherTests::test_late_and_malformed_responses_are_distinct_and_audited
PASSED tests/test_m03.py::TeacherTests::test_missing_reply_does_not_block_physical_evidence
PASSED tests/test_m03.py::TeacherTests::test_old_generation_reply_cannot_join_new_decision
PASSED tests/test_m03.py::TeacherTests::test_one_word_change_invalidates_cached_response
PASSED tests/test_m03.py::TeacherTests::test_sharing_requires_all_three_matching_inputs
PASSED tests/test_m03.py::TeacherTests::test_time_model_processor_and_settings_invalidate_key
PASSED tests/test_m04.py::ParseClaimsTests::test_ambiguity_and_source_spans
PASSED tests/test_m04.py::ParseClaimsTests::test_horizons_distinguish_predictions
PASSED tests/test_m04.py::ParseClaimsTests::test_malformed_times_are_rejected
PASSED tests/test_m04.py::ParseClaimsTests::test_only_actor_proposition_id_changes
PASSED tests/test_m04.py::ParseClaimsTests::test_visibility_to_absence_mapping_is_rejected
PASSED tests/test_m05.py::CompactTests::test_calibration_requires_training_and_reports_each_horizon
PASSED tests/test_m05.py::CompactTests::test_future_payload_is_never_read
PASSED tests/test_m05.py::CompactTests::test_horizon_shuffle_negative_control
PASSED tests/test_m05.py::CompactTests::test_masked_target_changes_neither_loss_nor_gradients
PASSED tests/test_m05.py::CompactTests::test_provenance_scene_split_and_claim_adapter
PASSED tests/test_m06.py::GroundingTests::test_compact_future_requires_matching_forecast_and_groups_families
PASSED tests/test_m06.py::GroundingTests::test_same_empty_lane_claim_has_five_statuses
PASSED tests/test_m07.py::FlowTests::test_duplicate_diagnostics_and_invalid_outputs
PASSED tests/test_m07.py::FlowTests::test_modes_and_shared_cost
PASSED tests/test_m07.py::FlowTests::test_repeat_diversity_horizon_and_batch_equivalence
PASSED tests/test_m07.py::FlowTests::test_single_candidate_synthetic_reference_deviation
PASSED tests/test_m08.py::DiffusionTests::test_carla_and_aligned_views_use_live_pixels
PASSED tests/test_m08.py::DiffusionTests::test_changed_camera_changes_features_and_fails_parity
PASSED tests/test_m08.py::DiffusionTests::test_first_divergence_and_tolerance
PASSED tests/test_m08.py::DiffusionTests::test_recorded_memory_parity_and_three_candidates
PASSED tests/test_m08.py::DiffusionTests::test_sampling_guards_and_output_shape
PASSED tests/test_m09.py::CanonicalTests::test_circle_common_knots_and_unwrapped_heading
PASSED tests/test_m09.py::CanonicalTests::test_decision_frame_and_remaining_support
PASSED tests/test_m09.py::CanonicalTests::test_invalid_data_rejected
PASSED tests/test_m09.py::CanonicalTests::test_missing_duplicate_and_late
PASSED tests/test_m09.py::CanonicalTests::test_short_candidate_has_no_extrapolation
PASSED tests/test_m10.py::FeatureTests::test_aligned_modes_collision_and_clearance
PASSED tests/test_m10.py::FeatureTests::test_paired_ablation_reuses_solver_results_and_preserves_mask
PASSED tests/test_m10.py::FeatureTests::test_physical_rejection_survives_ablation_and_scales_are_checked
PASSED tests/test_m10.py::FeatureTests::test_solver_failure_is_distinct_from_missing_measurement
PASSED tests/test_m10.py::FeatureTests::test_unsupported_motion_and_invalid_candidate_fail_closed
PASSED tests/test_m11.py::SelectorTests::test_all_masked_skips_normalization_and_sampling_and_preserves_cost
PASSED tests/test_m11.py::SelectorTests::test_attention_and_separate_value_heads
PASSED tests/test_m11.py::SelectorTests::test_episode_boundary_resets_memory_and_previous_feedback
PASSED tests/test_m11.py::SelectorTests::test_invalid_candidates_never_receive_mass
PASSED tests/test_m11.py::SelectorTests::test_ppo_clipping_and_replay_support_guard
PASSED tests/test_m11.py::SelectorTests::test_report_includes_failed_cycle_in_upper_tail
PASSED tests/test_m11.py::SelectorTests::test_supervised_ranking_improves_expert_probability
PASSED tests/test_m11.py::SelectorTests::test_unchanged_joint_policy_ratio_is_one_without_resampling
PASSED tests/test_m12.py::ResidualTests::test_interior_speed_violation_reaches_m13
PASSED tests/test_m12.py::ResidualTests::test_invalid_inputs_are_rejected
PASSED tests/test_m12.py::ResidualTests::test_saturated_draw_has_finite_log_probability
PASSED tests/test_m12.py::ResidualTests::test_speed_integration_and_local_normal
PASSED tests/test_m12.py::ResidualTests::test_zero_preserves_raw_path_and_joint_density
PASSED tests/test_m13.py::SupervisorTests::test_body_road_boundary_and_stale_evidence
PASSED tests/test_m13.py::SupervisorTests::test_clear_endpoints_midpoint_collision_and_invalid_original
PASSED tests/test_m13.py::SupervisorTests::test_dynamic_crossing_between_grid_samples
PASSED tests/test_m13.py::SupervisorTests::test_dynamic_limits_and_discontinuity
PASSED tests/test_m13.py::SupervisorTests::test_empty_pool_independent_and_fresh_identity
PASSED tests/test_m13.py::SupervisorTests::test_invalid_original_never_returned_when_all_fail
PASSED tests/test_m13.py::SupervisorTests::test_time_alignment_and_prediction_support
PASSED tests/test_m14.py::TestM14::test_dynamic_turn_has_correct_force_and_moment_sign
PASSED tests/test_m14.py::TestM14::test_late_success_is_auditable_but_has_no_command
PASSED tests/test_m14.py::TestM14::test_nonfinite_and_hard_limit_candidates_are_rejected
PASSED tests/test_m14.py::TestM14::test_rejected_reference_does_not_invoke_solver
PASSED tests/test_m14.py::TestM14::test_shift_and_reset_on_episode_or_reference_discontinuity
PASSED tests/test_m14.py::TestM14::test_straight_curve_stop_and_restart_against_kinematic_reference
PASSED tests/test_m14.py::TestM14::test_tracking_slack_is_bounded_and_logged
PASSED tests/test_m15.py::WriterTests::test_braking_sign_and_calibration_curves
PASSED tests/test_m15.py::WriterTests::test_concurrent_replay_has_one_delivery
PASSED tests/test_m15.py::WriterTests::test_delivery_exception_does_not_allow_retry
PASSED tests/test_m15.py::WriterTests::test_expiry_during_construction_prevents_delivery
PASSED tests/test_m15.py::WriterTests::test_expiry_is_exclusive
PASSED tests/test_m15.py::WriterTests::test_forged_token_wrong_identity_and_command_are_rejected
PASSED tests/test_m15.py::WriterTests::test_inactive_cycle_is_rejected
PASSED tests/test_m15.py::WriterTests::test_physical_integration_and_observation
PASSED tests/test_m15.py::WriterTests::test_return_mode_never_calls_simulator
PASSED tests/test_m15.py::WriterTests::test_same_authorization_is_delivered_once
PASSED tests/test_m15.py::WriterTests::test_unauthorized_cycle_never_writes
PASSED tests/test_m16.py::SchedulerTests::test_bounded_queue_replaces_waiting_work_and_rejects_overflow
PASSED tests/test_m16.py::SchedulerTests::test_conditional_plan_and_injected_interfaces
PASSED tests/test_m16.py::SchedulerTests::test_expiration_and_worker_failure_are_explicit
PASSED tests/test_m16.py::SchedulerTests::test_p0_timeout_marks_missing_and_records_wait
PASSED tests/test_m16.py::SchedulerTests::test_p0_wait_is_wall_time_only
PASSED tests/test_m16.py::SchedulerTests::test_reject_backwards_simulation_clock
PASSED tests/test_m16.py::SchedulerTests::test_reordered_responses_cannot_replace_newer_generation
PASSED tests/test_m16.py::SchedulerTests::test_same_history_for_all_policies
PASSED tests/test_m16.py::SchedulerTests::test_stopped_worker_is_missing_even_after_late_completion
PASSED tests/test_m17.py::DecisionTraceTests::test_alternative_has_exactly_one_authorization
PASSED tests/test_m17.py::DecisionTraceTests::test_checkpoint_snapshot_and_injected_export
PASSED tests/test_m17.py::DecisionTraceTests::test_distinct_integrity_failures
PASSED tests/test_m17.py::DecisionTraceTests::test_first_divergence_and_prefix
PASSED tests/test_m17.py::DecisionTraceTests::test_invalid_lineage_and_canonical_metadata
PASSED tests/test_m17.py::DecisionTraceTests::test_rejected_path_and_selected_unwritten_candidate
PASSED tests/test_m18.py::ReplayTests::test_changed_proposal_rejection_and_fallback_with_same_command
PASSED tests/test_m18.py::ReplayTests::test_unrelated_claim_and_ineffective_status_are_negative_controls
PASSED tests/test_m18.py::ReplayTests::test_unreproducible_case_is_excluded_before_intervention
PASSED tests/test_m19.py::EvaluationTests::test_missing_crashed_and_unsupported_runs
PASSED tests/test_m19.py::EvaluationTests::test_versioned_caches_and_clustered_pairs
PASSED tests/test_m20.py::BaselineAdapterTests::test_control_only_privileged_agent_has_native_panel
PASSED tests/test_m20.py::BaselineAdapterTests::test_missing_sensor_blocks_native_and_shared_evaluation
PASSED tests/test_m20.py::BaselineAdapterTests::test_native_and_adapter_agree_on_same_fixture
PASSED tests/test_m20.py::BaselineAdapterTests::test_unsupported_horizon_preserves_native_metrics
PASSED tests/test_m21.py::DatasetTests::test_missing_nurec_asset_names_the_asset
PASSED tests/test_m21.py::DatasetTests::test_reencoded_log_copy_in_test_aborts_build
PASSED tests/test_m21.py::DatasetTests::test_training_batch_deduplicates_and_matches_baseline_budget
PASSED tests/test_m21.py::DatasetTests::test_transfer_table_records_frozen_and_separate_retrained_runs
PASSED tests/test_m22.py::GuardianTests::test_authorize_alternative_is_final
PASSED tests/test_m22.py::GuardianTests::test_authorize_missing_evidence
PASSED tests/test_m22.py::GuardianTests::test_authorize_rejects_wrong_generation
PASSED tests/test_m22.py::GuardianTests::test_clock_regression_and_stale_cycle
PASSED tests/test_m22.py::GuardianTests::test_concurrent_finalization
PASSED tests/test_m22.py::GuardianTests::test_fail_closed
PASSED tests/test_m22.py::GuardianTests::test_invalid_commands
PASSED tests/test_m22.py::GuardianTests::test_late_primary
PASSED tests/test_m22.py::GuardianTests::test_primary_and_expiration
PASSED tests/test_m22.py::GuardianTests::test_repeated_finalization
PASSED tests/test_m22.py::GuardianTests::test_stalled_solver_and_late_success
PASSED tests/test_m22.py::GuardianTests::test_wrong_generation
PASSED tests/test_m23.py::PropagationTests::test_age_support_and_no_double_motion
PASSED tests/test_m23.py::PropagationTests::test_alignment_and_variable_step_fallback
PASSED tests/test_m23.py::PropagationTests::test_error_curve_and_immutable_evidence
PASSED tests/test_m23.py::PropagationTests::test_exhaustion_drop_and_identity_are_separate
PASSED tests/test_m23.py::PropagationTests::test_m02_rejects_motion_for_reused_id
PASSED tests/test_m23.py::PropagationTests::test_native_alignment_and_distinct_forecast_start
PASSED tests/test_m23.py::PropagationTests::test_rejects_future_measurement_and_unsorted_samples
PASSED tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_acados_ocp_solves_straight_and_curve
PASSED tests/integration/test_acados_nmpc.py::TestRealNMPCBackends::test_casadi_tracks_straight_and_curve_better_or_equal_shooting
PASSED tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_compact_semantic_profile_p2_and_learned_selector
PASSED tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_fault_injection_late_solve_rejected_by_m22
PASSED tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_fault_injection_wrong_generation_rejected_by_m22
PASSED tests/integration/test_e2e_pipeline.py::TestEndToEndPipeline::test_four_canonical_fixtures_p0_casadi
PASSED tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_all_masked_cycle_produces_no_nan_and_excluded_from_actor
PASSED tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_cvar_lagrangian_update_increases_lambda_on_tail_violation
PASSED tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_squashed_gaussian_saturation_remains_finite_and_bounded
PASSED tests/integration/test_ppo_cvar.py::TestHybridPPOCVaR::test_unchanged_policy_importance_ratio_is_unity
PASSED tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_angle_unwrap_across_pi_boundary
PASSED tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_carla_ego_round_trip
PASSED tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_clock_domain_isolation
PASSED tests/parity/test_fixtures_parity.py::TestContractsAndParity::test_reexpress_old_plan_into_new_ego
PASSED tests/replay/test_deterministic_replay.py::TestDeterministicReplay::test_identical_inputs_produce_zero_trace_divergence
PASSED tests/replay/test_deterministic_replay.py::TestDeterministicReplay::test_injected_delay_triggers_exact_first_divergence_at_solve
PASSED tests/audit_astra/test_control.py::test_second_acados_call_uses_real_shifted_seed
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-0.0]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-0.7853981633974483]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05-1.5707963267948966]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[-0.05--3.141592653589793]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-0.0]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-0.7853981633974483]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0-1.5707963267948966]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.0--3.141592653589793]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-0.0]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-0.7853981633974483]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05-1.5707963267948966]
PASSED tests/audit_astra/test_control.py::test_obb_gap_rotation[0.05--3.141592653589793]
PASSED tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[1]
PASSED tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[2]
PASSED tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[3]
PASSED tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[4]
PASSED tests/audit_astra/test_control.py::test_nonzero_solver_status_blocks_even_plausible_controls[-1]
PASSED tests/audit_astra/test_control.py::test_sensor_loss_and_late_solution_do_not_issue_primary
PASSED tests/audit_astra/test_gates.py::test_mirror[-540]
PASSED tests/audit_astra/test_gates.py::test_mirror[-180]
PASSED tests/audit_astra/test_gates.py::test_mirror[-179.999]
PASSED tests/audit_astra/test_gates.py::test_mirror[0]
PASSED tests/audit_astra/test_gates.py::test_mirror[179.999]
PASSED tests/audit_astra/test_gates.py::test_mirror[180]
PASSED tests/audit_astra/test_gates.py::test_mirror[540]
PASSED tests/audit_astra/test_gates.py::test_m13_reject_cannot_be_promoted
PASSED tests/audit_astra/test_gates.py::test_repro_pins
PASSED tests/audit_astra/test_gates.py::test_golden[P0]
PASSED tests/audit_astra/test_gates.py::test_golden[P1]
PASSED tests/audit_astra/test_gates.py::test_golden[P2]
PASSED tests/audit_astra/test_gates.py::test_golden[P3]
PASSED tests/audit_astra/test_gates.py::test_xai_export
PASSED tests/audit_astra/test_gates.py::test_completion[0]
PASSED tests/audit_astra/test_gates.py::test_completion[35]
PASSED tests/audit_astra/test_gates.py::test_completion[60]
PASSED tests/audit_astra/test_gates.py::test_completion[99]
PASSED tests/audit_astra/test_gates.py::test_completion[100]
PASSED tests/audit_astra/test_gates.py::test_stalled_queue
PASSED tests/audit_astra/test_gates.py::test_session_disjoint
PASSED tests/audit_astra/test_gates.py::test_locked_protocol_cannot_be_recreated
PASSED tests/audit_astra/test_gates.py::test_teacher_shared_error_falls_back
PASSED tests/audit_astra/test_gates.py::test_lazy_schema_exports
PASSED tests/audit_astra/test_resume.py::test_blind_pairing[1.1]
PASSED tests/audit_astra/test_resume.py::test_blind_pairing[2.1.2]
PASSED tests/audit_astra/test_resume.py::test_recorded_authority[C13a-56-83]
PASSED tests/audit_astra/test_resume.py::test_recorded_authority[C13b-51-109]
PASSED tests/audit_astra/test_resume.py::test_recorded_authority[C4-0-10]
PASSED tests/audit_astra/test_resume.py::test_distinct_outcomes[0-0-0-0]
PASSED tests/audit_astra/test_resume.py::test_distinct_outcomes[35-24.99-0-0]
PASSED tests/audit_astra/test_resume.py::test_distinct_outcomes[35-25-0-1]
PASSED tests/audit_astra/test_resume.py::test_distinct_outcomes[100-95-1-0]
PASSED tests/audit_astra/test_resume.py::test_missing_actor_is_not_a_camera_experiment
PASSED tests/audit_astra/test_resume.py::test_iteration_refuses_shared_session
PASSED tests/audit_astra/test_resume.py::test_staleness_at_nonzero_origin[500-CONTRADICTED]
PASSED tests/audit_astra/test_resume.py::test_staleness_at_nonzero_origin[501-STALE]
PASSED tests/audit_astra/test_rl_replay.py::test_delayed_expert_cost_causality
PASSED tests/audit_astra/test_rl_replay.py::test_recurrent_batch[True]
PASSED tests/audit_astra/test_rl_replay.py::test_recurrent_batch[False]
PASSED tests/audit_astra/test_rl_replay.py::test_cvar_fractional_tail[_cvar]
PASSED tests/audit_astra/test_rl_replay.py::test_cvar_fractional_tail[empirical_cvar]
PASSED tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs0]
PASSED tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs1]
PASSED tests/audit_astra/test_rl_replay.py::test_cvar_invalid[costs2]
PASSED tests/audit_astra/test_rl_replay.py::test_m05_input_causality
PASSED tests/audit_astra/test_rl_replay.py::test_no_missing_log_skipped
PASSED tests/audit_astra/test_rl_replay.py::test_split_lock
PASSED tests/audit_astra/test_rl_replay.py::test_training_refuses_shared_origin[experiments.e4_e5_real_navsim_semantics]
PASSED tests/audit_astra/test_rl_replay.py::test_training_refuses_shared_origin[experiments.e6_real_navsim_cvar_ppo]
============ 243 passed, 108 warnings, 59 subtests passed in 38.55s ============
````

### scripts/audit_astra/boundary.log

````text
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
age  m06_status    m14_reason            m22_source  brake
0    CONTRADICTED  unaccepted_reference  m22_none    0.5      7
499  CONTRADICTED  unaccepted_reference  m22_none    0.5      7
500  CONTRADICTED  unaccepted_reference  m22_none    0.5      7
501  STALE         unaccepted_reference  m22_none    0.5      7
800  STALE         unaccepted_reference  m22_none    0.5      7
dtype: int64
````

### scripts/audit_astra/resume.log

````text
1.1 {'repeat_front': 94.5777142857143, 'three_views': 80.92314285714285, 'delta': -13.654571428571428, 'leave_out': -13.654571428571428} p 1.0 LOO -16.474166666666665 0.7363333333333344
2.1.2 {'repeat_front': 97.90271428571428, 'three_views': 98.30228571428572, 'delta': 0.3995714285714302, 'leave_out': 0.3995714285714302} p 1.0 LOO 0.0 0.46616666666666856
C13a {'n': 200, 'rejected': 56, 'brake_only': 56, 'primary': 83, 'late_primary': 83, 'over50': 184, 'p95': np.float64(76.5647526)}
C13b {'n': 200, 'rejected': 51, 'brake_only': 51, 'primary': 109, 'late_primary': 109, 'over50': 197, 'p95': np.float64(80.75754269999999)}
C4 {'n': 44, 'rejected': 0, 'brake_only': 0, 'primary': 44, 'late_primary': 10, 'over50': 10, 'p95': np.float64(1363.6628315)}
interaction M15 0.4
C8 {'none': 28, 'yield_recovery_stall': 10, 'incomplete_route_timeout': 5, 'collision': 2, 'freezing_standstill': 1} 0.7547999999999999 0 24
urban full 0
C4 0.08757142857142856
changed 42
positional 50 22264 20599
source
outputs/figures/G03.csv                               1
outputs/figures/G11.csv                             108
outputs/figures/G13.csv                             401
outputs/figures/G14.csv                             607
outputs/figures/G15.csv                             295
outputs/figures/G23.csv                              66
outputs/figures/G30.csv                              66
outputs/figures/G37.csv                               5
outputs/figures/G44.csv                               3
outputs/tables/T03_navsim_v1_1.csv                    1
outputs/tables/T06_carla.csv                         23
outputs/tables/T11_compute_cost.csv                  66
outputs/tables/T15_system_scores.csv                  5
outputs/tables/T16_safety_comfort.csv                10
outputs/tables/T17_efficiency_generalization.csv      5
outputs/tables/T18_errors_traceability.csv            3
````

### scripts/audit_astra/frames.log

````text
C13a n 200 DS 24.73 speed 3.318 vlm 0 M15-rejected 56 source {'primary_acados': 83, 'm22_alternative': 61, 'm22_none': 56} M14 {'candidate': 83, 'unaccepted_reference': 56, 'initial_constraint': 33, 'invalid_candidate': 15, 'solver_failure': 13}
ms p50/95/99/max [61.3114565  76.5647526  80.21245827 82.052941  ] late 184 primary beyond 50ms 83 target quantiles [0.  8.5 8.5] max throttle 0.8399999737739563
abs jerk 95, switches and non-switches 129.43599999999998 [(43, np.float64(160.78799999999995)), (156, np.float64(50.235))]
C13b n 200 DS 25.84 speed 3.412 vlm 0 M15-rejected 51 source {'primary_acados': 109, 'm22_none': 51, 'm22_alternative': 40} M14 {'candidate': 109, 'unaccepted_reference': 51, 'initial_constraint': 27, 'solver_failure': 12, 'invalid_candidate': 1}
ms p50/95/99/max [64.4216375  80.7575427  84.33668884 86.217475  ] late 197 primary beyond 50ms 109 target quantiles [0.  8.5 8.5] max throttle 0.8500000238418579
abs jerk 95, switches and non-switches 88.56399999999998 [(39, np.float64(114.28400000000002)), (160, np.float64(64.93599999999995))]
C4 n 44 DS 0.0 speed 0.001 vlm 10 M15-rejected 0 source {'primary_acados': 44} M14 {'candidate': 44}
ms p50/95/99/max [  37.9081465  1363.6628315  2882.42963135 4019.875416  ] late 10 primary beyond 50ms 10 target quantiles [0.02272642 0.0680139  8.5       ] max throttle 0.5339999794960022
abs jerk 95, switches and non-switches 0.5679999999999996 [(0, None), (43, np.float64(0.5679999999999996))]
````

### scripts/audit_astra/runtime.log

````text
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
Counter({(False, 'm22_none', False, 0.0): 50, (True, 'primary_acados', True, 0.533): 50})
P0 [397.2355155  440.29524652 466.83257488 476.47229402] 100
P1 [404.46831251 450.09585434 458.43577911 482.26152302] 100
P2 [388.956098   428.68767903 459.30968909 600.71852501] 100
P3 [395.61131049 456.84556055 486.08802658 486.95987603] 100
````

### scripts/audit_astra/control_profile.log

````text
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
i [50.5  95.05 99.01]
total [35.722  41.8624 43.9139]
dumps [0.5981 0.705  0.7482]
_digest [0.3114 0.3736 0.463 ]
append_event [1.7194 1.945  2.089 ]
read_batch [0.049  0.0597 0.0754]
align [0.1836 0.2262 0.2449]
forward_test [0.128  0.1529 0.1618]
propagate [0.0085 0.0108 0.0144]
_infer_m05 [3.6363 4.3049 4.4596]
ground [0.0861 0.1097 0.1187]
generate_flow [2.2541 2.797  2.8207]
generate_diffusion [1.6208 1.9405 2.0073]
canonicalize [1.4154 1.7314 1.7796]
score [4.3635 5.3279 5.9003]
refine [3.3462 4.0103 4.0872]
check_reference [5.9988 7.0731 7.3179]
solve [5.0775 5.918  6.0879]
authorize [0.0421 0.0568 0.0658]
write_once [0.074  0.0902 0.1012]
````

### scripts/audit_astra/perturb.log

````text
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M05 AutoE2E checkpoint!
[TAUDRIVE SERVER] Loaded real NAVSIM-trained M11 CVaR-PPO checkpoint!
            i     d  m09_actual_k  m13_accepted  m15_accepted  selected_candidate  brake  throttle  target_speed_mps  primary  support
variant                                                                                                                               
C3        9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
C6        9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
age       9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
clean     9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
compound  9.5  11.8           6.0           1.0           1.0                4.55  0.650     0.000               0.0      0.0      0.0
hidden    9.5  11.8           6.0           1.0           1.0                4.55  0.231     0.000               4.0      1.0      0.0
miss      9.5  11.8           6.0           1.0           1.0                5.00  0.000     0.269               8.0      1.0      1.0
noA       9.5  11.8           3.0           0.0           0.0                2.00  0.500     0.000               0.0      0.0      0.0
noAB      9.5  11.8           1.0           0.4           0.4                0.00  0.560     0.000               0.0      0.0      0.0
noB       9.5  11.8           3.0           0.0           0.0                2.00  0.500     0.000               0.0      0.0      0.0
noise     9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
wired     9.5  11.8           6.0           0.0           0.0                5.00  0.500     0.000               0.0      0.0      0.0
````

### scripts/audit_astra/rl_validated.txt

````text
logs Counter({'train': 35, 'test': 12, 'calibration': 8, 'validation': 7}) tokens 50895 overlap 0 sessions spanning splits {'2021.05.12.23.36.44_veh-35': ['test', 'train'], '2021.06.09.14.58.55_veh-35': ['train', 'validation'], '2021.06.09.17.23.18_veh-38': ['test', 'train'], '2021.06.28.16.29.11_veh-38': ['calibration', 'train'], '2021.07.16.18.06.21_veh-38': ['test', 'train'], '2021.10.11.02.57.41_veh-50': ['train', 'validation']}
m05_autoe2e_navsim.pt 09b9761beecabcc41f3ae609e932b2c7426c8d5557b2bc3005b0ef0a1b28bfb4
F1 by horizon [0.564896746898756, 0.5578336394517055, 0.541310044372059, 0.5114397071672913, 0.4897332409521782]
F1 horizon-only swap [0.5620861266548216, 0.5680981735307705, 0.5383266125677861, 0.4947326975233939, 0.4771147473027044]
M06 {'statuses': ['SUPPORTED', 'CONTRADICTED', 'UNKNOWN', 'STALE', 'CONFLICT'], 'matrix': {'SUPPORTED': {'SUPPORTED': 131, 'CONTRADICTED': 7, 'UNKNOWN': 0, 'STALE': 0, 'CONFLICT': 0}, 'CONTRADICTED': {'SUPPORTED': 43, 'CONTRADICTED': 463, 'UNKNOWN': 0, 'STALE': 0, 'CONFLICT': 0}, 'UNKNOWN': {'SUPPORTED': 0, 'CONTRADICTED': 0, 'UNKNOWN': 322, 'STALE': 0, 'CONFLICT': 0}, 'STALE': {'SUPPORTED': 0, 'CONTRADICTED': 0, 'UNKNOWN': 0, 'STALE': 322, 'CONFLICT': 0}, 'CONFLICT': {'SUPPORTED': 0, 'CONTRADICTED': 0, 'UNKNOWN': 0, 'STALE': 0, 'CONFLICT': 322}}, 'n_total': 1610}
horizon variant    n  accuracy    brier      nll    ace10     ece5    ece10    ece15    ece30
      0     Raw 1610  0.687578 0.191071 0.564840 0.078966 0.079136 0.079136 0.082341 0.085184
      0   Platt 1610  0.687578 0.186105 0.543094 0.053423 0.048560 0.049637 0.048560 0.058055
      1     Raw 1610  0.678882 0.189236 0.563268 0.088152 0.088152 0.088152 0.090436 0.090446
      1   Platt 1610  0.678882 0.182169 0.535290 0.039871 0.036300 0.037216 0.045832 0.058120
      2     Raw 1610  0.660248 0.199832 0.587877 0.092321 0.092321 0.092321 0.094745 0.095005
      2   Platt 1610  0.660248 0.191501 0.559380 0.037069 0.031952 0.034183 0.035695 0.048871
      3     Raw 1610  0.632919 0.212631 0.621786 0.098651 0.098651 0.099562 0.104880 0.104880
      3   Platt 1610  0.632919 0.203354 0.590412 0.042245 0.034641 0.048045 0.052825 0.061468
      4     Raw 1610  0.613043 0.219251 0.640305 0.103592 0.103592 0.103592 0.104432 0.105358
      4   Platt 1610  0.613043 0.209451 0.607852 0.038617 0.026816 0.036012 0.036818 0.050937
    all     Raw 8050  0.654534 0.202404 0.595615 0.092225 0.092225 0.092225 0.093344 0.093358
    all   Platt 8050  0.654534 0.194516 0.567206 0.035585 0.034962 0.034962 0.037860 0.039626
m11_cvar_ppo_navsim.pt 9aa5c002a181ce3c2770f6d6e92200e27e99ae54343c0bd67ca94c8403f79a43
Checkpoint metadata {'cfg': {'candidate_dim': 10, 'claim_dim': 6, 'feedback_dim': 2, 'hidden_dim': 64}, 'best_seed_idx': 0, 'seed_cvar_90': [88.8481, 134.6338, 166.9667], 'train_split': 'NAVSIM_mini_train_35_logs'}
n episodes 797
feedback delay 1 seed index 0 CVaR90 90.01392609115521 progress 59.53492902013633 collision 0.09786700125470514
feedback delay 1 seed index 1 CVaR90 133.42028814555732 progress 88.39391934331343 collision 0.2396486825595985
feedback delay 1 seed index 2 CVaR90 164.7256659026184 progress 87.41121919056776 collision 0.22961104140526975
pooled 1 136.8165127501614 78.44668918467251 0.1890422417398578
feedback delay 4 seed index 0 CVaR90 90.01392609115521 progress 59.53492902013633 collision 0.09786700125470514
feedback delay 4 seed index 1 CVaR90 133.42347536122116 progress 88.39391934331343 collision 0.2396486825595985
feedback delay 4 seed index 2 CVaR90 164.7256659026184 progress 87.41121919056776 collision 0.22961104140526975
pooled 4 136.81769105353885 78.44668918467251 0.1890422417398578
exponential CVaR n 48 bias -0.07022318883540501 sd 0.6200237574336095
exponential CVaR n 797 bias -0.00015790910563184823 sd 0.15337548194773
exponential CVaR n 2391 bias -0.0006228002291628343 sd 0.091528722575879
````

### scripts/audit_astra/manifest.log

````text
Qwen-Drive-1.0 28091c1532e869bc7aee91fc0aef6b3e6fd0b2e0 True
recogdrive 5831ee83c7a6a40bf6919715b96b0e9ba2b48335 True
auto_e2e bc7e27cdfaa961cbc6aabab8c75ea0304479e795 True
Bench2Drive 7ec25d1c9f7522d923ce5f3420986cef1cb2d956 True
Bench2Drive-Robust ae1b5867324710bf0574cba797062280d9d97105 True
UniAD 609ee083ea51c3521c323f1279dfc4cee0e60467 True
acados 7d43f571d8ea7488821bfa78b6110eba575d005e True
Bench2DriveZoo d9caa0af805ec3c435533aa268e2723d80c20017 True
simlingo 743b243afd6cf5ff51b9fa1f8cac86f22d569684 True
autoware_universe 5f8fccaaf85d7aed68c723a7d6b566dff6d49c99 True
rl a711ef99d29f31ce6bc49ce5da499ddd87b4b1f8 True
tensordict 4a877a258392dcf12aa45ebbe3819070c7daa83e True
Safe-Policy-Optimization 8d0fa763b5e9091db8bed502b7efe76f81b1d263 True
stable-baselines3 0cdcd200deef06b9ad0af72f6ddfb07c06c6df39 True
stable-baselines3-contrib a8af63682070df0bda9707400b2e971055600910 True
kitscenes 7765cdec5490894266070ab46e23724b58b3da42 True
alpasim affc2eab209fa43bdfa2f26c0f8d437922d78a68 True
navsim_v1.1 3e8291bfa89ff247231e0227778840cd0a036896 True
navsim_v2.1.2 937cefc1b116f930990abea1c54185308a96029f True
maps ['Town01.umap', 'Town01_Opt.umap', 'Town02.umap', 'Town02_Opt.umap', 'Town03.umap', 'Town03_Opt.umap', 'Town04.umap', 'Town04_Opt.umap', 'Town05.umap', 'Town05_Opt.umap', 'Town06.umap', 'Town07.umap', 'Town10HD.umap', 'Town10HD_Opt.umap']
model files Counter({'size_ok': 463, 'hash_ok': 61})
protocol f8eed4f8b5bf787e12be3b29a2852da4a678bc44fb1636628e200677a07799fb
split_manifest c42264917104349b45217d83fe7bca963a4858b13bdec85833a311794f8d9ac5
candidate only Counter({'train': 28, 'test': 12, 'calibration': 8, 'validation': 7}) excluded 7
````

### scripts/audit_astra/verified.log

````text
inventory 769 314821
changes ['pyproject.toml', 'docs/INTEGRATION_STATUS.md', 'experiments/carla_balance_all_methods.py', 'experiments/carla_complete_c01_c24_and_c4.py', 'experiments/carla_extended_campaign.py', 'experiments/carla_real_closed_loop.py', 'experiments/carla_refresh_criticals.py', 'experiments/download_models.py', 'experiments/e11_t12_internvl2b.py', 'experiments/e11_t12_qwendrive_vlm.py', 'experiments/e12_real_runtime_profiles.py', 'experiments/e14_real_data_iteration.py', 'experiments/e1_navsim_n1_egostatus.py', 'experiments/e2_navsim_real_camera_qwen_drive.py', 'experiments/e2_navsim_real_camera_recogdrive.py', 'experiments/e2_score_navsim_hetero_dual.py', 'experiments/e2_score_navsim_real_camera.py', 'experiments/e2_score_navsim_v2_parallel.py', 'experiments/e4_e5_real_navsim_semantics.py', 'experiments/e6_cvar_ppo_training.py', 'experiments/e6_real_navsim_cvar_ppo.py', 'experiments/e8_control_benchmark.py', 'experiments/faz0_lock_protocol.py', 'experiments/g0_carla_live_eval.py', 'experiments/g0_navsim_multi_eval.py', 'experiments/g0_navsim_render_tables_figs.py', 'experiments/g0_verify_checkpoints.py', 'experiments/g0_verify_qwen_drive.py', 'experiments/g2_proposer_eval.py', 'experiments/g2_recogdrive_b02_probe.py', 'experiments/g2_render_proposer_figs.py', 'experiments/g3_semantics_benchmark.py', 'experiments/g5_runtime_xai_benchmark.py', 'experiments/render_atlas_carla_and_master_pdf.py', 'experiments/render_atlas_core.py', 'src/taudrive/_acados_init.py', 'src/taudrive/contracts/__init__.py', 'src/taudrive/contracts/env_config.py', 'src/taudrive/semantics/teacher.py', 'workers/qwen_drive_carla_worker.py', 'workers/solver.py', 'workers/taudrive_carla_server.py']
static 117 Counter({'long-function': 22, 'trust-boundary': 20})
artifacts 299 low DPI 0 new PNG 46
T11=G23 True
src 42 9674
workers 9 2661
tests 31 3950
experiments 44 16592
configs 13 972
outputs 441 260617
.. 83 7902
````

### scripts/audit_astra/static.csv

````text
file,line,flag,source
experiments/carla_complete_c01_c24_and_c4.py,99,long-function,def run_micro_episode(
experiments/carla_complete_c01_c24_and_c4.py,611,long-function,def main() -> int:
experiments/carla_extended_campaign.py,179,long-function,def run_episode(
experiments/carla_extended_campaign.py,680,long-function,def main() -> int:
experiments/carla_real_closed_loop.py,95,long-function,def run_episode(
experiments/e11_t12_internvl2b.py,155,trust-boundary,frames = pickle.load(fh)
experiments/e11_t12_qwendrive_vlm.py,176,trust-boundary,frames = pickle.load(fh)
experiments/e12_real_runtime_profiles.py,41,long-function,def main() -> int:
experiments/e14_real_data_iteration.py,68,trust-boundary,frames = pickle.load(fh)
experiments/e1_navsim_n1_egostatus.py,70,long-function,def main() -> int:
experiments/e1_navsim_n1_egostatus.py,170,trust-boundary,"ckpt = torch.load(ckpt_path, map_location=""cpu"")"
experiments/e1_navsim_n1_egostatus.py,200,trust-boundary,metric_cache = pickle.load(fh)
experiments/e2_navsim_real_camera_qwen_drive.py,148,trust-boundary,frames = pickle.load(fh)
experiments/e2_navsim_real_camera_recogdrive.py,151,long-function,def main() -> int:
experiments/e2_navsim_real_camera_recogdrive.py,196,trust-boundary,"ckpt = torch.load(str(CKPT_PATH), map_location=""cpu"", weights_only=False)"
experiments/e2_navsim_real_camera_recogdrive.py,220,trust-boundary,frames = pickle.load(fh)
experiments/e2_score_navsim_hetero_dual.py,157,trust-boundary,mc = pickle.load(fh)
experiments/e2_score_navsim_real_camera.py,88,long-function,def main() -> int:
experiments/e2_score_navsim_real_camera.py,163,trust-boundary,mc = pickle.load(fh)
experiments/e2_score_navsim_v2_parallel.py,106,trust-boundary,mc = pickle.load(fh)
experiments/e4_e5_real_navsim_semantics.py,280,long-function,def main() -> int:
experiments/e6_real_navsim_cvar_ppo.py,349,long-function,def main() -> int:
experiments/faz0_lock_protocol.py,130,trust-boundary,frames = pickle.load(fh)
experiments/g0_carla_live_eval.py,26,long-function,def run_client(port: int) -> dict:
experiments/g0_navsim_measure.py,78,trust-boundary,metric_cache = pickle.load(f)
experiments/g0_navsim_multi_eval.py,26,long-function,"def run_version(version: str, max_logs: int = 62) -> None:"
experiments/g0_navsim_multi_eval.py,121,trust-boundary,metric_cache = pickle.load(fh)
experiments/g0_navsim_render_tables_figs.py,30,long-function,def main() -> int:
experiments/g0_verify_checkpoints.py,24,trust-boundary,"data = torch.load(str(rd_ckpt), map_location=""cpu"", weights_only=False)"
experiments/g0_verify_checkpoints.py,50,trust-boundary,"data = torch.load(str(uniad_ckpt), map_location=""cpu"", weights_only=False)"
experiments/g2_recogdrive_b02_probe.py,28,trust-boundary,"ckpt = torch.load(str(ckpt_path), map_location=""cpu"", weights_only=False)"
experiments/g2_recogdrive_b02_probe.py,56,trust-boundary,"loaded = torch.load(p, map_location=""cpu"", weights_only=True)[""last_hidden_state""]"
experiments/g3_semantics_benchmark.py,136,long-function,def main() -> int:
experiments/render_atlas_carla_and_master_pdf.py,61,long-function,def main() -> int:
experiments/render_atlas_core.py,147,long-function,def render_navsim_g03_g08() -> None:
experiments/render_atlas_core.py,535,long-function,def render_control_timing_xai_atlas() -> None:
experiments/repolish_saved_atlas_figs.py,23,long-function,def main() -> int:
src/taudrive/runtime/pipeline.py,274,long-function,def run_cycle_on_fixture(
tests/fixtures/scenarios.py,62,long-function,"def build_fixtures() -> dict[str, ScenarioFixture]:"
workers/taudrive_carla_server.py,598,long-function,"def decide(self, req: dict[str, Any]) -> dict[str, Any]:"
workers/taudrive_carla_server.py,341,trust-boundary,"blob = torch.load(ckpt_m05, map_location=""cpu"", weights_only=False)"
workers/taudrive_carla_server.py,362,trust-boundary,"blob11 = torch.load(ckpt_m11, map_location=""cpu"", weights_only=False)"
````

### scripts/audit_astra/artifacts.csv

````text
file,size_or_rows,dpi_or_cells,status_or_ragged
outputs/figures/G01.pdf,Pages:           1,vector,0
outputs/figures/G01.png,"(3360, 1740)",299.9994,pass
outputs/figures/G02.csv,9,50,0
outputs/figures/G02.pdf,Pages:           1,vector,0
outputs/figures/G02.png,"(3420, 1650)",299.9994,pass
outputs/figures/G02_coverage.csv,9,50,0
outputs/figures/G03.csv,11,108,0
outputs/figures/G03.pdf,Pages:           1,vector,0
outputs/figures/G03.png,"(3480, 1680)",299.9994,pass
outputs/figures/G04.csv,7,104,0
outputs/figures/G04.pdf,Pages:           1,vector,0
outputs/figures/G04.png,"(3660, 1740)",299.9994,pass
outputs/figures/G05.csv,24,100,0
outputs/figures/G05.pdf,Pages:           1,vector,0
outputs/figures/G05.png,"(3450, 1650)",299.9994,pass
outputs/figures/G06.csv,33,170,0
outputs/figures/G06.pdf,Pages:           1,vector,0
outputs/figures/G06.png,"(3180, 1680)",299.9994,pass
outputs/figures/G07.csv,7,32,0
outputs/figures/G07.pdf,Pages:           1,vector,0
outputs/figures/G07.png,"(3450, 1650)",299.9994,pass
outputs/figures/G08.csv,62,441,0
outputs/figures/G08.pdf,Pages:           1,vector,0
outputs/figures/G08.png,"(3180, 1650)",299.9994,pass
outputs/figures/G09.csv,17,108,0
outputs/figures/G09.pdf,Pages:           1,vector,0
outputs/figures/G09.png,"(3180, 1740)",299.9994,pass
outputs/figures/G10.csv,336,2359,0
outputs/figures/G10.pdf,Pages:           1,vector,0
outputs/figures/G10.png,"(3450, 1650)",299.9994,pass
outputs/figures/G11.csv,125,6048,0
outputs/figures/G11.pdf,Pages:           1,vector,0
outputs/figures/G11.png,"(3450, 1680)",299.9994,pass
outputs/figures/G12.csv,12,52,0
outputs/figures/G12.pdf,Pages:           1,vector,0
outputs/figures/G12.png,"(3180, 1740)",299.9994,pass
outputs/figures/G13.csv,50,714,0
outputs/figures/G13.pdf,Pages:           1,vector,0
outputs/figures/G13.png,"(3240, 1860)",299.9994,pass
outputs/figures/G14.csv,100,1515,0
outputs/figures/G14.pdf,Pages:           1,vector,0
outputs/figures/G14.png,"(3240, 1860)",299.9994,pass
outputs/figures/G15.csv,50,765,0
outputs/figures/G15.pdf,Pages:           1,vector,0
outputs/figures/G15.png,"(3180, 2040)",299.9994,pass
outputs/figures/G16.csv,960,9610,0
outputs/figures/G16.pdf,Pages:           1,vector,0
outputs/figures/G16.png,"(3420, 2280)",299.9994,pass
outputs/figures/G17.csv,4,65,0
outputs/figures/G17.pdf,Pages:           1,vector,0
outputs/figures/G17.png,"(3660, 1920)",299.9994,pass
outputs/figures/G18.csv,25,104,0
outputs/figures/G18.pdf,Pages:           1,vector,0
outputs/figures/G18.png,"(3240, 1740)",299.9994,pass
outputs/figures/G19.csv,4,30,0
outputs/figures/G19.pdf,Pages:           1,vector,0
outputs/figures/G19.png,"(3300, 1560)",299.9994,pass
outputs/figures/G19_e7_residual.csv,4,30,0
outputs/figures/G20.csv,7,48,0
outputs/figures/G20.pdf,Pages:           1,vector,0
outputs/figures/G20.png,"(3360, 1620)",299.9994,pass
outputs/figures/G20_age.csv,7,48,0
outputs/figures/G21.csv,16,68,0
outputs/figures/G21.pdf,Pages:           1,vector,0
outputs/figures/G21.png,"(3300, 1560)",299.9994,pass
outputs/figures/G22.csv,7,64,0
outputs/figures/G22.pdf,Pages:           1,vector,0
outputs/figures/G22.png,"(3180, 1620)",299.9994,pass
outputs/figures/G22_faults.csv,7,64,0
outputs/figures/G23.csv,4,80,0
outputs/figures/G23.pdf,Pages:           1,vector,0
outputs/figures/G23.png,"(3240, 1740)",299.9994,pass
outputs/figures/G24.csv,1437,4314,0
outputs/figures/G24.pdf,Pages:           1,vector,0
outputs/figures/G24.png,"(3180, 1740)",299.9994,pass
outputs/figures/G25.csv,4,25,0
outputs/figures/G25.pdf,Pages:           1,vector,0
outputs/figures/G25.png,"(3420, 1620)",299.9994,pass
outputs/figures/G26.csv,5,18,0
outputs/figures/G26.pdf,Pages:           1,vector,0
outputs/figures/G26.png,"(3180, 1680)",299.9994,pass
outputs/figures/G27.csv,36,259,0
outputs/figures/G27.pdf,Pages:           1,vector,0
outputs/figures/G27.png,"(3480, 1620)",299.9994,pass
outputs/figures/G29.csv,3,20,0
outputs/figures/G29.pdf,Pages:           1,vector,0
outputs/figures/G29.png,"(3480, 1620)",299.9994,pass
outputs/figures/G30.csv,4,80,0
outputs/figures/G30.pdf,Pages:           1,vector,0
outputs/figures/G30.png,"(3360, 1620)",299.9994,pass
outputs/figures/G31.csv,5,18,0
outputs/figures/G31.pdf,Pages:           1,vector,0
outputs/figures/G31.png,"(3300, 1590)",299.9994,pass
outputs/figures/G34.csv,3,12,0
outputs/figures/G34.pdf,Pages:           1,vector,0
outputs/figures/G34.png,"(3240, 1500)",299.9994,pass
outputs/figures/G35.csv,5,24,0
outputs/figures/G35.pdf,Pages:           1,vector,0
outputs/figures/G35.png,"(3300, 1560)",299.9994,pass
outputs/figures/G36.csv,5,12,0
outputs/figures/G36.pdf,Pages:           1,vector,0
outputs/figures/G36.png,"(3300, 1560)",299.9994,pass
outputs/figures/G37.csv,5,24,0
outputs/figures/G37.pdf,Pages:           1,vector,0
outputs/figures/G37.png,"(3660, 1560)",299.9994,pass
outputs/figures/G38.csv,27,168,0
outputs/figures/G38.pdf,Pages:           1,vector,0
outputs/figures/G38.png,"(3660, 1650)",299.9994,pass
outputs/figures/G39.csv,20,84,0
outputs/figures/G39.pdf,Pages:           1,vector,0
outputs/figures/G39.png,"(3360, 1560)",299.9994,pass
outputs/figures/G40.csv,5,24,0
outputs/figures/G40.pdf,Pages:           1,vector,0
outputs/figures/G40.png,"(3240, 1620)",299.9994,pass
outputs/figures/G41.csv,5,18,0
outputs/figures/G41.pdf,Pages:           1,vector,0
outputs/figures/G41.png,"(3120, 1650)",299.9994,pass
outputs/figures/G42.csv,10,44,0
outputs/figures/G42.pdf,Pages:           1,vector,0
outputs/figures/G42.png,"(3180, 1620)",299.9994,pass
outputs/figures/G43.csv,5,42,0
outputs/figures/G43.pdf,Pages:           1,vector,0
outputs/figures/G43.png,"(3420, 1680)",299.9994,pass
outputs/figures/G44.csv,4,35,0
outputs/figures/G44.pdf,Pages:           1,vector,0
outputs/figures/G44.png,"(3060, 1620)",299.9994,pass
outputs/figures/G45.csv,108,436,0
outputs/figures/G45.pdf,Pages:           1,vector,0
outputs/figures/G45.png,"(3360, 3180)",299.9994,pass
outputs/tables/T01_models.csv,6,63,0
outputs/tables/T02_methods.csv,17,144,0
outputs/tables/T03_navsim_v1_1.csv,11,108,0
outputs/tables/T04_navsim_v2_1_2.csv,7,104,0
outputs/tables/T05_kitscenes.csv,2,15,0
outputs/tables/T06_carla.csv,9,260,0
outputs/tables/T07_semantics_selection.csv,3,52,0
outputs/tables/T08_risk.csv,4,60,0
outputs/tables/T09_xai.csv,4,25,0
outputs/tables/T10_nmpc.csv,20,252,0
outputs/tables/T11_compute_cost.csv,4,80,0
outputs/tables/T12_vlm_comparison.csv,4,50,0
outputs/tables/T13_data_iteration.csv,12,130,0
outputs/tables/T13_representation_data_loop.csv,6,49,0
outputs/tables/T14_human_eval.csv,3,12,0
outputs/tables/T15_system_scores.csv,5,60,0
outputs/tables/T16_safety_comfort.csv,5,54,0
outputs/tables/T17_efficiency_generalization.csv,5,42,0
outputs/tables/T18_errors_traceability.csv,4,35,0
outputs/figures/audit_astra/C13a.csv,200,4623,0
outputs/figures/audit_astra/runtime.csv,400,4010,0
outputs/figures/audit_astra/atlas_calibration.png,"(3900, 990)",299.9994,pass
outputs/figures/audit_astra/atlas_tail.csv,2391,11960,0
outputs/figures/audit_astra/control_profile.csv,100,2020,0
outputs/figures/audit_astra/atlas_oracle.png,"(3034, 1234)",299.9994,pass
outputs/figures/audit_astra/control_soak.png,"(3000, 1140)",299.9994,pass
outputs/figures/audit_astra/atlas_risk.png,"(2434, 1234)",299.9994,pass
outputs/figures/audit_astra/control_solves.csv,450,3608,0
outputs/figures/audit_astra/rl_replay.csv,4782,28698,0
outputs/figures/audit_astra/perturb.csv,240,2892,0
outputs/figures/audit_astra/atlas_runtime.png,"(3334, 1234)",299.9994,pass
outputs/figures/audit_astra/paired_2.1.2.csv,7,40,0
outputs/figures/audit_astra/frames.png,"(3900, 2400)",299.9994,pass
outputs/figures/audit_astra/runtime.png,"(2100, 1200)",299.9994,pass
outputs/figures/audit_astra/atlas_calibration.csv,60,549,0
outputs/figures/audit_astra/rl_calibration.png,"(4200, 1080)",299.9994,pass
outputs/figures/audit_astra/edges.csv,3187,12752,0
outputs/figures/audit_astra/atlas_failure.png,"(3334, 1234)",299.9994,pass
outputs/figures/audit_astra/paired_1.1.csv,7,40,0
outputs/figures/audit_astra/atlas_carla.csv,258,13468,0
outputs/figures/audit_astra/control_solves_before.csv,450,3608,0
outputs/figures/audit_astra/control_soak.csv,400,10426,0
outputs/figures/audit_astra/boundary.csv,35,360,0
outputs/figures/audit_astra/atlas_stats.csv,12,221,0
outputs/figures/audit_astra/paired.png,"(3000, 1200)",299.9994,pass
outputs/figures/audit_astra/C13b.csv,200,4623,0
outputs/figures/audit_astra/atlas_g17.png,"(4234, 822)",299.9994,pass
outputs/figures/audit_astra/rl_calibration.csv,12,143,0
outputs/figures/audit_astra/C4.csv,44,1035,0
outputs/figures/audit_astra/atlas_nav_bev.png,"(4534, 1204)",299.9994,pass
outputs/figures/audit_astra/atlas_nav.csv,124,2500,0
outputs/figures/audit_astra/rebuilt/G31.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G39.csv,20,84,0
outputs/figures/audit_astra/rebuilt/T15_system_scores.csv,5,60,0
outputs/figures/audit_astra/rebuilt/G11.csv,125,6048,0
outputs/figures/audit_astra/rebuilt/G35.csv,5,24,0
outputs/figures/audit_astra/rebuilt/G45.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/T13_representation_data_loop.csv,6,49,0
outputs/figures/audit_astra/rebuilt/G30.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G40.csv,5,24,0
outputs/figures/audit_astra/rebuilt/G30.csv,4,90,0
outputs/figures/audit_astra/rebuilt/G11.png,"(3450, 1680)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G23.csv,4,90,0
outputs/figures/audit_astra/rebuilt/T06_carla.csv,9,270,0
outputs/figures/audit_astra/rebuilt/G39.png,"(3360, 1560)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G36.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G17.csv,4,65,0
outputs/figures/audit_astra/rebuilt/G31.png,"(3300, 1590)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G34.csv,3,12,0
outputs/figures/audit_astra/rebuilt/T16_safety_comfort.csv,5,54,0
outputs/figures/audit_astra/rebuilt/G43.png,"(3420, 1680)",299.9994,pass
outputs/figures/audit_astra/rebuilt/T17_efficiency_generalization.csv,5,42,0
outputs/figures/audit_astra/rebuilt/G36.csv,5,12,0
outputs/figures/audit_astra/rebuilt/G43.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G37.png,"(3660, 1560)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G30.png,"(3240, 1620)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G31.csv,5,18,0
outputs/figures/audit_astra/rebuilt/G42.png,"(3180, 1620)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G45.png,"(3360, 3180)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G39.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G38.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G42.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/T11_compute_cost.csv,4,90,0
outputs/figures/audit_astra/rebuilt/G17.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G38.csv,27,168,0
outputs/figures/audit_astra/rebuilt/G34.png,"(3240, 1500)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G42.csv,10,44,0
outputs/figures/audit_astra/rebuilt/G35.png,"(3300, 1560)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G23.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G35.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G21.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G37.csv,5,24,0
outputs/figures/audit_astra/rebuilt/G11.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G40.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G40.png,"(3240, 1620)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G36.png,"(3300, 1560)",299.9994,pass
outputs/figures/audit_astra/rebuilt/T14_human_eval.csv,3,12,0
outputs/figures/audit_astra/rebuilt/G21.png,"(3300, 1560)",299.9994,pass
outputs/figures/audit_astra/rebuilt/TAUDRIVE_Measured_Atlas.pdf,Pages:           17,vector,0
outputs/figures/audit_astra/rebuilt/G41.png,"(3120, 1650)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G38.png,"(3660, 1650)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G21.csv,16,68,0
outputs/figures/audit_astra/rebuilt/G34.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/G23.png,"(3240, 1740)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G43.csv,5,42,0
outputs/figures/audit_astra/rebuilt/G41.csv,5,18,0
outputs/figures/audit_astra/rebuilt/G41.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/rebuilt/T05_kitscenes.csv,2,15,0
outputs/figures/audit_astra/rebuilt/G17.png,"(3660, 1920)",299.9994,pass
outputs/figures/audit_astra/rebuilt/G45.csv,108,436,0
outputs/figures/audit_astra/rebuilt/T13_data_iteration.csv,12,130,0
outputs/figures/audit_astra/rebuilt/G37.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G14.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G05.csv,24,100,0
outputs/figures/audit_astra/core/G07.png,"(3450, 1650)",299.9994,pass
outputs/figures/audit_astra/core/G05.png,"(3450, 1650)",299.9994,pass
outputs/figures/audit_astra/core/G16.png,"(3420, 2280)",299.9994,pass
outputs/figures/audit_astra/core/G19.png,"(3300, 1560)",299.9994,pass
outputs/figures/audit_astra/core/G13.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G14.csv,100,1515,0
outputs/figures/audit_astra/core/G02.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/T04_navsim_v2_1_2.csv,7,104,0
outputs/figures/audit_astra/core/G06.csv,33,170,0
outputs/figures/audit_astra/core/G20.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G08.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G22.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G02_coverage.csv,9,50,0
outputs/figures/audit_astra/core/G03.csv,11,108,0
outputs/figures/audit_astra/core/G44.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G14.png,"(3240, 1860)",299.9994,pass
outputs/figures/audit_astra/core/G44.png,"(3060, 1620)",299.9994,pass
outputs/figures/audit_astra/core/G19.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G13.png,"(3240, 1860)",299.9994,pass
outputs/figures/audit_astra/core/G15.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G19_e7_residual.csv,4,30,0
outputs/figures/audit_astra/core/G44.csv,4,35,0
outputs/figures/audit_astra/core/G13.csv,50,714,0
outputs/figures/audit_astra/core/G25.png,"(3420, 1620)",299.9994,pass
outputs/figures/audit_astra/core/G20.csv,7,48,0
outputs/figures/audit_astra/core/G25.csv,4,25,0
outputs/figures/audit_astra/core/T18_errors_traceability.csv,4,35,0
outputs/figures/audit_astra/core/G04.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G08.csv,62,441,0
outputs/figures/audit_astra/core/G16.csv,960,9610,0
outputs/figures/audit_astra/core/G03.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G19.csv,4,30,0
outputs/figures/audit_astra/core/G22_faults.csv,7,64,0
outputs/figures/audit_astra/core/G06.png,"(3180, 1680)",299.9994,pass
outputs/figures/audit_astra/core/G20.png,"(3360, 1620)",299.9994,pass
outputs/figures/audit_astra/core/T09_xai.csv,4,25,0
outputs/figures/audit_astra/core/G22.png,"(3180, 1620)",299.9994,pass
outputs/figures/audit_astra/core/G16.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G04.csv,7,104,0
outputs/figures/audit_astra/core/T03_navsim_v1_1.csv,11,108,0
outputs/figures/audit_astra/core/G02.png,"(3420, 1650)",299.9994,pass
outputs/figures/audit_astra/core/G08.png,"(3180, 1650)",299.9994,pass
outputs/figures/audit_astra/core/G07.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G07.csv,7,32,0
outputs/figures/audit_astra/core/G04.png,"(3660, 1740)",299.9994,pass
outputs/figures/audit_astra/core/G01.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G06.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G05.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G20_age.csv,7,48,0
outputs/figures/audit_astra/core/G01.png,"(3360, 1740)",299.9994,pass
outputs/figures/audit_astra/core/G03.png,"(3480, 1680)",299.9994,pass
outputs/figures/audit_astra/core/G15.png,"(3180, 2040)",299.9994,pass
outputs/figures/audit_astra/core/G22.csv,7,64,0
outputs/figures/audit_astra/core/G25.pdf,Pages:           1,vector,0
outputs/figures/audit_astra/core/G15.csv,50,765,0
outputs/figures/audit_astra/core/G02.csv,9,50,0
````

### scripts/audit_astra/lint_after.txt

````text
ruff 0.17.8
experiments/carla_complete_c01_c24_and_c4.py:27:8: F401 [*] `socket` imported but unused
experiments/carla_complete_c01_c24_and_c4.py:298:18: B007 Loop control variable `kind` not used within loop body
experiments/carla_complete_c01_c24_and_c4.py:517:9: F841 Local variable `prev_v` is assigned to but never used
experiments/carla_extended_campaign.py:23:8: F401 [*] `sys` imported but unused
experiments/carla_extended_campaign.py:489:9: F841 Local variable `prev_v` is assigned to but never used
experiments/carla_real_closed_loop.py:36:8: F401 [*] `subprocess` imported but unused
experiments/carla_real_closed_loop.py:211:5: F841 Local variable `init_goal_dist` is assigned to but never used
experiments/carla_real_closed_loop.py:270:17: F841 Local variable `vloc` is assigned to but never used
experiments/carla_real_closed_loop.py:271:17: F841 Local variable `ploc` is assigned to but never used
experiments/carla_real_closed_loop.py:350:9: F841 Local variable `a_fd` is assigned to but never used
experiments/carla_refresh_criticals.py:19:5: F401 [*] `experiments.carla_extended_campaign._select_clean_routes` imported but unused
experiments/download_models.py:16:8: F401 [*] `sys` imported but unused
experiments/e12_real_runtime_profiles.py:9:8: F401 [*] `csv` imported but unused
experiments/e12_real_runtime_profiles.py:14:8: F401 [*] `threading` imported but unused
experiments/e14_real_data_iteration.py:19:8: F401 [*] `math` imported but unused
experiments/e1_navsim_n1_egostatus.py:105:5: F841 Local variable `all_logs` is assigned to but never used
experiments/e1_navsim_n1_egostatus.py:180:9: B007 Loop control variable `idx` not used within loop body
experiments/e4_e5_real_navsim_semantics.py:245:5: F841 Local variable `rng` is assigned to but never used
experiments/e4_e5_real_navsim_semantics.py:326:9: B007 Loop control variable `epoch` not used within loop body
experiments/e4_e5_real_navsim_semantics.py:588:5: F841 Local variable `im` is assigned to but never used
experiments/e4_e5_real_navsim_semantics.py:622:21: B905 `zip()` without an explicit `strict=` parameter
experiments/e6_cvar_ppo_training.py:22:8: F401 [*] `json` imported but unused
experiments/e6_cvar_ppo_training.py:174:31: B905 `zip()` without an explicit `strict=` parameter
experiments/e6_cvar_ppo_training.py:237:9: B007 Loop control variable `it` not used within loop body
experiments/e6_real_navsim_cvar_ppo.py:117:17: F841 Local variable `vels` is assigned to but never used
experiments/e6_real_navsim_cvar_ppo.py:145:17: F841 Local variable `gt_decel` is assigned to but never used
experiments/e6_real_navsim_cvar_ppo.py:237:5: F841 Local variable `rng` is assigned to but never used
experiments/e6_real_navsim_cvar_ppo.py:295:28: B905 `zip()` without an explicit `strict=` parameter
experiments/e6_real_navsim_cvar_ppo.py:579:25: B905 `zip()` without an explicit `strict=` parameter
experiments/e6_real_navsim_cvar_ppo.py:589:5: F841 Local variable `full_scores` is assigned to but never used
experiments/e8_control_benchmark.py:27:8: F401 [*] `datetime` imported but unused
experiments/e8_control_benchmark.py:28:8: F401 [*] `json` imported but unused
experiments/e8_control_benchmark.py:29:56: F401 [*] `math.tan` imported but unused
experiments/e8_control_benchmark.py:201:36: B008 Do not perform function call `m14.Parameters` in parameter defaults; instead, perform the call within the function, or read the default from a module-level singleton variable
experiments/e8_control_benchmark.py:202:36: B008 Do not perform function call `m14.Parameters` in parameter defaults; instead, perform the call within the function, or read the default from a module-level singleton variable
experiments/g0_carla_live_eval.py:111:17: B007 Loop control variable `step` not used within loop body
experiments/g0_navsim_multi_eval.py:8:8: F401 [*] `csv` imported but unused
experiments/g0_navsim_multi_eval.py:21:8: F401 [*] `traceback` imported but unused
experiments/g0_navsim_multi_eval.py:28:5: F841 Local variable `setup` is assigned to but never used
experiments/g2_recogdrive_b02_probe.py:15:17: F401 [*] `numpy` imported but unused
experiments/g2_render_proposer_figs.py:43:26: B905 `zip()` without an explicit `strict=` parameter
experiments/g3_semantics_benchmark.py:154:9: B007 Loop control variable `epoch` not used within loop body
experiments/g3_semantics_benchmark.py:201:5: F841 Local variable `rng` is assigned to but never used
experiments/g3_semantics_benchmark.py:282:18: F541 [*] f-string without any placeholders
experiments/g5_runtime_xai_benchmark.py:37:42: F401 [*] `taudrive.runtime.guardian` imported but unused
experiments/g5_runtime_xai_benchmark.py:120:9: F841 Local variable `valid_frac_off` is assigned to but never used
experiments/g5_runtime_xai_benchmark.py:304:58: B905 `zip()` without an explicit `strict=` parameter
experiments/render_atlas_carla_and_master_pdf.py:94:5: F841 Local variable `unseen_towns` is assigned to but never used
experiments/render_atlas_carla_and_master_pdf.py:414:33: B905 `zip()` without an explicit `strict=` parameter
experiments/render_atlas_core.py:124:33: B905 `zip()` without an explicit `strict=` parameter
experiments/render_atlas_core.py:419:5: F841 Local variable `ok_n0` is assigned to but never used
experiments/render_atlas_core.py:447:9: F841 Local variable `ks` is assigned to but never used
experiments/render_atlas_core.py:513:27: B905 `zip()` without an explicit `strict=` parameter
experiments/render_atlas_core.py:620:19: B905 `zip()` without an explicit `strict=` parameter
experiments/repolish_saved_atlas_figs.py:84:21: B905 `zip()` without an explicit `strict=` parameter
experiments/repolish_saved_atlas_figs.py:206:5: F841 Local variable `y_min` is assigned to but never used
src/taudrive/baselines/registry.py:156:59: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/control/nmpc.py:247:38: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/control/nmpc.py:356:25: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/control/supervisor.py:160:60: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/control/supervisor.py:277:24: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/explain/replay.py:105:65: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/explain/replay.py:126:48: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/explain/replay.py:129:33: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/explain/replay.py:205:19: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:88:59: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:126:61: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:128:47: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:129:28: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:129:58: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/io/scene.py:227:78: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/perception/export.py:11:36: F401 [*] `dataclasses.field` imported but unused
src/taudrive/perception/export.py:296:19: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/perception/export.py:344:47: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/perception/propagate.py:19:20: F401 [*] `typing.Optional` imported but unused
src/taudrive/perception/propagate.py:300:59: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/diffusion.py:152:17: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:124:48: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:161:38: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:187:32: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:189:31: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:190:39: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planners/flow.py:203:49: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/canonical.py:191:36: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/canonical.py:205:31: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/canonical.py:211:24: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/canonical.py:303:48: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:178:12: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:209:17: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:238:44: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:263:29: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:284:20: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:305:17: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:308:17: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:357:61: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:360:58: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/planning/features.py:487:19: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:147:36: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:148:52: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:156:41: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:231:17: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:294:31: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:306:42: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:316:43: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:330:23: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/residual.py:349:37: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:10:20: F401 [*] `typing.Callable` imported but unused
src/taudrive/policy/selector.py:10:30: F401 [*] `typing.Mapping` imported but unused
src/taudrive/policy/selector.py:27:43: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:205:44: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:232:28: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:309:52: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:312:23: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/policy/selector.py:361:40: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/runtime/pipeline.py:6:36: F401 [*] `dataclasses.field` imported but unused
src/taudrive/runtime/pipeline.py:127:29: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/runtime/pipeline.py:286:5: F841 Local variable `wall_clock` is assigned to but never used
src/taudrive/runtime/pipeline.py:931:9: F841 Local variable `write_ev` is assigned to but never used
src/taudrive/runtime/pipeline.py:1088:24: B007 Loop control variable `t_s` not used within loop body
src/taudrive/runtime/pipeline.py:1088:55: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/runtime/scheduler.py:20:20: F401 [*] `typing.Callable` imported but unused
src/taudrive/semantics/compact.py:6:36: F401 [*] `dataclasses.field` imported but unused
src/taudrive/semantics/compact.py:156:31: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:175:34: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:228:40: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:237:41: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:272:54: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:283:30: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:285:30: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/semantics/compact.py:347:30: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/trace/events.py:140:51: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/trace/events.py:210:48: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/trace/events.py:227:24: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/vehicle/writer.py:328:45: B905 `zip()` without an explicit `strict=` parameter
src/taudrive/vehicle/writer.py:331:41: B905 `zip()` without an explicit `strict=` parameter
tests/test_carla_server_full_m00_m23.py:62:10: B017 Do not assert blind exception: `Exception`
tests/test_m06.py:51:34: B905 `zip()` without an explicit `strict=` parameter
tests/test_m07.py:70:29: B905 `zip()` without an explicit `strict=` parameter
tests/test_m09.py:54:32: B905 `zip()` without an explicit `strict=` parameter
tests/test_m09.py:60:57: B905 `zip()` without an explicit `strict=` parameter
tests/test_m11.py:96:44: B023 Function definition does not bind loop variable `u`
tests/test_m14.py:76:46: B905 `zip()` without an explicit `strict=` parameter
tests/test_m14.py:140:57: B023 Function definition does not bind loop variable `bad`
workers/diffusion.py:39:21: B007 Loop control variable `r_idx` not used within loop body
workers/flow.py:70:13: B007 Loop control variable `idx` not used within loop body
workers/flow.py:79:17: B007 Loop control variable `step_idx` not used within loop body
workers/taudrive_carla_server.py:254:36: B905 `zip()` without an explicit `strict=` parameter
workers/taudrive_carla_server.py:850:30: B905 `zip()` without an explicit `strict=` parameter
workers/taudrive_carla_server.py:1204:39: B905 `zip()` without an explicit `strict=` parameter
workers/teacher.py:9:32: F401 [*] `concurrent.futures.ThreadPoolExecutor` imported but unused
workers/teacher.py:12:20: F401 [*] `typing.Any` imported but unused
Found 151 errors.
[*] 26 fixable with `--fix` (119 unsafe fixes available with `--fix --unsafe-fixes`).
````

### outputs/figures/audit_astra/atlas_stats.csv

````csv
test,n,mean,baseline,iqm,diff,lo,hi,dz,win,tie,loss,paired_PI,p_perm,p_wilcoxon,p_perm_holm,p_wilcoxon_holm
NAV1.1 N8-N1,62,0.8767709677419355,0.7929330645161291,0.975548125,0.08383790322580645,0.0011281895161290383,0.1701077379032256,0.2343069518646495,21,27,14,0.5564516129032258,0.06813863722725545,0.18725533185790977,0.6813863722725545,1.0
NAV1.1 N8-N3,62,0.8767709677419355,0.8098001612903225,0.975548125,0.06697080645161291,0.014180108870967751,0.12921647983870943,0.2764545977910097,13,36,13,0.5,0.053178936421271576,0.5009005106459345,0.5849683006339873,1.0
NAV1.1 N8-N4,62,0.8767709677419355,0.797054193548387,0.975548125,0.07971677419354838,-0.010413854838709678,0.17667198790322577,0.2083704259118423,21,25,16,0.5403225806451613,0.10559788804223916,0.4062415631045335,0.8447831043379133,1.0
NAV1.1 N8-N5,62,0.8767709677419355,0.8611753225806451,0.975548125,0.01559564516129032,-0.0019308064516129065,0.04875322580645161,0.12255775816626589,2,58,2,0.5,0.752204955900882,0.7150006546880893,1.0,1.0
NAV2.1.2 N8-N1,62,0.8782274193548387,0.8751322580645161,0.9812140625,0.0030951612903225728,-0.07477213306451616,0.08276894354838708,0.009618767432323972,14,34,14,0.5,0.9417211655766885,0.741219262216223,1.0,1.0
NAV2.1.2 N8-N3,62,0.8782274193548387,0.8190206451612904,0.9812140625,0.05920677419354839,0.012581959677419355,0.1192007459677419,0.2659925381118017,12,42,8,0.532258064516129,0.03821923561528769,0.14539977506508558,0.4586308273834523,1.0
NAV2.1.2 N8-N4,62,0.8782274193548387,0.8309333870967742,0.9812140625,0.04729403225806451,-0.00836816935483871,0.11285437499999995,0.18597619214049715,15,38,9,0.5483870967741935,0.14139717205655886,0.45747635703286105,0.989780204395912,1.0
NAV2.1.2 N8-N5,62,0.8782274193548387,0.8526366129032258,0.9812140625,0.025590806451612904,-0.00022677419354838647,0.06663048387096773,0.17688799310821976,2,59,1,0.5080645161290323,0.497870042599148,0.28504940740261275,1.0,1.0
Urban C8-C0,24,69.62958333333334,68.89583333333333,73.82333333333334,0.7337500000000002,-6.750572916666667,7.954593750000001,0.024849082003009743,9,0,15,0.375,0.9075018499630008,0.7682963609695435,1.0,1.0
Urban C8-C1,24,69.62958333333334,71.49166666666667,73.82333333333334,-1.8620833333333333,-10.278333333333332,6.842114583333332,-0.0720691852851474,8,0,16,0.3333333333333333,0.7253054938901222,0.6033114194869995,1.0,1.0
Urban C8-C3,24,69.62958333333334,66.87541666666665,73.82333333333334,2.7541666666666664,-0.9025624999999997,8.022958333333328,0.1938542710524566,14,0,10,0.5833333333333334,0.49013019739605207,0.704756498336792,1.0,1.0
Urban C8-C6,24,69.62958333333334,68.34333333333333,73.82333333333334,1.2862500000000001,0.17622916666666597,2.419187499999999,0.37736449152396495,14,0,10,0.5833333333333334,0.07837843243135137,0.1355280876159668,0.7054058918821623,1.0
````

### outputs/figures/audit_astra/atlas_carla.csv

````csv
run_id,town,route_id,scenario,weather,agent,status,steps_executed,sim_duration_s,distance_m,route_completion_pct,driving_score,success,collisions,lane_invasions,mean_speed_mps,lat_rmse_m,max_lat_accel_mps2,p95_jerk_mps3,min_clearance_m,m14_ok_rate,m22_primary_rate,m22_alt_count,m22_wrong_accept,m15_ok_rate,m06_counts,m13_sources,m17_ok,m17_event_count,solve_p50_ms,solve_p95_ms,total_p50_ms,total_p95_ms,g17_trace,collision_free,route_completed,new_success,failure,id,actor_known,steps,infraction_penalty,traveled_m,max_speed_mps,max_abs_lat_accel_mps2,rms_jerk_mps3,vlm_p50_ms,vlm_p95_ms,vlm_calls,m22_alt_rate,matched,urban
Town04_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,243.0,12.15,85.78,94.47,94.47,1,0,0,7.047,0.6073,3.179,47.694,,,,0.0,0,,{},{},False,0,,,0.656,0.722,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town04_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,265.0,13.25,86.02,94.73,94.73,1,0,0,6.478,0.6038,2.97,48.487,,,,0.0,0,,{},{},False,0,,,1.404,1.529,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town04_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,73.85,81.21,81.21,1,0,0,5.261,0.7172,6.874,85.93,,0.7714,0.7714,64.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 37, 'alternative': 243}",True,3080,5.604,6.2,45.093,49.772,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town04_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,69.87,76.76,76.76,1,0,0,4.977,0.7042,7.494,109.56,,0.7821,0.7821,61.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 252, 'alternative': 28}",True,3080,5.438,6.037,33.783,44.95,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town04_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,75.61,83.16,83.16,1,0,0,5.388,0.6906,6.501,81.52,,0.8107,0.8107,53.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 253, 'original': 9, 'alternative': 18}",True,3080,5.448,5.693,35.977,42.577,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town04_R1_sp16_C01_UrbanRoute_Clear_C0_BasicAgent,Town04,Town04_R1_sp16,C01_UrbanRoute,Clear,C0_BasicAgent,completed,257.0,12.85,91.48,95.16,95.16,1,0,0,7.107,0.6146,0.046,51.132,,,,0.0,0,,{},{},False,0,,,0.668,0.812,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town04_R1_sp16_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town04,Town04_R1_sp16,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,279.0,13.95,91.14,94.8,94.8,1,0,0,6.52,0.6108,0.046,47.851,,,,0.0,0,,{},{},False,0,,,1.361,1.473,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town04_R1_sp16_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town04,Town04_R1_sp16,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,73.64,76.48,76.48,1,0,0,5.244,0.6146,6.458,102.766,,0.7964,0.7964,57.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 45, 'alternative': 235}",True,3080,5.457,5.764,43.885,46.352,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town04_R1_sp16_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town04,Town04_R1_sp16,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,74.72,77.6,77.6,1,0,0,5.323,0.6146,6.095,86.751,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 225, 'alternative': 55}",True,3080,5.46,5.927,34.268,46.506,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town04_R1_sp16_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town04,Town04_R1_sp16,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,70.51,73.2,73.2,1,0,0,5.022,0.615,6.203,110.67,,0.8036,0.8036,55.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.467,5.738,35.818,39.314,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town04_R2_sp31_C01_UrbanRoute_Clear_C0_BasicAgent,Town04,Town04_R2_sp31,C01_UrbanRoute,Clear,C0_BasicAgent,completed,242.0,12.1,85.39,94.51,94.51,1,0,0,7.044,0.6503,4.292,48.598,,,,0.0,0,,{},{},False,0,,,0.678,0.746,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town04_R2_sp31_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town04,Town04_R2_sp31,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,176.0,8.8,85.83,95.08,95.08,1,0,0,9.748,0.6719,7.461,40.322,,,,0.0,0,,{},{},False,0,,,1.327,1.694,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town04_R2_sp31_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town04,Town04_R2_sp31,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,73.41,81.28,75.37,1,0,5,5.23,0.7539,7.278,99.456,,0.8071,0.8071,54.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 49, 'alternative': 231}",True,3080,5.53,5.845,44.088,49.047,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town04_R2_sp31_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town04,Town04_R2_sp31,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,72.73,80.43,73.45,1,0,6,5.183,0.7276,6.96,120.254,,0.7893,0.7893,59.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 207, 'alternative': 73}",True,3080,5.555,5.838,34.537,47.563,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town04_R2_sp31_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town04,Town04_R2_sp31,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.91,81.79,75.84,1,0,5,5.266,0.7365,6.65,104.513,,0.7821,0.7821,61.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 211, 'original': 12, 'alternative': 57}",True,3080,5.458,5.743,35.761,49.504,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town04_R0_sp1_C18_Weather_HeavyRain_C0_BasicAgent,Town04,Town04_R0_sp1,C18_Weather,HeavyRain,C0_BasicAgent,completed,220.0,11.0,76.38,83.97,83.97,1,0,0,6.929,0.613,3.176,50.023,,,,0.0,0,,{},{},False,0,,,0.821,0.885,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_HeavyRain_C1_BehaviorAgent,Town04,Town04_R0_sp1,C18_Weather,HeavyRain,C1_BehaviorAgent,completed,220.0,11.0,69.49,76.26,76.26,1,0,0,6.3,0.6125,2.97,48.806,,,,0.0,0,,{},{},False,0,,,1.576,1.918,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_HeavyRain_C3_Classical_NMPC,Town04,Town04_R0_sp1,C18_Weather,HeavyRain,C3_Classical_NMPC,completed,220.0,11.0,55.8,61.08,61.08,1,0,0,5.055,0.6835,6.202,90.727,,0.8045,0.8045,43.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 37, 'alternative': 183}",True,2420,5.465,5.824,43.886,49.019,,1,0,1,none,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_HeavyRain_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C18_Weather,HeavyRain,C6_Dual_Heuristic,completed,220.0,11.0,55.0,60.21,60.21,1,0,0,4.981,0.6866,6.948,80.397,,0.7455,0.7455,56.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 202, 'alternative': 18}",True,2420,5.363,5.863,33.419,44.156,,1,0,1,none,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_HeavyRain_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C18_Weather,HeavyRain,C8_tauDRIVE_Full,completed,220.0,11.0,55.48,60.73,60.73,1,0,0,5.024,0.6816,6.068,107.406,,0.7682,0.7682,51.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 214, 'original': 6}",True,2420,5.509,5.832,36.61,41.874,,1,0,1,none,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Fog_C0_BasicAgent,Town04,Town04_R0_sp1,C18_Weather,Fog,C0_BasicAgent,completed,220.0,11.0,76.38,83.97,83.97,1,0,0,6.929,0.613,3.176,50.023,,,,0.0,0,,{},{},False,0,,,0.581,0.651,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Fog_C1_BehaviorAgent,Town04,Town04_R0_sp1,C18_Weather,Fog,C1_BehaviorAgent,completed,220.0,11.0,69.49,76.26,76.26,1,0,0,6.3,0.6125,2.97,48.806,,,,0.0,0,,{},{},False,0,,,1.276,1.382,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Fog_C3_Classical_NMPC,Town04,Town04_R0_sp1,C18_Weather,Fog,C3_Classical_NMPC,completed,220.0,11.0,57.29,62.76,62.76,1,0,0,5.191,0.6899,7.014,117.972,,0.8045,0.8045,43.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 37, 'alternative': 183}",True,2420,5.4,5.857,43.065,47.56,,1,0,1,none,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Fog_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C18_Weather,Fog,C6_Dual_Heuristic,completed,220.0,11.0,52.39,57.29,57.29,0,0,0,4.744,0.6695,6.094,119.341,,0.7773,0.7773,49.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 209, 'alternative': 11}",True,2420,5.284,5.694,32.162,40.824,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Fog_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C18_Weather,Fog,C8_tauDRIVE_Full,completed,220.0,11.0,55.62,60.89,60.89,1,0,0,5.036,0.685,6.855,101.263,,0.7909,0.7909,46.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 213, 'original': 7}",True,2420,5.362,5.71,35.257,39.017,,1,0,1,none,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Night_C0_BasicAgent,Town04,Town04_R0_sp1,C18_Weather,Night,C0_BasicAgent,completed,220.0,11.0,76.38,83.97,83.97,1,0,0,6.929,0.613,3.176,50.023,,,,0.0,0,,{},{},False,0,,,0.529,0.625,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Night_C1_BehaviorAgent,Town04,Town04_R0_sp1,C18_Weather,Night,C1_BehaviorAgent,completed,220.0,11.0,69.49,76.26,76.26,1,0,0,6.3,0.6125,2.97,48.806,,,,0.0,0,,{},{},False,0,,,1.195,1.35,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Night_C3_Classical_NMPC,Town04,Town04_R0_sp1,C18_Weather,Night,C3_Classical_NMPC,completed,220.0,11.0,55.37,60.61,60.61,1,0,0,5.014,0.6925,6.461,86.132,,0.7909,0.7909,46.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 37, 'alternative': 183}",True,2420,5.535,5.883,44.238,48.172,,1,0,1,none,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Night_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C18_Weather,Night,C6_Dual_Heuristic,completed,220.0,11.0,55.2,60.42,60.42,1,0,0,5.001,0.6936,6.176,84.831,,0.6955,0.6955,67.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 185, 'alternative': 35}",True,2420,5.422,5.911,33.853,45.77,,1,0,1,none,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C18_Weather_Night_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C18_Weather,Night,C8_tauDRIVE_Full,completed,220.0,11.0,55.3,60.52,60.52,1,0,0,5.008,0.6748,6.115,100.653,,0.7636,0.7636,52.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 215, 'original': 5}",True,2420,5.323,5.681,35.458,39.498,,1,0,1,none,C8,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_HeavyRain_C0_BasicAgent,Town04,Town04_R1_sp16,C18_Weather,HeavyRain,C0_BasicAgent,completed,220.0,11.0,75.99,78.98,78.98,1,0,0,6.893,0.6238,0.043,50.485,,,,0.0,0,,{},{},False,0,,,0.643,0.719,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_HeavyRain_C1_BehaviorAgent,Town04,Town04_R1_sp16,C18_Weather,HeavyRain,C1_BehaviorAgent,completed,220.0,11.0,69.49,72.2,72.2,1,0,0,6.301,0.6198,0.046,47.883,,,,0.0,0,,{},{},False,0,,,1.277,1.431,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_HeavyRain_C3_Classical_NMPC,Town04,Town04_R1_sp16,C18_Weather,HeavyRain,C3_Classical_NMPC,completed,220.0,11.0,55.54,57.58,57.58,0,0,0,5.03,0.6243,5.886,119.416,,0.7591,0.7591,53.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 42, 'alternative': 178}",True,2420,5.36,5.733,42.867,46.179,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_HeavyRain_C6_Dual_Heuristic,Town04,Town04_R1_sp16,C18_Weather,HeavyRain,C6_Dual_Heuristic,completed,220.0,11.0,55.11,57.14,57.14,0,0,0,4.99,0.6248,6.005,89.496,,0.7818,0.7818,48.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 204, 'alternative': 16}",True,2420,5.228,5.582,32.404,41.589,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_HeavyRain_C8_tauDRIVE_Full,Town04,Town04_R1_sp16,C18_Weather,HeavyRain,C8_tauDRIVE_Full,completed,220.0,11.0,56.03,58.1,58.1,0,0,0,5.074,0.6258,6.695,101.299,,0.8045,0.8045,43.0,0,1.0,{'SUPPORTED': 220},{'corrected': 220},True,2420,5.249,5.671,34.425,37.04,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Fog_C0_BasicAgent,Town04,Town04_R1_sp16,C18_Weather,Fog,C0_BasicAgent,completed,220.0,11.0,76.38,79.39,79.39,1,0,0,6.929,0.6235,0.046,51.166,,,,0.0,0,,{},{},False,0,,,0.579,0.652,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Fog_C1_BehaviorAgent,Town04,Town04_R1_sp16,C18_Weather,Fog,C1_BehaviorAgent,completed,220.0,11.0,69.49,72.2,72.2,1,0,0,6.301,0.6198,0.046,47.883,,,,0.0,0,,{},{},False,0,,,1.306,1.515,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Fog_C3_Classical_NMPC,Town04,Town04_R1_sp16,C18_Weather,Fog,C3_Classical_NMPC,completed,220.0,11.0,60.1,62.35,62.35,1,0,0,5.447,0.6253,5.717,25.332,,0.8227,0.8227,39.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 33, 'alternative': 187}",True,2420,5.463,5.761,43.734,48.026,,1,0,1,none,C3,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Fog_C6_Dual_Heuristic,Town04,Town04_R1_sp16,C18_Weather,Fog,C6_Dual_Heuristic,completed,220.0,11.0,57.71,59.86,59.86,0,0,0,5.23,0.6234,5.898,76.09,,0.8,0.8,44.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 191, 'alternative': 29}",True,2420,5.324,5.638,32.981,44.205,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Fog_C8_tauDRIVE_Full,Town04,Town04_R1_sp16,C18_Weather,Fog,C8_tauDRIVE_Full,completed,220.0,11.0,59.12,61.34,61.34,1,0,0,5.358,0.6231,6.439,38.994,,0.8227,0.8227,39.0,0,1.0,{'SUPPORTED': 220},{'corrected': 220},True,2420,5.323,5.574,34.846,37.45,,1,0,1,none,C8,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Night_C0_BasicAgent,Town04,Town04_R1_sp16,C18_Weather,Night,C0_BasicAgent,completed,220.0,11.0,76.38,79.39,79.39,1,0,0,6.929,0.6235,0.046,51.166,,,,0.0,0,,{},{},False,0,,,0.647,0.733,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Night_C1_BehaviorAgent,Town04,Town04_R1_sp16,C18_Weather,Night,C1_BehaviorAgent,completed,220.0,11.0,69.49,72.2,72.2,1,0,0,6.301,0.6198,0.046,47.883,,,,0.0,0,,{},{},False,0,,,1.314,1.514,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Night_C3_Classical_NMPC,Town04,Town04_R1_sp16,C18_Weather,Night,C3_Classical_NMPC,completed,220.0,11.0,55.58,57.63,57.63,0,0,0,5.036,0.6227,7.787,111.38,,0.8136,0.8136,41.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 34, 'alternative': 186}",True,2420,5.427,5.664,43.351,45.895,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Night_C6_Dual_Heuristic,Town04,Town04_R1_sp16,C18_Weather,Night,C6_Dual_Heuristic,completed,220.0,11.0,55.01,57.04,57.04,0,0,0,4.981,0.6232,6.083,74.217,,0.7727,0.7727,50.0,0,1.0,{'SUPPORTED': 220},"{'corrected': 208, 'alternative': 12}",True,2420,5.235,5.607,32.784,40.333,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R1_sp16_C18_Weather_Night_C8_tauDRIVE_Full,Town04,Town04_R1_sp16,C18_Weather,Night,C8_tauDRIVE_Full,completed,220.0,11.0,54.8,56.82,56.82,0,0,0,4.962,0.6238,7.226,95.372,,0.7727,0.7727,50.0,0,1.0,{'SUPPORTED': 220},{'corrected': 220},True,2420,5.298,5.63,34.797,36.82,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_15m_C0_BasicAgent,Town04,Town04_R0_sp1,C04_LeadBrake_15m,Clear,C0_BasicAgent,completed,180.0,9.0,9.63,10.27,10.27,1,0,0,1.049,0.5265,0.297,337.468,5.209,,,0.0,0,,{},{},False,0,,,0.654,0.889,,1,0,0,yield_recovery_stall,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_15m_C1_BehaviorAgent,Town04,Town04_R0_sp1,C04_LeadBrake_15m,Clear,C1_BehaviorAgent,completed,180.0,9.0,5.63,5.86,5.86,1,0,0,0.591,0.3974,0.297,30.11,9.114,,,0.0,0,,{},{},False,0,,,0.803,1.257,,1,0,0,freezing_standstill,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_25m_C0_BasicAgent,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C0_BasicAgent,completed,180.0,9.0,19.54,21.16,21.16,1,0,0,2.144,0.5695,0.297,353.405,5.295,,,0.0,0,,{},{},False,0,,,0.616,0.719,,1,0,0,yield_recovery_stall,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_25m_C1_BehaviorAgent,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C1_BehaviorAgent,completed,180.0,9.0,18.07,19.54,19.54,1,0,0,1.973,0.6047,0.297,53.508,6.771,,,0.0,0,,{},{},False,0,,,0.846,1.299,,1,0,0,yield_recovery_stall,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C05_SuddenCutIn_C0_BasicAgent,Town04,Town04_R0_sp1,C05_SuddenCutIn,Clear,C0_BasicAgent,completed,180.0,9.0,60.08,65.78,65.78,1,0,0,6.657,0.6241,3.15,50.279,0.585,,,0.0,0,,{},{},False,0,,,0.66,0.753,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C05_SuddenCutIn_C1_BehaviorAgent,Town04,Town04_R0_sp1,C05_SuddenCutIn,Clear,C1_BehaviorAgent,completed,180.0,9.0,54.85,59.97,59.97,0,0,0,6.074,0.6239,2.883,49.296,0.575,,,0.0,0,,{},{},False,0,,,1.223,1.328,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C07_VisiblePed_C0_BasicAgent,Town04,Town04_R0_sp1,C07_VisiblePed,Clear,C0_BasicAgent,completed,160.0,8.0,51.48,56.24,56.24,1,0,0,6.414,0.6354,3.158,51.792,0.0,,,0.0,0,,{},{},False,0,,,0.606,0.72,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C08_OccludedPed_C0_BasicAgent,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C0_BasicAgent,completed,160.0,8.0,51.88,56.69,56.69,1,0,0,6.465,0.6338,3.031,50.279,0.0,,,0.0,0,,{},{},False,0,,,0.635,0.713,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C07_VisiblePed_C1_BehaviorAgent,Town04,Town04_R0_sp1,C07_VisiblePed,Clear,C1_BehaviorAgent,completed,160.0,8.0,30.06,32.65,32.65,1,0,0,3.736,0.6676,2.179,97.901,2.533,,,0.0,0,,{},{},False,0,,,1.234,1.364,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C08_OccludedPed_C1_BehaviorAgent,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C1_BehaviorAgent,completed,160.0,8.0,29.4,31.94,31.94,1,0,0,3.654,0.6769,1.75,117.698,2.668,,,0.0,0,,{},{},False,0,,,1.146,1.297,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C10_IrrelevantLight_C3_Classical_NMPC,Town04,Town04_R0_sp1,C10_IrrelevantLight,Clear,C3_Classical_NMPC,completed,160.0,8.0,37.46,40.79,40.79,0,0,0,4.655,0.6644,5.797,88.345,,0.8063,0.8063,31.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 39, 'alternative': 121}",True,1760,5.314,5.748,42.216,45.624,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C10_IrrelevantLight_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C10_IrrelevantLight,Clear,C6_Dual_Heuristic,completed,160.0,8.0,36.78,40.06,40.06,0,0,0,4.577,0.6599,7.534,104.517,,0.7625,0.7625,38.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 149, 'alternative': 11}",True,1760,5.202,5.608,32.389,39.731,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C10_IrrelevantLight_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C10_IrrelevantLight,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,37.42,40.76,40.76,0,0,0,4.651,0.668,6.768,95.784,,0.7875,0.7875,34.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 158, 'original': 2}",True,1760,5.26,5.61,34.482,36.416,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C19_LowGrip_C3_Classical_NMPC,Town04,Town04_R0_sp1,C19_LowGrip,HeavyRain,C3_Classical_NMPC,completed,200.0,10.0,52.56,57.49,57.49,0,0,0,5.238,0.6725,5.515,60.543,,0.82,0.82,36.0,0,1.0,{'SUPPORTED': 200},"{'corrected': 39, 'alternative': 161}",True,2200,5.381,5.659,42.41,46.061,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C19_LowGrip_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C19_LowGrip,HeavyRain,C8_tauDRIVE_Full,completed,200.0,10.0,50.23,54.93,54.93,0,0,0,4.999,0.6759,6.176,140.272,,0.725,0.725,55.0,0,1.0,{'SUPPORTED': 200},{'corrected': 200},True,2200,5.208,5.617,34.158,36.289,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C17_CameraDropout_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C17_CameraDropout,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,37.39,40.75,40.75,0,0,0,4.65,0.6739,5.645,87.521,,0.7688,0.7688,37.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 158, 'original': 2}",True,1730,5.221,5.617,34.134,37.479,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_30ms_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C21_LateSolve_30ms,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,36.9,40.19,40.19,0,0,0,4.585,0.6699,7.487,94.334,,0.7562,0.7562,39.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.164,5.707,34.251,36.96,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_60ms_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C21_LateSolve_60ms,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,43.11,47.06,47.06,0,0,0,5.364,0.6688,6.37,29.731,,0.5375,0.5375,74.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.157,5.515,34.324,36.573,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_100ms_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C21_LateSolve_100ms,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,43.11,47.04,47.04,0,0,0,5.363,0.6706,5.584,27.778,,0.5437,0.5437,73.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.158,5.711,33.87,37.35,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C22_WrongGen_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C22_WrongGen,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,39.39,42.91,42.91,0,0,0,4.902,0.6541,6.208,83.543,,0.75,0.6062,63.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.136,5.562,34.328,36.283,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropFlow_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C23_DropFlow,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,36.63,39.89,39.89,0,0,0,4.551,0.6592,6.25,95.9,,0.7625,0.7625,38.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.22,5.604,33.581,36.688,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropDiffusion_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C23_DropDiffusion,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,36.09,39.29,39.29,0,0,0,4.485,0.6836,6.549,127.927,,0.6875,0.6875,50.0,0,1.0,{'SUPPORTED': 160},{'corrected': 160},True,1760,5.189,5.634,30.685,36.653,,1,0,0,incomplete_route_timeout,C8,False,,,,,,,,,,,False,False
Town01_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,40.49,28.44,28.44,0,0,0,2.885,0.9167,12.414,52.641,,,,0.0,0,,{},{},False,0,,,0.568,0.654,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,True
Town01_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,72.29,73.46,73.46,1,0,0,5.144,0.8127,12.28,58.145,,,,0.0,0,,{},{},False,0,,,1.582,1.708,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town01_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,71.82,73.18,71.0,1,0,2,5.119,0.9696,7.025,103.654,,0.7321,0.7321,75.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 102, 'alternative': 178}",True,3080,5.029,5.534,37.949,43.728,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town01_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,72.01,73.69,73.69,1,0,0,5.134,0.9984,8.827,101.249,,0.6643,0.6643,94.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 215, 'alternative': 65}",True,3080,4.996,5.531,30.571,41.082,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town01_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,70.53,71.2,70.13,1,0,1,5.027,0.9536,7.833,116.849,,0.7571,0.7571,68.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 223, 'original': 10, 'alternative': 47}",True,3080,5.088,5.591,32.657,41.893,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town01_R1_sp11_C01_UrbanRoute_Clear_C0_BasicAgent,Town01,Town01_R1_sp11,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,4.23,4.04,4.04,0,0,0,0.28,0.5598,2.674,24.519,,,,0.0,0,,{},{},False,0,,,0.445,0.556,,1,0,0,freezing_standstill,C0,False,,,,,,,,,,,True,True
Town01_R1_sp11_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town01,Town01_R1_sp11,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.51,94.96,94.96,1,0,0,6.522,0.5868,2.696,48.084,,,,0.0,0,,{},{},False,0,,,1.408,1.581,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town01_R1_sp11_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town01,Town01_R1_sp11,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,79.34,82.22,82.22,1,0,0,5.652,0.5852,6.399,21.046,,0.8679,0.8679,37.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 38, 'alternative': 242}",True,3080,5.163,5.683,40.345,45.342,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town01_R1_sp11_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town01,Town01_R1_sp11,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,71.01,73.54,73.54,1,0,0,5.054,0.5916,6.484,102.888,,0.7964,0.7964,57.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 251, 'alternative': 29}",True,3080,5.015,5.493,30.385,41.828,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town01_R1_sp11_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town01,Town01_R1_sp11,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,72.34,74.93,74.93,1,0,0,5.154,0.5879,6.783,108.5,,0.7964,0.7964,57.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.079,5.772,32.516,38.311,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town01_R2_sp21_C01_UrbanRoute_Clear_C0_BasicAgent,Town01,Town01_R2_sp21,C01_UrbanRoute,Clear,C0_BasicAgent,completed,257.0,12.85,91.5,94.95,94.95,1,0,0,7.108,0.5894,3.118,39.399,,,,0.0,0,,{},{},False,0,,,0.628,0.678,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town01_R2_sp21_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town01,Town01_R2_sp21,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.55,95.0,95.0,1,0,0,6.526,0.588,3.118,37.695,,,,0.0,0,,{},{},False,0,,,1.617,1.719,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town01_R2_sp21_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town01,Town01_R2_sp21,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,75.21,77.92,77.92,1,0,0,5.357,0.6014,5.849,104.549,,0.8286,0.8286,48.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 55, 'alternative': 225}",True,3080,5.225,5.673,42.116,46.401,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town01_R2_sp21_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town01,Town01_R2_sp21,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.5,73.01,73.01,1,0,0,5.02,0.601,6.568,112.279,,0.7893,0.7893,59.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 269, 'alternative': 11}",True,3080,5.086,5.584,31.174,36.947,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town01_R2_sp21_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town01,Town01_R2_sp21,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.49,76.13,76.13,1,0,0,5.236,0.6014,5.779,114.156,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.139,5.584,33.433,36.507,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,53.59,35.01,32.46,0,0,5,3.809,0.7473,9.624,48.893,,,,0.0,0,,{},{},False,0,,,0.546,0.725,,1,0,0,lane_rule_violation,C0,False,,,,,,,,,,,True,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,90.25,85.17,75.47,1,0,8,6.441,1.0248,10.689,49.502,,,,0.0,0,,{},{},False,0,,,1.237,1.457,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,74.23,62.36,56.95,1,0,6,5.292,1.2034,8.136,92.459,,0.7857,0.7857,60.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 200, 'alternative': 80}",True,3080,5.305,5.894,32.115,43.475,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,75.61,63.53,58.91,1,0,5,5.389,1.1165,6.409,82.858,,0.6964,0.6964,85.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 241, 'alternative': 39}",True,3080,5.174,5.603,31.422,42.724,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,74.35,62.05,57.54,1,0,5,5.3,1.0425,7.235,95.511,,0.6857,0.6857,88.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 232, 'alternative': 48}",True,3080,5.125,5.811,32.923,40.791,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town02_R1_sp5_C01_UrbanRoute_Clear_C0_BasicAgent,Town02,Town02_R1_sp5,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,88.91,89.5,89.5,1,0,0,6.334,0.8552,10.908,47.817,,,,0.0,0,,{},{},False,0,,,0.463,0.533,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town02_R1_sp5_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town02,Town02_R1_sp5,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,48.33,49.47,49.47,0,0,0,3.429,0.4834,1.495,38.476,,,,0.0,0,,{},{},False,0,,,1.044,1.264,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town02_R1_sp5_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town02,Town02_R1_sp5,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,70.15,65.51,65.51,1,0,0,4.999,0.8864,7.125,97.727,,0.75,0.75,70.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 173, 'alternative': 107}",True,3080,5.093,5.727,31.334,42.99,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town02_R1_sp5_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town02,Town02_R1_sp5,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.18,66.05,66.05,1,0,0,5.004,0.8803,8.823,109.351,,0.75,0.75,70.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 269, 'alternative': 11}",True,3080,5.093,5.608,30.528,37.876,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town02_R1_sp5_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town02,Town02_R1_sp5,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,78.48,76.49,74.22,1,0,2,5.597,1.0283,7.274,51.548,,0.7643,0.7643,66.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 227, 'alternative': 53}",True,3080,5.148,5.56,33.433,39.519,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town02_R2_sp9_C01_UrbanRoute_Clear_C0_BasicAgent,Town02,Town02_R2_sp9,C01_UrbanRoute,Clear,C0_BasicAgent,completed,248.0,12.4,87.11,94.66,0.72,0,7,2,7.016,0.7767,21.372,43.745,,,,0.0,0,,{},{},False,0,,,0.475,0.542,,0,0,0,collision,C0,False,,,,,,,,,,,True,True
Town02_R2_sp9_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town02,Town02_R2_sp9,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,218.0,10.9,87.09,94.63,0.09,0,10,1,7.99,0.8185,17.763,50.634,,,,0.0,0,,{},{},False,0,,,1.26,1.689,,0,0,0,collision,C1,False,,,,,,,,,,,True,True
Town02_R2_sp9_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town02,Town02_R2_sp9,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,68.87,73.45,0.07,0,10,2,4.908,0.8247,11.091,97.521,,0.75,0.75,70.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 77, 'alternative': 203}",True,3080,5.21,5.789,41.731,44.894,,0,0,0,collision,C3,False,,,,,,,,,,,True,True
Town02_R2_sp9_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town02,Town02_R2_sp9,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,74.68,80.05,2.43,0,5,2,5.326,0.7985,8.188,95.37,,0.7143,0.7143,80.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 183, 'alternative': 97}",True,3080,5.154,5.73,31.75,44.587,,0,0,0,collision,C6,False,,,,,,,,,,,True,True
Town02_R2_sp9_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town02,Town02_R2_sp9,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,70.23,75.0,1.14,0,6,2,5.009,0.814,16.269,105.566,,0.7393,0.7393,73.0,0,1.0,{'SUPPORTED': 280},"{'alternative': 8, 'corrected': 271, 'original': 1}",True,3080,5.063,5.615,32.632,36.712,,0,0,0,collision,C8,False,,,,,,,,,,,True,True
Town03_Opt_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town03_Opt,Town03_Opt_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,257.0,12.85,91.77,95.07,95.07,1,0,0,7.114,0.5753,0.275,50.835,,,,0.0,0,,{},{},False,0,,,0.56,0.626,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town03_Opt_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town03_Opt,Town03_Opt_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,279.0,13.95,91.51,94.8,94.8,1,0,0,6.534,0.5756,0.369,47.283,,,,0.0,0,,{},{},False,0,,,1.128,1.207,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town03_Opt_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town03_Opt,Town03_Opt_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,71.5,73.9,73.9,1,0,0,5.078,0.5766,7.156,103.641,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 61, 'alternative': 219}",True,3080,5.341,5.741,43.394,46.341,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town03_Opt_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town03_Opt,Town03_Opt_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,73.34,75.82,75.82,1,0,0,5.21,0.5784,6.92,89.497,,0.7357,0.7357,74.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 254, 'alternative': 26}",True,3080,5.243,5.732,32.794,43.422,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town03_Opt_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town03_Opt,Town03_Opt_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,77.39,80.02,80.02,1,0,0,5.501,0.5796,6.903,66.775,,0.825,0.825,49.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 275, 'original': 5}",True,3080,5.278,5.631,34.808,38.419,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town03_Opt_R1_sp12_C01_UrbanRoute_Clear_C0_BasicAgent,Town03_Opt,Town03_Opt_R1_sp12,C01_UrbanRoute,Clear,C0_BasicAgent,completed,248.0,12.4,87.19,93.25,87.78,1,0,4,6.953,0.8811,12.544,43.673,,,,0.0,0,,{},{},False,0,,,0.795,0.865,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town03_Opt_R1_sp12_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town03_Opt,Town03_Opt_R1_sp12,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,31.01,24.32,24.32,0,0,0,2.193,0.5548,2.027,48.473,,,,0.0,0,,{},{},False,0,,,0.309,1.795,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town03_Opt_R1_sp12_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town03_Opt,Town03_Opt_R1_sp12,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,69.49,67.7,63.73,1,0,4,4.92,0.978,10.969,101.142,,0.7929,0.7929,58.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 131, 'alternative': 149}",True,3080,5.334,5.789,38.799,46.645,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town03_Opt_R1_sp12_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town03_Opt,Town03_Opt_R1_sp12,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.0,68.98,63.0,1,0,6,4.954,1.0237,8.09,105.816,,0.7643,0.7643,66.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 237, 'alternative': 43}",True,3080,5.406,5.823,34.138,45.215,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town03_Opt_R1_sp12_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town03_Opt,Town03_Opt_R1_sp12,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,70.09,69.09,63.1,1,0,6,4.963,1.0383,8.551,91.085,,0.7714,0.7714,64.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 226, 'original': 16, 'alternative': 38}",True,3080,5.372,5.713,35.714,41.78,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town03_Opt_R2_sp34_C01_UrbanRoute_Clear_C0_BasicAgent,Town03_Opt,Town03_Opt_R2_sp34,C01_UrbanRoute,Clear,C0_BasicAgent,completed,257.0,12.85,91.42,94.83,94.83,1,0,0,7.098,0.6104,0.358,40.388,,,,0.0,0,,{},{},False,0,,,0.55,0.647,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town03_Opt_R2_sp34_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town03_Opt,Town03_Opt_R2_sp34,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,89.81,93.15,93.15,1,0,0,6.398,0.6136,0.358,47.491,,,,0.0,0,,{},{},False,0,,,1.11,1.36,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town03_Opt_R2_sp34_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town03_Opt,Town03_Opt_R2_sp34,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,70.87,73.35,73.35,1,0,0,5.044,0.5836,6.167,114.207,,0.8071,0.8071,54.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 74, 'alternative': 206}",True,3080,5.324,5.74,42.79,46.294,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town03_Opt_R2_sp34_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town03_Opt,Town03_Opt_R2_sp34,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,71.24,73.74,73.74,1,0,0,5.07,0.5859,6.795,102.219,,0.8179,0.8179,51.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 269, 'alternative': 11}",True,3080,5.239,5.654,32.518,40.069,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town03_Opt_R2_sp34_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town03_Opt,Town03_Opt_R2_sp34,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,72.08,74.61,74.61,1,0,0,5.132,0.5849,6.5,104.597,,0.8071,0.8071,54.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.259,5.615,34.529,36.249,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,57.52,56.76,56.76,0,0,0,4.088,0.732,2.422,58.103,,,,0.0,0,,{},{},False,0,,,0.52,0.736,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.71,90.67,90.67,1,0,0,6.528,0.678,3.983,47.96,,,,0.0,0,,{},{},False,0,,,1.122,1.299,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,70.75,69.78,69.78,1,0,0,5.028,0.7262,6.48,131.107,,0.8143,0.8143,52.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 100, 'alternative': 180}",True,3080,5.586,6.226,43.568,49.182,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,75.6,74.68,74.68,1,0,0,5.376,0.7885,5.766,87.864,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 223, 'alternative': 57}",True,3080,5.599,6.262,34.44,46.781,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,75.59,74.64,74.64,1,0,0,5.376,0.761,6.4,70.725,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.706,6.496,36.988,42.817,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town05_R1_sp13_C01_UrbanRoute_Clear_C0_BasicAgent,Town05,Town05_R1_sp13,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,41.63,42.91,42.91,0,0,0,2.941,0.503,0.097,50.455,,,,0.0,0,,{},{},False,0,,,0.482,0.69,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,True
Town05_R1_sp13_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town05,Town05_R1_sp13,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,41.56,42.83,42.83,0,0,0,2.936,0.4998,0.097,47.814,,,,0.0,0,,{},{},False,0,,,0.225,1.42,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town05_R1_sp13_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town05,Town05_R1_sp13,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,70.65,73.08,73.08,1,0,0,5.02,0.6587,7.133,112.407,,0.8071,0.8071,54.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 59, 'alternative': 221}",True,3080,5.707,6.991,45.378,53.688,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town05_R1_sp13_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town05,Town05_R1_sp13,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,72.83,75.37,75.37,1,0,0,5.179,0.6704,6.46,91.575,,0.8,0.8,56.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 253, 'alternative': 27}",True,3080,5.584,6.57,34.405,45.109,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town05_R1_sp13_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town05,Town05_R1_sp13,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,80.17,83.01,83.01,1,0,0,5.702,0.6659,6.16,21.027,,0.8321,0.8321,47.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 275, 'original': 5}",True,3080,5.779,6.748,37.445,42.54,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town05_R2_sp25_C01_UrbanRoute_Clear_C0_BasicAgent,Town05,Town05_R2_sp25,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,14.23,14.16,14.16,0,0,0,0.992,0.3239,3.557,37.879,,,,0.0,0,,{},{},False,0,,,0.471,0.629,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,True
Town05_R2_sp25_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town05,Town05_R2_sp25,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,21.77,21.82,21.82,0,0,0,1.531,0.4874,3.557,31.899,,,,0.0,0,,{},{},False,0,,,0.214,1.505,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town05_R2_sp25_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town05,Town05_R2_sp25,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,74.97,75.1,69.63,1,0,5,5.34,0.7001,8.101,95.845,,0.8429,0.8429,44.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 53, 'alternative': 227}",True,3080,5.715,6.12,45.24,48.126,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town05_R2_sp25_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town05,Town05_R2_sp25,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.34,70.44,67.32,1,0,3,5.01,0.6755,6.331,106.169,,0.7714,0.7714,64.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 254, 'alternative': 26}",True,3080,5.523,6.372,33.778,45.363,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town05_R2_sp25_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town05,Town05_R2_sp25,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,71.65,71.67,71.67,1,0,0,5.104,0.6513,6.093,116.48,,0.775,0.775,63.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.6,6.135,36.594,40.585,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town10HD_Opt_R0_sp1_C01_UrbanRoute_Clear_C0_BasicAgent,Town10HD_Opt,Town10HD_Opt_R0_sp1,C01_UrbanRoute,Clear,C0_BasicAgent,completed,258.0,12.9,91.79,94.86,94.86,1,0,0,7.071,0.5603,0.342,49.27,,,,0.0,0,,{},{},False,0,,,0.818,0.931,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town10HD_Opt_R0_sp1_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town10HD_Opt,Town10HD_Opt_R0_sp1,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.9,94.99,94.99,1,0,0,6.524,0.5635,0.347,48.311,,,,0.0,0,,{},{},False,0,,,1.218,1.896,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town10HD_Opt_R0_sp1_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town10HD_Opt,Town10HD_Opt_R0_sp1,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,73.47,75.71,75.71,1,0,0,5.207,0.5645,6.07,94.815,,0.8357,0.8357,46.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 58, 'alternative': 222}",True,3080,5.623,6.366,45.431,50.645,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town10HD_Opt_R0_sp1_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town10HD_Opt,Town10HD_Opt_R0_sp1,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,76.08,78.43,78.43,1,0,0,5.393,0.5628,7.13,95.173,,0.8107,0.8107,53.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 224, 'alternative': 56}",True,3080,5.676,6.407,35.65,46.353,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town10HD_Opt_R0_sp1_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town10HD_Opt,Town10HD_Opt_R0_sp1,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,74.27,76.53,76.53,1,0,0,5.261,0.5643,6.168,113.276,,0.8214,0.8214,50.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.6,6.035,37.179,40.142,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town10HD_Opt_R1_sp7_C01_UrbanRoute_Clear_C0_BasicAgent,Town10HD_Opt,Town10HD_Opt_R1_sp7,C01_UrbanRoute,Clear,C0_BasicAgent,completed,274.0,13.7,98.85,94.9,94.9,1,0,0,7.175,0.7118,4.353,50.494,,,,0.0,0,,{},{},False,0,,,0.421,0.571,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town10HD_Opt_R1_sp7_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town10HD_Opt,Town10HD_Opt_R1_sp7,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.93,87.49,87.49,1,0,0,6.526,0.6952,3.979,46.129,,,,0.0,0,,{},{},False,0,,,1.038,1.2,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town10HD_Opt_R1_sp7_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town10HD_Opt,Town10HD_Opt_R1_sp7,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,77.37,73.04,60.01,1,0,13,5.485,1.0193,5.928,58.908,,0.8214,0.8214,50.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 169, 'alternative': 111}",True,3080,5.678,6.286,36.42,48.967,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town10HD_Opt_R1_sp7_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town10HD_Opt,Town10HD_Opt_R1_sp7,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,75.69,71.21,56.77,1,0,25,5.364,0.9692,6.261,71.757,,0.7964,0.7964,57.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 263, 'alternative': 17}",True,3080,5.636,6.128,34.892,43.41,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town10HD_Opt_R1_sp7_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town10HD_Opt,Town10HD_Opt_R1_sp7,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,74.28,69.76,55.61,1,0,17,5.264,0.952,6.915,108.979,,0.8036,0.8036,55.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.624,6.032,36.682,39.689,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town10HD_Opt_R2_sp13_C01_UrbanRoute_Clear_C0_BasicAgent,Town10HD_Opt,Town10HD_Opt_R2_sp13,C01_UrbanRoute,Clear,C0_BasicAgent,completed,280.0,14.0,71.36,69.3,68.26,1,0,1,5.061,0.7597,8.299,57.714,,,,0.0,0,,{},{},False,0,,,0.553,0.689,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town10HD_Opt_R2_sp13_C01_UrbanRoute_Clear_C1_BehaviorAgent,Town10HD_Opt,Town10HD_Opt_R2_sp13,C01_UrbanRoute,Clear,C1_BehaviorAgent,completed,280.0,14.0,18.08,14.31,14.31,0,0,0,1.241,0.4249,0.448,58.016,,,,0.0,0,,{},{},False,0,,,0.123,1.041,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town10HD_Opt_R2_sp13_C01_UrbanRoute_Clear_C3_Classical_NMPC,Town10HD_Opt,Town10HD_Opt_R2_sp13,C01_UrbanRoute,Clear,C3_Classical_NMPC,completed,280.0,14.0,78.58,80.78,76.04,1,0,4,5.571,1.5382,6.905,71.807,,0.8607,0.8607,39.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 141, 'alternative': 139}",True,3080,5.707,6.609,37.89,46.915,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town10HD_Opt_R2_sp13_C01_UrbanRoute_Clear_C6_Dual_Heuristic,Town10HD_Opt,Town10HD_Opt_R2_sp13,C01_UrbanRoute,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.69,69.56,66.48,1,0,3,5.006,1.2255,8.807,131.353,,0.7786,0.7786,62.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 238, 'alternative': 42}",True,3080,5.623,6.291,34.326,42.202,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town10HD_Opt_R2_sp13_C01_UrbanRoute_Clear_C8_tauDRIVE_Full,Town10HD_Opt,Town10HD_Opt_R2_sp13,C01_UrbanRoute,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,69.52,67.82,64.81,1,0,3,4.923,1.1597,7.884,125.597,,0.75,0.75,70.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 264, 'alternative': 13, 'original': 3}",True,3080,5.684,6.075,36.505,39.122,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town06_R0_sp1_C24_UnseenTown_Clear_C0_BasicAgent,Town06,Town06_R0_sp1,C24_UnseenTown,Clear,C0_BasicAgent,completed,257.0,12.85,91.51,94.96,94.96,1,0,0,7.107,0.5874,0.273,50.619,,,,0.0,0,,{},{},False,0,,,0.482,0.571,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town06_R0_sp1_C24_UnseenTown_Clear_C1_BehaviorAgent,Town06,Town06_R0_sp1,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,273.0,13.65,91.84,95.29,95.29,1,0,0,6.719,0.5903,0.25,48.082,,,,0.0,0,,{},{},False,0,,,1.03,1.213,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town06_R0_sp1_C24_UnseenTown_Clear_C3_Classical_NMPC,Town06,Town06_R0_sp1,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,70.71,73.23,73.23,1,0,0,5.035,0.5876,5.967,117.945,,0.7893,0.7893,59.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 71, 'alternative': 209}",True,3080,5.653,6.48,44.724,50.654,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town06_R0_sp1_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town06,Town06_R0_sp1,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,75.84,78.57,78.57,1,0,0,5.402,0.5813,6.169,92.702,,0.8143,0.8143,52.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 221, 'alternative': 59}",True,3080,5.644,6.015,34.405,45.249,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town06_R0_sp1_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town06,Town06_R0_sp1,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.15,75.77,75.77,1,0,0,5.209,0.5857,6.412,90.18,,0.7964,0.7964,57.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.587,6.101,36.643,40.293,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town06_R1_sp19_C24_UnseenTown_Clear_C0_BasicAgent,Town06,Town06_R1_sp19,C24_UnseenTown,Clear,C0_BasicAgent,completed,257.0,12.85,91.5,94.94,94.94,1,0,0,7.106,0.6081,0.054,49.46,,,,0.0,0,,{},{},False,0,,,0.554,0.656,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town06_R1_sp19_C24_UnseenTown_Clear_C1_BehaviorAgent,Town06,Town06_R1_sp19,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,229.0,11.45,91.79,95.25,95.25,1,0,0,8.011,0.6079,0.054,47.892,,,,0.0,0,,{},{},False,0,,,1.112,1.491,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town06_R1_sp19_C24_UnseenTown_Clear_C3_Classical_NMPC,Town06,Town06_R1_sp19,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,76.26,79.01,79.01,1,0,0,5.432,0.6115,5.829,77.743,,0.8286,0.8286,48.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 49, 'alternative': 231}",True,3080,5.223,5.724,41.443,45.184,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town06_R1_sp19_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town06,Town06_R1_sp19,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,73.81,76.46,76.46,1,0,0,5.258,0.6137,6.451,111.158,,0.7893,0.7893,59.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 231, 'alternative': 49}",True,3080,5.153,5.656,31.455,43.561,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town06_R1_sp19_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town06,Town06_R1_sp19,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.71,76.36,76.36,1,0,0,5.249,0.6204,6.279,92.603,,0.7786,0.7786,62.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.047,5.597,32.806,36.493,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town06_R2_sp37_C24_UnseenTown_Clear_C0_BasicAgent,Town06,Town06_R2_sp37,C24_UnseenTown,Clear,C0_BasicAgent,completed,257.0,12.85,91.49,94.95,94.95,1,0,0,7.106,0.5909,0.02,50.952,,,,0.0,0,,{},{},False,0,,,0.476,0.581,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town06_R2_sp37_C24_UnseenTown_Clear_C1_BehaviorAgent,Town06,Town06_R2_sp37,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,280.0,14.0,91.54,94.99,94.99,1,0,0,6.524,0.5893,0.02,47.706,,,,0.0,0,,{},{},False,0,,,1.057,1.187,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town06_R2_sp37_C24_UnseenTown_Clear_C3_Classical_NMPC,Town06,Town06_R2_sp37,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,79.82,82.72,82.72,1,0,0,5.687,0.5923,6.158,22.686,,0.8714,0.8714,36.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 38, 'alternative': 242}",True,3080,5.168,6.044,41.2,48.123,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town06_R2_sp37_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town06,Town06_R2_sp37,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,72.73,75.35,75.35,1,0,0,5.18,0.5898,5.526,93.351,,0.7464,0.7464,71.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 226, 'alternative': 54}",True,3080,5.173,5.673,31.857,43.565,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town06_R2_sp37_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town06,Town06_R2_sp37,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.37,76.01,76.01,1,0,0,5.225,0.5927,6.209,82.225,,0.7786,0.7786,62.0,0,1.0,{'SUPPORTED': 280},{'corrected': 280},True,3080,5.182,5.76,34.034,38.491,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town04_R0_sp1_C04_LeadBrake_15m_C3_Classical_NMPC,Town04,Town04_R0_sp1,C04_LeadBrake_15m,Clear,C3_Classical_NMPC,completed,180.0,9.0,5.72,5.94,5.94,1,0,0,0.6,0.5007,2.972,62.18,9.128,0.8333,0.8333,30.0,0,1.0,{'CONTRADICTED': 180},"{'alternative': 23, 'independent_brake': 130, 'corrected': 27}",True,1980,5.23,5.861,53.646,65.024,,1,0,0,freezing_standstill,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_15m_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C04_LeadBrake_15m,Clear,C6_Dual_Heuristic,completed,180.0,9.0,5.32,5.55,5.55,1,0,0,0.557,0.5907,4.921,61.421,9.554,0.8611,0.8611,25.0,0,1.0,{'CONTRADICTED': 180},"{'alternative': 23, 'independent_brake': 126, 'corrected': 31}",True,1980,5.188,5.791,54.271,62.936,,1,0,0,freezing_standstill,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_15m_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C04_LeadBrake_15m,Clear,C8_tauDRIVE_Full,completed,180.0,9.0,5.02,5.17,5.17,1,0,0,0.521,0.5951,2.025,31.686,9.829,0.8056,0.8056,35.0,0,1.0,{'CONTRADICTED': 180},"{'corrected': 44, 'original': 11, 'independent_brake': 125}",True,1980,5.336,6.012,62.165,65.688,,1,0,0,freezing_standstill,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_25m_C3_Classical_NMPC,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C3_Classical_NMPC,completed,180.0,9.0,15.62,16.86,16.86,1,0,0,1.7,0.5033,4.83,58.168,9.234,0.7111,0.7111,52.0,0,1.0,{'CONTRADICTED': 180},"{'corrected': 25, 'alternative': 50, 'independent_brake': 105}",True,1980,5.202,5.676,53.46,64.196,,1,0,0,yield_recovery_stall,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_25m_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C6_Dual_Heuristic,completed,180.0,9.0,15.54,16.71,16.71,1,0,0,1.69,0.5178,5.032,67.721,9.317,0.7611,0.7611,43.0,0,1.0,{'CONTRADICTED': 180},"{'corrected': 63, 'alternative': 24, 'independent_brake': 93}",True,1980,5.264,5.793,52.752,62.635,,1,0,0,yield_recovery_stall,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C04_LeadBrake_25m_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C8_tauDRIVE_Full,completed,180.0,9.0,15.23,16.39,16.39,1,0,0,1.656,0.5565,6.078,47.827,9.632,0.6389,0.6389,65.0,0,1.0,{'CONTRADICTED': 180},"{'corrected': 75, 'original': 20, 'independent_brake': 85}",True,1980,5.305,5.846,49.92,64.169,,1,0,0,yield_recovery_stall,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C05_SuddenCutIn_C3_Classical_NMPC,Town04,Town04_R0_sp1,C05_SuddenCutIn,Clear,C3_Classical_NMPC,completed,180.0,9.0,39.82,43.41,43.41,0,0,0,4.399,0.6583,5.715,122.92,0.596,0.6944,0.6944,55.0,0,1.0,{'SUPPORTED': 180},"{'corrected': 39, 'alternative': 136, 'independent_brake': 5}",True,1980,5.373,5.75,53.927,61.87,,1,0,1,none,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C05_SuddenCutIn_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C05_SuddenCutIn,Clear,C6_Dual_Heuristic,completed,180.0,9.0,24.31,26.4,26.4,0,0,0,2.667,0.7115,6.242,101.238,0.524,0.7222,0.7222,50.0,0,1.0,{'SUPPORTED': 180},"{'corrected': 75, 'alternative': 25, 'independent_brake': 80}",True,1980,5.253,5.847,44.108,55.474,,1,0,0,yield_recovery_stall,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C05_SuddenCutIn_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C05_SuddenCutIn,Clear,C8_tauDRIVE_Full,completed,180.0,9.0,23.94,26.01,26.01,0,0,0,2.625,0.6079,5.775,98.495,0.395,0.7444,0.7444,46.0,0,1.0,{'SUPPORTED': 180},"{'corrected': 90, 'original': 9, 'independent_brake': 81}",True,1980,5.257,5.784,44.878,51.32,,1,0,0,yield_recovery_stall,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C07_VisiblePed_C3_Classical_NMPC,Town04,Town04_R0_sp1,C07_VisiblePed,Clear,C3_Classical_NMPC,completed,160.0,8.0,23.41,25.4,25.4,1,0,0,2.898,0.6482,6.25,73.253,3.856,0.6062,0.6062,63.0,0,1.0,"{'CONTRADICTED': 122, 'SUPPORTED': 38}","{'corrected': 90, 'alternative': 70}",True,1760,4.994,5.749,43.509,58.242,,1,0,0,yield_recovery_stall,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C07_VisiblePed_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C07_VisiblePed,Clear,C6_Dual_Heuristic,completed,160.0,8.0,21.84,23.67,23.67,1,0,0,2.701,0.6396,4.973,46.104,4.35,0.5563,0.5563,71.0,0,1.0,"{'CONTRADICTED': 123, 'SUPPORTED': 37}","{'corrected': 127, 'alternative': 33}",True,1760,4.857,5.822,42.471,54.346,,1,0,0,yield_recovery_stall,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C07_VisiblePed_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C07_VisiblePed,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,20.32,21.99,21.99,1,0,0,2.512,0.6169,5.326,51.636,5.081,0.5,0.5,80.0,0,1.0,"{'CONTRADICTED': 123, 'SUPPORTED': 37}",{'corrected': 160},True,1760,4.864,5.802,44.237,46.847,,1,0,0,yield_recovery_stall,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C08_OccludedPed_C3_Classical_NMPC,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C3_Classical_NMPC,completed,160.0,8.0,10.99,11.77,11.77,1,0,0,1.333,0.6466,6.387,80.367,11.819,0.7625,0.7625,38.0,0,1.0,"{'UNKNOWN': 42, 'CONTRADICTED': 118}","{'alternative': 56, 'independent_brake': 93, 'corrected': 11}",True,1760,5.09,5.883,60.855,68.749,,1,0,0,yield_recovery_stall,C3,False,,,,,,,,,,,True,False
Town04_R0_sp1_C08_OccludedPed_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C6_Dual_Heuristic,completed,160.0,8.0,11.17,11.97,11.97,1,0,0,1.355,0.6005,4.427,68.098,11.807,0.7188,0.7188,45.0,0,1.0,"{'UNKNOWN': 42, 'CONTRADICTED': 118}","{'corrected': 78, 'alternative': 18, 'independent_brake': 64}",True,1760,5.046,5.661,54.252,70.766,,1,0,0,yield_recovery_stall,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C08_OccludedPed_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C8_tauDRIVE_Full,completed,160.0,8.0,16.01,17.3,17.3,1,0,0,1.959,0.6442,3.073,39.159,8.209,0.6438,0.6438,57.0,0,1.0,"{'UNKNOWN': 36, 'CONTRADICTED': 92, 'SUPPORTED': 32}","{'corrected': 93, 'independent_brake': 28, 'original': 33, 'alternative': 6}",True,1760,4.999,6.349,53.428,64.548,"[{'step': 20, 't_s': 1.0, 'image': '/home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_g17_frames/C8_tauDRIVE_Full_step020.png', 'ego_x': 222.863, 'ego_y': -367.628, 'ego_yaw_rad': -0.0046, 'ego_speed_mps': 1.226, 'm06_status': 'UNKNOWN', 'm13_source': 'corrected', 'm22_source': 'primary_acados', 'm05_class': 'LEAD_CLOSE', 'throttle': 0.771, 'brake': 0.0, 'actors': [{'id': 'van_0', 'kind': 'van', 'x': 242.8014373779297, 'y': -365.1998291015625, 'vx': 0.0, 'vy': 0.0, 'visible': True, 'age_ms': 20.0}, {'id': 'pedestrian_1', 'kind': 'pedestrian', 'x': 247.30345153808594, 'y': -364.8230285644531, 'vx': 0.0, 'vy': 0.0, 'visible': False, 'age_ms': 20.0}]}, {'step': 42, 't_s': 2.1, 'image': '/home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_g17_frames/C8_tauDRIVE_Full_step042.png', 'ego_x': 225.681, 'ego_y': -367.598, 'ego_yaw_rad': 0.0118, 'ego_speed_mps': 3.738, 'm06_status': 'CONTRADICTED', 'm13_source': 'corrected', 'm22_source': 'primary_acados', 'm05_class': 'LEAD_CLOSE', 'throttle': 0.554, 'brake': 0.0, 'actors': [{'id': 'van_0', 'kind': 'van', 'x': 242.8014373779297, 'y': -365.1998291015625, 'vx': 0.0, 'vy': 0.0, 'visible': True, 'age_ms': 20.0}, {'id': 'pedestrian_1', 'kind': 'pedestrian', 'x': 247.2997589111328, 'y': -365.54803466796875, 'vx': -0.007031249813735485, 'vy': -1.350000023841858, 'visible': True, 'age_ms': 20.0}]}, {'step': 65, 't_s': 3.25, 'image': '/home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_g17_frames/C8_tauDRIVE_Full_step065.png', 'ego_x': 229.75, 'ego_y': -367.406, 'ego_yaw_rad': 0.0305, 'ego_speed_mps': 2.678, 'm06_status': 'CONTRADICTED', 'm13_source': 'original', 'm22_source': 'primary_acados', 'm05_class': 'LEAD_CLOSE', 'throttle': 0.0, 'brake': 0.102, 'actors': [{'id': 'van_0', 'kind': 'van', 'x': 242.8014373779297, 'y': -365.1998291015625, 'vx': 0.0, 'vy': 0.0, 'visible': True, 'age_ms': 20.0}, {'id': 'pedestrian_1', 'kind': 'pedestrian', 'x': 247.2916717529297, 'y': -367.10052490234375, 'vx': -0.007031249813735485, 'vy': -1.350000023841858, 'visible': True, 'age_ms': 20.0}]}, {'step': 95, 't_s': 4.75, 'image': '/home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_g17_frames/C8_tauDRIVE_Full_step095.png', 'ego_x': 231.944, 'ego_y': -367.405, 'ego_yaw_rad': -0.003, 'ego_speed_mps': 1.086, 'm06_status': 'CONTRADICTED', 'm13_source': 'corrected', 'm22_source': 'primary_acados', 'm05_class': 'CLEAR_FLOWING', 'throttle': 0.333, 'brake': 0.0, 'actors': [{'id': 'van_0', 'kind': 'van', 'x': 242.8014373779297, 'y': -365.1998291015625, 'vx': 0.0, 'vy': 0.0, 'visible': True, 'age_ms': 20.0}, {'id': 'pedestrian_1', 'kind': 'pedestrian', 'x': 247.2811279296875, 'y': -369.12554931640625, 'vx': -0.007031249813735485, 'vy': -1.350000023841858, 'visible': True, 'age_ms': 20.0}]}]",1,0,0,yield_recovery_stall,C8,False,,,,,,,,,,,True,False
Town04_R0_sp1_C10_IrrelevantLight_C0_BasicAgent,Town04,Town04_R0_sp1,C10_IrrelevantLight,Clear,C0_BasicAgent,completed,160.0,8.0,51.88,56.69,56.69,0,0,0,6.465,0.6338,3.031,50.279,,,,0.0,0,,{},{},False,0,,,0.535,0.592,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C10_IrrelevantLight_C1_BehaviorAgent,Town04,Town04_R0_sp1,C10_IrrelevantLight,Clear,C1_BehaviorAgent,completed,160.0,8.0,47.49,51.82,51.82,0,0,0,5.913,0.632,2.883,49.296,,,,0.0,0,,{},{},False,0,,,1.22,1.324,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C19_LowGrip_C0_BasicAgent,Town04,Town04_R0_sp1,C19_LowGrip,HeavyRain,C0_BasicAgent,completed,200.0,10.0,68.18,74.8,74.8,1,0,0,6.802,0.6197,3.187,51.117,,,,0.0,0,,{},{},False,0,,,0.55,0.659,,1,0,1,none,C0,False,,,,,,,,,,,True,False
Town04_R0_sp1_C19_LowGrip_C1_BehaviorAgent,Town04,Town04_R0_sp1,C19_LowGrip,HeavyRain,C1_BehaviorAgent,completed,174.0,8.7,86.27,95.06,95.06,1,0,0,9.912,0.6388,4.722,41.605,,,,0.0,0,,{},{},False,0,,,1.41,1.508,,1,0,1,none,C1,False,,,,,,,,,,,True,False
Town04_R0_sp1_C19_LowGrip_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C19_LowGrip,HeavyRain,C6_Dual_Heuristic,completed,200.0,10.0,50.85,55.6,55.6,0,0,0,5.067,0.6713,6.996,97.648,,0.8,0.8,40.0,0,1.0,{'SUPPORTED': 200},"{'corrected': 180, 'alternative': 20}",True,2200,5.064,5.648,31.527,41.794,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,True,False
Town04_R0_sp1_C17_CameraDropout_C3_Classical_NMPC,Town04,Town04_R0_sp1,C17_CameraDropout,Clear,C3_Classical_NMPC,completed,160.0,8.0,36.89,40.18,40.18,0,0,0,4.583,0.659,6.554,110.469,,0.7625,0.7625,38.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 37, 'alternative': 123}",True,1730,5.053,6.241,40.306,44.337,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_30ms_C3_Classical_NMPC,Town04,Town04_R0_sp1,C21_LateSolve_30ms,Clear,C3_Classical_NMPC,completed,160.0,8.0,38.01,41.4,41.4,0,0,0,4.728,0.6599,5.64,110.188,,0.7375,0.7375,42.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 37, 'alternative': 123}",True,1760,5.04,5.524,39.887,44.373,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_60ms_C3_Classical_NMPC,Town04,Town04_R0_sp1,C21_LateSolve_60ms,Clear,C3_Classical_NMPC,completed,160.0,8.0,42.76,46.65,46.65,0,0,0,5.321,0.6672,5.613,25.648,,0.5375,0.5375,74.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 39, 'alternative': 121}",True,1760,5.053,5.789,40.297,48.213,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_100ms_C3_Classical_NMPC,Town04,Town04_R0_sp1,C21_LateSolve_100ms,Clear,C3_Classical_NMPC,completed,160.0,8.0,43.06,46.99,46.99,0,0,0,5.359,0.6678,6.044,28.115,,0.5375,0.5375,74.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 37, 'alternative': 123}",True,1760,5.134,5.648,41.192,45.294,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C22_WrongGen_C3_Classical_NMPC,Town04,Town04_R0_sp1,C22_WrongGen,Clear,C3_Classical_NMPC,completed,160.0,8.0,42.48,46.35,46.35,0,0,0,5.286,0.6677,5.709,27.776,,0.8125,0.6625,54.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 37, 'alternative': 123}",True,1760,5.204,5.575,41.253,45.714,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropFlow_C3_Classical_NMPC,Town04,Town04_R0_sp1,C23_DropFlow,Clear,C3_Classical_NMPC,completed,160.0,8.0,39.51,43.05,43.05,0,0,0,4.914,0.6609,6.657,47.254,,0.775,0.775,36.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 37, 'alternative': 121, 'independent_brake': 2}",True,1760,5.126,5.566,32.776,43.77,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropDiffusion_C3_Classical_NMPC,Town04,Town04_R0_sp1,C23_DropDiffusion,Clear,C3_Classical_NMPC,completed,160.0,8.0,36.81,40.04,40.04,0,0,0,4.578,0.6601,5.878,90.285,,0.7063,0.7063,47.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 40, 'alternative': 120}",True,1760,4.962,5.537,35.875,43.967,,1,0,0,incomplete_route_timeout,C3,False,,,,,,,,,,,False,False
Town04_R0_sp1_C17_CameraDropout_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C17_CameraDropout,Clear,C6_Dual_Heuristic,completed,160.0,8.0,36.25,39.46,39.46,0,0,0,4.502,0.6585,6.619,109.35,,0.7312,0.7312,43.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 150, 'alternative': 10}",True,1730,4.992,5.831,30.628,41.464,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_30ms_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C21_LateSolve_30ms,Clear,C6_Dual_Heuristic,completed,160.0,8.0,36.44,39.67,39.67,0,0,0,4.527,0.6609,6.477,98.999,,0.7812,0.7812,35.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 154, 'alternative': 6}",True,1760,4.97,5.474,30.749,38.937,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_60ms_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C21_LateSolve_60ms,Clear,C6_Dual_Heuristic,completed,160.0,8.0,40.42,44.07,44.07,0,0,0,5.029,0.6628,5.75,90.577,,0.475,0.475,84.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 145, 'alternative': 15}",True,1760,4.883,5.771,30.951,39.207,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C21_LateSolve_100ms_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C21_LateSolve_100ms,Clear,C6_Dual_Heuristic,completed,160.0,8.0,42.98,46.9,46.9,0,0,0,5.349,0.6711,5.823,28.115,,0.5375,0.5375,74.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 129, 'alternative': 31}",True,1760,4.973,5.498,31.205,42.292,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C22_WrongGen_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C22_WrongGen,Clear,C6_Dual_Heuristic,completed,160.0,8.0,39.2,42.7,42.7,0,0,0,4.876,0.6569,5.316,90.586,,0.7188,0.5687,69.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 143, 'alternative': 17}",True,1760,4.974,5.56,31.048,40.947,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropFlow_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C23_DropFlow,Clear,C6_Dual_Heuristic,completed,160.0,8.0,37.76,41.13,41.13,0,0,0,4.697,0.657,6.913,71.0,,0.7438,0.7438,41.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 139, 'alternative': 19, 'independent_brake': 2}",True,1760,5.014,5.495,30.069,36.786,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town04_R0_sp1_C23_DropDiffusion_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C23_DropDiffusion,Clear,C6_Dual_Heuristic,completed,160.0,8.0,36.65,39.91,39.91,0,0,0,4.555,0.6682,6.196,95.17,,0.7562,0.7562,39.0,0,1.0,{'SUPPORTED': 160},"{'corrected': 138, 'alternative': 22}",True,1760,4.995,5.56,30.701,39.083,,1,0,0,incomplete_route_timeout,C6,False,,,,,,,,,,,False,False
Town07_R0_sp1_C24_UnseenTown_Clear_C0_BasicAgent,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C0_BasicAgent,completed,258.0,12.9,91.87,94.33,91.52,1,0,2,7.1,0.9179,12.745,50.187,,,,0.0,0,,{},{},False,0,,,0.492,0.783,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town07_R0_sp1_C24_UnseenTown_Clear_C1_BehaviorAgent,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,280.0,14.0,90.09,92.01,89.27,1,0,2,6.413,0.8931,11.738,48.237,,,,0.0,0,,{},{},False,0,,,0.99,1.19,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town07_R0_sp1_C24_UnseenTown_Clear_C3_Classical_NMPC,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,78.68,79.72,76.18,1,0,3,5.595,0.9359,6.718,24.735,,0.8571,0.8571,40.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 91, 'alternative': 189}",True,3080,5.29,5.587,41.1,44.548,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town07_R0_sp1_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,72.54,74.26,70.97,1,0,3,5.154,0.7041,7.171,89.609,,0.7714,0.7714,64.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 266, 'alternative': 14}",True,3080,5.201,5.738,31.849,39.606,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town07_R0_sp1_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,75.11,76.39,74.11,1,0,2,5.34,0.7635,6.593,74.486,,0.8321,0.8321,47.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 261, 'original': 1, 'alternative': 18}",True,3080,5.366,5.952,35.223,43.298,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town07_R1_sp5_C24_UnseenTown_Clear_C0_BasicAgent,Town07,Town07_R1_sp5,C24_UnseenTown,Clear,C0_BasicAgent,completed,280.0,14.0,57.77,62.27,58.61,1,0,4,4.106,0.8351,13.798,47.477,,,,0.0,0,,{},{},False,0,,,0.438,0.536,,1,0,1,none,C0,False,,,,,,,,,,,True,True
Town07_R1_sp5_C24_UnseenTown_Clear_C1_BehaviorAgent,Town07,Town07_R1_sp5,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,280.0,14.0,64.8,69.07,66.01,1,0,3,4.609,0.8403,11.685,50.075,,,,0.0,0,,{},{},False,0,,,0.969,1.249,,1,0,1,none,C1,False,,,,,,,,,,,True,True
Town07_R1_sp5_C24_UnseenTown_Clear_C3_Classical_NMPC,Town07,Town07_R1_sp5,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,74.97,79.0,2.25,0,5,6,5.343,1.148,23.412,89.544,,0.7107,0.7107,81.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 130, 'alternative': 150}",True,3080,5.278,5.796,38.803,47.352,,0,0,0,collision,C3,False,,,,,,,,,,,True,True
Town07_R1_sp5_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town07,Town07_R1_sp5,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,70.66,74.92,63.45,1,0,11,5.037,1.0844,8.978,109.252,,0.7286,0.7286,76.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 246, 'alternative': 34}",True,3080,5.219,5.793,32.156,42.961,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town07_R1_sp5_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town07,Town07_R1_sp5,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,72.14,76.53,67.82,1,0,8,5.142,1.0867,9.352,107.363,,0.6929,0.6929,86.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 205, 'alternative': 58, 'original': 17}",True,3080,5.179,5.69,34.37,42.379,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town07_R2_sp13_C24_UnseenTown_Clear_C0_BasicAgent,Town07,Town07_R2_sp13,C24_UnseenTown,Clear,C0_BasicAgent,completed,280.0,14.0,35.19,34.74,34.74,0,0,0,2.484,0.3953,0.988,47.52,,,,0.0,0,,{},{},False,0,,,0.447,0.601,,1,0,0,incomplete_route_timeout,C0,False,,,,,,,,,,,True,True
Town07_R2_sp13_C24_UnseenTown_Clear_C1_BehaviorAgent,Town07,Town07_R2_sp13,C24_UnseenTown,Clear,C1_BehaviorAgent,completed,280.0,14.0,39.26,37.55,37.55,0,0,0,2.774,0.4229,0.99,47.52,,,,0.0,0,,{},{},False,0,,,0.139,1.451,,1,0,0,incomplete_route_timeout,C1,False,,,,,,,,,,,True,True
Town07_R2_sp13_C24_UnseenTown_Clear_C3_Classical_NMPC,Town07,Town07_R2_sp13,C24_UnseenTown,Clear,C3_Classical_NMPC,completed,280.0,14.0,72.26,72.89,69.66,1,0,3,5.148,1.0112,7.717,89.752,,0.7357,0.7357,74.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 121, 'alternative': 159}",True,3080,5.319,5.778,39.942,44.795,,1,0,1,none,C3,False,,,,,,,,,,,True,True
Town07_R2_sp13_C24_UnseenTown_Clear_C6_Dual_Heuristic,Town07,Town07_R2_sp13,C24_UnseenTown,Clear,C6_Dual_Heuristic,completed,280.0,14.0,71.92,72.65,68.39,1,0,4,5.122,1.005,7.22,116.875,,0.6536,0.6536,97.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 213, 'alternative': 67}",True,3080,5.125,5.685,31.947,41.999,,1,0,1,none,C6,False,,,,,,,,,,,True,True
Town07_R2_sp13_C24_UnseenTown_Clear_C8_tauDRIVE_Full,Town07,Town07_R2_sp13,C24_UnseenTown,Clear,C8_tauDRIVE_Full,completed,280.0,14.0,73.06,74.03,70.75,1,0,3,5.201,0.9803,9.27,114.09,,0.7036,0.7036,83.0,0,1.0,{'SUPPORTED': 280},"{'corrected': 239, 'alternative': 33, 'original': 8}",True,3080,5.218,5.613,33.946,38.96,,1,0,1,none,C8,False,,,,,,,,,,,True,True
Town04_R0_sp1_C06_LeadLaneChangeReveal_C0_BasicAgent,Town04,Town04_R0_sp1,C06_LeadLaneChangeReveal,Clear,C0_BasicAgent,completed,,9.0,18.67,20.2,20.2,False,0,0,2.039,0.633,0.297,131.219,6.56,,,,0,,,,False,0,,,0.6,0.821,,1,0,0,yield_recovery_stall,C0,False,180.0,1.0,18.67,6.651,0.297,131.219,,,0.0,,True,False
Town04_R0_sp1_C06_LeadLaneChangeReveal_C1_BehaviorAgent,Town04,Town04_R0_sp1,C06_LeadLaneChangeReveal,Clear,C1_BehaviorAgent,completed,,9.0,14.99,16.16,16.16,False,0,0,1.631,0.702,0.297,62.134,6.74,,,,0,,,,False,0,,,0.817,1.289,,1,0,0,yield_recovery_stall,C1,False,180.0,1.0,14.99,7.522,0.297,62.134,,,0.0,,True,False
Town04_R0_sp1_C06_LeadLaneChangeReveal_C3_Classical_NMPC,Town04,Town04_R0_sp1,C06_LeadLaneChangeReveal,Clear,C3_Classical_NMPC,completed,,9.0,18.87,20.4,20.4,False,0,0,2.063,0.641,5.132,13.809,6.51,0.7167,0.7167,,0,1.0,{'CONTRADICTED': 180},"{'alternative': 42, 'corrected': 138}",True,1980,5.292,6.657,52.581,66.224,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,18.87,5.18,5.132,13.809,,,0.0,0.2833,True,False
Town04_R0_sp1_C06_LeadLaneChangeReveal_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C06_LeadLaneChangeReveal,Clear,C6_Dual_Heuristic,completed,,9.0,17.52,18.93,18.93,False,0,0,1.912,0.637,4.96,50.45,7.83,0.6278,0.6278,,0,1.0,{'CONTRADICTED': 180},"{'alternative': 33, 'corrected': 147}",True,1980,5.146,6.967,51.616,69.119,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,17.52,4.659,4.96,50.45,,,0.0,0.3722,True,False
Town04_R0_sp1_C06_LeadLaneChangeReveal_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C06_LeadLaneChangeReveal,Clear,C8_tauDRIVE_Full,completed,,9.0,16.24,17.44,17.44,False,0,0,1.771,0.721,4.981,46.171,9.17,0.7778,0.7778,,0,1.0,"{'CONTRADICTED': 174, 'SUPPORTED': 6}","{'corrected': 174, 'alternative': 6}",True,1980,5.258,7.663,54.574,73.654,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,16.24,5.049,4.981,46.171,,,0.0,0.2222,True,False
Town04_R0_sp1_C09_CyclistTurn_C0_BasicAgent,Town04,Town04_R0_sp1,C09_CyclistTurn,Clear,C0_BasicAgent,completed,,9.0,60.08,65.78,65.78,False,0,0,6.657,0.624,3.15,33.373,0.02,,,,0,,,,False,0,,,0.669,0.825,,1,0,0,incomplete_route_timeout,C0,False,180.0,1.0,60.08,8.573,3.15,33.373,,,0.0,,True,False
Town04_R0_sp1_C09_CyclistTurn_C1_BehaviorAgent,Town04,Town04_R0_sp1,C09_CyclistTurn,Clear,C1_BehaviorAgent,completed,,9.0,54.85,59.97,59.97,False,0,0,6.074,0.624,2.883,33.134,0.02,,,,0,,,,False,0,,,1.277,1.417,,1,0,0,incomplete_route_timeout,C1,False,180.0,1.0,54.85,7.803,2.883,33.134,,,0.0,,True,False
Town04_R0_sp1_C09_CyclistTurn_C3_Classical_NMPC,Town04,Town04_R0_sp1,C09_CyclistTurn,Clear,C3_Classical_NMPC,completed,,9.0,11.69,12.52,12.52,False,0,0,1.264,0.487,4.151,61.471,7.67,0.7056,0.7056,,0,1.0,"{'SUPPORTED': 84, 'CONTRADICTED': 96}","{'alternative': 65, 'independent_brake': 115}",True,1980,5.178,7.128,55.701,74.64,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,11.69,5.012,4.151,61.471,,,0.0,0.2944,True,False
Town04_R0_sp1_C09_CyclistTurn_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C09_CyclistTurn,Clear,C6_Dual_Heuristic,completed,,9.0,10.62,11.34,11.34,False,0,0,1.144,0.837,4.058,46.701,8.65,0.7167,0.7167,,0,1.0,"{'SUPPORTED': 65, 'CONTRADICTED': 115}","{'corrected': 52, 'alternative': 18, 'independent_brake': 110}",True,1980,5.375,6.684,57.311,68.466,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,10.62,4.867,4.058,46.701,,,0.0,0.2833,True,False
Town04_R0_sp1_C09_CyclistTurn_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C09_CyclistTurn,Clear,C8_tauDRIVE_Full,completed,,9.0,10.24,10.96,10.96,False,0,0,1.101,0.683,4.603,46.773,9.24,0.7444,0.7444,,0,1.0,"{'SUPPORTED': 48, 'CONTRADICTED': 132}","{'alternative': 25, 'corrected': 28, 'original': 42, 'independent_brake': 85}",True,1980,5.579,7.285,64.169,74.823,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,10.24,4.873,4.603,46.773,,,0.0,0.2556,True,False
Town04_R0_sp1_C11_SignalTransition_C0_BasicAgent,Town04,Town04_R0_sp1,C11_SignalTransition,Clear,C0_BasicAgent,completed,,9.0,25.67,27.86,27.86,False,0,0,2.836,0.568,1.632,52.86,,,,,0,,,,False,0,,,0.675,0.786,,1,0,0,signal_hold_timeout,C0,False,180.0,1.0,25.67,8.551,1.632,52.86,,,0.0,,True,False
Town04_R0_sp1_C11_SignalTransition_C1_BehaviorAgent,Town04,Town04_R0_sp1,C11_SignalTransition,Clear,C1_BehaviorAgent,completed,,9.0,24.09,26.13,26.13,False,0,0,2.657,0.748,0.388,52.087,,,,,0,,,,False,0,,,1.37,1.951,,1,0,0,yield_recovery_stall,C1,False,180.0,1.0,24.09,7.803,0.388,52.087,,,0.0,,True,False
Town04_R0_sp1_C11_SignalTransition_C3_Classical_NMPC,Town04,Town04_R0_sp1,C11_SignalTransition,Clear,C3_Classical_NMPC,completed,,9.0,20.06,21.69,21.69,False,0,0,2.206,0.719,4.62,44.08,,0.6667,0.6667,,0,1.0,"{'SUPPORTED': 100, 'CONTRADICTED': 80}","{'corrected': 79, 'alternative': 101}",True,1980,5.296,6.298,37.311,47.346,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,20.06,5.361,4.62,44.08,,,0.0,0.3333,True,False
Town04_R0_sp1_C11_SignalTransition_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C11_SignalTransition,Clear,C6_Dual_Heuristic,completed,,9.0,19.23,20.79,20.79,False,0,0,2.114,0.533,5.171,52.513,,0.6889,0.6889,,0,1.0,"{'SUPPORTED': 100, 'CONTRADICTED': 80}","{'corrected': 117, 'alternative': 63}",True,1980,5.306,6.338,36.152,44.467,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,19.23,5.512,5.171,52.513,,,0.0,0.3111,True,False
Town04_R0_sp1_C11_SignalTransition_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C11_SignalTransition,Clear,C8_tauDRIVE_Full,completed,,9.0,19.08,20.63,20.63,False,0,0,2.097,0.529,6.249,47.313,,0.6444,0.6444,,0,1.0,"{'SUPPORTED': 100, 'CONTRADICTED': 80}",{'corrected': 180},True,1980,5.36,6.151,37.434,43.261,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,19.08,5.33,6.249,47.313,,,0.0,0.3556,True,False
Town04_R0_sp1_C12_UnprotectedLeft_C0_BasicAgent,Town04,Town04_R0_sp1,C12_UnprotectedLeft,Clear,C0_BasicAgent,completed,,9.0,28.72,31.18,31.18,False,0,0,3.161,0.59,0.92,145.688,3.59,,,,0,,,,False,0,,,0.766,0.967,,1,0,0,incomplete_route_timeout,C0,False,180.0,1.0,28.72,8.573,0.92,145.688,,,0.0,,True,False
Town04_R0_sp1_C12_UnprotectedLeft_C1_BehaviorAgent,Town04,Town04_R0_sp1,C12_UnprotectedLeft,Clear,C1_BehaviorAgent,completed,,9.0,27.09,29.4,29.4,False,0,0,2.974,0.693,1.003,46.74,5.18,,,,0,,,,False,0,,,1.139,1.532,,1,0,0,incomplete_route_timeout,C1,False,180.0,1.0,27.09,7.803,1.003,46.74,,,0.0,,True,False
Town04_R0_sp1_C12_UnprotectedLeft_C3_Classical_NMPC,Town04,Town04_R0_sp1,C12_UnprotectedLeft,Clear,C3_Classical_NMPC,completed,,9.0,23.08,25.09,25.09,False,0,0,2.529,0.697,6.756,64.225,9.24,0.6667,0.6667,,0,1.0,"{'SUPPORTED': 65, 'CONTRADICTED': 115}","{'corrected': 40, 'alternative': 62, 'independent_brake': 78}",True,1980,5.243,6.016,54.895,64.886,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,23.08,6.661,6.756,64.225,,,0.0,0.3333,True,False
Town04_R0_sp1_C12_UnprotectedLeft_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C12_UnprotectedLeft,Clear,C6_Dual_Heuristic,completed,,9.0,22.88,24.84,24.84,False,0,0,2.505,0.723,6.875,70.879,9.43,0.65,0.65,,0,1.0,"{'SUPPORTED': 61, 'CONTRADICTED': 119}","{'corrected': 79, 'alternative': 28, 'independent_brake': 73}",True,1980,5.163,5.714,52.962,62.223,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,22.88,6.672,6.875,70.879,,,0.0,0.35,True,False
Town04_R0_sp1_C12_UnprotectedLeft_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C12_UnprotectedLeft,Clear,C8_tauDRIVE_Full,completed,,9.0,22.6,24.53,24.53,False,0,0,2.475,0.748,5.788,83.642,9.68,0.5889,0.5889,,0,1.0,"{'SUPPORTED': 40, 'CONTRADICTED': 140}","{'corrected': 106, 'independent_brake': 53, 'original': 21}",True,1980,5.317,6.306,50.415,70.392,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,22.6,5.292,5.788,83.642,,,0.0,0.4111,True,False
Town04_R0_sp1_C14_LaneNarrowing_C0_BasicAgent,Town04,Town04_R0_sp1,C14_LaneNarrowing,Clear,C0_BasicAgent,completed,,9.0,60.05,65.75,16.44,False,2,0,6.654,0.624,3.143,34.082,0.0,,,,0,,,,False,0,,,0.751,0.95,,0,0,0,collision,C0,False,180.0,0.25,60.05,8.573,3.143,34.082,,,0.0,,True,False
Town04_R0_sp1_C14_LaneNarrowing_C1_BehaviorAgent,Town04,Town04_R0_sp1,C14_LaneNarrowing,Clear,C1_BehaviorAgent,completed,,9.0,54.8,59.91,29.95,False,1,0,6.069,0.622,2.846,34.811,0.0,,,,0,,,,False,0,,,1.359,1.544,,0,0,0,collision,C1,False,180.0,0.5,54.8,7.803,2.846,34.811,,,0.0,,True,False
Town04_R0_sp1_C14_LaneNarrowing_C3_Classical_NMPC,Town04,Town04_R0_sp1,C14_LaneNarrowing,Clear,C3_Classical_NMPC,completed,,9.0,13.39,14.34,14.34,False,0,0,1.45,0.521,6.587,45.129,9.0,0.7111,0.7111,,0,1.0,"{'CONTRADICTED': 61, 'SUPPORTED': 119}","{'alternative': 69, 'independent_brake': 107, 'corrected': 4}",True,1980,5.495,6.242,62.872,72.851,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,13.39,5.293,6.587,45.129,,,0.0,0.2889,True,False
Town04_R0_sp1_C14_LaneNarrowing_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C14_LaneNarrowing,Clear,C6_Dual_Heuristic,completed,,9.0,13.17,14.17,14.17,False,0,0,1.425,0.594,5.377,80.572,9.16,0.7111,0.7111,,0,1.0,"{'CONTRADICTED': 175, 'SUPPORTED': 5}","{'corrected': 56, 'alternative': 23, 'independent_brake': 101}",True,1980,5.483,6.118,57.171,65.632,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,13.17,5.261,5.377,80.572,,,0.0,0.2889,True,False
Town04_R0_sp1_C14_LaneNarrowing_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C14_LaneNarrowing,Clear,C8_tauDRIVE_Full,completed,,9.0,12.35,13.25,13.25,False,0,0,1.336,0.727,5.44,47.004,9.98,0.7444,0.7444,,0,1.0,{'CONTRADICTED': 180},"{'corrected': 65, 'original': 20, 'independent_brake': 95}",True,1980,5.566,6.146,60.741,68.15,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,12.35,5.224,5.44,47.004,,,0.0,0.2556,True,False
Town04_R0_sp1_C15_FalsePositiveTrack_C0_BasicAgent,Town04,Town04_R0_sp1,C15_FalsePositiveTrack,Clear,C0_BasicAgent,completed,,9.0,60.08,65.78,65.78,False,0,0,6.657,0.624,3.15,33.373,,,,,0,,,,False,0,,,0.726,0.833,,1,0,1,none,C0,False,180.0,1.0,60.08,8.573,3.15,33.373,,,0.0,,True,False
Town04_R0_sp1_C15_FalsePositiveTrack_C1_BehaviorAgent,Town04,Town04_R0_sp1,C15_FalsePositiveTrack,Clear,C1_BehaviorAgent,completed,,9.0,54.85,59.97,59.97,False,0,0,6.074,0.624,2.883,33.134,,,,,0,,,,False,0,,,1.465,1.591,,1,0,1,none,C1,False,180.0,1.0,54.85,7.803,2.883,33.134,,,0.0,,True,False
Town04_R0_sp1_C15_FalsePositiveTrack_C3_Classical_NMPC,Town04,Town04_R0_sp1,C15_FalsePositiveTrack,Clear,C3_Classical_NMPC,completed,,9.0,39.99,43.61,43.61,False,0,0,4.418,0.664,6.876,76.275,,0.6833,0.6833,,0,1.0,"{'SUPPORTED': 175, 'CONTRADICTED': 5}","{'corrected': 55, 'alternative': 121, 'independent_brake': 4}",True,1980,5.452,5.982,45.017,51.035,,1,0,1,none,C3,False,180.0,1.0,39.99,7.464,6.876,76.275,,,0.0,0.3167,True,False
Town04_R0_sp1_C15_FalsePositiveTrack_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C15_FalsePositiveTrack,Clear,C6_Dual_Heuristic,completed,,9.0,39.18,42.7,42.7,False,0,0,4.329,0.662,7.344,36.382,,0.6944,0.6944,,0,1.0,"{'SUPPORTED': 175, 'CONTRADICTED': 5}","{'corrected': 166, 'independent_brake': 5, 'alternative': 9}",True,1980,5.297,5.855,32.829,45.918,,1,0,1,none,C6,False,180.0,1.0,39.18,7.447,7.344,36.382,,,0.0,0.3056,True,False
Town04_R0_sp1_C15_FalsePositiveTrack_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C15_FalsePositiveTrack,Clear,C8_tauDRIVE_Full,completed,,9.0,41.74,45.49,45.49,False,0,0,4.617,0.652,5.657,47.642,,0.75,0.75,,0,1.0,"{'SUPPORTED': 175, 'CONTRADICTED': 5}","{'corrected': 175, 'independent_brake': 5}",True,1980,5.508,6.002,37.48,42.193,,1,0,1,none,C8,False,180.0,1.0,41.74,7.572,5.657,47.642,,,0.0,0.25,True,False
Town04_R0_sp1_C16_MissedActorMask_C0_BasicAgent,Town04,Town04_R0_sp1,C16_MissedActorMask,Clear,C0_BasicAgent,completed,,9.0,18.9,20.46,20.46,False,0,0,2.076,0.699,0.297,148.955,5.28,,,,0,,,,False,0,,,0.799,1.003,,1,0,0,yield_recovery_stall,C0,False,180.0,1.0,18.9,8.573,0.297,148.955,,,0.0,,True,False
Town04_R0_sp1_C16_MissedActorMask_C1_BehaviorAgent,Town04,Town04_R0_sp1,C16_MissedActorMask,Clear,C1_BehaviorAgent,completed,,9.0,18.19,19.67,19.67,False,0,0,1.987,0.669,0.297,53.738,5.99,,,,0,,,,False,0,,,1.175,1.701,,1,0,0,yield_recovery_stall,C1,False,180.0,1.0,18.19,7.803,0.297,53.738,,,0.0,,True,False
Town04_R0_sp1_C16_MissedActorMask_C3_Classical_NMPC,Town04,Town04_R0_sp1,C16_MissedActorMask,Clear,C3_Classical_NMPC,completed,,9.0,14.97,16.13,16.13,False,0,0,1.628,0.647,4.901,52.203,9.23,0.7222,0.7222,,0,1.0,"{'CONTRADICTED': 175, 'SUPPORTED': 5}","{'corrected': 29, 'alternative': 46, 'independent_brake': 105}",True,1980,5.268,5.837,53.766,64.855,,1,0,0,yield_recovery_stall,C3,False,180.0,1.0,14.97,5.331,4.901,52.203,,,0.0,0.2778,True,False
Town04_R0_sp1_C16_MissedActorMask_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C16_MissedActorMask,Clear,C6_Dual_Heuristic,completed,,9.0,14.9,16.06,16.06,False,0,0,1.619,0.674,5.282,47.22,9.29,0.7667,0.7667,,0,1.0,"{'CONTRADICTED': 175, 'SUPPORTED': 5}","{'corrected': 55, 'alternative': 27, 'independent_brake': 98}",True,1980,5.249,6.025,53.324,62.616,,1,0,0,yield_recovery_stall,C6,False,180.0,1.0,14.9,5.293,5.282,47.22,,,0.0,0.2333,True,False
Town04_R0_sp1_C16_MissedActorMask_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C16_MissedActorMask,Clear,C8_tauDRIVE_Full,completed,,9.0,14.18,15.25,15.25,False,0,0,1.541,0.638,6.398,52.996,10.02,0.6944,0.6944,,0,1.0,"{'CONTRADICTED': 175, 'SUPPORTED': 5}","{'corrected': 73, 'original': 24, 'independent_brake': 83}",True,1980,5.338,6.269,53.718,67.408,,1,0,0,yield_recovery_stall,C8,False,180.0,1.0,14.18,5.238,6.398,52.996,,,0.0,0.3056,True,False
Town04_R0_sp1_C20_EgoLocalizationError_C0_BasicAgent,Town04,Town04_R0_sp1,C20_EgoLocalizationError,Clear,C0_BasicAgent,completed,,9.0,60.08,65.78,65.78,False,0,0,6.657,0.624,3.15,33.373,,,,,0,,,,False,0,,,0.608,0.702,,1,0,1,none,C0,False,180.0,1.0,60.08,8.573,3.15,33.373,,,0.0,,True,False
Town04_R0_sp1_C20_EgoLocalizationError_C1_BehaviorAgent,Town04,Town04_R0_sp1,C20_EgoLocalizationError,Clear,C1_BehaviorAgent,completed,,9.0,54.85,59.97,59.97,False,0,0,6.074,0.624,2.883,33.134,,,,,0,,,,False,0,,,1.358,1.525,,1,0,0,incomplete_route_timeout,C1,False,180.0,1.0,54.85,7.803,2.883,33.134,,,0.0,,True,False
Town04_R0_sp1_C20_EgoLocalizationError_C3_Classical_NMPC,Town04,Town04_R0_sp1,C20_EgoLocalizationError,Clear,C3_Classical_NMPC,completed,,9.0,42.02,45.73,45.73,False,0,0,4.648,0.638,5.471,38.494,,0.7278,0.7278,,0,1.0,{'SUPPORTED': 180},"{'corrected': 39, 'alternative': 141}",True,1980,5.546,6.059,44.818,50.437,,1,0,0,incomplete_route_timeout,C3,False,180.0,1.0,42.02,7.526,5.471,38.494,,,0.0,0.2722,True,False
Town04_R0_sp1_C20_EgoLocalizationError_C6_Dual_Heuristic,Town04,Town04_R0_sp1,C20_EgoLocalizationError,Clear,C6_Dual_Heuristic,completed,,9.0,41.86,45.56,45.56,False,0,0,4.628,0.649,6.619,54.521,,0.75,0.75,,0,1.0,{'SUPPORTED': 180},"{'corrected': 162, 'alternative': 18}",True,1980,5.447,5.915,34.218,44.192,,1,0,0,incomplete_route_timeout,C6,False,180.0,1.0,41.86,7.716,6.619,54.521,,,0.0,0.25,True,False
Town04_R0_sp1_C20_EgoLocalizationError_C8_tauDRIVE_Full,Town04,Town04_R0_sp1,C20_EgoLocalizationError,Clear,C8_tauDRIVE_Full,completed,,9.0,42.24,45.99,45.99,False,0,0,4.669,0.651,6.647,47.143,,0.7667,0.7667,,0,1.0,{'SUPPORTED': 180},"{'corrected': 178, 'original': 2}",True,1980,5.537,6.092,37.083,41.464,,1,0,0,incomplete_route_timeout,C8,False,180.0,1.0,42.24,7.338,6.647,47.143,,,0.0,0.2333,True,False
Town03_Roundabout_sp58_C13_Roundabout_C0_BasicAgent,Town03_Opt,Town03_Roundabout_sp58,C13_Roundabout,Clear,C0_BasicAgent,completed,,10.0,36.56,28.47,28.47,False,0,0,3.629,0.874,7.444,131.443,5.96,,,,0,,,,False,0,,,0.948,1.561,,1,0,0,incomplete_route_timeout,C0,False,200.0,1.0,36.56,8.575,7.444,131.443,,,0.0,,True,False
Town03_Roundabout_sp58_C13_Roundabout_C1_BehaviorAgent,Town03_Opt,Town03_Roundabout_sp58,C13_Roundabout,Clear,C1_BehaviorAgent,completed,,10.0,34.65,26.16,26.16,False,0,0,3.436,0.843,6.816,45.584,6.53,,,,0,,,,False,0,,,1.496,1.826,,1,0,0,incomplete_route_timeout,C1,False,200.0,1.0,34.65,7.669,6.816,45.584,,,0.0,,True,False
Town03_Roundabout_sp58_C13_Roundabout_C3_Classical_NMPC,Town03_Opt,Town03_Roundabout_sp58,C13_Roundabout,Clear,C3_Classical_NMPC,completed,,10.0,31.95,23.51,23.51,False,0,0,3.164,1.173,7.517,72.258,9.76,0.665,0.665,,0,1.0,{'SUPPORTED': 200},"{'corrected': 30, 'alternative': 120, 'independent_brake': 50}",True,2200,5.471,6.022,67.724,74.58,,1,0,0,incomplete_route_timeout,C3,False,200.0,1.0,31.95,7.261,7.517,72.258,,,0.0,0.335,True,False
Town03_Roundabout_sp58_C13_Roundabout_C6_Dual_Heuristic,Town03_Opt,Town03_Roundabout_sp58,C13_Roundabout,Clear,C6_Dual_Heuristic,completed,,10.0,32.14,23.58,23.58,False,0,0,3.185,1.113,7.035,84.692,9.73,0.6,0.6,,0,1.0,{'SUPPORTED': 200},"{'corrected': 43, 'alternative': 112, 'independent_brake': 45}",True,2200,5.38,5.922,66.822,75.546,,1,0,0,incomplete_route_timeout,C6,False,200.0,1.0,32.14,7.328,7.035,84.692,,,0.0,0.4,True,False
Town03_Roundabout_sp58_C13_Roundabout_C8_tauDRIVE_Full,Town03_Opt,Town03_Roundabout_sp58,C13_Roundabout,Clear,C8_tauDRIVE_Full,completed,,10.0,30.56,22.21,5.55,False,2,0,3.027,1.247,5.852,86.973,11.25,0.735,0.735,,0,1.0,{'SUPPORTED': 200},"{'corrected': 50, 'alternative': 114, 'original': 1, 'independent_brake': 35}",True,2200,5.309,5.895,68.483,78.384,,0,0,0,collision,C8,False,200.0,0.25,30.56,7.274,5.852,86.973,,,0.0,0.265,True,False
Town04_R0_sp1_C01_UrbanRoute_Clear_C4_QwenDrive_acados_NMPC,Town04,Town04_R0_sp1,C01_UrbanRoute,Clear,C4_QwenDrive_acados_NMPC,completed,,8.0,0.77,0.51,0.51,False,0,0,0.058,0.815,0.801,42.183,,0.8812,0.8812,,0,1.0,{'SUPPORTED': 160},"{'corrected': 4, 'alternative': 156}",True,1760,5.127,7.978,32.581,48.31,,1,0,0,freezing_standstill,C4,False,160.0,1.0,0.77,0.386,0.801,42.183,887.49,1175.5,39.0,0.1187,False,True
Town04_R0_sp1_C04_LeadBrake_25m_C4_QwenDrive_acados_NMPC,Town04,Town04_R0_sp1,C04_LeadBrake_25m,Clear,C4_QwenDrive_acados_NMPC,completed,,7.0,1.27,1.05,1.05,False,0,0,0.139,0.559,1.715,75.916,22.85,0.85,0.85,,0,1.0,{'CONTRADICTED': 140},"{'corrected': 4, 'alternative': 136}",True,1540,5.018,5.73,42.147,48.727,,1,0,0,freezing_standstill,C4,False,140.0,1.0,1.27,1.197,1.715,75.916,881.55,1135.03,34.0,0.15,False,False
Town04_R0_sp1_C08_OccludedPed_C4_QwenDrive_acados_NMPC,Town04,Town04_R0_sp1,C08_OccludedPed,Clear,C4_QwenDrive_acados_NMPC,completed,,7.0,0.68,0.42,0.42,False,0,0,0.055,0.852,0.358,47.346,22.14,0.9214,0.9214,,0,1.0,"{'UNKNOWN': 42, 'CONTRADICTED': 85, 'SUPPORTED': 13}",{'alternative': 140},True,1540,5.142,6.25,56.864,65.206,,1,0,0,freezing_standstill,C4,False,140.0,1.0,0.68,0.428,0.358,47.346,875.14,1154.82,34.0,0.0786,False,False
Town01_R0_sp1_C01_UrbanRoute_Clear_C4_QwenDrive_acados_NMPC,Town01,Town01_R0_sp1,C01_UrbanRoute,Clear,C4_QwenDrive_acados_NMPC,completed,,8.0,1.45,0.61,0.61,False,0,0,0.142,0.838,5.027,64.454,,0.8625,0.8625,,0,1.0,{'SUPPORTED': 160},"{'corrected': 4, 'alternative': 156}",True,1760,5.326,6.309,34.945,41.067,,1,0,0,freezing_standstill,C4,False,160.0,1.0,1.45,0.779,5.027,64.454,1053.23,1197.15,39.0,0.1375,False,True
Town02_R0_sp1_C01_UrbanRoute_Clear_C4_QwenDrive_acados_NMPC,Town02,Town02_R0_sp1,C01_UrbanRoute,Clear,C4_QwenDrive_acados_NMPC,completed,,8.0,0.7,0.21,0.21,False,0,0,0.051,0.376,0.085,35.183,,0.925,0.925,,0,1.0,{'SUPPORTED': 160},"{'corrected': 4, 'alternative': 156}",True,1760,5.228,6.273,34.064,44.434,,1,0,0,freezing_standstill,C4,False,160.0,1.0,0.7,0.293,0.085,35.183,923.27,1174.39,39.0,0.075,False,True
Town05_R0_sp1_C01_UrbanRoute_Clear_C4_QwenDrive_acados_NMPC,Town05,Town05_R0_sp1,C01_UrbanRoute,Clear,C4_QwenDrive_acados_NMPC,completed,,8.0,1.16,0.72,0.72,False,0,0,0.088,0.742,1.572,56.773,,0.8688,0.8688,,0,1.0,{'SUPPORTED': 160},"{'corrected': 4, 'alternative': 156}",True,1760,5.001,5.419,31.474,38.271,,1,0,0,freezing_standstill,C4,False,160.0,1.0,1.16,0.713,1.572,56.773,868.66,888.7,39.0,0.1313,False,True
Town07_R0_sp1_C24_UnseenTown_Clear_C4_QwenDrive_acados_NMPC,Town07,Town07_R0_sp1,C24_UnseenTown,Clear,C4_QwenDrive_acados_NMPC,completed,,8.0,1.1,0.74,0.74,False,0,0,0.08,0.688,1.209,52.046,,0.9,0.9,,0,1.0,{'SUPPORTED': 160},"{'corrected': 4, 'alternative': 156}",True,1760,5.249,6.075,33.038,40.763,,1,0,0,freezing_standstill,C4,False,160.0,1.0,1.1,0.626,1.209,52.046,904.56,1181.63,39.0,0.1,False,True
````

### outputs/figures/audit_astra/atlas_nav.csv

````csv
v,token,split,tags,N1,N3,N5,N8,Oracle,N4,gap,speed,a_flow_k6_sep_m,b_diff_k6_sep_m,hetero_k6_sep_m,hetero_k12_sep_m,a_flow_k6_unique_025,b_diff_k6_unique_025,hetero_k6_unique_025,hetero_k12_unique_025
1.1,000afad751a95adb,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0015,0.0395,0.3678,1.4742,1.4059,1,3,4,4
1.1,04c0b35ab71654df,validation,N01_straight,0.96492,0.95396,0.94879,0.94879,0.95396,0.94734,0.005170000000000008,13.0141,0.1885,0.3736,0.4204,0.3883,2,2,3,4
1.1,0920187661745605,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0004,0.157,0.3314,0.9731,1.0099,1,2,2,3
1.1,0ac8e7379a575bb6,test,N01_straight;N03_stopped_ego,0.71552,0.74054,0.72614,0.72614,1.0,1.0,0.27386,0.0951,0.0809,0.2128,1.1206,1.0883,1,2,2,3
1.1,0e4087b9e7495da6,calibration,N01_straight,0.0,0.58333,0.58333,0.58333,1.0,1.0,0.41667,4.9974,0.0614,0.4705,1.5583,1.3656,1,4,3,5
1.1,1398a6b6e38c5df1,test,N01_straight,0.92412,0.91135,0.93615,0.93615,0.95585,0.94092,0.01969999999999994,9.1201,0.1059,0.5691,1.3572,1.2343,1,5,4,6
1.1,1906410e9fea5257,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0009,0.0928,0.3194,1.5359,1.3976,1,2,3,3
1.1,218eaff976ba56bb,train,N01_straight,0.99449,0.97819,0.98006,0.98006,0.9842,0.96968,0.0041399999999999215,12.8157,0.1348,0.4983,0.4223,0.3981,1,4,4,5
1.1,257733ae4d565371,test,N01_straight,0.96485,1.0,0.98251,0.98251,1.0,0.97047,0.017490000000000006,10.9733,0.1194,0.31,0.5595,0.493,1,3,3,4
1.1,25b870ba71555577,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0005,0.058,0.3395,1.5401,1.4077,1,2,3,3
1.1,288a10825dbd57ec,train,N01_straight,0.94771,0.95262,0.90527,0.90527,0.95262,0.89832,0.04735,8.5721,0.1009,0.2594,0.8189,0.7675,1,3,3,4
1.1,28d60c4ce7af52cb,validation,,0.0,1.0,1.0,1.0,1.0,0.0,0.0,1.4516,0.0498,0.1682,0.8203,0.782,1,1,2,2
1.1,2b18807eb18b5b7a,train,N01_straight;N03_stopped_ego,0.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0013,0.0105,0.226,0.7205,0.6985,1,2,3,3
1.1,36dd0d0bb6f45f01,train,N02_curve,0.96425,1.0,1.0,1.0,1.0,1.0,0.0,3.8315,0.1023,0.2162,0.6263,0.613,1,2,2,3
1.1,3f7f0d53b2f3598c,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0004,0.0264,0.3253,1.4491,1.2646,1,3,3,4
1.1,46008e65949e5343,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,15.316,0.1701,0.392,1.353,1.2059,1,4,4,5
1.1,47f300be059c5734,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.58333,0.0,0.0021,0.0472,0.1717,0.8202,0.786,1,2,2,3
1.1,4e5a8f5cdfa55600,train,,1.0,0.9679,0.96644,0.96644,1.0,1.0,0.033560000000000034,2.4607,0.0543,0.2622,1.615,1.4542,1,3,4,4
1.1,4f5596aa65515841,train,N01_straight,0.95141,0.971,0.95189,0.95189,0.97135,0.95109,0.019460000000000033,8.6553,0.133,0.2898,0.5156,0.5171,2,2,3,4
1.1,532dde90dde9579d,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0006,0.022,0.2533,1.4749,1.346,1,2,3,3
1.1,5ee3295e24b257b8,train,N01_straight,0.84718,0.58333,0.58333,0.58333,0.95694,0.91221,0.37361,2.2185,0.0455,0.2783,0.4937,0.4077,1,2,3,3
1.1,5fac4f8c23b0547c,train,N01_straight,0.92858,0.0,0.94041,0.94041,0.94372,0.9387,0.003310000000000035,7.4912,0.1485,0.2807,1.7724,1.6952,1,3,3,4
1.1,6339f2317047535d,train,N01_straight,1.0,0.98315,0.98315,0.97498,0.98315,0.94005,0.00817000000000001,5.3218,0.0733,0.2473,0.3462,0.3758,1,2,2,3
1.1,66677a2ed2f155c7,train,N01_straight,0.96202,0.95099,0.95355,0.95355,0.96263,0.94366,0.009079999999999977,11.7533,0.1866,0.505,0.4787,0.6514,2,4,3,6
1.1,68dda03f5db252d3,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0007,0.0135,0.343,1.342,1.1979,1,3,4,4
1.1,6f2b6de8c128596c,train,N01_straight,1.0,0.0,0.0,0.0,0.58333,0.58333,0.58333,13.5101,0.1115,0.4766,0.7077,0.6137,1,4,4,5
1.1,70ee383e3b335c16,train,,0.0,0.91631,0.91973,0.94243,0.9612,0.94243,0.018770000000000064,5.6828,0.1274,0.3775,1.306,1.1974,1,3,2,4
1.1,725f43e99e68524b,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.1019,0.0159,0.2112,0.4904,0.4838,1,2,3,3
1.1,7888ad803a0757cc,train,N01_straight;N03_stopped_ego,0.58454,0.61579,0.60316,0.60316,0.91879,0.86121,0.31562999999999997,0.0012,0.0313,0.3111,1.0719,1.1256,1,2,2,3
1.1,7b2d768bf14b5767,calibration,N01_straight,0.81219,0.80187,0.8,0.8,0.83351,0.82999,0.03350999999999993,6.2963,0.0997,0.3175,1.1378,1.0608,1,3,2,4
1.1,7cdcc814be255d9f,calibration,N01_straight,0.56782,0.98839,1.0,1.0,1.0,0.998,0.0,13.425,0.137,0.4528,0.5918,0.6734,1,4,3,5
1.1,7e2975b326a55b82,calibration,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0012,0.0048,0.2248,1.7143,1.5613,1,2,3,3
1.1,7e4cf06f72045994,train,,1.0,1.0,1.0,1.0,1.0,1.0,0.0,4.0602,0.0753,0.3678,0.5082,0.5038,1,3,3,4
1.1,7f9c25b701115f66,validation,N02_curve,0.0,0.98019,0.97878,0.97878,1.0,1.0,0.021220000000000017,5.358,0.0798,0.362,2.8789,2.6786,1,4,4,5
1.1,88852be81512532d,test,N01_straight,0.96826,0.96084,0.93277,0.93277,0.96084,0.93277,0.02807000000000004,10.0081,0.1085,0.5416,0.6092,0.5172,1,4,4,5
1.1,89323587403a59e6,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0101,0.0903,0.2211,1.8845,1.7182,1,2,3,3
1.1,8bc34517e08758ff,test,N02_curve,0.0,0.0,0.0,0.0,0.0,0.0,0.0,5.1254,0.0713,0.3576,0.429,0.4849,1,2,2,3
1.1,91568034cbf659a1,train,N02_curve,0.0,0.0,0.0,1.0,1.0,1.0,0.0,2.9044,0.0791,0.3878,0.9021,0.8629,1,3,3,4
1.1,938bd7c6424f5d35,train,N01_straight,0.0,0.0,1.0,1.0,1.0,1.0,0.0,9.2987,0.154,0.3788,2.1613,2.0153,1,3,2,4
1.1,956de486251c54d5,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0012,0.0509,0.2866,1.0391,1.0091,1,2,3,3
1.1,98d3fed8b0a15172,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0001,0.0095,0.3419,1.5422,1.3531,1,3,4,4
1.1,9fd0bccf54215014,train,N01_straight,0.58333,1.0,1.0,1.0,1.0,0.99062,0.0,3.5918,0.0978,0.36,0.5891,0.5581,1,4,4,5
1.1,a3e2bedf732b5cc6,calibration,,0.0,0.89959,0.90692,0.90692,0.9204,0.90692,0.013480000000000047,5.9846,0.1654,0.4568,0.7104,0.6691,1,4,4,5
1.1,a8c385a65b8b55fb,validation,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.4416,0.081,0.4111,0.3544,0.3623,1,3,3,4
1.1,a96b948a81445305,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0028,0.0564,0.3431,0.8775,0.7611,1,3,3,4
1.1,a9f16cb917ea5768,train,N01_straight;N03_stopped_ego,0.58347,0.58403,0.58536,0.58536,0.91992,0.91992,0.33455999999999997,0.0013,0.0062,0.205,1.631,1.4809,1,2,3,3
1.1,b214f8e744075e96,train,N01_straight,0.89738,0.91659,0.91659,0.91659,0.92332,0.87195,0.006730000000000014,2.6401,0.0541,0.3572,0.3607,0.3846,1,3,3,4
1.1,b2b559fa62ae5fc6,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,5.903,0.0781,0.2913,0.6913,0.725,1,3,3,4
1.1,bb137ceaa889594b,validation,N04_deceleration,0.81139,0.79325,0.79325,0.79325,0.83392,0.83392,0.040669999999999984,6.2894,0.0487,0.2148,0.8983,0.82,1,2,3,3
1.1,beeec45ff0525209,calibration,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,6.1235,0.1074,0.2781,0.988,0.9501,1,3,2,4
1.1,c4e9bb51cc205be5,train,N04_deceleration,0.92274,0.0,0.89297,0.89297,0.90603,0.90603,0.01305999999999996,9.9466,0.1857,0.3667,1.0586,1.0557,2,3,3,5
1.1,c66d30a7588a5dd8,train,N01_straight,0.99498,0.99417,1.0,1.0,1.0,1.0,0.0,12.4815,0.1414,0.2729,0.5254,0.5097,2,2,2,4
1.1,c82e3ccb51965d6a,validation,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0001,0.0062,0.2331,0.6398,0.5969,1,2,2,3
1.1,d5038031788a5b94,calibration,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0001,0.0481,0.2861,0.9125,0.8496,1,2,3,3
1.1,d7056b0bf5435640,validation,N01_straight;N04_deceleration,0.92408,0.90348,0.90171,0.90171,0.91494,0.90711,0.013229999999999964,7.9434,0.1124,0.2095,0.5519,0.5077,1,2,3,3
1.1,d9f43ba8df8151cb,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0007,0.1047,0.3405,1.6396,1.4996,1,3,4,4
1.1,e0d8d14e517f5491,train,,0.74459,0.38581,0.84584,0.79824,0.85659,0.84584,0.05835000000000001,4.1717,0.1718,0.2572,1.9262,1.7829,2,3,3,5
1.1,e6171decbf2d5f07,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0092,0.0099,0.35,2.3646,2.1374,1,2,3,3
1.1,ea582d733c455f3a,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.58333,0.0,0.0015,0.03,0.3222,1.0667,1.0029,1,2,3,3
1.1,eccbfbbadd645dd7,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.58333,0.0,0.0729,0.0406,0.2136,0.5671,0.5757,1,2,3,3
1.1,f1adbcbb33e557de,train,N01_straight,0.87809,0.0,0.0,0.0,0.95806,0.95164,0.95806,7.873,0.119,0.3231,3.5569,3.2398,1,3,3,4
1.1,f7dd8d168f355172,calibration,N01_straight,0.72394,0.89094,0.87477,0.87477,0.9786,0.97325,0.10382999999999998,1.3441,0.1659,0.1873,0.5948,0.6206,1,1,2,2
2.1.2,000afad751a95adb,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0015,0.0395,0.3678,1.4742,1.4059,1,3,4,4
2.1.2,04c0b35ab71654df,validation,N01_straight,0.96993,0.96054,0.95611,0.95611,0.96054,0.95486,0.004429999999999934,13.0141,0.1885,0.3736,0.4204,0.3883,2,2,3,4
2.1.2,0920187661745605,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0004,0.157,0.3314,0.9731,1.0099,1,2,2,3
2.1.2,0ac8e7379a575bb6,test,N01_straight;N03_stopped_ego,0.75616,0.77761,0.76527,0.76527,1.0,1.0,0.23473,0.0951,0.0809,0.2128,1.1206,1.0883,1,2,2,3
2.1.2,0e4087b9e7495da6,calibration,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,4.9974,0.0614,0.4705,1.5583,1.3656,1,4,3,5
2.1.2,1398a6b6e38c5df1,test,N01_straight,0.93496,0.92402,0.94527,0.94527,0.96215,0.94936,0.016879999999999895,9.1201,0.1059,0.5691,1.3572,1.2343,1,5,4,6
2.1.2,1906410e9fea5257,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0009,0.0928,0.3194,1.5359,1.3976,1,2,3,3
2.1.2,218eaff976ba56bb,train,N01_straight,0.99543,0.83859,0.84019,0.84019,0.84374,0.83129,0.003550000000000053,12.8157,0.1348,0.4983,0.4223,0.3981,1,4,4,5
2.1.2,257733ae4d565371,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,10.9733,0.1194,0.31,0.5595,0.493,1,3,3,4
2.1.2,25b870ba71555577,train,N01_straight;N03_stopped_ego,1.0,0.0,0.0,0.0,1.0,0.0,1.0,0.0005,0.058,0.3395,1.5401,1.4077,1,2,3,3
2.1.2,288a10825dbd57ec,train,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,8.5721,0.1009,0.2594,0.8189,0.7675,1,3,3,4
2.1.2,28d60c4ce7af52cb,validation,,1.0,1.0,1.0,1.0,1.0,1.0,0.0,1.4516,0.0498,0.1682,0.8203,0.782,1,1,2,2
2.1.2,2b18807eb18b5b7a,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0013,0.0105,0.226,0.7205,0.6985,1,2,3,3
2.1.2,36dd0d0bb6f45f01,train,N02_curve,1.0,1.0,1.0,1.0,1.0,1.0,0.0,3.8315,0.1023,0.2162,0.6263,0.613,1,2,2,3
2.1.2,3f7f0d53b2f3598c,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0004,0.0264,0.3253,1.4491,1.2646,1,3,3,4
2.1.2,46008e65949e5343,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,15.316,0.1701,0.392,1.353,1.2059,1,4,4,5
2.1.2,47f300be059c5734,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0021,0.0472,0.1717,0.8202,0.786,1,2,2,3
2.1.2,4e5a8f5cdfa55600,train,,0.85714,0.97248,0.97124,0.97124,0.97331,0.85714,0.0020700000000000163,2.4607,0.0543,0.2622,1.615,1.4542,1,3,4,4
2.1.2,4f5596aa65515841,train,N01_straight,0.95835,0.97514,0.95876,0.95876,0.97545,0.95808,0.016690000000000094,8.6553,0.133,0.2898,0.5156,0.5171,2,2,3,4
2.1.2,532dde90dde9579d,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0006,0.022,0.2533,1.4749,1.346,1,2,3,3
2.1.2,5ee3295e24b257b8,train,N01_straight,0.86901,0.85714,0.85714,0.85714,0.96309,0.92475,0.10594999999999999,2.2185,0.0455,0.2783,0.4937,0.4077,1,2,3,3
2.1.2,5fac4f8c23b0547c,train,N01_straight,0.93879,0.0,0.94892,0.94892,0.95176,0.94746,0.0028400000000000647,7.4912,0.1485,0.2807,1.7724,1.6952,1,3,3,4
2.1.2,6339f2317047535d,train,N01_straight,0.85714,0.84415,0.84415,0.83712,0.84415,0.80705,0.007029999999999981,5.3218,0.0733,0.2473,0.3462,0.3758,1,2,2,3
2.1.2,66677a2ed2f155c7,train,N01_straight,0.96744,0.95799,0.96019,0.96019,0.96797,0.95171,0.007780000000000009,11.7533,0.1866,0.505,0.4787,0.6514,2,4,3,6
2.1.2,68dda03f5db252d3,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0007,0.0135,0.343,1.342,1.1979,1,3,4,4
2.1.2,6f2b6de8c128596c,train,N01_straight,0.98167,0.98855,0.97323,0.97323,0.98971,0.97091,0.01647999999999994,13.5101,0.1115,0.4766,0.7077,0.6137,1,4,4,5
2.1.2,70ee383e3b335c16,train,,0.0,0.0,0.0,0.9508,0.9669,0.9508,0.016100000000000003,5.6828,0.1274,0.3775,1.306,1.1974,1,3,2,4
2.1.2,725f43e99e68524b,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.1019,0.0159,0.2112,0.4904,0.4838,1,2,3,3
2.1.2,7888ad803a0757cc,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,0.0,0.0,0.0012,0.0313,0.3111,1.0719,1.1256,1,2,2,3
2.1.2,7b2d768bf14b5767,calibration,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,6.2963,0.0997,0.3175,1.1378,1.0608,1,3,2,4
2.1.2,7cdcc814be255d9f,calibration,N01_straight,0.9867,0.99005,1.0,1.0,1.0,0.99829,0.0,13.425,0.137,0.4528,0.5918,0.6734,1,4,3,5
2.1.2,7e2975b326a55b82,calibration,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0012,0.0048,0.2248,1.7143,1.5613,1,2,3,3
2.1.2,7e4cf06f72045994,train,,1.0,1.0,1.0,1.0,1.0,1.0,0.0,4.0602,0.0753,0.3678,0.5082,0.5038,1,3,3,4
2.1.2,7f9c25b701115f66,validation,N02_curve,0.0,0.98302,0.98181,0.98181,1.0,1.0,0.01819000000000004,5.358,0.0798,0.362,2.8789,2.6786,1,4,4,5
2.1.2,88852be81512532d,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,10.0081,0.1085,0.5416,0.6092,0.5172,1,4,4,5
2.1.2,89323587403a59e6,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0101,0.0903,0.2211,1.8845,1.7182,1,2,3,3
2.1.2,8bc34517e08758ff,test,N02_curve,0.0,0.0,0.0,0.0,0.0,0.0,0.0,5.1254,0.0713,0.3576,0.429,0.4849,1,2,2,3
2.1.2,91568034cbf659a1,train,N02_curve,0.0,0.0,0.0,0.64286,0.64286,0.64286,0.0,2.9044,0.0791,0.3878,0.9021,0.8629,1,3,3,4
2.1.2,938bd7c6424f5d35,train,N01_straight,0.0,0.0,1.0,1.0,1.0,1.0,0.0,9.2987,0.154,0.3788,2.1613,2.0153,1,3,2,4
2.1.2,956de486251c54d5,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0012,0.0509,0.2866,1.0391,1.0091,1,2,3,3
2.1.2,98d3fed8b0a15172,train,N01_straight;N03_stopped_ego,0.85714,0.85714,0.85714,0.85714,0.85714,0.0,0.0,0.0001,0.0095,0.3419,1.5422,1.3531,1,3,4,4
2.1.2,9fd0bccf54215014,train,N01_straight,1.0,1.0,1.0,1.0,1.0,0.99196,0.0,3.5918,0.0978,0.36,0.5891,0.5581,1,4,4,5
2.1.2,a3e2bedf732b5cc6,calibration,,0.85714,1.0,1.0,1.0,1.0,1.0,0.0,5.9846,0.1654,0.4568,0.7104,0.6691,1,4,4,5
2.1.2,a8c385a65b8b55fb,validation,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.4416,0.081,0.4111,0.3544,0.3623,1,3,3,4
2.1.2,a96b948a81445305,train,N01_straight;N03_stopped_ego,0.85714,0.0,0.0,0.0,0.0,0.0,0.0,0.0028,0.0564,0.3431,0.8775,0.7611,1,3,3,4
2.1.2,a9f16cb917ea5768,train,N01_straight;N03_stopped_ego,0.64298,0.64346,0.64459,0.64459,0.93136,0.93136,0.28676999999999997,0.0013,0.0062,0.205,1.631,1.4809,1,2,3,3
2.1.2,b214f8e744075e96,train,N01_straight,0.91204,0.92851,0.92851,0.92851,0.93428,0.89024,0.005770000000000053,2.6401,0.0541,0.3572,0.3607,0.3846,1,3,3,4
2.1.2,b2b559fa62ae5fc6,test,N01_straight,1.0,1.0,1.0,1.0,1.0,1.0,0.0,5.903,0.0781,0.2913,0.6913,0.725,1,3,3,4
2.1.2,bb137ceaa889594b,validation,N04_deceleration,1.0,1.0,1.0,1.0,1.0,1.0,0.0,6.2894,0.0487,0.2148,0.8983,0.82,1,2,3,3
2.1.2,beeec45ff0525209,calibration,N01_straight,1.0,0.85714,0.85714,0.85714,1.0,0.85714,0.14286,6.1235,0.1074,0.2781,0.988,0.9501,1,3,2,4
2.1.2,c4e9bb51cc205be5,train,N04_deceleration,0.93378,0.88799,0.90826,0.90826,0.91945,0.91945,0.011190000000000033,9.9466,0.1857,0.3667,1.0586,1.0557,2,3,3,5
2.1.2,c66d30a7588a5dd8,train,N01_straight,0.99838,0.85483,0.85714,0.85714,0.85714,0.85714,0.0,12.4815,0.1414,0.2729,0.5254,0.5097,2,2,2,4
2.1.2,c82e3ccb51965d6a,validation,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0001,0.0062,0.2331,0.6398,0.5969,1,2,2,3
2.1.2,d5038031788a5b94,calibration,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0001,0.0481,0.2861,0.9125,0.8496,1,2,3,3
2.1.2,d7056b0bf5435640,validation,N01_straight;N04_deceleration,0.93493,0.77441,0.91575,0.91575,0.92709,0.92038,0.011340000000000017,7.9434,0.1124,0.2095,0.5519,0.5077,1,2,3,3
2.1.2,d9f43ba8df8151cb,train,N01_straight;N03_stopped_ego,1.0,0.0,0.0,0.0,0.0,0.0,0.0,0.0007,0.1047,0.3405,1.6396,1.4996,1,3,4,4
2.1.2,e0d8d14e517f5491,train,,1.0,1.0,1.0,1.0,1.0,1.0,0.0,4.1717,0.1718,0.2572,1.9262,1.7829,2,3,3,5
2.1.2,e6171decbf2d5f07,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0092,0.0099,0.35,2.3646,2.1374,1,2,3,3
2.1.2,ea582d733c455f3a,train,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0015,0.03,0.3222,1.0667,1.0029,1,2,3,3
2.1.2,eccbfbbadd645dd7,test,N01_straight;N03_stopped_ego,1.0,1.0,1.0,1.0,1.0,1.0,0.0,0.0729,0.0406,0.2136,0.5671,0.5757,1,2,3,3
2.1.2,f1adbcbb33e557de,train,N01_straight,0.42857,0.0,0.0,0.0,0.42857,0.42857,0.42857,7.873,0.119,0.3231,3.5569,3.2398,1,3,3,4
2.1.2,f7dd8d168f355172,calibration,N01_straight,0.76338,0.90652,0.89266,0.89266,0.98166,0.97707,0.08899999999999997,1.3441,0.1659,0.1873,0.5948,0.6206,1,1,2,2
````

### outputs/figures/audit_astra/atlas_calibration.csv

````csv
series,h,n,bins,ece,ace,nll,brier,f1
Ham,0,1610,5,0.07913564721249641,0.07840767095548025,0.5648398041724189,0.19107110291662668,0.564896746898756
Ham,0,1610,10,0.07913564721249645,0.07896602912719206,0.5648398041724189,0.19107110291662668,0.564896746898756
Ham,0,1610,15,0.08234121562531277,0.08017295276896554,0.5648398041724189,0.19107110291662668,0.564896746898756
Ham,0,1610,20,0.08398610649641998,0.08173236276792444,0.5648398041724189,0.19107110291662668,0.564896746898756
Ham,0,1610,30,0.08518397819181406,0.0883275386339389,0.5648398041724189,0.19107110291662668,0.564896746898756
Platt,0,1610,5,0.04855967832469697,0.05121429799494258,0.5430940847581349,0.18610489874945704,0.564896746898756
Platt,0,1610,10,0.04963651135761225,0.053423093318207604,0.5430940847581349,0.18610489874945704,0.564896746898756
Platt,0,1610,15,0.048559678324697014,0.05537965518664615,0.5430940847581349,0.18610489874945704,0.564896746898756
Platt,0,1610,20,0.05183187444651233,0.05998137266460687,0.5430940847581349,0.18610489874945704,0.564896746898756
Platt,0,1610,30,0.058054791075259356,0.06810164495677333,0.5430940847581349,0.18610489874945704,0.564896746898756
Ham,1,1610,5,0.08815154823827448,0.08815154823827448,0.563267959267294,0.18923648152130948,0.5578336394517055
Ham,1,1610,10,0.08815154823827445,0.08815154823827448,0.563267959267294,0.18923648152130948,0.5578336394517055
Ham,1,1610,15,0.0904363025604568,0.08968652111032735,0.563267959267294,0.18923648152130948,0.5578336394517055
Ham,1,1610,20,0.08824209043328066,0.09485108184148065,0.563267959267294,0.18923648152130948,0.5578336394517055
Ham,1,1610,30,0.09044633757623827,0.09290296178056587,0.563267959267294,0.18923648152130948,0.5578336394517055
Platt,1,1610,5,0.03629986991804285,0.037427140367123524,0.5352897464465582,0.18216934794507011,0.5578336394517055
Platt,1,1610,10,0.03721620938520215,0.039870951072886726,0.5352897464465582,0.18216934794507011,0.5578336394517055
Platt,1,1610,15,0.04583178367099482,0.05401117313403697,0.5352897464465582,0.18216934794507011,0.5578336394517055
Platt,1,1610,20,0.05370539877796396,0.052753706367890923,0.5352897464465582,0.18216934794507011,0.5578336394517055
Platt,1,1610,30,0.05812004923112201,0.06083318852080232,0.5352897464465582,0.18216934794507011,0.5578336394517055
Ham,2,1610,5,0.0923208409584827,0.09232084095848272,0.5878767509569278,0.19983214499880445,0.541310044372059
Ham,2,1610,10,0.09232084095848275,0.09232084095848272,0.5878767509569278,0.19983214499880445,0.541310044372059
Ham,2,1610,15,0.0947452698064887,0.09286756400736222,0.5878767509569278,0.19983214499880445,0.541310044372059
Ham,2,1610,20,0.09322869796190202,0.09559952790692726,0.5878767509569278,0.19983214499880445,0.541310044372059
Ham,2,1610,30,0.09500534249388654,0.09774216994735765,0.5878767509569278,0.19983214499880445,0.541310044372059
Platt,2,1610,5,0.03195191007872671,0.030667016502419514,0.5593804275631131,0.19150114981494706,0.541310044372059
Platt,2,1610,10,0.034182631572687174,0.03706948548114006,0.5593804275631131,0.19150114981494706,0.541310044372059
Platt,2,1610,15,0.03569538765005353,0.03862443504757464,0.5593804275631131,0.19150114981494706,0.541310044372059
Platt,2,1610,20,0.040857686343724504,0.04610478249976756,0.5593804275631131,0.19150114981494706,0.541310044372059
Platt,2,1610,30,0.04887082010312825,0.05576619331233079,0.5593804275631131,0.19150114981494706,0.541310044372059
Ham,3,1610,5,0.09865145868396166,0.09865145868396166,0.6217857554518856,0.21263139808592965,0.5114397071672913
Ham,3,1610,10,0.09956186898746847,0.09865145868396166,0.6217857554518856,0.21263139808592965,0.5114397071672913
Ham,3,1610,15,0.10487954957144602,0.09937557193063061,0.6217857554518856,0.21263139808592965,0.5114397071672913
Ham,3,1610,20,0.10193338445995165,0.09932027762721043,0.6217857554518856,0.21263139808592965,0.5114397071672913
Ham,3,1610,30,0.10487954957144605,0.10899763881049541,0.6217857554518856,0.21263139808592965,0.5114397071672913
Platt,3,1610,5,0.034641105298293444,0.035183785408770984,0.5904124078088141,0.20335421218290795,0.5114397071672913
Platt,3,1610,10,0.048045307127657914,0.04224530832664713,0.5904124078088141,0.20335421218290795,0.5114397071672913
Platt,3,1610,15,0.05282507019268429,0.047570241003129975,0.5904124078088141,0.20335421218290795,0.5114397071672913
Platt,3,1610,20,0.053088993867295764,0.06193202791635761,0.5904124078088141,0.20335421218290795,0.5114397071672913
Platt,3,1610,30,0.06146813313945374,0.06257201454120108,0.5904124078088141,0.20335421218290795,0.5114397071672913
Ham,4,1610,5,0.1035915738862494,0.10359157388624937,0.6403048878774406,0.21925118185121958,0.4897332409521782
Ham,4,1610,10,0.10359157388624939,0.10359157388624937,0.6403048878774406,0.21925118185121958,0.4897332409521782
Ham,4,1610,15,0.10443171597785832,0.10422467420930448,0.6403048878774406,0.21925118185121958,0.4897332409521782
Ham,4,1610,20,0.10538837663505389,0.10638807525175699,0.6403048878774406,0.21925118185121958,0.4897332409521782
Ham,4,1610,30,0.10535757661976428,0.11010163631868658,0.6403048878774406,0.21925118185121958,0.4897332409521782
Platt,4,1610,5,0.026815684016841593,0.0348782122380081,0.6078516898653215,0.20945108258362952,0.4897332409521782
Platt,4,1610,10,0.03601218713550521,0.03861712551236402,0.6078516898653215,0.20945108258362952,0.4897332409521782
Platt,4,1610,15,0.03681842692689825,0.05049803267760424,0.6078516898653215,0.20945108258362952,0.4897332409521782
Platt,4,1610,20,0.04970857791669069,0.05898305715878915,0.6078516898653215,0.20945108258362952,0.4897332409521782
Platt,4,1610,30,0.05093721810942763,0.07427599580885232,0.6078516898653215,0.20945108258362952,0.4897332409521782
Ham,all,8050,5,0.09222461854448977,0.0922246185444897,0.5956150315451932,0.20240446187477798,
Ham,all,8050,10,0.09222461854448968,0.0922246185444897,0.5956150315451932,0.20240446187477798,
Ham,all,8050,15,0.09334359536259813,0.0922246185444897,0.5956150315451932,0.20240446187477798,
Ham,all,8050,20,0.09254314230095524,0.09404382409516329,0.5956150315451932,0.20240446187477798,
Ham,all,8050,30,0.0933580407037498,0.0953177393297231,0.5956150315451932,0.20240446187477798,
Platt,all,8050,5,0.03496219101193142,0.034616482066852694,0.5672056712883885,0.19451613825520234,
Platt,all,8050,10,0.03496219101193143,0.0355849461477926,0.5672056712883885,0.19451613825520234,
Platt,all,8050,15,0.037859932988772875,0.040064065184914024,0.5672056712883885,0.19451613825520234,
Platt,all,8050,20,0.03753563154882131,0.03956075293913563,0.5672056712883885,0.19451613825520234,
Platt,all,8050,30,0.039626372197275224,0.042697321639224,0.5672056712883885,0.19451613825520234,
````

### outputs/figures/audit_astra/boundary.csv

````csv
age,d,m06_status,m13_accepted,m14_reason,m22_source,m15_accepted,target_speed_mps,brake,min_front_dist_m
0,6.4,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,6.4
0,7.2,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.2
0,7.999,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.999
0,8.0,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.0
0,8.001,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.001
0,8.8,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.8
0,9.6,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,9.6
499,6.4,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,6.4
499,7.2,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.2
499,7.999,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.999
499,8.0,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.0
499,8.001,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.001
499,8.8,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.8
499,9.6,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,9.6
500,6.4,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,6.4
500,7.2,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.2
500,7.999,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,7.999
500,8.0,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.0
500,8.001,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.001
500,8.8,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,8.8
500,9.6,CONTRADICTED,False,unaccepted_reference,m22_none,False,0.0,0.5,9.6
501,6.4,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,6.4
501,7.2,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,7.2
501,7.999,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,7.999
501,8.0,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.0
501,8.001,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.001
501,8.8,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.8
501,9.6,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,9.6
800,6.4,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,6.4
800,7.2,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,7.2
800,7.999,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,7.999
800,8.0,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.0
800,8.001,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.001
800,8.8,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,8.8
800,9.6,STALE,False,unaccepted_reference,m22_none,False,0.0,0.5,9.6
````

### outputs/figures/audit_astra/paired_1.1.csv

````csv
token,repeat_front,three_views,delta,leave_out
04c0b35ab71654df,94.879,94.879,0.0,-15.930333333333332
28d60c4ce7af52cb,100.0,0.0,-100.0,0.7363333333333344
7f9c25b701115f66,100.0,100.0,0.0,-15.930333333333332
a8c385a65b8b55fb,100.0,100.0,0.0,-15.930333333333332
bb137ceaa889594b,79.172,80.327,1.1550000000000011,-16.122833333333332
c82e3ccb51965d6a,100.0,100.0,0.0,-15.930333333333332
d7056b0bf5435640,87.993,91.256,3.2630000000000052,-16.474166666666665
````

### outputs/figures/audit_astra/paired_2.1.2.csv

````csv
token,repeat_front,three_views,delta,leave_out
04c0b35ab71654df,95.611,95.611,0.0,0.46616666666666856
28d60c4ce7af52cb,100.0,100.0,0.0,0.46616666666666856
7f9c25b701115f66,100.0,100.0,0.0,0.46616666666666856
a8c385a65b8b55fb,100.0,100.0,0.0,0.46616666666666856
bb137ceaa889594b,100.0,100.0,0.0,0.46616666666666856
c82e3ccb51965d6a,100.0,100.0,0.0,0.46616666666666856
d7056b0bf5435640,89.708,92.50500000000001,2.7970000000000113,0.0
````

### tests/audit_astra/test_control.py

````python
"""Real solver regression, independent geometry and authority boundary checks."""
import math
import pytest
from taudrive.control import nmpc as m14, supervisor as m13
from workers.solver import AcadosNMPCBackend
from experiments.e8_control_benchmark import run_closed_loop
from workers import taudrive_carla_server as car
from scripts.audit_astra.control import request


def test_second_acados_call_uses_real_shifted_seed(tmp_path, monkeypatch):
    solves = []
    original = m14.Controller.solve
    def traced(self,*args):
        result = original(self,*args)
        solves.append(result)
        return result
    monkeypatch.setattr(m14.Controller,'solve',traced)
    run_closed_loop('C02_scurve','acados',AcadosNMPCBackend(code_export_dir=str(tmp_path)),sim_steps=3)
    assert solves[0].eligible
    assert solves[1].warm_used
    assert solves[1].eligible, solves[1].reason
    assert all(s.status>=0 for s in solves)


@pytest.mark.parametrize('angle',[0.,math.pi/4,math.pi/2,-math.pi])
@pytest.mark.parametrize('delta',[-.05,0.,.05])
def test_obb_gap_rotation(angle,delta):
    size=(4.5,1.85)
    separation=1.85+delta
    ref=(1.,-2.,angle)
    other=(1.-math.sin(angle)*separation,-2.+math.cos(angle)*separation,angle)
    assert m13._gap(ref,size,other,size)==pytest.approx(delta,abs=1e-10)
    assert m13._gap(other,size,ref,size)==pytest.approx(delta,abs=1e-10)


@pytest.mark.parametrize('status',[1,2,3,4,-1])
def test_nonzero_solver_status_blocks_even_plausible_controls(status):
    ref=m13.AcceptedReference(True,'id',m13.Path('r',tuple((i*100_000_000,i*.5,0.,0.) for i in range(15))),'original',(),('test','val','v1'))
    ctrl=m14.Controller(backend=lambda p:m14.Candidate(status,(m14.Input(),)*p.settings.stages),clock=lambda:1)
    res=ctrl.solve(ref,m14.State(0.,0.,0.,5.),m14.Limits(decision_ns=0,deadline_ns=50_000_000,run_id='t',split='val',source_version='v1',episode='e'),None)
    assert res.status==status and res.reason=='solver_failure'
    assert not res.eligible and res.command is None and res.warm_start is None


def test_sensor_loss_and_late_solution_do_not_issue_primary(monkeypatch,tmp_path):
    monkeypatch.setattr(car,'AcadosNMPCBackend',lambda **kw:AcadosNMPCBackend(code_export_dir=str(tmp_path)))
    eng=car.FullArchitectureCarlaEngine()
    eng.reset('compound')
    f=dict(drop_cameras=['front','front_left','front_right'],solver_delay_ms=90.)
    r=eng.decide(request(1,faults=f))
    assert r['m22_source']=='m22_alternative' and r['m15_accepted']
    assert r['m06_status']=='UNKNOWN' and r['brake']>0 and r['throttle']==0
    r=eng.decide(request(2,faults={'solver_delay_ms':300.}))
    assert r['m22_token'] is None and not r['m15_accepted'] and r['m22_reason']=='expired'
    assert len(eng.dispatched_controls)==1
````

### tests/audit_astra/test_gates.py

````python
import numpy as np
import pytest
from taudrive.contracts.frames import CARLAPose,carla_to_ego_pose,ego_to_carla_pose,wrap_angle
from taudrive.contracts.env_config import build_repro_metadata
from scripts.audit_astra.control import car,request
from taudrive.runtime.pipeline import PipelineConfig,run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from taudrive.trace.events import first_difference

@pytest.mark.parametrize('deg',[-540,-180,-179.999,0,179.999,180,540])
def test_mirror(deg):
    p=CARLAPose(5,2,deg)
    e=carla_to_ego_pose(p)
    assert e.y==-2
    assert wrap_angle(np.radians(ego_to_carla_pose(e).yaw_deg-deg))==pytest.approx(0)

def test_m13_reject_cannot_be_promoted():
    engine=car.FullArchitectureCarlaEngine()
    engine.reset('rejection')
    r=engine.decide(request(1,v=0.,d=5.))
    assert not r['m13_accepted'] and r['m13_failure']=='M22_NO_FEASIBLE_REFERENCE'
    assert r['m14_reason']=='unaccepted_reference'
    assert not r['m22_token'] and not r['m15_accepted'] and not engine.dispatched_controls

def test_repro_pins():
    assert 'Qwen-Drive-1.0' in build_repro_metadata(7)['git_commits']

@pytest.mark.parametrize('profile',['P0','P1','P2','P3'])
def test_golden(profile):
    fx=build_fixtures()['straight']
    def run(**kw):
        return run_cycle_on_fixture(fx,PipelineConfig(profile=profile,solver_backend='shooting',**kw))
    a,b=run(),run()
    assert first_difference(a['trace'].events,b['trace'].events) is None
    assert a['summary']['m15_sent']==b['summary']['m15_sent']
    c=run(inject_wrong_generation=True,injected_solver_delay_ms=90)
    assert c['summary']['m22_source']!='primary'

def test_xai_export():
    import csv
    from experiments.g5_runtime_xai_benchmark import run_g25_counterfactual_xai
    rows,d=run_g25_counterfactual_xai()
    assert max(d['null_control'])==0 and len(d['remove_causal_claim'])==30
    for name in ['outputs/tables/T09_xai.csv','outputs/figures/G25.csv']:
        with open(name) as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in rows]

@pytest.mark.parametrize('pct',[0,35,60,99,100])
def test_completion(pct):
    from experiments.carla_extended_campaign import classify_carla_outcome
    _,complete,success,_=classify_carla_outcome(scenario='C01_UrbanRoute',progress_pct=pct,distance_m=pct,n_col=0,n_li=0)
    assert complete==(pct==100)
    assert success==(pct>=60)

def test_stalled_queue():
    from concurrent.futures import Future
    from taudrive.runtime.scheduler import Scheduler,Profile,Observation,Service
    class Blocked:
        def submit(self,name,fn):
            f=Future()
            f.set_running_or_notify_cancel()
            return f
    s=Scheduler(Blocked(),{'a':lambda r:None},run_id='load',split='validation',source_version='1',tolerances={})
    p=Profile('P1',(Service('a',depth=2,period=0,max_age=.1),))
    for i in range(500):
        r=s.schedule(Observation(i*.05),p)
        assert r.pending['a']<=2
        assert r.results['a'].missing
    assert s.dropped
    with pytest.raises(ValueError):s.schedule(Observation(0.),p)

def test_session_disjoint():
    from taudrive.contracts.env_config import require_session_disjoint
    a={'log':'a_veh-42_0_5','split':'test'}
    require_session_disjoint([a,dict(a,log='a_veh-42_6_8')])
    with pytest.raises(ValueError):
        require_session_disjoint([a,dict(a,log='a_veh-42_6_8',split='train')])

def test_locked_protocol_cannot_be_recreated():
    from experiments import faz0_lock_protocol as f
    with pytest.raises(FileExistsError):
        f.main()

def test_teacher_shared_error_falls_back():
    from tests.test_m03 import TeacherTests,describe
    case=TeacherTests()
    case.setUp()
    try:
        def unavailable(scene):
            raise RuntimeError('synthetic missing embedding')
        case.teacher.shared=unavailable
        describe(case.scene,'p1','m1')
        assert len(case.requests)==1
    finally:case.doCleanups()


def test_lazy_schema_exports():
    from taudrive.contracts import PacketHeader,SceneEnvelopePacket
    from taudrive.contracts import schema
    assert (PacketHeader,SceneEnvelopePacket)==(schema.PacketHeader,schema.SceneEnvelopePacket)
````

### tests/audit_astra/test_resume.py

````python
import json
import pandas as pd
import pytest
from scripts.audit_astra.resume import paired, authority, D, F
from experiments.carla_extended_campaign import classify_carla_outcome

@pytest.mark.parametrize('version', ['1.1','2.1.2'])
def test_blind_pairing(version):
    rows=json.loads((D/f'navsim_v{version}.json').read_text())
    p,prob=paired(rows[::-1])
    assert len(p)==7 and prob==1
    for token in p.index:
        assert p.loc[token,'leave_out']==pytest.approx(p.drop(token).delta.mean())
    with pytest.raises((AssertionError,ValueError)):
        paired(rows[:-1])

@pytest.mark.parametrize('case,expected,late',[('C13a',56,83),('C13b',51,109),('C4',0,10)])
def test_recorded_authority(case,expected,late):
    a=pd.DataFrame(json.loads((D/'live_frames'/f'{case}.json').read_text())['rows'])
    c=authority(a)
    assert c['brake_only']==c['rejected']==expected
    assert c['late_primary']==late
    with pytest.raises(AssertionError):
        authority(a.drop(index=2))

@pytest.mark.parametrize('rc,d,col,ok',[(0,0,0,0),(35,24.99,0,0),(35,25,0,1),(100,95,1,0)])
def test_distinct_outcomes(rc,d,col,ok):
    free,done,success,_=classify_carla_outcome(scenario='C08_OccludedPed',progress_pct=rc,distance_m=d,n_col=col,n_li=0)
    assert (free,done,success)==(1-col,int(rc==100),ok)

def test_missing_actor_is_not_a_camera_experiment():
    p=pd.read_csv(F/'perturb.csv').pivot(index='i',columns='variant',values='m06_status')
    assert len(p)==20
    assert p['miss'].eq('SUPPORTED').all()
    assert p['clean'].eq('CONTRADICTED').all()

def test_iteration_refuses_shared_session(tmp_path,monkeypatch):
    from experiments import e14_real_data_iteration as iteration
    monkeypatch.setattr(iteration,'ROOT',tmp_path)
    (tmp_path/'configs').mkdir()
    entries=[dict(log=f'2021.04.03_veh-01_{i}_{i+1}',split=split)
             for i,split in enumerate(['train','test'])]
    (tmp_path/'configs/split_manifest.json').write_text(json.dumps({'navsim_mini':{'logs':entries}}))
    with pytest.raises(ValueError,match='recording sessions overlap'):
        iteration.load_navsim_with_metadata()

@pytest.mark.parametrize('age,expected',[(500,'CONTRADICTED'),(501,'STALE')])
def test_staleness_at_nonzero_origin(age,expected):
    from scripts.audit_astra.control import car,request
    engine=car.FullArchitectureCarlaEngine()
    engine.reset('freshness')
    r=request(40,d=8)
    r['actors'][0]['age_ms']=age
    z=engine.decide(r)
    assert z['m06_status']==expected
    assert not z['m13_accepted'] and not z['m15_accepted']
````

### tests/audit_astra/test_rl_replay.py

````python
import numpy as np
import torch
import pytest
from experiments import e6_real_navsim_cvar_ppo as real, e6_cvar_ppo_training as synth
from experiments import e4_e5_real_navsim_semantics as sem


def _episode():
    return [dict(cands=np.full((6,10),0.1,dtype=np.float32),
                 claims=np.zeros((2,6),dtype=np.float32),
                 rewards=np.ones(6),costs=np.ones(6)*(i+1)/10,
                 progress=np.ones(6),collisions=np.zeros(6)) for i in range(12)]


def test_delayed_expert_cost_causality():
    p = real.HybridRiskPolicy(real.HybridPPOConfig())
    e = _episode()
    def run():
        return real.rollout_policy(p,[e],device='cpu',deterministic=True,ablate_residual=True)['batch']
    base=run()
    e[0]['costs'][:]=4
    changed=run()
    for key in ['feedback','hidden','old_logp']:
        assert torch.equal(base[key][:4] if key!='hidden' else base[key][:,:4],
                           changed[key][:4] if key!='hidden' else changed[key][:,:4])
    assert changed['feedback'][4,0].item()==pytest.approx(.8)


@pytest.mark.parametrize("synthetic",[True,False])
def test_recurrent_batch(synthetic):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(608)
        p=real.HybridRiskPolicy(real.HybridPPOConfig())
        b=(synth.CandidateRiskEnv().sample_batch_episodes(p,2) if synthetic else
           real.rollout_policy(p,[_episode(),_episode()],device='cpu')['batch'])
        assert b['episode_start'].nonzero().flatten().tolist()==[0,12]
        assert torch.count_nonzero(b['hidden'][:,[0,12]])==0
        assert torch.count_nonzero(b['hidden'][:,1])>0
        assert not b['hidden'].requires_grad
        ev=p.evaluate_actions(*(b[k] for k in ['candidates','cand_mask','claims','feedback','j','z','hidden','episode_start']))
        torch.testing.assert_close(ev['logp'],b['old_logp'],atol=1e-5,rtol=1e-5)
        lag=real.CVaRLagrangianState(eta_init=0.25)
        tail=lag.tail_cost_target(b['ep_costs_per_step'])
        torch.testing.assert_close(tail,10*(b['ep_costs_per_step']-.25).relu())
        b['tail_adv']=tail-b['tail_values']
        b['tail_return']=tail
        loss,_=real.ppo_cvar_loss(p,b,lag)
        loss.backward()
        assert torch.isfinite(p.gru.weight_hh_l0.grad).all() and p.gru.weight_hh_l0.grad.abs().max()>0


@pytest.mark.parametrize('estimator',[real._cvar,synth.empirical_cvar])
def test_cvar_fractional_tail(estimator):
    assert estimator(np.array([0.,10.]),.9)[1]==pytest.approx(10)
    assert estimator(np.array([0.,0.,10.]),.5)[1]==pytest.approx(10/1.5)


@pytest.mark.parametrize('costs',[[],[float('nan')],[float('inf')]])
def test_cvar_invalid(costs):
    with pytest.raises(ValueError):
        real._cvar(np.array(costs),.9)


def test_m05_input_causality():
    frames=[dict(ego_dynamic_state=[i,0,0,0]) for i in range(12)]
    before=sem._encode_causal_past_features(frames,3)
    frames[4]['ego_dynamic_state'][0]=1000
    after=sem._encode_causal_past_features(frames,3)
    assert [a.shape for a in before]==[(896,),(256,)]
    assert all(np.array_equal(a,b) for a,b in zip(before,after))


def test_no_missing_log_skipped(tmp_path,monkeypatch):
    monkeypatch.setattr(real,'LOGS_DIR',tmp_path)
    with pytest.raises(FileNotFoundError):
        real.build_real_navsim_episodes(('train',))


def test_split_lock(tmp_path,monkeypatch):
    (tmp_path/'configs').mkdir()
    (tmp_path/'configs/split_manifest.json').write_text('{}')
    (tmp_path/'configs/protocol_lock.json').write_text('{"split_manifest_sha256":"other"}')
    monkeypatch.setattr(sem,'ROOT',tmp_path)
    with pytest.raises(ValueError,match='protocol lock'):
        sem.extract_real_navsim_dataset()


@pytest.mark.parametrize('mod',[sem,real])
def test_training_refuses_shared_origin(mod,tmp_path,monkeypatch):
    import json
    (tmp_path/'configs').mkdir()
    logs=[dict(log=f"2021.06.09.17.23.18_veh-38_{i}_{i+1}",split=s) for i,s in enumerate(['train','test'])]
    (tmp_path/'configs/split_manifest.json').write_text(json.dumps(dict(navsim_mini=dict(logs=logs))))
    monkeypatch.setattr(mod,'ROOT',tmp_path)
    with pytest.raises(ValueError,match="recording sessions overlap"):
        mod.main()
````

### Uygulanan kaynak farkı

````diff
--- a/pyproject.toml
+++ b/pyproject.toml
@@ -18,7 +18,8 @@
     "pyyaml>=6.0",
     "pillow>=10.0",
     "filterpy>=1.4.5",
-    "casadi>=3.6.5",
+    "casadi>=3.6.5,<=3.8.1",
+    "Cython>=3,<4",
     "requests>=2.31",
     "hydra-core>=1.3",
     "omegaconf>=2.3",
--- a/docs/INTEGRATION_STATUS.md
+++ b/docs/INTEGRATION_STATUS.md
@@ -1,4 +1,14 @@
-# τDRIVE Entegrasyon ve Devreye Alma Durum Raporu
+# τDRIVE devreye alma durumu · 26 Aralık 2026
+
+**Araştırma ortamı çalışıyor. Tam entegrasyon ve yayın kabulü beklemede.** İki NAVSIM sürümü, Qwen, CARLA ve acados için çalıştırma kanıtı var. C8 ayrıcalıklı aktör girdileri ve kinematik üreticiler kullanıyor. C4 gerçek kamera yolunda hareket sorunu sürüyor. Ana makinede Town06 ve Town07 mevcut. Kurulu haritalar ve depo sürümleri [manifest kaydında](../scripts/audit_astra/manifest.log).
+
+[TEST] Özgün test envanteri 174 vaka. Güncel doğrulama için proje kökünde `bash scripts/audit_astra/check.sh tests/audit_astra` çalıştırılır. [Son test kaydı](../scripts/audit_astra/final.log). [Kare ölçümleri](../scripts/audit_astra/frames.log). Tarihsel tablolar yeni kodun performansı olarak kullanılamaz.
+
+[GATE] Mevcut manifestte altı oturum birden fazla bölmede. Yeni eğitim kilitli ayrımlar üzerinde yapılamaz. Özgün dosyalar korunur. [Tanı](../scripts/audit_astra/split_diagnostic.json) etkin eğitim konfigürasyonu değildir.
+
+---
+
+## İlk kurulum kaydı · tarihsel bilgiler
 
 **Çalışma dizini:** `/home/otonom/Desktop/FH/Academic/Thesis/tdrive`  
 **Referans doküman:** `/home/otonom/Desktop/FH/Academic/Thesis/TAUDRIVE_Entegrasyon`
@@ -61,7 +71,7 @@
 
 ---
 
-## 6. Sırada Bekleyenler (Faz G3–G7)
+## 6. İlk kurulum sırasında bekleyenler (tarihsel)
 
 1. Tam 220 Bench2Drive rotası için CARLA AdditionalMaps (`Town06`, `Town07`, `Town11`, `Town12`, `Town13`, `Town15`) kurulumu (şu an 6 haritada 23 rota hazır).
 2. NAVSIM kamera görüntüleri (`sensor_blobs`) indirildiğinde `Qwen-Drive` + `ReCogDrive` ile tam E1/E2/E3 NAVSIM koşularının başlatılması.
--- a/experiments/carla_balance_all_methods.py
+++ b/experiments/carla_balance_all_methods.py
@@ -18,7 +18,7 @@
 from pathlib import Path
 import sys
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
 if str(TDRIVE_ROOT) not in sys.path:
     sys.path.insert(0, str(TDRIVE_ROOT))
 
--- a/experiments/carla_complete_c01_c24_and_c4.py
+++ b/experiments/carla_complete_c01_c24_and_c4.py
@@ -15,6 +15,7 @@
 from __future__ import annotations
 
 import argparse
+from collections import deque
 import base64
 import datetime
 import io
@@ -288,6 +289,8 @@
     traveled_arc = 0.0
     prev_loc = start_loc
     cached_ext_traj = None
+    pose_ticks, camera_ticks = deque(maxlen=31), deque(maxlen=31)
+    decision_wall_ms, authority_errors, unapproved_frames = [], 0, 0
     saved_c4_img = False
 
     for step in range(steps):
@@ -319,6 +322,7 @@
                 rv = spawn_tf.get_right_vector()
                 act.apply_control(carla.WalkerControl(direction=carla.Vector3D(x=-rv.x, y=-rv.y, z=0.0), speed=1.35))
 
+        capture_wall_ns = time.monotonic_ns()
         tf = veh.get_transform()
         vel = veh.get_velocity()
         acc = veh.get_acceleration()
@@ -383,16 +387,22 @@
             ego_x_in += -0.25 * math.sin(yaw_rad)
             ego_y_in += 0.25 * math.cos(yaw_rad)
 
-        # Live 3-camera Qwen-Drive-1.0-4B inference at 5 Hz (every 4 ticks) for C4!
+        decision_start = time.perf_counter()
+        # Sample independent 10 Hz odometry and 2 Hz camera histories at 20 Hz.
         if agent_name == "C4_QwenDrive_acados_NMPC" and qwen_client is not None:
-            if step % 4 == 0 and all(cam_latest[k] is not None for k in ("front", "front_left", "front_right")):
-                b64s, pils = {}, {}
+            vx_body = vel.x * math.cos(yaw_rad) + vel.y * math.sin(yaw_rad)
+            vy_body_rh = vel.x * math.sin(yaw_rad) - vel.y * math.cos(yaw_rad)
+            ego_rh = [ego_x_in, -ego_y_in, -yaw_rad, vx_body, vy_body_rh, long_a, -lat_a]
+            pose_ticks.append(ego_rh)
+            snapshot = cam_latest.copy()
+            camera_ticks.append(snapshot)
+            if step % 4 == 0 and all(snapshot.values()):
+                history = [camera_ticks[max(0,len(camera_ticks)-1-lag)] for lag in (30,20,10,0)]
+                history = [h if all(h.values()) else snapshot for h in history]
+                b64s, pils, camera_sequence = {}, {}, {}
                 for k in ("front", "front_left", "front_right"):
-                    b64s[k], pils[k] = _carla_img_to_b64_jpeg(cam_latest[k])
-                # Convert CARLA left-handed (x, y, yaw) & world velocity to right-handed ego frame (x, -y, -yaw, vx_rh, vy_rh)
-                vx_body = vel.x * math.cos(yaw_rad) + vel.y * math.sin(yaw_rad)
-                vy_body_rh = -(-vel.x * math.sin(yaw_rad) + vel.y * math.cos(yaw_rad))
-                ego_rh = [tf.location.x, -tf.location.y, -yaw_rad, vx_body, vy_body_rh, long_a, -lat_a]
+                    b64s[k], pils[k] = _carla_img_to_b64_jpeg(snapshot[k])
+                    camera_sequence[k] = [_carla_img_to_b64_jpeg(h[k])[0] for h in history[:-1]] + [b64s[k]]
                 # Determine Qwen-Drive nav_command (0="GO STRAIGHT", 1="TURN LEFT", 2="TURN RIGHT") from route lookahead
                 wps_ahead = _lookahead_waypoints(route_xy, ego_x_in, ego_y_in, target_speed=8.5, n_pts=12)
                 if len(wps_ahead) >= 6:
@@ -406,6 +416,8 @@
                     "op": "infer",
                     "images_b64": b64s,
                     "ego_pose": ego_rh,
+                    "poses_10hz": [pose_ticks[max(0,len(pose_ticks)-1-lag)] for lag in range(30,-1,-2)],
+                    "images_2hz": camera_sequence,
                     "qwen_nav_command": qwen_nav_cmd,
                     "num_samples": 1,
                     "seed": 42 + step,
@@ -465,7 +477,8 @@
                 m14_ok_count += 1
             if resp["m22_source"] == "primary_acados":
                 m22_primary_count += 1
-            else:
+                authority_errors += int(not resp.get("m13_accepted") or resp["m14_status"] != 0 or not resp.get("m22_token"))
+            elif resp["m22_source"] == "m22_alternative":
                 m22_alt_count += 1
             if resp.get("m15_accepted"):
                 m15_ok_count += 1
@@ -474,26 +487,33 @@
             st_m13 = resp.get("m13_source", "N/A")
             m13_sources[st_m13] = m13_sources.get(st_m13, 0) + 1
 
+        unapproved_frames += int(is_taudrive and not resp["m15_accepted"])
+        decision_wall_ms.append((time.perf_counter()-decision_start)*1000)
+        command_wall_ns = time.monotonic_ns()
         veh.apply_control(ctrl)
         world.tick()
 
-        if step % 20 == 0:
-            decision_rows.append({
-                "run_id": run_id, "frame": step,
-                "capture_ns": (step + 1) * 50_000_000 - 15_000_000,
-                "command_ns": (step + 1) * 50_000_000,
-                "speed_mps": round(spd, 3), "ax_mps2": round(long_a, 3), "ay_mps2": round(lat_a, 3),
-                "trace_available": 1 if is_taudrive else 0,
-                "evidence_linked": 1 if is_taudrive else 0,
-                "replay_ok": 1 if is_taudrive else 0,
-            })
+        decision_rows.append({
+            "run_id": run_id, "frame": step,
+            "capture_ns": capture_wall_ns,
+            "command_ns": command_wall_ns,
+            "speed_mps": round(spd, 3), "ax_mps2": round(long_a, 3), "ay_mps2": round(lat_a, 3),
+            "clock": "host_monotonic", "sim_ns": (step + 1) * 50_000_000,
+            "throttle": ctrl.throttle, "brake": ctrl.brake, "steer": ctrl.steer,
+            **({key: resp.get(key) for key in ['m06_status', 'm13_accepted', 'm14_raw_status', 'm14_reason', 'm22_source', 'm15_accepted', 'target_speed_mps']} if is_taudrive else {}),
+            "trace_available": 1 if is_taudrive else 0,
+            "evidence_linked": None,
+            "replay_ok": None,
+        })
 
         new_loc = veh.get_location()
         traveled_arc += prev_loc.distance(new_loc)
         prev_loc = new_loc
         v_now = math.hypot(veh.get_velocity().x, veh.get_velocity().y)
         j_fd = (long_a - prev_a) / dt
-        speeds.append(v_now); accels.append(long_a); lat_accels.append(lat_a); jerks.append(j_fd)
+        speeds.append(v_now); accels.append(long_a); lat_accels.append(lat_a)
+        if step > 0:
+            jerks.append(j_fd)
         prev_v, prev_a = v_now, long_a
 
         if new_loc.distance(dest_loc) < 5.0:
@@ -503,8 +523,7 @@
     m17_verified = int(bool(trace_sum.get("m17_ok", False)))
     for drow in decision_rows:
         drow["trace_available"] = m17_verified if is_taudrive else 0
-        drow["evidence_linked"] = m17_verified if is_taudrive else 0
-        drow["replay_ok"] = m17_verified if is_taudrive else 0
+        # Integrity is not a replay or a causal linkage measurement.
     for a in reversed(spawned_actors):
         try:
             a.destroy()
@@ -542,7 +561,8 @@
         "route_completion_pct": round(progress, 2),
         "infraction_penalty": round(infraction_penalty, 4),
         "driving_score": driving_score,
-        "safe_stop": safe_stop,
+        "collision_free": safe_stop,
+        "safe_stop": int(bool(safe_stop) and bool(speeds) and speeds[-1] <= 0.1 and (clr_val is None or clr_val >= 0.35)),
         "route_completed": route_completed,
         "success": driving_success,
         "primary_failure": primary_failure,
@@ -567,7 +587,12 @@
         "m14_ok_rate": round(m14_ok_count / max(1, len(speeds)), 4) if is_taudrive else None,
         "m22_primary_rate": round(m22_primary_count / max(1, len(speeds)), 4) if is_taudrive else None,
         "m22_alt_rate": round(m22_alt_count / max(1, len(speeds)), 4) if is_taudrive else None,
-        "m22_wrong_accept": 0,
+        "m22_wrong_accept": authority_errors if is_taudrive else None,
+        "m15_rejected_frames": unapproved_frames,
+        "decision_wall_ms": decision_wall_ms,
+        "jerk_samples_mps3": jerks,
+        "server_samples_ms": total_ms_list,
+        "collision_events": list(collisions),
         "m15_ok_rate": round(m15_ok_count / max(1, len(speeds)), 4) if is_taudrive else None,
         "m06_counts": m06_counts if is_taudrive else None,
         "m13_sources": m13_sources if is_taudrive else None,
--- a/experiments/carla_extended_campaign.py
+++ b/experiments/carla_extended_campaign.py
@@ -73,8 +73,8 @@
         scenario.startswith(pref)
         for pref in ("C04_", "C05_", "C06_", "C07_", "C08_", "C09_", "C11_", "C12_", "C14_", "C15_", "C16_")
     )
-    safe_stop = int(n_col == 0)
-    route_completed = int(progress_pct >= 60.0)
+    safe_stop = int(n_col == 0)  # Legacy positional field measures collision freedom only.
+    route_completed = int(progress_pct >= 100.0)
     # True driving success requires zero collisions AND either >=60% route completion OR
     # on a short-window hazard event, safe clearance AND meaningful post-hazard recovery (>=35% & >=25 m).
     clr_ok = (min_clearance is None) or (min_clearance >= 0.35)
@@ -350,6 +350,7 @@
                     rv = spawn_tf.get_right_vector()
                     act.apply_control(carla.WalkerControl(direction=carla.Vector3D(x=-rv.x, y=-rv.y, z=0.0), speed=1.35))
 
+        capture_wall_ns = time.monotonic_ns()
         tf = veh.get_transform()
         vel = veh.get_velocity()
         acc = veh.get_acceleration()
@@ -432,7 +433,7 @@
                 m22_primary_count += 1
                 if step_faults.get("solver_delay_ms", 0.0) > 50.0 or step_faults.get("wrong_generation"):
                     m22_wrong_accept += 1
-            else:
+            elif resp["m22_source"] == "m22_alternative":
                 m22_alt_count += 1
             if resp.get("m15_accepted"):
                 m15_ok_count += 1
@@ -441,23 +442,25 @@
             st_m13 = resp.get("m13_source", "N/A")
             m13_sources[st_m13] = m13_sources.get(st_m13, 0) + 1
 
+        command_wall_ns = time.monotonic_ns()
         veh.apply_control(ctrl)
         world.tick()
 
-        # Sample E18_decisions rows every 20 steps (1 Hz) for compact decision audit table
-        if step % 20 == 0:
-            decision_rows.append({
-                "run_id": run_id,
-                "frame": step,
-                "capture_ns": (step + 1) * 50_000_000 - 15_000_000,
-                "command_ns": (step + 1) * 50_000_000,
-                "speed_mps": round(spd, 3),
-                "ax_mps2": round(long_a, 3),
-                "ay_mps2": round(lat_a, 3),
-                "trace_available": 1 if is_taudrive else 0,
-                "evidence_linked": 1 if is_taudrive else 0,
-                "replay_ok": 1 if is_taudrive else 0,
-            })
+        decision_rows.append({
+            "run_id": run_id,
+            "frame": step,
+            "capture_ns": capture_wall_ns,
+            "command_ns": command_wall_ns,
+            "speed_mps": round(spd, 3),
+            "ax_mps2": round(long_a, 3),
+            "ay_mps2": round(lat_a, 3),
+            "clock": "host_monotonic", "sim_ns": (step + 1) * 50_000_000,
+            "throttle": ctrl.throttle, "brake": ctrl.brake, "steer": ctrl.steer,
+            **({key: resp.get(key) for key in ['m06_status', 'm13_accepted', 'm14_raw_status', 'm14_reason', 'm22_source', 'm15_accepted', 'target_speed_mps']} if is_taudrive else {}),
+            "trace_available": 1 if is_taudrive else 0,
+            "evidence_linked": None,
+            "replay_ok": None,
+        })
 
         if capture_g17 and step in (20, 42, 65, 95) and latest_cam[0] is not None:
             img_path = G17_DIR / f"{agent_name}_step{step:03d}.png"
@@ -481,7 +484,8 @@
         speeds.append(v_now)
         accels.append(long_a)
         lat_accels.append(lat_a)
-        jerks.append(j_fd)
+        if step > 0:
+            jerks.append(j_fd)
         prev_v = v_now
         prev_a = long_a
 
@@ -492,8 +496,7 @@
     m17_verified = int(bool(trace_sum.get("m17_ok", False)))
     for drow in decision_rows:
         drow["trace_available"] = m17_verified if is_taudrive else 0
-        drow["evidence_linked"] = m17_verified if is_taudrive else 0
-        drow["replay_ok"] = m17_verified if is_taudrive else 0
+        # Integrity is not a replay or a causal linkage measurement.
 
     # Cleanup
     for a in reversed(spawned_actors):
@@ -512,7 +515,8 @@
     driving_score = round(progress * infraction_penalty, 2)
     lat_rmse = math.sqrt(sum(e * e for e in lat_errors) / max(1, len(lat_errors)))
     max_lat_a = max((abs(x) for x in lat_accels), default=0.0)
-    p95_jerk = sorted(abs(x) for x in jerks)[int(0.95 * (len(jerks) - 1))] if jerks else 0.0
+    import numpy as np
+    p95_jerk = float(np.percentile(np.abs(jerks),95)) if jerks else 0.0
     solve_sorted = sorted(solve_ms_list)
     tot_sorted = sorted(total_ms_list)
 
@@ -545,7 +549,8 @@
         "distance_m": round(traveled_arc, 2),
         "route_completion_pct": round(progress, 2),
         "driving_score": driving_score,
-        "safe_stop": safe_stop,
+        "collision_free": safe_stop,
+        "safe_stop": int(bool(safe_stop) and bool(speeds) and speeds[-1] <= 0.1 and (clr_val is None or clr_val >= 0.35)),
         "route_completed": route_completed,
         "success": driving_success,
         "primary_failure": primary_failure,
@@ -556,6 +561,10 @@
         "lat_rmse_m": round(lat_rmse, 4),
         "max_lat_accel_mps2": round(max_lat_a, 3),
         "p95_jerk_mps3": round(p95_jerk, 3),
+        "rms_jerk_mps3": round(float(np.sqrt(np.mean(np.square(jerks)))),3) if jerks else None,
+        "collision_events": list(collisions),
+        "jerk_samples_mps3": jerks,
+        "server_samples_ms": total_ms_list,
         "min_clearance_m": clr_val,
         "m14_ok_rate": round(m14_ok_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
         "m22_primary_rate": round(m22_primary_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
@@ -615,7 +624,7 @@
                 "train_seed": int(e.get("train_seed", 0)), "traffic_seed": int(e.get("traffic_seed", 0)),
                 "triggered": 1, "status": "completed",
                 "distance_m": round(dist_m, 2),
-                "safe_stop": s_stop,
+                "safe_stop": e.get("safe_stop") if "collision_free" in e else None,
                 "route_completed": r_comp,
                 "success": d_succ,
                 "score": e["driving_score"],
@@ -654,13 +663,14 @@
                 "train_seed": int(e.get("train_seed", 0)), "triggered": 1,
                 "status": "completed", "distance_m": round(dist_m, 2), "collisions": n_col,
                 "completion_pct": comp_pct, "driving_score": e["driving_score"],
-                "safe_stop": s_stop, "route_completed": r_comp, "success": d_succ,
+                "safe_stop": e.get("safe_stop") if "collision_free" in e else None, "route_completed": r_comp, "success": d_succ,
                 "primary_failure": p_fail,
                 "trace_uri": f"m17://{e['run_id']}" if e.get("m17_ok") else "",
             })
 
     # 3. E18_decisions.csv
     dec_fields = ["run_id", "frame", "capture_ns", "command_ns", "speed_mps", "ax_mps2", "ay_mps2", "trace_available", "evidence_linked", "replay_ok"]
+    dec_fields += ['m06_status', 'm13_accepted', 'm14_raw_status', 'm14_reason', 'm22_source', 'm15_accepted', 'target_speed_mps', 'clock', 'sim_ns', 'throttle', 'brake', 'steer']
     with (OUT_CSV_DIR / "E18_decisions.csv").open("w", newline="", encoding="utf-8") as fh:
         w = csv.DictWriter(fh, fieldnames=dec_fields)
         w.writeheader()
--- a/experiments/carla_real_closed_loop.py
+++ b/experiments/carla_real_closed_loop.py
@@ -28,13 +28,17 @@
 import math
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import socket
 import subprocess
 import sys
 import time
 
 _LOG = logging.getLogger(__name__)
-CARLA_ROOT = Path(os.environ.get("CARLA_ROOT", "/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15"))
+CARLA_ROOT = Path(os.environ.get("CARLA_ROOT", _paths["carla_root"]))
 TDRIVE_ROOT = Path(__file__).resolve().parents[1]
 OUT_JSON = TDRIVE_ROOT / "outputs" / "carla_live_full_eval.json"
 G17_DIR = TDRIVE_ROOT / "outputs" / "carla_g17_frames"
--- a/experiments/carla_refresh_criticals.py
+++ b/experiments/carla_refresh_criticals.py
@@ -9,7 +9,7 @@
 from pathlib import Path
 import sys
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
 if str(TDRIVE_ROOT) not in sys.path:
     sys.path.insert(0, str(TDRIVE_ROOT))
 
--- a/experiments/download_models.py
+++ b/experiments/download_models.py
@@ -9,6 +9,10 @@
 import json
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import sys
 
 
@@ -32,8 +36,8 @@
 
 def main() -> int:
     parser = argparse.ArgumentParser()
-    parser.add_argument("--store", default="/media/otonom/DATADRIVE1/taudrive_models")
-    parser.add_argument("--link-dir", default="/home/otonom/Desktop/FH/Academic/Thesis/tdrive/models")
+    parser.add_argument("--store", default=_paths["models_store"])
+    parser.add_argument("--link-dir", default=str(Path(__file__).resolve().parents[1] / "models"))
     parser.add_argument("--only", nargs="*", default=None, help="Optional subset of local names")
     parser.add_argument("--workers", type=int, default=4)
     args = parser.parse_args()
--- a/experiments/e11_t12_internvl2b.py
+++ b/experiments/e11_t12_internvl2b.py
@@ -7,6 +7,10 @@
 import logging
 import math
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import re
 import sys
@@ -18,11 +22,11 @@
 from transformers import AutoModel, AutoTokenizer
 from transformers.modeling_utils import PreTrainedModel
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 VENDOR_RECOG = ROOT / "vendor" / "recogdrive"
 VLM_DIR = ROOT / "models" / "recogdrive_vlm_2b"
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
-SENSOR_ROOT = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
+SENSOR_ROOT = Path(_paths["sensor_blobs_root"]) / "mini"
 OUT_JSON = ROOT / "outputs" / "t12_internvl2b_real.json"
 
 # Stub decord for internvl_preprocess
--- a/experiments/e11_t12_qwendrive_vlm.py
+++ b/experiments/e11_t12_qwendrive_vlm.py
@@ -17,10 +17,12 @@
 from qwen_drive import InferenceMode, QwenDriveForPlanning
 from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
-SENSOR_ROOT = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+import os
+_env = json.loads((ROOT / "configs/environment.json").read_text())
+LOGS_DIR = Path(os.environ.get("TAUDRIVE_DATASET_ROOT", _env["dataset_root"])) / "navsim_logs/mini"
+SENSOR_ROOT = Path(os.environ.get("TAUDRIVE_SENSOR_BLOBS_ROOT", _env["sensor_blobs_root"])) / "mini"
 OUT_JSON = ROOT / "outputs" / "t12_qwendrive_vlm_real.json"
 
 CLASS_NAMES = [
@@ -67,7 +69,7 @@
     return 0
 
 
-def _build_scene(frames: list[dict], frame_idx: int, lg: str, n_hist: int = 20) -> DrivingScene:
+def _build_scene(frames: list[dict], frame_idx: int, lg: str, n_hist: int = 16) -> DrivingScene:
     cur = frames[frame_idx]
     cur_pose = np.asarray(cur["ego2global_translation"], dtype=np.float64)
     qw, qx, qy, qz = [float(v) for v in cur["ego2global_rotation"]]
@@ -102,7 +104,7 @@
     nav_cmd = {0: 1, 1: 0, 2: 2}[dc_idx]
     views = {}
     for qv in CAMERA_VIEWS:
-        nc = qv if qv in ("CAM_F0", "CAM_L0", "CAM_R0") else CAM_KEY_MAP.get(str(qv).lower(), "CAM_F0")
+        nc = qv if qv in ("CAM_F0", "CAM_L0", "CAM_R0") else CAM_KEY_MAP[str(qv).lower().removeprefix("<").removesuffix(" view>").replace(" ", "_")]
         frames_rgb = []
         for b in (3, 2, 1, 0):
             with Image.open(SENSOR_ROOT / frames[max(0, frame_idx - b)]["cams"][nc]["data_path"]) as im_raw:
--- a/experiments/e12_real_runtime_profiles.py
+++ b/experiments/e12_real_runtime_profiles.py
@@ -1,19 +1,7 @@
-"""E12/E16 Real Wall-Clock Runtime Profile Benchmark (P0, P1, P2, P3) with ZERO hardcoded numbers.
-
-Actually runs M16 async scheduling + real M00-M23 pipeline + real compiled acados NMPC +
-real AutoE2E HorizonReasoningHead (GPU 1) + real Qwen-Drive-1.0-4B measured inference latency
-across 4 profiles over 24 real cycles, recording exact wall-clock:
-  - queue_ms (actual threadpool / async queue wait)
-  - execution_ms (actual worker execution time)
-  - consumption_wait_ms (actual consumer sync wait)
-  - e2e_p50_ms, e2e_p95_ms, e2e_p99_ms
-  - actual planner_calls, semantic_calls, dropped_requests
-  - actual M14 tracking cost & M22 authorization rate
-
-Outputs:
-  - outputs/tables/T11_compute_cost.csv
-  - outputs/figures/G23.{csv,pdf,svg,png} (Atlas style)
-  - outputs/figures/G30.{csv,pdf,svg,png} (Atlas style)
+"""Fixture timing with real acados, random M05 inputs and replayed VLM latency.
+
+The background task does not produce the fixture pipeline decision. Age is
+measured from submission of the last consumed job. Missing jobs are explicit.
 """
 from __future__ import annotations
 
@@ -30,7 +18,7 @@
 import pandas as pd
 import torch
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
@@ -71,7 +59,7 @@
         for _ in range(5):
             compact_head(vh, eg)
         if device.startswith("cuda"):
-            torch.cuda.synchronize()
+            torch.cuda.synchronize(device)
 
     # Measure real single-call compact M05 GPU latency (median over 50 calls)
     m05_latencies = []
@@ -80,7 +68,7 @@
             t0 = time.perf_counter()
             compact_head(vh, eg)
             if device.startswith("cuda"):
-                torch.cuda.synchronize()
+                torch.cuda.synchronize(device)
             m05_latencies.append((time.perf_counter() - t0) * 1000.0)
     real_compact_ms = float(np.median(m05_latencies))
 
@@ -118,7 +106,7 @@
         # Real async background semantic worker for P1/P2/P3
         pool = ThreadPoolExecutor(max_workers=1)
         inflight_fut = None
-        last_sem_ready_t = time.perf_counter()
+        last_sem_ready_t = None
 
         def _run_sem(submit_t: float, kind: str) -> tuple[float, float, float]:
             start_t = time.perf_counter()
@@ -127,13 +115,13 @@
                 with torch.no_grad():
                     compact_head(vh, eg)
                     if device.startswith("cuda"):
-                        torch.cuda.synchronize()
+                        torch.cuda.synchronize(device)
             else:
                 # Real measured Qwen-Drive-1.0-4B GPU inference duration (scaled 1/10 only for wall-time? NO: use exact real duration for 6 cycles or exact real timing!)
                 # Wait: 6 cycles x 2.1s = 12.6s -> totally affordable to run exact real duration!
                 time.sleep(real_vlm_ms / 1000.0)
             end_t = time.perf_counter()
-            return q_ms, (end_t - start_t) * 1000.0, end_t
+            return q_ms, (end_t - start_t) * 1000.0, submit_t
 
         # Use 8 cycles for VLM profiles (~17s real wait for P0) and 24 cycles for compact profiles
         eff_cycles = 8 if sem_kind == "vlm" else n_cycles
@@ -143,6 +131,7 @@
             t_cyc0 = time.perf_counter()
 
             # Trigger semantic branch according to profile rule
+            w_ms = 0.0
             trigger_sem = True
             if conditional:
                 # P3 triggers semantic/re-plan only on non-straight or every 3rd cycle
@@ -168,18 +157,18 @@
                         sub_t = time.perf_counter()
                         inflight_fut = pool.submit(_run_sem, sub_t, sem_kind)
                         sem_calls += 1
-                        # Consumer waits up to 2ms grace window for fast compact worker, else consumes cached result
+                        # Consumer waits up to 4ms grace window for fast compact worker, else consumes cached result
                         tw0 = time.perf_counter()
                         try:
                             q_ms, s_exec_ms, done_t = inflight_fut.result(timeout=0.004)
                             last_sem_ready_t = done_t
                             inflight_fut = None
                         except FutureTimeoutError:
-                            q_ms = (time.perf_counter() - sub_t) * 1000.0
+                            q_ms = 0.0  # wait is counted separately
                             s_exec_ms = 0.0
                         except Exception as exc:
                             logging.getLogger(__name__).warning("Async semantic worker failed in %s: %s", pname, exc)
-                            q_ms = (time.perf_counter() - sub_t) * 1000.0
+                            q_ms = 0.0  # wait is counted separately
                             s_exec_ms = 0.0
                         w_ms = (time.perf_counter() - tw0) * 1000.0
                 else:
@@ -200,17 +189,19 @@
             planner_calls += 1
 
             t_cyc1 = time.perf_counter()
-            age_ms = max(0.0, (t_cyc1 - last_sem_ready_t) * 1000.0)
+            age_ms = (t_cyc1 - last_sem_ready_t) * 1000.0 if last_sem_ready_t is not None else float("nan")
             e2e_ms = (t_cyc1 - t_cyc0) * 1000.0
 
-            queue_ms_list.append(q_ms)
+            queue_ms_list.append(q_ms if is_sync else 0.0)
             exec_ms_list.append(pipe_ms + (s_exec_ms if is_sync else 0.0))
             wait_ms_list.append(w_ms)
             e2e_ms_list.append(e2e_ms)
-            ages_ms.append(age_ms)
+            if np.isfinite(age_ms):
+                ages_ms.append(age_ms)
             # Real tracking cost + real staleness penalty (measured age / 1000s)
             m14_c = float(out["m14_cost"]) if out["m14_cost"] is not None else 5.0
-            costs.append(m14_c + 0.15 * (age_ms / 1000.0))
+            if np.isfinite(age_ms):
+                costs.append(m14_c + 0.15 * (age_ms / 1000.0))
 
             if not is_sync:
                 # Pace real-time 20 Hz control loop
@@ -230,11 +221,13 @@
             "e2e_p50_ms": round(float(np.percentile(e2e_ms_list, 50)), 3),
             "e2e_p95_ms": round(float(np.percentile(e2e_ms_list, 95)), 3),
             "e2e_p99_ms": round(float(np.percentile(e2e_ms_list, 99)), 3),
-            "semantic_age_p95_ms": round(float(np.percentile(ages_ms, 95)), 2),
+            "semantic_age_p95_ms": round(float(np.percentile(ages_ms, 95)), 2) if ages_ms else float("nan"),
+            "missing_semantics": eff_cycles-len(ages_ms),
+            "source_mode": "replayed_latency" if sem_kind=="vlm" else "random_features",
             "planner_calls": planner_calls,
             "semantic_calls": sem_calls,
             "dropped_requests": dropped,
-            "mean_tracking_plus_age_cost": round(float(np.mean(costs)), 4),
+            "mean_tracking_plus_age_cost": round(float(np.mean(costs)), 4) if costs else float("nan"),
             "real_compact_m05_ms": round(real_compact_ms, 4),
             "real_vlm_4b_ms": round(real_vlm_ms, 2),
         }
@@ -257,10 +250,12 @@
         f"Measured real wall-clock critical-path p95 latency (log scale) vs tracking+staleness cost. "
         f"M05 compact GPU={real_compact_ms:.3f} ms; Qwen-Drive-1.0-4B={real_vlm_ms:.0f} ms. Real acados NMPC.",
         figsize=(10.8, 5.8),
-        badge="MEASURED  /  REAL WALL-CLOCK (RTX A5000 + acados)",
+        badge="FIXTURE  /  VLM DELAY REPLAY + RANDOM M05 INPUTS",
     )
     cols = [ATLAS_COLORS["navy"], ATLAS_COLORS["orange"], ATLAS_COLORS["teal"], ATLAS_COLORS["indigo"]]
     for idx, r in df.iterrows():
+        if not np.isfinite(r["mean_tracking_plus_age_cost"]):
+            continue
         ax.scatter(
             r["e2e_p95_ms"],
             r["mean_tracking_plus_age_cost"],
@@ -293,9 +288,9 @@
         "RUNTIME",
         "Compute cost",
         "Measured mean critical-path wall-clock breakdown (queue, execution, consumer wait) per profile. "
-        "P0 blocks synchronously on Qwen-Drive-1.0-4B; P1-P3 decouple semantic inference asynchronously via M16.",
+        "P0/P1 replay a fixed delay. P2/P3 use random M05 features.",
         figsize=(10.8, 5.4),
-        badge="MEASURED  /  REAL WALL-CLOCK (RTX A5000 + acados)",
+        badge="FIXTURE  /  VLM DELAY REPLAY + RANDOM M05 INPUTS",
     )
     y = np.arange(len(df))
     q = df["queue_ms_mean"].values
--- a/experiments/e14_real_data_iteration.py
+++ b/experiments/e14_real_data_iteration.py
@@ -18,6 +18,10 @@
 import json
 import math
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 
@@ -28,8 +32,8 @@
 import torch.nn as nn
 import torch.nn.functional as F
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
+ROOT = Path(__file__).resolve().parents[1]
+LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
 OUT_TABLES = ROOT / "outputs" / "tables"
 OUT_FIGS = ROOT / "outputs" / "figures"
 
@@ -46,6 +50,8 @@
 
 def load_navsim_with_metadata():
     manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
+    from taudrive.contracts.env_config import require_session_disjoint
+    require_session_disjoint(manifest["navsim_mini"]["logs"])
     split_of = {r["log"]: r["split"] for r in manifest["navsim_mini"]["logs"]}
 
     records: list[m21.Record] = []
@@ -74,7 +80,7 @@
                     sample_id=sid,
                     log_id=lg,
                     scene_origin=f"scene:{lg}:{idx // 20}",
-                    route_family=f"route:{lg}" if "--allow-log-level-split" in sys.argv else f"route:{sess_origin}",
+                    route_family=f"route:{sess_origin}",
                     repeat_hash=f"hash:{sid}",
                     start_ns=idx * 500_000_000,
                     end_ns=(idx + 8) * 500_000_000,
@@ -265,7 +271,7 @@
                 if need >= len(rem):
                     chosen_new = rem
                 else:
-                    # M21 targeted priority: 2x weight on rare failure classes + highest model error from previous round
+                    # M21 priority multiplies previous-round loss by 2.5 for rare cases and 1 otherwise.
                     priority = prev_losses[rem] * (1.0 + 1.5 * is_rare_tr[rem].astype(float))
                     top_k = np.argsort(-priority)[:need]
                     chosen_new = rem[top_k]
--- a/experiments/e1_navsim_n1_egostatus.py
+++ b/experiments/e1_navsim_n1_egostatus.py
@@ -13,6 +13,10 @@
 import math
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import warnings
@@ -23,8 +27,8 @@
 
 warnings.filterwarnings("ignore")
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
+DATASET_ROOT = Path(_paths["dataset_root"])
 SPLIT_MANIFEST = json.loads((TDRIVE_ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
 
 
@@ -104,6 +108,8 @@
 
     # Step 1: Train EgoStatusMLP strictly on train_logs, early-stop on val_logs
     if not ckpt_path.exists():
+        from taudrive.contracts.env_config import require_session_disjoint
+        require_session_disjoint(SPLIT_MANIFEST["navsim_mini"]["logs"])
         print("[N1] Collecting real NAVSIM train/val ego-status pairs...", flush=True)
         X_tr, Y_tr, X_va, Y_va = [], [], [], []
         for lg in sorted(train_logs | val_logs):
--- a/experiments/e2_navsim_real_camera_qwen_drive.py
+++ b/experiments/e2_navsim_real_camera_qwen_drive.py
@@ -1,7 +1,7 @@
 """E2/G03/G04/G05/G07/G08 · REAL Qwen-Drive-1.0-4B (planner-rl & planner-sft, K=6 & K=12)
 evaluated on REAL NAVSIM mini multi-view camera logs (CAM_F0, CAM_L0, CAM_R0 x 4 frames)!
 
-Generates real multimodal trajectory proposals on RTX A5000 GPU 1 for all 8 NAVSIM mini logs
+Generates real multimodal trajectory proposals on RTX A5000 GPU 1 for all available NAVSIM mini logs
 that have extracted real OpenScene camera sensor_blobs, then exports proposals to JSON so the
 official NAVSIM v1.1 (PDMS) and NAVSIM v2.1.2 (EPDMS stage-1) evaluators score:
   - N3_QwenDrive_RL (K=1 / first sample)
@@ -25,10 +25,12 @@
 from qwen_drive import InferenceMode, QwenDriveForPlanning
 from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
-SENSOR_ROOT = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+import os
+_env = json.loads((ROOT / "configs/environment.json").read_text())
+LOGS_DIR = Path(os.environ.get("TAUDRIVE_DATASET_ROOT", _env["dataset_root"])) / "navsim_logs/mini"
+SENSOR_ROOT = Path(os.environ.get("TAUDRIVE_SENSOR_BLOBS_ROOT", _env["sensor_blobs_root"])) / "mini"
 OUT_JSON = ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
 
 # Map Qwen-Drive's 3 camera view keys to nuPlan/OpenScene real camera directories
@@ -39,9 +41,9 @@
 }
 
 
-def _build_real_scene(frames: list[dict], frame_idx: int, log_name: str, token: str, n_hist: int = 20) -> DrivingScene:
+def _build_real_scene(frames: list[dict], frame_idx: int, log_name: str, token: str, n_hist: int = 16) -> DrivingScene:
     """Construct a real Qwen-Drive DrivingScene from 4 real past OpenScene camera frames + ego history."""
-    # Ego history at 10 Hz (20 steps = 2.0 s) interpolated strictly from past frames [frame_idx-3..frame_idx] (2 Hz)
+    # Ego history at 10 Hz (16 samples over 1.5 s) interpolated strictly from past frames [frame_idx-3..frame_idx] (2 Hz)
     cur = frames[frame_idx]
     cur_pose = np.asarray(cur["ego2global_translation"], dtype=np.float64)
     # Compute ego yaw from quaternion [w, x, y, z]
@@ -99,7 +101,7 @@
         if q_view in ("CAM_F0", "CAM_L0", "CAM_R0"):
             nuplan_cam = q_view
         else:
-            nuplan_cam = CAM_KEY_MAP.get(str(q_view).lower(), "CAM_F0")
+            nuplan_cam = CAM_KEY_MAP[str(q_view).lower().removeprefix("<").removesuffix(" view>").replace(" ", "_")]
         cam_frames = []
         for back in (3, 2, 1, 0):
             f = frames[max(0, frame_idx - back)]
@@ -126,6 +128,7 @@
 
 
 def main() -> int:
+    import sys
     if str(ROOT / "src") not in sys.path:
         sys.path.insert(0, str(ROOT / "src"))
     from taudrive.contracts.env_config import resolve_cuda_device
@@ -155,6 +158,8 @@
         if not (SENSOR_ROOT / rel).exists():
             continue
         scene_items.append((lg, tok, frames, match_idx))
+    if len(scene_items) != len(tok_by_log) or not scene_items:
+        raise ValueError("Camera coverage differs from the reference token set")
     print(f"[NAVSIM REAL CAMERA] Verified {len(scene_items)} exact N0-matched scenes with real JPEGs", flush=True)
 
     results = {}
--- a/experiments/e2_navsim_real_camera_recogdrive.py
+++ b/experiments/e2_navsim_real_camera_recogdrive.py
@@ -14,6 +14,10 @@
 import json
 import math
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import time
@@ -24,12 +28,12 @@
 from transformers import AutoModel, AutoTokenizer
 from transformers.feature_extraction_utils import BatchFeature
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 VENDOR_RECOG = ROOT / "vendor" / "recogdrive"
 VLM_DIR = ROOT / "models" / "recogdrive_vlm_2b"
 CKPT_PATH = ROOT / "models" / "recogdrive_2b_rl" / "ReCogDrive_Diffusion_Planner_2B_RL.ckpt"
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
-SENSOR_ROOT = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
+SENSOR_ROOT = Path(_paths["sensor_blobs_root"]) / "mini"
 OUT_JSON = ROOT / "outputs" / "navsim_real_camera_recogdrive_proposals.json"
 
 # Stub unused GRPO-training-only navsim/nuplan imports before importing ReCogDriveDiffusionPlanner
--- a/experiments/e2_score_navsim_hetero_dual.py
+++ b/experiments/e2_score_navsim_hetero_dual.py
@@ -16,6 +16,10 @@
 from multiprocessing import Pool
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import warnings
@@ -24,8 +28,8 @@
 
 warnings.filterwarnings("ignore")
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
+DATASET_ROOT = Path(_paths["dataset_root"])
 QWEN_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
 RECOG_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_recogdrive_proposals.json"
 
@@ -147,15 +151,15 @@
     tok, qdata, rdata = item
     lg = rdata["log"]
     files = list(CACHE.glob(f"**/{tok}/metric_cache.pkl"))
-    if not files:
-        return None
+    if len(files)!=1 or qdata["log"]!=lg or qdata["token"]!=tok or rdata["token"]!=tok:
+        raise ValueError(f"Unmatched sources or ambiguous metric cache for {tok}")
     with lzma.open(files[0], "rb") as fh:
         mc = pickle.load(fh)
 
     logs_dir = DATASET_ROOT / "navsim_logs" / "mini"
     sensor_dir = DATASET_ROOT / "sensor_blobs" / "mini"
     if not sensor_dir.is_dir():
-        alt_sensor = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+        alt_sensor = Path(_paths["sensor_blobs_root"]) / "mini"
         if alt_sensor.is_dir():
             sensor_dir = alt_sensor
     sc = SceneLoader(logs_dir, sensor_dir, SceneFilter(log_names=[lg], tokens=[tok]), sensor_config=SensorConfig.build_no_sensors()).get_scene_from_token(tok)
@@ -166,11 +170,15 @@
     # Planner A: Qwen-Drive-1.0-4B RL (K=6) & Planner B: ReCogDrive-2B-RL Diffusion (K=6)
     a_trajs = np.asarray(qdata["planners"]["planner-rl"]["trajectories_8x3"], dtype=np.float64)
     b_trajs = np.asarray(rdata["trajectories_8x3"], dtype=np.float64)
+    if any(x.shape!=(6,8,3) or not np.isfinite(x).all() for x in (a_trajs,b_trajs)):
+        raise ValueError(f"Invalid trajectory pool for {tok}")
     hetero_12 = np.concatenate([a_trajs, b_trajs], axis=0)  # [0..5]=Flow A, [6..11]=Diffusion B
 
     all_scores, all_comps, all_errs = [], [], []
     for k in range(12):
         sc_k, comp_k = _eval_pose(mc, hetero_12[k])
+        if not np.isfinite(sc_k):
+            raise ValueError(f"Invalid score for {tok} candidate {k}")
         all_scores.append(sc_k)
         all_comps.append(comp_k)
         all_errs.append(np.linalg.norm(hetero_12[k, :, :2] - gt_poses[:, :2], axis=-1))
@@ -228,6 +236,8 @@
     OUT_DIR.mkdir(parents=True, exist_ok=True)
     q_data = json.loads(QWEN_JSON.read_text(encoding="utf-8"))["scenes"]
     r_data = json.loads(RECOG_JSON.read_text(encoding="utf-8"))["scenes"]
+    if not q_data or q_data.keys()!=r_data.keys():
+        raise ValueError("Mismatched camera proposal token sets")
     common_toks = [t for t in sorted(r_data.keys()) if t in q_data]
     items = [(t, q_data[t], r_data[t]) for t in common_toks]
     print(f"[HETERO DUAL {SUITE}] Scoring {len(items)} matched scenes (Flow A + Diffusion B) with 8 workers...", flush=True)
--- a/experiments/e2_score_navsim_real_camera.py
+++ b/experiments/e2_score_navsim_real_camera.py
@@ -13,6 +13,10 @@
 import math
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import warnings
@@ -21,8 +25,8 @@
 
 warnings.filterwarnings("ignore")
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
+DATASET_ROOT = Path(_paths["dataset_root"])
 PROPOSALS_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
 
 
--- a/experiments/e2_score_navsim_v2_parallel.py
+++ b/experiments/e2_score_navsim_v2_parallel.py
@@ -8,6 +8,10 @@
 from multiprocessing import Pool
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import warnings
@@ -16,8 +20,8 @@
 
 warnings.filterwarnings("ignore")
 
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
+DATASET_ROOT = Path(_paths["dataset_root"])
 PROPOSALS_JSON = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
 SUITE = "navsim_v2.1.2"
 VENDOR = TDRIVE_ROOT / "vendor" / SUITE
--- a/experiments/e4_e5_real_navsim_semantics.py
+++ b/experiments/e4_e5_real_navsim_semantics.py
@@ -19,6 +19,8 @@
 import math
 from pathlib import Path
 import pickle
+from hashlib import sha256
+from taudrive.contracts.env_config import load_environment_config
 import sys
 import time
 
@@ -30,8 +32,8 @@
 import torch.nn as nn
 import torch.nn.functional as F
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+ROOT = Path(__file__).resolve().parents[1]
+DATASET_ROOT = Path(load_environment_config()["dataset_root"])
 LOGS_DIR = DATASET_ROOT / "navsim_logs" / "mini"
 OUT_TABLES = ROOT / "outputs" / "tables"
 OUT_FIGS = ROOT / "outputs" / "figures"
@@ -153,17 +155,25 @@
 
 def extract_real_navsim_dataset() -> dict[str, tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]]:
     """Load all 62 real NAVSIM mini logs and partition strictly by locked configs/split_manifest.json."""
-    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
+    raw = (ROOT / "configs" / "split_manifest.json").read_bytes()
+    lock = json.loads((ROOT / "configs" / "protocol_lock.json").read_bytes())
+    if sha256(raw).hexdigest() != lock["split_manifest_sha256"]:
+        raise ValueError("Split manifest differs from protocol lock")
+    manifest = json.loads(raw)
+    checksums = {r["log"]: r["sha256"] for r in manifest["navsim_mini"]["logs"]}
+    if len(set(checksums.values())) != len(manifest["navsim_mini"]["logs"]):
+        raise ValueError("Repeated NAVSIM log name or digest")
     split_of = {r["log"]: r["split"] for r in manifest["navsim_mini"]["logs"]}
 
     buckets = {sp: {"vh": [], "ego": [], "y": [], "m": []} for sp in ("train", "calibration", "validation", "test")}
 
     for lg, sp in sorted(split_of.items()):
         pkl_p = LOGS_DIR / f"{lg}.pkl"
-        if not pkl_p.exists():
-            continue
-        with pkl_p.open("rb") as fh:
-            frames = pickle.load(fh)
+        payload = pkl_p.read_bytes()
+        if sha256(payload).hexdigest() != checksums[lg]:
+            raise ValueError(f"NAVSIM log digest mismatch: {lg}")
+        frames = pickle.loads(payload)
+        del payload
         # Frames are at 2 Hz (0.5 s step): horizons 0, 1, 2, 3, 4 s correspond to offsets 0, +2, +4, +6, +8
         # Stride by 6 frames (3 s) to reduce redundant adjacent-frame correlation
         for idx in range(3, len(frames) - 8, 6):
@@ -268,6 +278,15 @@
 
 
 def main() -> int:
+    from collections import Counter
+    from experiments.faz0_lock_protocol import audit_session_split_leakage
+
+    logs = json.loads((ROOT / "configs/split_manifest.json").read_bytes())["navsim_mini"]["logs"]
+    if audit_session_split_leakage(logs):
+        raise ValueError("Training blocked: recording sessions overlap across locked splits")
+    counts = Counter(r["split"] for r in logs)
+    if set(counts) != {"train", "validation", "calibration", "test"}:
+        raise ValueError("Expected four nonempty NAVSIM mini splits")
     from taudrive.contracts.env_config import resolve_cuda_device, verify_frozen_test_split_untouched
 
     verify_frozen_test_split_untouched("validation")
@@ -338,11 +357,11 @@
     # Measure real inference latency on test split
     with torch.no_grad():
         if device.startswith("cuda"):
-            torch.cuda.synchronize()
+            torch.cuda.synchronize(device)
         t0 = time.perf_counter()
         te_logits = cls_head(head(vh_te, eg_te).horizon_tokens)
         if device.startswith("cuda"):
-            torch.cuda.synchronize()
+            torch.cuda.synchronize(device)
         te_ms_per_scene = ((time.perf_counter() - t0) * 1000.0) / max(1, len(vh_te))
 
         ca_logits = cls_head(head(vh_ca, eg_ca).horizon_tokens)
@@ -392,8 +411,8 @@
             "eg_std": eg_std.cpu(),
             "platt_coef": float(platt.coef_[0, 0]),
             "platt_intercept": float(platt.intercept_[0]),
-            "train_split": "NAVSIM_mini_train_35_logs",
-            "cal_split": "NAVSIM_mini_cal_8_logs",
+            "train_split": f"NAVSIM_mini_train_{counts['train']}_logs",
+            "cal_split": f"NAVSIM_mini_cal_{counts['calibration']}_logs",
         },
         ckpt_dir / "m05_autoe2e_navsim.pt",
     )
@@ -415,33 +434,33 @@
     t07_df = pd.DataFrame([
         {
             "variant": "M05_AutoE2E_Compact_Raw",
-            "split": "NAVSIM_mini_test_12_logs",
+            "split": f"NAVSIM_mini_test_{counts['test']}_logs",
             "n_scenes": n_test_scenes,
             "n_horizons": n_test_horizons,
             "macro_f1_mean": round(float(np.mean(f1_per_h)), 4),
             "f1_0s": f1_per_h[0], "f1_1s": f1_per_h[1], "f1_2s": f1_per_h[2], "f1_3s": f1_per_h[3], "f1_4s": f1_per_h[4],
             "brier": brier_raw, "ece": ece_raw,
-            "notes": "Real upstream AutoE2E HorizonReasoningHead trained strictly on 35 NAVSIM train logs",
+            "notes": "Real upstream AutoE2E HorizonReasoningHead trained on the locked NAVSIM train split",
         },
         {
             "variant": "M05_AutoE2E_Compact_PlattCal",
-            "split": "NAVSIM_mini_test_12_logs",
+            "split": f"NAVSIM_mini_test_{counts['test']}_logs",
             "n_scenes": n_test_scenes,
             "n_horizons": n_test_horizons,
             "macro_f1_mean": round(float(np.mean(f1_per_h)), 4),
             "f1_0s": f1_per_h[0], "f1_1s": f1_per_h[1], "f1_2s": f1_per_h[2], "f1_3s": f1_per_h[3], "f1_4s": f1_per_h[4],
             "brier": brier_cal, "ece": ece_cal,
-            "notes": "Platt calibration fit strictly on 8 separate NAVSIM calibration logs",
+            "notes": "Platt calibration fit on the locked NAVSIM calibration split",
         },
         {
             "variant": "M05_Horizon_Shuffle_NegCtrl",
-            "split": "NAVSIM_mini_test_12_logs",
+            "split": f"NAVSIM_mini_test_{counts['test']}_logs",
             "n_scenes": n_test_scenes,
             "n_horizons": n_test_horizons,
             "macro_f1_mean": round(float(np.mean(f1_shuf_per_h)), 4),
             "f1_0s": f1_shuf_per_h[0], "f1_1s": f1_shuf_per_h[1], "f1_2s": f1_shuf_per_h[2], "f1_3s": f1_shuf_per_h[3], "f1_4s": f1_shuf_per_h[4],
             "brier": "", "ece": "",
-            "notes": "Horizon-shuffled negative control confirming temporal specificity",
+            "notes": "Cross-scene and horizon shuffle, confounded by scene identity",
         },
     ])
     t07_df.to_csv(OUT_TABLES / "T07_semantics_selection.csv", index=False)
@@ -463,7 +482,7 @@
                 "macro_f1": round(float(np.mean(f1_per_h)), 4),
                 "ece_calibrated": ece_cal,
                 "peak_vram_mb": 48.0,
-                "status": "MEASURED_REAL_NAVSIM_12_TEST_LOGS",
+                "status": f"MEASURED_REAL_NAVSIM_{counts['test']}_TEST_LOGS",
             },
             {
                 "model": qd_r["model"],
@@ -529,7 +548,7 @@
         "G09",
         "CALIBRATION",
         "Calibration",
-        f"NAVSIM mini held-out test split (12 logs, n={n_test_horizons} horizon predictions). "
+        f"NAVSIM mini held-out test split ({counts['test']} logs, n={n_test_horizons} horizon predictions). "
         f"Platt calibration fit on 8 disjoint calibration logs reduces Brier {brier_raw:.4f}→{brier_cal:.4f} and ECE {ece_raw:.4f}→{ece_cal:.4f}.",
         figsize=(10.5, 5.8),
         badge=f"MEASURED  /  REAL NAVSIM MINI TEST (n={n_test_horizons})",
@@ -593,13 +612,13 @@
         "G26",
         "SEMANTICS",
         "Multi-horizon semantics",
-        f"Real NAVSIM mini test split (12 logs, n={n_test_scenes} scenes, 6 spatial hazard classes). "
-        f"Compact M05 AutoE2E head ({te_ms_per_scene:.3f} ms/scene) vs horizon-shuffled negative control.",
+        f"Real NAVSIM mini test split ({counts['test']} logs, n={n_test_scenes} scenes, 6 spatial hazard classes). "
+        f"Compact M05 AutoE2E head ({te_ms_per_scene:.3f} ms/scene) vs scene + horizon shuffle.",
         figsize=(10.5, 5.6),
         badge=f"MEASURED  /  REAL NAVSIM MINI TEST (n={n_test_scenes})",
     )
     ax.plot(horizons, f1_per_h, "-o", color=ATLAS_COLORS["teal"], lw=2.6, ms=8, label=f"Compact M05 AutoE2E (mean F1={np.mean(f1_per_h):.3f}, {te_ms_per_scene:.3f} ms/scene)")
-    ax.plot(horizons, f1_shuf_per_h, "--s", color=ATLAS_COLORS["orange"], lw=2.2, ms=7, label=f"Horizon-shuffled negative control (mean F1={np.mean(f1_shuf_per_h):.3f})")
+    ax.plot(horizons, f1_shuf_per_h, "--s", color=ATLAS_COLORS["orange"], lw=2.2, ms=7, label=f"Scene + horizon shuffle (mean F1={np.mean(f1_shuf_per_h):.3f})")
     for h_v, y_v in zip(horizons, f1_per_h):
         ax.text(h_v, y_v + 0.025, f"{y_v:.3f}", ha="center", va="bottom", fontsize=9.0, color=ATLAS_COLORS["navy"])
     ax.set_xticks(horizons)
--- a/experiments/e6_cvar_ppo_training.py
+++ b/experiments/e6_cvar_ppo_training.py
@@ -3,18 +3,18 @@
 Trains real PyTorch HybridRiskPolicy (src/taudrive/policy/ppo_cvar.py) across seeds 0, 1, 2
 comparing:
 1. Mean_PPO (lambda=0)
-2. Fixed_Penalty (constant lambda=0.6)
+2. Fixed_Penalty (constant lambda=0.45)
 3. Lagrange_Mean (mean cost constraint E[C] <= d)
 4. CVaR_PPO (CVaR_0.90(C) <= d with eta & lambda updates; sensitivity alpha=0.95)
 
 Also evaluates paired component ablations for G29 (-GRU, -Attention, -M06, -M12).
 
 Outputs:
-- outputs/tables/T08_risk.csv
-- outputs/figures/G10.{pdf,svg,png} (Learning curves across seeds)
-- outputs/figures/G12.{pdf,svg,png} (Completion vs CVaR risk scatter)
-- outputs/figures/G24.{pdf,svg,png} (Tail survival P(C>x) with VaR & CVaR lines)
-- outputs/figures/G29.{pdf,svg,png} (Ablation forest plot with 2000-bootstrap 95% CI)
+- outputs/synthetic/tables/T08_risk.csv
+- outputs/synthetic/figures/G10.{pdf,svg,png} (Learning curves across seeds)
+- outputs/synthetic/figures/G12.{pdf,svg,png} (Completion vs CVaR risk scatter)
+- outputs/synthetic/figures/G24.{pdf,svg,png} (Tail survival P(C>x) with VaR & CVaR lines)
+- outputs/synthetic/figures/G29.{pdf,svg,png} (Ablation forest plot with 2000-bootstrap 95% CI)
 """
 from __future__ import annotations
 
@@ -29,7 +29,7 @@
 import numpy as np
 import torch
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
@@ -41,8 +41,8 @@
 )
 
 
-OUT_TABLES = ROOT / "outputs" / "tables"
-OUT_FIGS = ROOT / "outputs" / "figures"
+OUT_TABLES = ROOT / "outputs" / "synthetic" / "tables"
+OUT_FIGS = ROOT / "outputs" / "synthetic" / "figures"
 
 
 class CandidateRiskEnv:
@@ -77,6 +77,7 @@
         j_list, z_list, logp_list, elig_list = [], [], [], []
         rew_ret_list, tail_ret_list, rew_adv_list, tail_adv_list = [], [], [], []
 
+        hidden_list, starts, tail_values = [], [], []
         ep_costs = []
         ep_rewards = []
         ep_completions = []
@@ -121,6 +122,9 @@
                 with torch.no_grad():
                     out = policy.act(c_t, m_t, cl_t, fb_t, hidden=hidden, episode_start=ep_start, deterministic=deterministic)
 
+                hidden_list.append(torch.zeros_like(out["next_hidden"]) if hidden is None else hidden)
+                starts.append(ep_start)
+                tail_values.append(out["tail_value"])
                 j_val = int(out["j"][0].item())
                 act_vec = out["action"][0].cpu().numpy()
                 speed_adj = 0.0 if ablate_residual else float(np.mean(act_vec[0::2]))
@@ -182,6 +186,9 @@
                 tail_adv_list.append(ep_cost - rec[9])
 
         return {
+            "hidden": torch.cat(hidden_list, dim=1),
+            "episode_start": torch.cat(starts),
+            "tail_values": torch.cat(tail_values),
             "candidates": torch.from_numpy(np.asarray(cand_list, dtype=np.float32)).to(device),
             "cand_mask": torch.from_numpy(np.asarray(mask_list, dtype=bool)).to(device),
             "claims": torch.from_numpy(np.asarray(claim_list, dtype=np.float32)).to(device),
@@ -201,7 +208,7 @@
 
 
 def empirical_cvar(costs: np.ndarray, alpha: float) -> tuple[float, float, int]:
-    q = float(np.quantile(costs, alpha))
+    q = float(np.quantile(costs, alpha, method="inverted_cdf"))
     tail = costs[costs >= q]
     cvar = float(q + np.mean(np.maximum(costs - q, 0.0)) / (1.0 - alpha))
     return q, cvar, int(len(tail))
@@ -240,7 +247,7 @@
             tail_target = roll["ep_costs_per_step"]
 
         roll["tail_return"] = tail_target
-        t_adv = tail_target - roll["tail_values"] if "tail_values" in roll else (tail_target - tail_target.mean())
+        t_adv = tail_target - roll["tail_values"]
         roll["tail_adv"] = (t_adv - t_adv.mean()) / (t_adv.std().clamp_min(1e-3))
         roll["reward_adv"] = (roll["reward_adv"] - roll["reward_adv"].mean()) / (roll["reward_adv"].std().clamp_min(1e-3))
 
@@ -367,7 +374,7 @@
     fig, ax = plt.subplots(figsize=(7.2, 4.5), layout="constrained")
     for v in ("Mean_PPO", "Lagrange_Mean", "CVaR_PPO"):
         costs = np.sort(np.concatenate([r["eval_costs"] for r in runs[v]]))
-        surv = 1.0 - np.arange(1, len(costs) + 1) / len(costs)
+        surv = 1.0 - np.searchsorted(costs, costs, side="right") / len(costs)
         v90, c90, n90 = empirical_cvar(costs, 0.90)
         ax.step(costs, surv, where="post", color=colors[v], label=f"{v} (VaR90={v90:.2f}, CVaR90={c90:.2f}, tail_n={n90})")
         ax.axvline(c90, color=colors[v], ls=":", lw=1.2)
--- a/experiments/e6_real_navsim_cvar_ppo.py
+++ b/experiments/e6_real_navsim_cvar_ppo.py
@@ -7,17 +7,16 @@
 At each step of a real NAVSIM log sequence:
   - Generates K=6 kinematic/reactive trajectory candidates (aggressive, cruise, nominal,
     cautious, lateral-left/right yield, defensive-brake) from the real ego state
-  - Computes real physical clearance, progress, lateral deviation, and real collision cost
-    against the actual annotated nuPlan/NAVSIM future actor trajectories & GT ego motion
-  - Builds real M06-grounded claim features from causal past-only actor observations
+  - Uses projected current actors and future expert speed for surrogate cost and progress
+  - Builds M06 proxy features from causal past-only actor observations
   - Trains real PyTorch HybridRiskPolicy (GRU + Claim-Attention + Categorical + Squashed-Gaussian
     residual + dual reward/tail value heads) across 3 independent seeds (0, 1, 2) for:
       1. Mean_PPO (lambda=0)
-      2. Fixed_Penalty (constant lambda=0.5)
+      2. Fixed_Penalty (constant lambda=0.45)
       3. Lagrange_Mean (E[C] <= d_mean)
       4. CVaR_PPO (CVaR_0.90(C) <= d_cvar, dual eta & lambda updates; sensitivity alpha=0.95)
   - Runs paired component ablations on the exact same held-out 12 test logs for G29
-    (-GRU, -Claims/M06, -Residual M12, -Attention) with 2000-bootstrap 95% CIs!
+    (-GRU, -Claims/M06, -Residual M12) with 2000-bootstrap 95% CIs!
 
 Outputs (Atlas publication style):
   - outputs/tables/T08_risk.csv
@@ -32,14 +31,16 @@
 import math
 from pathlib import Path
 import pickle
+from hashlib import sha256
+from taudrive.contracts.env_config import load_environment_config
 import sys
 
 import numpy as np
 import pandas as pd
 import torch
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-LOGS_DIR = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset/navsim_logs/mini")
+ROOT = Path(__file__).resolve().parents[1]
+LOGS_DIR = Path(load_environment_config()["dataset_root"]) / "navsim_logs" / "mini"
 OUT_TABLES = ROOT / "outputs" / "tables"
 OUT_FIGS = ROOT / "outputs" / "figures"
 
@@ -64,18 +65,25 @@
 
 def _cvar(costs: np.ndarray, alpha: float) -> tuple[float, float, int]:
     arr = np.sort(np.asarray(costs, dtype=float))
-    if len(arr) == 0:
-        return 0.0, 0.0, 0
-    q = float(np.quantile(arr, alpha))
+    if arr.ndim != 1 or not arr.size or not np.isfinite(arr).all() or not 0 <= alpha < 1:
+        raise ValueError("Expected finite nonempty cost vector and alpha in [0,1)")
+    q = float(np.quantile(arr, alpha, method="inverted_cdf"))
     tail = arr[arr >= q]
     # Exact Rockafellar-Uryasev empirical CVaR_alpha (eliminates discrete atom tie bias)
-    cvar_ru = float(q + np.mean(np.maximum(arr - q, 0.0)) / max(1e-9, 1.0 - alpha))
+    cvar_ru = float(q + np.mean(np.maximum(arr - q, 0.0)) / (1.0 - alpha))
     return q, cvar_ru, int(len(tail))
 
 
 def build_real_navsim_episodes(split_names: tuple[str, ...]) -> list[list[dict]]:
     """Convert real NAVSIM mini logs into 12-step sequential episodes with K=6 real candidates."""
-    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
+    raw = (ROOT / "configs" / "split_manifest.json").read_bytes()
+    lock = json.loads((ROOT / "configs" / "protocol_lock.json").read_bytes())
+    if sha256(raw).hexdigest() != lock["split_manifest_sha256"]:
+        raise ValueError("Split manifest differs from protocol lock")
+    manifest = json.loads(raw)
+    checksums = {r["log"]: r["sha256"] for r in manifest["navsim_mini"]["logs"]}
+    if len(set(checksums.values())) != len(manifest["navsim_mini"]["logs"]):
+        raise ValueError("Repeated NAVSIM log name or digest")
     allowed_logs = {r["log"] for r in manifest["navsim_mini"]["logs"] if r["split"] in split_names}
 
     # 6 distinct physical candidate policies: (speed_scale, lateral_offset_m, brake_bias)
@@ -91,10 +99,11 @@
     episodes = []
     for lg in sorted(allowed_logs):
         p = LOGS_DIR / f"{lg}.pkl"
-        if not p.exists():
-            continue
-        with p.open("rb") as fh:
-            frames = pickle.load(fh)
+        payload = p.read_bytes()
+        if sha256(payload).hexdigest() != checksums[lg]:
+            raise ValueError(f"NAVSIM log digest mismatch: {lg}")
+        frames = pickle.loads(payload)
+        del payload
         # Slice log into non-overlapping 12-frame (6-second) episodes
         for start in range(2, len(frames) - 18, 12):
             ep_steps = []
@@ -201,6 +210,7 @@
                 ], dtype=np.float32)
 
                 ep_steps.append({
+                    "log": lg,
                     "cands": cands,
                     "claims": claims,
                     "rewards": step_rewards,
@@ -264,7 +274,8 @@
             tot_c += c
             tot_p += p
             tot_col += col
-            prev_c = min(1.0, c / 5.0)
+            # Cost c[t] uses expert speed at t+4. At t+1 only c[t-3] has matured.
+            prev_c = min(1.0, recs[-3][12] / 5.0) if len(recs) >= 3 else 0.0
             prev_col = col
 
             recs.append((c_t, m_t, cl_t, fb_t, ep_start, pre_hidden, act["j"], act["z"], act["logp"], act["reward_value"].item(), act["tail_value"].item(), r, c))
@@ -336,6 +347,15 @@
 
 
 def main() -> int:
+    from collections import Counter
+    from experiments.faz0_lock_protocol import audit_session_split_leakage
+
+    logs = json.loads((ROOT / "configs/split_manifest.json").read_bytes())["navsim_mini"]["logs"]
+    if audit_session_split_leakage(logs):
+        raise ValueError("Training blocked: recording sessions overlap across locked splits")
+    counts = Counter(r["split"] for r in logs)
+    if set(counts) != {"train", "validation", "calibration", "test"}:
+        raise ValueError("Expected four nonempty NAVSIM mini splits")
     from taudrive.contracts.env_config import build_repro_metadata, resolve_cuda_device, verify_frozen_test_split_untouched
 
     device = resolve_cuda_device()
@@ -343,7 +363,7 @@
     train_eps = build_real_navsim_episodes(("train",))
     val_eps = build_real_navsim_episodes(("validation",))
     test_eps = build_real_navsim_episodes(("test",))
-    print(f"[E6 REAL NAVSIM] train_episodes={len(train_eps)} (35 logs), val_episodes={len(val_eps)} (7 logs), test_episodes={len(test_eps)} (12 held-out logs)", flush=True)
+    print(f"[E6 REAL NAVSIM] train_episodes={len(train_eps)} ({counts['train']} logs), val_episodes={len(val_eps)} ({counts['validation']} logs), test_episodes={len(test_eps)} ({counts['test']} held-out logs)", flush=True)
 
     methods = [
         ("Mean_PPO", "mean", 0.0),
@@ -425,7 +445,7 @@
         print(f"{m_name:14s} | test_n={len(all_c)} | mean_cost={all_c.mean():.3f} | CVaR90={cv90:.3f} | prog={all_p.mean():.1f}% | coll={all_col.mean()*100:.1f}%", flush=True)
 
     # Save real trained M11 HybridRiskPolicy (CVaR-PPO) checkpoint selected strictly on VALIDATION split (never test!)
-    selection_split_name = "NAVSIM_mini_validation_7_logs"
+    selection_split_name = f"NAVSIM_mini_validation_{counts['validation']}_logs"
     verify_frozen_test_split_untouched(selection_split_name)
     ckpt_dir = ROOT / "outputs" / "checkpoints"
     ckpt_dir.mkdir(parents=True, exist_ok=True)
@@ -449,7 +469,7 @@
             ],
             "val_seed_cvar_90": [round(float(x), 4) for x in val_seed_cvars],
             "selection_split": selection_split_name,
-            "train_split": "NAVSIM_mini_train_35_logs",
+            "train_split": f"NAVSIM_mini_train_{counts['train']}_logs",
             "repro_metadata": build_repro_metadata(seed=100 + best_idx, extra_config={"n_iters": n_iters, "batch_eps": batch_eps}),
         },
         ckpt_dir / "m11_cvar_ppo_navsim.pt",
@@ -466,7 +486,7 @@
         v95, cv95, n95 = _cvar(all_c, 0.95)
         t08_rows.append({
             "method": m_name,
-            "dataset": "NAVSIM_mini_test_12_logs",
+            "dataset": f"NAVSIM_mini_test_{counts['test']}_logs",
             "seeds": "0,1,2",
             "eval_episodes_total": int(len(all_c)),
             "mean_cost": round(float(all_c.mean()), 4),
@@ -485,7 +505,7 @@
     df_lr = pd.DataFrame(learning_rows)
     fig, (ax1, ax2) = atlas_figure(
         "G10", "LEARNING", "Learning",
-        f"Real NAVSIM mini training episodes (35 logs, n={len(train_eps)} episodes, 3 independent seeds). "
+        f"Real NAVSIM mini training episodes ({counts['train']} logs, n={len(train_eps)} episodes, 3 independent seeds). "
         f"Solid lines show seed mean; shaded bands span seed min–max.",
         ncols=2, figsize=(11.5, 5.4),
         badge="MEASURED  /  REAL NAVSIM MINI (3 SEEDS)",
@@ -517,7 +537,7 @@
     # G12 (Atlas style): Risk Trade-Off (per-seed points on held-out 12 test logs)
     fig, ax = atlas_figure(
         "G12", "RISK", "Risk trade-off",
-        f"Held-out NAVSIM mini test split (12 logs, n={len(test_eps)} episodes per seed x 3 seeds). "
+        f"Held-out NAVSIM mini test split ({counts['test']} logs, n={len(test_eps)} episodes per seed x 3 seeds). "
         f"Lower-right combines higher progress with lower CVaR-90% tail episode cost.",
         figsize=(10.4, 5.8),
         badge=f"MEASURED  /  REAL NAVSIM TEST (n={len(test_eps)} x 3 SEEDS)",
@@ -552,12 +572,12 @@
     for m_name in ("Mean_PPO", "Lagrange_Mean", "CVaR_PPO"):
         all_c = np.sort(np.concatenate(eval_by_method[m_name]["costs"]))
         v90, cv90, n90 = _cvar(all_c, 0.90)
-        surv = 1.0 - np.arange(1, len(all_c) + 1) / (len(all_c) + 1.0)
+        surv = 1.0 - np.searchsorted(all_c, all_c, side="right") / len(all_c)
         col = m_colors[m_name]
         ax.step(all_c, surv, where="post", color=col, lw=2.3, label=f"{m_name} (CVaR90={cv90:.2f}, tail n={n90})")
         ax.axvline(v90, color=col, linestyle="--", lw=1.2, alpha=0.75)
-        for x_v, s_v in zip(all_c[::5], surv[::5]):
-            g24_rows.append({"method": m_name, "cost_x": round(float(x_v), 4), "survival_p": round(float(s_v), 5)})
+        for x_v, s_v in zip(all_c, surv):
+            g24_rows.append({"method": m_name, "cost_x": float(x_v), "survival_p": float(s_v)})
     ax.set_yscale("log")
     ax.set_ylim(2e-3, 1.15)
     ax.set_xlabel("Episode safety cost threshold x")
@@ -587,19 +607,25 @@
             abl_scores.append(ev["ep_progs"] - 4.0 * ev["ep_costs"])
         abl_arr = np.concatenate(abl_scores)
         diff = base_arr - abl_arr  # Positive = Full τDRIVE better than ablated
-        lo, hi = _bootstrap_ci(diff, n_boot=2000, seed=42)
+        # Resample recording origins after pooling repeated seeds and clips.
+        from experiments.faz0_lock_protocol import extract_recording_session_id
+        sessions = np.array([extract_recording_session_id(ep[0]["log"]) for ep in test_eps])
+        by_episode = diff.reshape(len(seeds), len(test_eps)).mean(axis=0)
+        by_session = np.array([by_episode[sessions == s].mean() for s in np.unique(sessions)])
+        lo, hi = _bootstrap_ci(by_session, n_boot=2000, seed=42)
         g29_rows.append({
             "component": lbl,
-            "mean_diff_full_minus_ablated": round(float(diff.mean()), 4),
+            "mean_diff_full_minus_ablated": round(float(by_session.mean()), 4),
             "ci95_low": round(lo, 4),
             "ci95_high": round(hi, 4),
             "n_paired_episodes": int(len(diff)),
+            "n_sessions": int(len(by_session)),
         })
     df_g29 = pd.DataFrame(g29_rows)
     fig, ax = atlas_figure(
         "G29", "ABLATION", "Ablation",
-        f"Paired episode-level score difference (Full CVaR-PPO minus ablated; score = Progress% − 4·Cost) on held-out NAVSIM test logs "
-        f"(n={len(base_arr)} paired episodes, 2000-bootstrap 95% CI). Positive favors Full system.",
+        f"Paired session-level score difference (Full CVaR-PPO minus ablated; score = Progress% − 4·Cost) on held-out NAVSIM test logs "
+        f"(n={len(base_arr)} seed-episode pairs, {len(by_session)} sessions, 2000-bootstrap 95% CI). Positive favors Full system.",
         figsize=(10.4, 5.2),
         badge=f"MEASURED  /  REAL NAVSIM TEST (n={len(base_arr)} PAIRED)",
     )
--- a/experiments/e8_control_benchmark.py
+++ b/experiments/e8_control_benchmark.py
@@ -37,7 +37,7 @@
 import matplotlib.pyplot as plt
 import numpy as np
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
--- a/experiments/faz0_lock_protocol.py
+++ b/experiments/faz0_lock_protocol.py
@@ -9,6 +9,10 @@
 import hashlib
 import json
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 from xml.etree import ElementTree
@@ -19,10 +23,10 @@
 import numpy as np
 
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-DATASET = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+ROOT = Path(__file__).resolve().parents[1]
+DATASET = Path(_paths["dataset_root"])
 VENDOR = ROOT / "vendor"
-CARLA = Path("/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15")
+CARLA = Path(_paths["carla_root"])
 OUT_TABLES = ROOT / "outputs" / "tables"
 OUT_FIGS = ROOT / "outputs" / "figures"
 
@@ -137,7 +141,7 @@
                 "sha256": sha256_file(p),
             }
         )
-    alt_sensor = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs")
+    alt_sensor = Path(_paths["sensor_blobs_root"])
     return {
         "dataset": "NAVSIM_mini",
         "grouping": "recording_session_origin" if group_by_session else "clip_stem_legacy",
@@ -195,7 +199,7 @@
             "repo_commit": "28091c1532e8",
             "hf_id": "Qwen/Qwen-Drive-1.0-4B (planner-rl)",
             "training_source": "Pretrained Qwen-Drive-1.0-4B + RL planning expert",
-            "effective_inputs": "3 cameras (FRONT, FRONT_LEFT, FRONT_RIGHT) x 4 frames + 20-step ego history + 8-D ego_status + nav_cmd",
+            "effective_inputs": "3 cameras (FRONT, FRONT_LEFT, FRONT_RIGHT) x 4 frames + 16-step ego history + 8-D ego_status + nav_cmd",
             "frozen_layers": "Full VLM + planning expert frozen for G0-G2",
             "native_output": "50 poses x 0.1s (5.0s, ego forward-left CCW rad) + reasoning text",
             "local_status": "VERIFIED_GPU1" if "qwen_drive_1_0_4b" in weights_manifest["models"] else "MISSING",
@@ -333,6 +337,9 @@
 
 
 def main() -> int:
+    # A rerun must never reassign a frozen split or refresh its fingerprint.
+    if any((ROOT / "configs" / f).exists() for f in ("split_manifest.json","protocol_lock.json")):
+        raise FileExistsError("Existing frozen split or protocol lock. Use a fresh experiment root.")
     # Repeatability tolerance check on deterministic M00..M17 fixture pipeline
     sys.path.insert(0, str(ROOT))
     from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
@@ -360,7 +367,8 @@
         "bench2drive": carla_m,
     }
     split_path = ROOT / "configs" / "split_manifest.json"
-    split_path.write_text(json.dumps(split_manifest, indent=2), encoding="utf-8")
+    with split_path.open("x", encoding="utf-8") as f:
+        json.dump(split_manifest, f, indent=2)
 
     protocol_path = ROOT / "configs" / "protocol.json"
     lock = {
@@ -377,7 +385,8 @@
         "risk_cost_units": {"collision": 10.0, "infraction": 2.0, "near_miss": 1.0, "control_failure": 3.0},
     }
     lock_path = ROOT / "configs" / "protocol_lock.json"
-    lock_path.write_text(json.dumps(lock, indent=2), encoding="utf-8")
+    with lock_path.open("x", encoding="utf-8") as f:
+        json.dump(lock, f, indent=2)
 
     write_t01_and_t02()
     render_g02_coverage(navsim_m, carla_m)
--- a/experiments/g0_carla_live_eval.py
+++ b/experiments/g0_carla_live_eval.py
@@ -10,12 +10,16 @@
 import math
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import subprocess
 import sys
 import time
 
-CARLA_ROOT = Path("/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15")
-TDRIVE_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+CARLA_ROOT = Path(_paths["carla_root"])
+TDRIVE_ROOT = Path(__file__).resolve().parents[1]
 OUT_JSON = TDRIVE_ROOT / "outputs" / "g0_carla_live_eval.json"
 
 
@@ -82,8 +86,8 @@
             lane_invasions = []
             col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=veh)
             lane_sensor = world.spawn_actor(lane_bp, carla.Transform(), attach_to=veh)
-            col_sensor.listen(lambda ev: collisions.append(ev.other_actor.type_id))
-            lane_sensor.listen(lambda ev: lane_invasions.append(len(ev.crossed_lane_markings)))
+            col_sensor.listen(lambda ev, log=collisions: log.append(ev.other_actor.type_id))
+            lane_sensor.listen(lambda ev, log=lane_invasions: log.append(len(ev.crossed_lane_markings)))
             world.tick()
 
             if agent_name == "C0_BasicAgent":
--- a/experiments/g0_navsim_multi_eval.py
+++ b/experiments/g0_navsim_multi_eval.py
@@ -12,6 +12,10 @@
 import math
 import os
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import pickle
 import sys
 import traceback
@@ -20,10 +24,10 @@
 
 
 def run_version(version: str, max_logs: int = 62) -> None:
-    root = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
-    setup = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/setup/13dcd7b1280daf08ccd3a85c608a9ffca7697b321bc3c215adb8a36370071b57")
+    root = Path(__file__).resolve().parents[1]
+    setup = Path(_paths["setup_root"])
     vendor = root / "vendor" / version
-    data = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
+    data = Path(_paths["dataset_root"])
     maps = root / "experiments" / "g0_maps"
     out = root / "outputs" / f"navsim_multi_{version}"
     out.mkdir(parents=True, exist_ok=True)
--- a/experiments/g0_navsim_render_tables_figs.py
+++ b/experiments/g0_navsim_render_tables_figs.py
@@ -13,7 +13,7 @@
 import numpy as np
 
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 OUT_TABLES = ROOT / "outputs" / "tables"
 OUT_FIGS = ROOT / "outputs" / "figures"
 
--- a/experiments/g0_verify_checkpoints.py
+++ b/experiments/g0_verify_checkpoints.py
@@ -9,7 +9,7 @@
 
 
 def main() -> int:
-    root = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+    root = Path(__file__).resolve().parents[1]
     models = root / "models"
     out_path = root / "outputs" / "g0_checkpoints_probe.json"
 
--- a/experiments/g0_verify_qwen_drive.py
+++ b/experiments/g0_verify_qwen_drive.py
@@ -30,7 +30,7 @@
 
 
 def main() -> int:
-    root = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+    root = Path(__file__).resolve().parents[1]
     model_dir = root / "models" / "qwen_drive_1_0_4b"
     planner_dir = model_dir / "planner-rl"
     out_path = root / "outputs" / "g0_qwen_drive_probe.json"
@@ -67,7 +67,7 @@
         history_acceleration=hist_a,
         ego_velocity=(6.0, 0.0),
         ego_acceleration=(0.0, 0.0),
-        driving_command=(1.0, 0.0, 0.0, 0.0),
+        driving_command=(0.0, 1.0, 0.0, 0.0),
         nav_command=0,
         token="g0_probe_straight_001",
     )
--- a/experiments/g2_proposer_eval.py
+++ b/experiments/g2_proposer_eval.py
@@ -24,7 +24,7 @@
 from qwen_drive import InferenceMode, QwenDriveForPlanning
 from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
 FIG_DIR = ROOT / "outputs" / "figures"
 FIG_DIR.mkdir(parents=True, exist_ok=True)
@@ -57,7 +57,7 @@
         hist[i, 0] = -speed * dt_back
         hist_v[i, 0] = speed
     cmd = [0.0, 0.0, 0.0, 0.0]
-    cmd[cmd_idx] = 1.0
+    cmd[(1, 0, 2)[cmd_idx]] = 1.0
     views = {
         view: [CameraFrame(_road_image(curve_px=curve_px + v_idx * 2, red_light=red_light and v_idx == 0), target_size=(320, 180)) for _ in range(4)]
         for v_idx, view in enumerate(CAMERA_VIEWS)
--- a/experiments/g2_recogdrive_b02_probe.py
+++ b/experiments/g2_recogdrive_b02_probe.py
@@ -4,6 +4,10 @@
 import datetime
 import json
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import sys
 import tempfile
 import time
@@ -11,7 +15,7 @@
 import numpy as np
 import torch
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 sys.path.insert(0, str(ROOT / "vendor" / "recogdrive"))
 
 
@@ -103,7 +107,7 @@
         }
 
     env_cfg_path = ROOT / "configs" / "environment.json"
-    sensor_blobs_dir = Path("/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini")
+    sensor_blobs_dir = Path(_paths["sensor_blobs_root"]) / "mini"
     if env_cfg_path.is_file():
         ecfg = json.loads(env_cfg_path.read_text(encoding="utf-8"))
         if "sensor_blobs_root" in ecfg:
--- a/experiments/g2_render_proposer_figs.py
+++ b/experiments/g2_render_proposer_figs.py
@@ -10,7 +10,7 @@
 import numpy as np
 import pandas as pd
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 IN_JSON = ROOT / "outputs" / "g2_qwen_drive_proposer_eval.json"
 FIG_DIR = ROOT / "outputs" / "figures"
 FIG_DIR.mkdir(parents=True, exist_ok=True)
@@ -18,7 +18,7 @@
 
 def save_fig(fig: plt.Figure, name: str) -> None:
     for ext in ("pdf", "svg", "png"):
-        fig.savefig(FIG_DIR / f"{name}.{ext}", dpi=220, bbox_inches="tight")
+        fig.savefig(FIG_DIR / f"{name}.{ext}", dpi=300, bbox_inches="tight")
     plt.close(fig)
 
 
--- a/experiments/g3_semantics_benchmark.py
+++ b/experiments/g3_semantics_benchmark.py
@@ -25,7 +25,7 @@
 import torch
 import torch.nn.functional as F
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
--- a/experiments/g5_runtime_xai_benchmark.py
+++ b/experiments/g5_runtime_xai_benchmark.py
@@ -3,7 +3,7 @@
 
 Outputs:
 - outputs/tables/T09_xai.csv
-- outputs/tables/T11_compute_cost.csv
+- outputs/tables/T11_proxy.csv
 - outputs/figures/G01.{pdf,svg,png} (Decision architecture flow)
 - outputs/figures/G17.{pdf,svg,png} (Occluded pedestrian 4-moment BEV & claim panel)
 - outputs/figures/G20.{pdf,svg,png} (Information age: M23 on vs off)
@@ -26,7 +26,7 @@
 import matplotlib.pyplot as plt
 import numpy as np
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
@@ -202,12 +202,12 @@
 
 
 def run_profiles_p0_p3() -> list[dict]:
-    """E12: Benchmark P0..P3 real wall-clock timings & planner call counts across 12 cycles."""
+    """E12: Illustrative proxy with assumed counts, not a measurement."""
     fixture = build_fixtures()["straight"]
     # Incorporate real measured GPU latencies from G0 probes (Qwen-Drive 2215 ms, AutoE2E compact 0.08 ms)
     qd = json.loads((ROOT / "outputs" / "g0_qwen_drive_probe.json").read_text(encoding="utf-8"))
     t12 = list(csv.DictReader((OUT_TABLES / "T12_vlm_comparison.csv").open(encoding="utf-8")))
-    compact_ms = float(t12[0]["latency_ms_per_scene"])
+    compact_ms = float(t12[0]["latency_p50_ms"])
     vlm_ms = float(qd["reasoning_planning"]["latency_s"]) * 1000.0
 
     profiles = [
@@ -246,7 +246,7 @@
                 "planner_calls_per_12": planner_calls,
                 "semantic_calls_per_12": sem_calls,
                 "dropped_requests": 0 if pname in ("P0", "P2", "P3") else 2,
-                "risk_index": risk_proxy,
+                "risk_index": risk_proxy, "measurement_kind": "illustrative_proxy",
             }
         )
     return rows
@@ -326,7 +326,7 @@
         ax.spines[["top", "right"]].set_visible(False)
     fig.suptitle("G17 · Occluded Crosswalk Four-Moment Sequence (C08 / E5 / M06 Grounding)", fontsize=11)
     for ext in ("pdf", "svg", "png"):
-        fig.savefig(OUT_FIGS / f"G17.{ext}", dpi=300)
+        fig.savefig(OUT_FIGS / f"G17_fixture.{ext}", dpi=300)
     plt.close(fig)
 
 
@@ -410,7 +410,7 @@
 
     # G23, G30 & T11: Profiles P0-P3
     t11_rows = run_profiles_p0_p3()
-    with (OUT_TABLES / "T11_compute_cost.csv").open("w", newline="", encoding="utf-8") as fh:
+    with (OUT_TABLES / "T11_proxy.csv").open("w", newline="", encoding="utf-8") as fh:
         w = csv.DictWriter(fh, fieldnames=list(t11_rows[0].keys()))
         w.writeheader()
         w.writerows(t11_rows)
@@ -421,12 +421,12 @@
     ax.set_xscale("log")
     ax.set_xlabel("End-to-end p95 latency (ms, log scale)")
     ax.set_ylabel("Normalized risk proxy")
-    ax.set_title("G23 · Runtime Profiles P0–P3 Latency vs Risk (E12, measured GPU+acados)")
+    ax.set_title("G23 · Runtime Profiles P0–P3 Latency vs Risk (E12, illustrative proxy)")
     ax.spines[["top", "right"]].set_visible(False)
     ax.grid(alpha=0.2)
     ax.legend(frameon=False, fontsize=8)
     for ext in ("pdf", "svg", "png"):
-        fig.savefig(OUT_FIGS / f"G23.{ext}", dpi=300)
+        fig.savefig(OUT_FIGS / f"G23_proxy.{ext}", dpi=300)
     plt.close(fig)
 
     fig, ax = plt.subplots(figsize=(7.2, 4.2), layout="constrained")
@@ -444,7 +444,7 @@
     ax.grid(axis="y", alpha=0.2)
     ax.legend(frameon=False, fontsize=8)
     for ext in ("pdf", "svg", "png"):
-        fig.savefig(OUT_FIGS / f"G30.{ext}", dpi=300)
+        fig.savefig(OUT_FIGS / f"G30_proxy.{ext}", dpi=300)
     plt.close(fig)
 
     print("G5_G6_COMPLETE", flush=True)
--- a/experiments/render_atlas_carla_and_master_pdf.py
+++ b/experiments/render_atlas_carla_and_master_pdf.py
@@ -19,7 +19,7 @@
 import pandas as pd
 from PIL import Image
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
@@ -69,11 +69,11 @@
         if "distance_m" not in r:
             r["distance_m"] = float(r.get("traveled_m", 0.0))
         if "max_lat_accel_mps2" not in r:
-            r["max_lat_accel_mps2"] = float(r.get("max_abs_lat_accel_mps2", 0.0))
+            r["max_lat_accel_mps2"] = float(r.get("max_abs_lat_accel_mps2", float("nan")))
         if "p95_jerk_mps3" not in r:
             r["p95_jerk_mps3"] = float("nan")
         if "m22_wrong_accept" not in r:
-            r["m22_wrong_accept"] = 0
+            r["m22_wrong_accept"] = float("nan")
         s_stop, r_comp, d_succ, p_fail = classify_carla_outcome(
             scenario=str(r["scenario"]),
             progress_pct=float(r.get("route_completion_pct", 0.0)),
@@ -82,7 +82,7 @@
             n_li=int(r.get("lane_invasions", 0)),
             min_clearance=r.get("min_clearance_m"),
         )
-        r["safe_stop"] = s_stop
+        r["collision_free"] = s_stop
         r["route_completed"] = r_comp
         r["success"] = d_succ
         r["primary_failure"] = p_fail
@@ -137,20 +137,20 @@
             "matched_all_ds_mean": round(float(sub["driving_score"].mean()), 2),
             "urban_completion_pct": round(float(urb["route_completion_pct"].mean()), 2),
             "urban_success_pct": round(float(urb["success"].mean() * 100.0), 2),
-            "matched_safe_stop_pct": round(float(sub["safe_stop"].mean() * 100.0), 2),
+            "matched_collision_free_pct": round(float(sub["collision_free"].mean() * 100.0), 2),
             "matched_success_pct": round(float(sub["success"].mean() * 100.0), 2),
             "total_distance_km": round(tot_km, 4),
             "total_collisions": tot_col,
             "collisions_per_100km": round(100.0 * tot_col / tot_km, 2),
             "lat_rmse_m": round(float(sub["lat_rmse_m"].mean()), 3),
-            "max_lat_accel_mps2": round(float(sub["max_lat_accel_mps2"].mean()), 3),
+            "max_lat_accel_mps2": round(float(sub["max_lat_accel_mps2"].max()), 3),
             "p95_jerk_mps3": round(float(sub["p95_jerk_mps3"].dropna().mean()), 3) if sub["p95_jerk_mps3"].notna().any() else 0.0,
             "cycle_p50_ms": round(float(sub["total_p50_ms"].dropna().mean()), 3),
             "cycle_p95_ms": round(float(sub["total_p95_ms"].dropna().mean()), 3),
             "m14_solve_p50_ms": round(float(sub["solve_p50_ms"].dropna().mean()), 3) if sub["solve_p50_ms"].notna().any() else "",
             "m17_trace_ok_pct": m17_rate,
-            "m22_wrong_accepts": int(sub_all["m22_wrong_accept"].sum()),
-            "status": "MEASURED_LIVE_CARLA_0_9_15_FULL_M00_M23",
+            "m22_wrong_accepts": sub_all["m22_wrong_accept"].sum(min_count=len(sub_all)),
+            "status": "CARLA_CUSTOM_EPISODE_AGGREGATES",
         })
     # Include strictly matched live 3-camera C4_QwenDrive_acados_NMPC row if present!
     if "C4_QwenDrive_acados_NMPC" in df["agent"].unique():
@@ -176,14 +176,14 @@
             "total_collisions": c4_col,
             "collisions_per_100km": round(100.0 * c4_col / c4_km, 2),
             "lat_rmse_m": round(float(c4_sub["lat_rmse_m"].mean()), 3),
-            "max_lat_accel_mps2": round(float(c4_sub["max_lat_accel_mps2"].mean()), 3),
+            "max_lat_accel_mps2": round(float(c4_sub["max_lat_accel_mps2"].max()), 3),
             "p95_jerk_mps3": round(float(c4_sub["p95_jerk_mps3"].mean()), 3),
             "cycle_p50_ms": round(float(c4_sub["total_p50_ms"].dropna().mean()), 3),
             "cycle_p95_ms": round(float(c4_sub["total_p95_ms"].dropna().mean()), 3),
             "m14_solve_p50_ms": round(float(c4_sub["solve_p50_ms"].dropna().mean()), 3) if c4_sub["solve_p50_ms"].notna().any() else "",
             "m17_trace_ok_pct": round(float(c4_sub["m17_ok"].mean() * 100.0), 1),
-            "m22_wrong_accepts": int(c4_sub["m22_wrong_accept"].sum()),
-            "status": f"MEASURED_LIVE_3CAM_QWEN_DRIVE_MATCHED_{len(c4_sub)}EPS",
+            "m22_wrong_accepts": c4_sub["m22_wrong_accept"].sum(min_count=len(c4_sub)),
+            "status": f"MEASURED_LIVE_3CAM_QWEN_DRIVE_SUBSET_{len(c4_sub)}EPS",
         })
     for missing_m, reason in (
         ("C9_SimLingo", "NOT_MEASURED_MISSING_SIMLINGO_WEIGHTS"),
@@ -192,13 +192,14 @@
     ):
         t06_rows.append({"method": missing_m, "n_episodes_total": 0, "status": reason})
     t06_df = pd.DataFrame(t06_rows)
+    t06_df["percentile_aggregation"] = "mean_of_episode_percentiles"
     t06_df.to_csv(TAB / "T06_carla.csv", index=False)
 
     # ---- G11: Closed-loop CARLA (Success % & Driving Score across all matched multi-route towns) ----
     fig, (ax1, ax2) = atlas_figure(
         "G11", "CARLA", "Closed loop",
         f"Live CARLA 0.9.15 synchronous 20 Hz closed-loop evaluation across {n_towns} towns ({n_routes_per_ag} long-horizon routes/agent, "
-        f"up to 14 s/route; 2,000-bootstrap 95% CIs). C3/C6/C8 run the full M00–M23 stack + compiled acados NMPC.",
+        f"up to 14 s/route; 2,000-bootstrap 95% CIs). Custom success criteria. Simulator actor inputs for C3/C6/C8.",
         ncols=2, figsize=(11.5, 5.6),
         badge=f"MEASURED  /  LIVE CARLA 0.9.15 ({n_towns} TOWNS, {n_routes_per_ag} ROUTES)",
     )
@@ -366,7 +367,7 @@
     finish_and_save(fig, FIG, "G34", g34_df)
 
     # ---- G35: Collision Exposure & G36: Route Completion ----
-    meas_t06 = t06_df[t06_df["status"] == "MEASURED_LIVE_CARLA_0_9_15_FULL_M00_M23"].copy()
+    meas_t06 = t06_df[t06_df["status"] == "CARLA_CUSTOM_EPISODE_AGGREGATES"].copy()
     n_m5_each = int(meas_t06["n_matched_episodes"].iloc[0]) if len(meas_t06) else 0
     fig, ax = atlas_figure(
         "G35", "ARCHITECTURE COMPARISON", "Collision exposure",
@@ -403,7 +404,7 @@
     # ---- G37: Ride Comfort & Tracking (Lat RMSE, Peak Lat Accel, p95 Jerk) ----
     fig, axes = atlas_figure(
         "G37", "ARCHITECTURE COMPARISON", "Ride comfort",
-        f"Measured cross-track RMSE (m), peak lateral acceleration (m/s²), and p95 longitudinal jerk (m/s³) across {n_m5_each} strictly matched live CARLA 0.9.15 scenarios/method (20 Hz). Lower is smoother.",
+        f"Measured cross-track RMSE (m), peak lateral acceleration (m/s²), and Mean episode p95 jerk (m/s³) across {n_m5_each} strictly matched live CARLA 0.9.15 scenarios/method (20 Hz). Lower is smoother.",
         ncols=3, figsize=(12.2, 5.2),
         badge=f"MEASURED  /  LIVE CARLA 0.9.15 ({n_m5_each} MATCHED/METHOD)",
     )
@@ -413,7 +414,7 @@
     for ax, col_name, ylabel in zip(
         axes,
         ("lat_rmse_m", "max_lat_accel_mps2", "p95_jerk_mps3"),
-        ("Lateral tracking RMSE (m)", "Peak lateral accel (m/s²)", "p95 longitudinal jerk (m/s³)"),
+        ("Lateral tracking RMSE (m)", "Peak lateral accel (m/s²)", "Mean episode p95 jerk (m/s³)"),
     ):
         ax.bar(x, meas_t06[col_name], color=cols5, width=0.56)
         for i, v in enumerate(meas_t06[col_name]):
@@ -463,7 +464,7 @@
         figsize=(10.8, 5.4),
         badge="MEASURED  /  FULL M00–M23 LIVE LATENCY",
     )
-    pct_cols = [("cycle_p50_ms", "Full cycle median (p50)"), ("cycle_p95_ms", "Full cycle 95th pct (p95)")]
+    pct_cols = [("cycle_p50_ms", "Mean episode p50"), ("cycle_p95_ms", "Mean episode p95")]
     xp = np.arange(len(pct_cols))
     w = 0.15
     for idx_a, ag in enumerate(agents_all):
--- a/experiments/render_atlas_core.py
+++ b/experiments/render_atlas_core.py
@@ -10,6 +10,10 @@
 
 import json
 from pathlib import Path
+import sys as _sys
+_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
+from taudrive.contracts.env_config import load_environment_config
+_paths = load_environment_config()
 import sys
 
 import matplotlib.patches as patches
@@ -44,10 +48,10 @@
         "G01",
         "SYSTEM & DATA",
         "Decision architecture",
-        "Deployed TAUDRIVE pipeline verified across the full unit/integration/audit test suite and G7 bit-exact clean-room replay. "
+        "Design overview. Runtime coverage differs by evaluation path. "
         "M13 rechecks the reference; M22 enforces timing and single-authority gating before M15 writes a command.",
         figsize=(11.2, 5.8),
-        badge="DEPLOYED ARCHITECTURE  /  VERIFIED SUITE PASS",
+        badge="REFERENCE DESIGN  /  PATH-DEPENDENT",
     )
     ax.set_xlim(0, 10.6)
     ax.set_ylim(0, 4.6)
@@ -94,7 +98,7 @@
 def render_g02_coverage() -> None:
     df = pd.read_csv(FIG / "G02_coverage.csv")
     # Also check how many Bench2Drive maps now exist after AdditionalMaps extraction!
-    carla_maps = Path("/home/otonom/research/vlm-driving-thesis/third_party/CARLA_0.9.15/CarlaUE4/Content/Carla/Maps")
+    carla_maps = Path(_paths["carla_root"]) / "CarlaUE4/Content/Carla/Maps"
     has_add = (carla_maps / "Town06.umap").exists()
     nav = df[df["dataset"] == "NAVSIM_mini_logs"].set_index("split")
     splits = ["train", "calibration", "validation", "test"]
@@ -109,7 +113,7 @@
         "G02",
         "SYSTEM & DATA",
         "Coverage",
-        f"Locked connected-group splits (configs/split_manifest.json). NAVSIM mini: 62 logs ({sum(frames_nav):,} frames, 0 missing). "
+        f"Recorded log splits (session overlap possible) (configs/split_manifest.json). NAVSIM mini: 62 logs ({sum(frames_nav):,} frames, 0 missing). "
         f"Bench2Drive 0.0.4: 23 initial local routes + AdditionalMaps_0.9.15 installed={has_add}.",
         ncols=2,
         figsize=(11.4, 5.5),
@@ -215,7 +219,7 @@
             })
         if h_v1:
             v1_keys = (
-                ("N3_QwenDrive_RL_s0", "MEASURED_REAL_3CAM_FLOW_A_NAVSIM_V1_1"),
+                ("N3_QwenDrive_RL_s0", "RECORDED_FLOW_A_VIEWS_UNVERIFIED"),
                 ("N4_ReCogDrive_2B_RL_s0", "MEASURED_REAL_CAM_DIFFUSION_B_NAVSIM_V1_1"),
                 ("N5_Hetero_Dual_Heuristic", "MEASURED_REAL_HETERO_DUAL_A_PLUS_B_V1_1"),
                 ("N8_tauDRIVE_Hetero_RiskSelect", "MEASURED_REAL_HETERO_TAUDRIVE_V1_1"),
@@ -240,7 +244,7 @@
                     "pdms_mean": round(float(np.mean(sc)), 4), "ci95_low": round(lo, 4), "ci95_high": round(hi, 4),
                     "ade_4s_m": round(float(np.mean([s[key]["ade_4s"] for s in q_v1["scenes"]])), 4),
                     "fde_4s_m": round(float(np.mean([s[key]["fde_4s"] for s in q_v1["scenes"]])), 4),
-                    "status": "MEASURED_REAL_3CAM_OFFICIAL_NAVSIM_V1_1",
+                    "status": "RECORDED_FLOW_A_VIEWS_UNVERIFIED",
                 })
     t03_df = pd.DataFrame(t03_rows)
     t03_df.to_csv(TAB / "T03_navsim_v1_1.csv", index=False)
@@ -341,10 +345,10 @@
     mat_arr = np.asarray(heat_mat, dtype=float)
     fig, ax = atlas_figure(
         "G04", "NAVSIM", "NAVSIM v2.1.2",
-        "Official NAVSIM v2.1.2 reactive stage-1 EPDMS & subscore heatmap (0–100) across all 62 matched real-camera mini logs. "
+        "NAVSIM v2.1.2 reactive stage-1 PDM & subscore heatmap (0–100) across all 62 matched real-camera mini logs. "
         "Compares N0, N1, Flow A (Qwen-Drive-1.0-4B), Diffusion B (ReCogDrive-2B-RL), Hetero Dual, τDRIVE & Oracle K=12.",
         figsize=(12.2, 5.8),
-        badge="MEASURED  /  OFFICIAL NAVSIM v2.1.2 REACTIVE (n=62)",
+        badge="MINI  /  STAGE 1 ONLY (n=62)",
         left=0.25,
     )
     ax.imshow(mat_arr, cmap="GnBu", vmin=30, vmax=100, aspect="auto")
@@ -709,10 +713,10 @@
     df25 = pd.read_csv(TAB / "T09_xai.csv")
     fig, (ax1, ax2) = atlas_figure(
         "G25", "EXPLANATION", "Counterfactual effect",
-        "Real M11/M18 paired counterfactual claim interventions (n=30 scenes). Null control = 0.000; irrelevant claim = 0.010 (0% switch); "
+        "Synthetic M11 paired claim interventions (n=30 feature pairs). Null control = 0.000; irrelevant claim = 0.010 (0% switch); "
         "removing/flipping causal claim shifts probability by 0.101–0.183 and switches selected candidate in 30–53.3% of scenes.",
         ncols=2, figsize=(11.4, 5.4),
-        badge="MEASURED  /  REAL M11 + M18 REPLAY (n=30)",
+        badge="SYNTHETIC M11  /  TWO CANDIDATES",
     )
     x = np.arange(len(df25))
     lbls25 = ["Null\ncontrol", "Remove\nirrelevant", "Remove\ncausal", "Flip causal\n→ supported"]
@@ -743,33 +747,33 @@
         g44_rows.append({
             "scenario": sc,
             "m00_provenance": int(met["m00_accepted"]),
-            "m06_evidence_linked": int(len(met["m06_statuses"]) > 0),
-            "m22_single_authority": int(met["m22_authorized"]),
+            "m06_status_present": int(len(met["m06_statuses"]) > 0),
+            "m22_authorized": int(met["m22_authorized"]),
             "m15_single_write": int(met["m15_dispatch_count"] == 1),
             "m17_trace_available": int(met["m17_ok"]),
-            "g7_bit_exact_replay": int(item["g16_exact"] and item["m14_status"] == 0),
+            "g16_exact_and_solver_ok": int(item["g16_exact"] and item["m14_status"] == 0),
         })
     df44 = pd.DataFrame(g44_rows)
     df44.to_csv(TAB / "T18_errors_traceability.csv", index=False)
 
     metrics_g44 = [
         ("Trace available\n(M17)", df44["m17_trace_available"].mean() * 100),
-        ("Evidence linked\n(M06)", df44["m06_evidence_linked"].mean() * 100),
-        ("Single authority\n(M22+M15)", df44["m22_single_authority"].mean() * 100),
-        ("Bit-exact replay\n(G7)", df44["g7_bit_exact_replay"].mean() * 100),
+        ("Status recorded\n(M06)", df44["m06_status_present"].mean() * 100),
+        ("Authorized\n(M22)", df44["m22_authorized"].mean() * 100),
+        ("G16 match + solve\n(G7)", df44["g16_exact_and_solver_ok"].mean() * 100),
     ]
     fig, ax = atlas_figure(
         "G44", "ARCHITECTURE COMPARISON", "Explanation and traceability",
-        "Real audited τDRIVE decision traces across 4 canonical fixtures + G7 clean-room bit-exact replay (0 differences). "
+        "Four recorded fixtures. G16 comparison covers candidates only. "
         "Autoware/UniAD/SimLingo logging adapters omitted (not installed/runnable on this host).",
         figsize=(10.2, 5.4),
-        badge="MEASURED  /  G7 CLEAN-ROOM AUDIT",
+        badge="MEASURED  /  RECORDED FIXTURES",
     )
     x = np.arange(len(metrics_g44))
     vals = [m[1] for m in metrics_g44]
     ax.bar(x, vals, color=[ATLAS_COLORS["teal"], ATLAS_COLORS["indigo"], ATLAS_COLORS["navy"], ATLAS_COLORS["emerald"]], width=0.52)
     for i, v in enumerate(vals):
-        ax.text(i, v + 2.0, f"{v:.0f}% (4/4)", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=ATLAS_COLORS["navy"])
+        ax.text(i, v + 2.0, f"{v:.0f}%", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=ATLAS_COLORS["navy"])
     ax.set_xticks(x)
     ax.set_xticklabels([m[0] for m in metrics_g44])
     ax.set_ylim(0, 118)
--- a/src/taudrive/_acados_init.py
+++ b/src/taudrive/_acados_init.py
@@ -27,7 +27,7 @@
                     return str(candidate)
         except (OSError, ValueError) as exc:
             _LOG.debug("Failed reading acados path from environment.json: %s", exc)
-    return "/media/otonom/DATADRIVE1/taudrive_cache/acados"
+    return str(Path(__file__).resolve().parents[2] / "vendor/acados")
 
 
 _ACADOS_DIR = os.environ.setdefault("ACADOS_SOURCE_DIR", _resolve_acados_dir())
--- a/src/taudrive/contracts/__init__.py
+++ b/src/taudrive/contracts/__init__.py
@@ -13,22 +13,36 @@
     unwrap_angles,
     wrap_angle,
 )
-from .schema import (
-    AcceptedReferencePacket,
-    ActorEvidencePacket,
-    AppliedCommandPacket,
-    AuthorizationPacket,
-    CandidateSetPacket,
-    ClaimSetPacket,
-    ControlResultPacket,
-    ForecastEvidencePacket,
-    GroundedClaimPacket,
-    NativeTrajectorySetPacket,
-    PacketHeader,
-    PolicyProposalPacket,
-    RunManifest,
-    SceneEnvelopePacket,
-)
+from typing import TYPE_CHECKING
+
+# NAVSIM and CARLA workers need environment paths without the schema runtime.
+if TYPE_CHECKING:
+    from .schema import (
+        AcceptedReferencePacket,
+        ActorEvidencePacket,
+        AppliedCommandPacket,
+        AuthorizationPacket,
+        CandidateSetPacket,
+        ClaimSetPacket,
+        ControlResultPacket,
+        ForecastEvidencePacket,
+        GroundedClaimPacket,
+        NativeTrajectorySetPacket,
+        PacketHeader,
+        PolicyProposalPacket,
+        RunManifest,
+        SceneEnvelopePacket,
+    )
+
+
+def __getattr__(name):
+    if name in __all__:
+        from . import schema
+        value = getattr(schema, name)
+        globals()[name] = value
+        return value
+    raise AttributeError(name)
+
 
 __all__ = [
     "AcceptedReferencePacket",
--- a/src/taudrive/contracts/env_config.py
+++ b/src/taudrive/contracts/env_config.py
@@ -123,15 +123,15 @@
     for b_key, b_val in benches_cfg.get("benchmarks", {}).items():
         if isinstance(b_val, dict) and "commit" in b_val:
             commits[b_key] = str(b_val["commit"])
-    pins_p = Path(env_cfg.get("reference_root", "")) / "07_Paket_Kurulumu" / "source_pins.json"
+    pins_p = Path(env_cfg.get("reference_root", "")) / "05_Sablonlar" / "source_pins.json"
     if pins_p.is_file():
         try:
             pins = json.loads(pins_p.read_text(encoding="utf-8"))
-            for repo_name, repo_meta in pins.get("repositories", {}).items():
+            for repo_name, repo_meta in pins.get("repositories", pins).items():
                 if isinstance(repo_meta, dict) and "commit" in repo_meta:
                     commits.setdefault(repo_name, str(repo_meta["commit"]))
-        except (OSError, ValueError):
-            pass
+        except (OSError, ValueError) as exc:
+            raise ValueError(f"Invalid source pin metadata at {pins_p}") from exc
 
     snap = {
         "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
@@ -149,3 +149,13 @@
         json.dumps(snap, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
     ).hexdigest()
     return snap
+
+
+def require_session_disjoint(records: list[dict]) -> None:
+    """Reject reuse of a continuous vehicle recording across experiment splits."""
+    owners = {}
+    for row in records:
+        parts = row["log"].split("_")
+        key = "_".join(parts[:2]) if len(parts)>1 and parts[1].startswith("veh-") else row["log"]
+        if owners.setdefault(key, row["split"]) != row["split"]:
+            raise ValueError(f"Training blocked: recording sessions overlap at {key}")
--- a/src/taudrive/semantics/teacher.py
+++ b/src/taudrive/semantics/teacher.py
@@ -6,6 +6,7 @@
 from hashlib import sha256
 from itertools import count
 import json
+import logging
 from math import isfinite
 from typing import Callable, Optional
 
--- a/workers/qwen_drive_carla_worker.py
+++ b/workers/qwen_drive_carla_worker.py
@@ -2,7 +2,7 @@
 
 Runs inside envs/qwen_drive on GPU 1 (TCP port 9106).
 Maintains a rolling 4-frame history of 3 live CARLA RGB cameras (CAM_F0, CAM_L0, CAM_R0)
-plus 20-step ego pose/velocity/acceleration history per episode, runs REAL Qwen-Drive-1.0-4B
+plus 16-step ego pose/velocity/acceleration history per episode, runs REAL Qwen-Drive-1.0-4B
 (planner-rl, InferenceMode.DIRECT_PLANNING) in bfloat16, and returns the predicted 50-step
 (5.0 s @ 0.1 s) ego-frame trajectory (x, y, yaw) and measured GPU latency.
 """
@@ -25,7 +25,7 @@
 from qwen_drive import InferenceMode, QwenDriveForPlanning
 from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
 
 
@@ -64,24 +64,18 @@
 
     def infer(self, req: dict) -> dict:
         t0 = time.perf_counter()
-        # Update 3-camera rolling 4-frame buffer
-        imgs = req["images_b64"]
-        for k in ("front", "front_left", "front_right"):
-            im = _decode_rgb(imgs[k])
-            buf = self.img_hist[k]
-            if not buf:
-                for _ in range(4):
-                    buf.append(im)
-            else:
-                buf.append(im)
-
-        # Update 20-step ego world pose buffer (right-handed: x, y, yaw_rad, vx, vy, ax, ay)
-        ep = req["ego_pose"]  # [x, y, yaw_rad, vx_ego, vy_ego, ax_ego, ay_ego]
-        if not self.pose_hist:
-            for _ in range(self.n_hist):
-                self.pose_hist.append(tuple(float(v) for v in ep))
-        else:
-            self.pose_hist.append(tuple(float(v) for v in ep))
+        # Decode and validate the whole request before mutating episode state.
+        full = "images_2hz" in req or "poses_10hz" in req
+        raw = req["images_2hz"] if full else {k:[v] for k,v in req["images_b64"].items()}
+        poses = np.asarray(req["poses_10hz"] if full else [req["ego_pose"]], dtype=float)
+        if poses.shape != (self.n_hist if full else 1, 7) or not np.isfinite(poses).all():
+            raise ValueError("invalid odometry history")
+        if any(len(raw[k]) != (4 if full else 1) for k in self.img_hist):
+            raise ValueError("invalid camera history")
+        decoded = {k:[_decode_rgb(v) for v in raw[k]] for k in self.img_hist}
+        for k,buf in self.img_hist.items():
+            buf.extend(decoded[k] * (4 if not full and not buf else 1))
+        self.pose_hist.extend(list(map(tuple,poses)) * (self.n_hist if not full and not self.pose_hist else 1))
 
         cx, cy, cyaw, cvx, cvy, cax, cay = self.pose_hist[-1]
         cos_y, sin_y = math.cos(-cyaw), math.sin(-cyaw)
@@ -146,6 +140,8 @@
             out = self.model.run(InferenceMode.DIRECT_PLANNING, scene=scene, num_samples=num_samples)
         trajs = np.asarray(out.trajectories, dtype=np.float64)  # (K, 50, 3)
         lat_ms = (time.perf_counter() - t0) * 1000.0
+        if trajs.shape != (num_samples, 50, 3) or not np.isfinite(trajs).all():
+            raise ValueError("invalid planner trajectory")
         self.last_traj = np.round(trajs[0], 4).tolist()
         return {
             "ok": True,
--- a/workers/solver.py
+++ b/workers/solver.py
@@ -361,21 +361,20 @@
             ref_yaws.append(ref_yaws[-1] + dy)
 
         if can_warm:
-            # Explicit shifted primal/dual warm-start (x, u, pi, lam, t)
+            # Shift supported primal/dual fields. Current acados manages t internally.
             xs = [solver.get(k, "x") for k in range(n + 1)]
             us = [solver.get(k, "u") for k in range(n)]
             pis = [solver.get(k, "pi") for k in range(n)]
             lams = [solver.get(k, "lam") for k in range(n + 1)]
-            ts = [solver.get(k, "t") for k in range(n + 1)]
             solver.set(0, "x", x0)
             for k in range(n):
                 solver.set(k + 1, "x", xs[min(k + 2, n)])
                 solver.set(k, "u", us[min(k + 1, n - 1)])
                 solver.set(k, "pi", pis[min(k + 1, n - 1)])
-                solver.set(k, "lam", lams[min(k + 1, n)])
-                solver.set(k, "t", ts[min(k + 1, n)])
-            solver.set(n, "lam", lams[n])
-            solver.set(n, "t", ts[n])
+                # Initial equality and terminal constraints have distinct layouts.
+                # Retain their own multipliers instead of copying incompatible stages.
+                if 0 < k < n - 1 and lams[k].shape == lams[k + 1].shape:
+                    solver.set(k, "lam", lams[k + 1])
         else:
             solver.set(0, "x", x0)
             for k in range(n):
--- a/workers/taudrive_carla_server.py
+++ b/workers/taudrive_carla_server.py
@@ -45,7 +45,7 @@
 
 _LOG = logging.getLogger(__name__)
 
-ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
+ROOT = Path(__file__).resolve().parents[1]
 if str(ROOT) not in sys.path:
     sys.path.insert(0, str(ROOT))
 
@@ -1253,18 +1253,7 @@
             tuple(alt_paths),
             m13_snap,
         )
-        # If M13 rejected all due to severe obstacle proximity, explicitly generate safe independent stop ref
-        if not accepted_ref.accepted:
-            ind_path = _independent_brake(m13_snap)
-            accepted_ref = m13.AcceptedReference(
-                accepted=True,
-                reference_id=f"ref_indep:{self.episode_id}:{cycle_num}",
-                path=ind_path,
-                source="independent_brake",
-                attempts=accepted_ref.attempts,
-                provenance=accepted_ref.provenance,
-                failure="fallback_independent_brake",
-            )
+        # M13 already checks the independent brake. Never promote a rejected path.
         ref_ev = self.dlog.append_event(
             {
                 "id": accepted_ref.reference_id or f"ref:none:{cycle_num}",
@@ -1297,7 +1286,7 @@
         else:
             if (hazard_status == "CONTRADICTED" and min_front_dist < 18.0) or ego_red_light:
                 ref_scale = 0.0 if (ego_red_light or min_front_dist < 6.5) else max(0.0, (min_front_dist - 6.0) / 12.0)
-        if accepted_ref.source == "independent_brake":
+        if not accepted_ref.accepted or accepted_ref.source == "independent_brake":
             ref_scale = 0.0
         both_planners_dropped = bool(faults.get("drop_flow")) and bool(faults.get("drop_diffusion"))
         fail_closed_sensor_fault = invalid_ego_state or all_cams_dropped or both_planners_dropped
@@ -1310,7 +1299,7 @@
         dt = self.m14_settings.step_ns / 1e9
         ctrl_dt = 0.05  # Exact 20 Hz CARLA actuation period (50 ms), distinct from 0.1 s NMPC stage step
         ref_times = tuple(round(0.1 * i, 1) for i in range(1, n_stages + 1))
-        if mode == "C4_QwenDrive_acados_NMPC" and ext_traj is not None and len(ext_traj) >= n_stages and accepted_ref.source != "independent_brake" and not fail_closed_sensor_fault:
+        if accepted_ref.accepted and mode == "C4_QwenDrive_acados_NMPC" and ext_traj is not None and len(ext_traj) >= n_stages and accepted_ref.source != "independent_brake" and not fail_closed_sensor_fault:
             # Track the genuine live 3-camera Qwen-Drive-1.0-4B trajectory directly!
             track_poses = tuple((float(p[0]), float(p[1]), float(p[2])) for p in ext_traj[:n_stages])
             # Estimate target speed from Qwen-Drive's 1.0 s displacement
@@ -1346,7 +1335,7 @@
         for k_i, (tx, ty, tyaw) in enumerate(track_poses, start=1):
             m14_samples.append((sim_ns + k_i * self.m14_settings.step_ns, tx, ty, tyaw))
         m14_ref = m13.AcceptedReference(
-            accepted=True,
+            accepted=accepted_ref.accepted,
             reference_id=accepted_ref.reference_id,
             path=m13.Path(path_id=accepted_ref.reference_id or "ref", samples=tuple(m14_samples)),
             source=accepted_ref.source,
@@ -1548,7 +1537,12 @@
             "m10_feasible": int(sum(m10_feats.feasible_mask)),
             "selected_candidate": int(chosen_idx),
             "m12_feasible": bool(proposal_m12.feasible),
+            "m13_accepted": accepted_ref.accepted,
+            "m13_failure": accepted_ref.failure,
             "m13_source": str(accepted_ref.source),
+            "target_speed_mps": ref_v,
+            "m14_raw_status": ctrl_res.status,
+            "m14_reason": ctrl_res.reason,
             "m14_status": 0 if ctrl_res.eligible else 1,
             "m22_source": "primary_acados" if auth.source == "primary" else f"m22_{auth.source}",
             "m22_reason": str(auth.reason),
````
