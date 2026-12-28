## Sistem, altyapı ve artefakt kanıt defteri

Kök `tdrive/`. Bu bölümde S = `scripts/audit_astra/`, F = `outputs/figures/audit_astra/`, U = `tests/audit_astra/test_gates.py`, P = `scripts/audit_astra/production.patch`. P satırları önceki oturumun başlangıç görüntüsüne göre farkı gösterir. Alt başlıklarda kullanılan komutlar aşağıdaki aynı kabukta çalışır. S/final.log son satırı birleşik doğrulama sonucudur. Tek bir düzeltmeye nedensel performans kazancı atamıyorum.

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
