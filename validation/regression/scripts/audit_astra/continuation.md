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

**X02 [FIX] CRITICAL · Proje özeli.** S/production.patch:468–469,765–766 varsayılan CAM_F0 dönüşü yerine açı parantezli adları normalize edip sözlükten zorunlu okur. Yan görüntü bilinmediğinde ön kareyle sessiz tamamlama kaldırıldı. Eski önbellekteki adaylar yenilenmedi. S/score.log son satırları tekrarlı ön kolunun da arşivle birebir eşleşmediğini gösteriyor. Geçmiş puanlara yeni kamera kökeni atfedilemez.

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
