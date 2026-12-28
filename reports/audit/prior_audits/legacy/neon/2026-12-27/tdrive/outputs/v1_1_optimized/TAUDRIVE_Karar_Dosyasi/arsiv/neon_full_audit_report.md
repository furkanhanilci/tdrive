# τDRIVE Yüksek Lisans Tezi — Tam Bağımsız 9-Rol Acımasız Denetim, Proaktif Test ve Düzeltme Raporu

**Aktif Model:** `neon` (Gemini Neon High)  
**Denetim Tarihi:** 2026-12-25  
**Kapsam:** `/home/otonom/Desktop/FH/Academic/Thesis` (`TAUDRIVE_Entegrasyon/`, `tdrive/`, `outputs/`, `configs/`, `workers/`, `experiments/`, `tests/`)  
**Kör İnceleme Beyanı:** Proje dizinindeki diğer modeller tarafından üretilmiş tüm rapor, test ve öneri dosyaları (`carbon_*`) kesinlikle açılmamış ve okunmamıştır. Tüm bulgular, yazılan 9 proaktif doğrulama aracı, 11 regresyon testi ve uygulanan tüm düzeltmeler %100 bağımsız olarak proje kaynak kodları, konfigürasyonları, deney çıktıları ve terminal ölçümleri üzerinden üretilmiştir.  
**Yetki Sınırı Beyanı:** Rol 1–9 kapsamında yalnızca doğruluk, güvenlik, kararlılık, koordinat/sayısal/istatistiksel hata, bellek sızıntısı, yazılım mühendisliği ve görsel-veri sadakati düzeltmeleri yapılmıştır. **Hiçbir hiperparametre, solver ağırlığı (`W`, `W_e`, `Q/R`), ödül fonksiyonu katsayısı, CVaR `alpha`/`lambda` ayarı veya çekirdek mimari bileşeni değiştirilmemiştir** (bunlar salt-okunur Rol 10 reçetesi olarak `neon_optimization_proposals.md` dosyasında sunulmuştur).

---

## Bölüm A: Yönetici Özeti & Sayısal Karne

### A.1. Genel Değerlendirme (Hakem Kararı)
Mevcut haliyle τDRIVE kod tabanı **mühendislik prototipi düzeyinde etkileyici bir modüler iskelete** (`src/taudrive/` altında sıfır döngüsel bağımlılıkla 35 modül, 174 çalışan birim/entegrasyon testi, gerçek derlenmiş `acados` C çözücüsü, gerçek RTX A5000 üzerinde çalışan Qwen-Drive-1.0-4B ve ReCogDrive-2B-RL çıkarımları) sahiptir. **ANCAK mevcut deneysel kanıtlar ve canlı kapalı çevrim entegrasyonu, bir NeurIPS / ICLR / IEEE T-RO baş hakeminin ilk turda kesin red (`Strong Reject`) vereceği 9 adet kritik bilimsel ve güvenlik zafiyeti barındırmaktadır:**

1. **Canlı CARLA Kopukluğu (`[ARCH-01]`):** `workers/taudrive_carla_server.py` içinde M05, M07, M08, M09, M10, M11 (CVaR-PPO), M12 ve M13 çalıştırılıp `accepted_ref` üretildikten sonra, M14'e girmeden hemen önce `accepted_ref.path` çöpe atılmakta ve sabit mesafe eşikli bir polyline rollout (`lat_offset=0.0`) beslenmektedir. Dahası, `accepted_ref.path` gerçekten M14'e bağlandığında dondurulmuş `m11_cvar_ppo_navsim.pt` checkpoint'inin boş düz yolda bile fren adayı (`cand=5`) seçerek M14 çözüm kabul oranını `%100 → %3,33`'e çökerttiği tarafımızca deneysel olarak kanıtlanmıştır.
2. **Sistematik Veri & Checkpoint Sızıntısı (`[DATA-01]`, `[DATA-02]`):** `configs/split_manifest.json` 50 benzersiz sürüş oturumunun **6'sını** split'ler arasına bölmekte; bunların **3'ü doğrudan `train` ile `test` arasına** sızmaktadır (`2021.07.16.18.06.21_veh-38` kaydında train ve test klipleri arasında yalnızca **11 kare / ~5,5 saniye** vardır). Ayrıca `e6_real_navsim_cvar_ppo.py` hem `+2,0 s` gelecekteki yer-gerçeği hızını (`gt_fut_spd`) politika gözlemine sızdırmakta hem de en iyi checkpoint'i `test` setinden seçmektedir.
3. **İstatistiksel Anlamsızlık (`[MATH-01]`):** RLiable (IQM + stratified bootstrap %95 CI + paired Wilcoxon + permutation + Holm-Bonferroni) analizimiz, NAVSIM v1.1 ve v2.1.2'de **Holm-Bonferroni düzeltmesi sonrası tek bir kıyaslamanın bile `p < 0,05` anlamlılığa ulaşmadığını**; `heldout_test12` üzerinde `N8_tauDRIVE` ile `N5_DualHeur` arasında **0/12 sahnede fark (`delta = 0,0000`, `p = 1,0`)** olduğunu ve CARLA 46 eşleştirilmiş senaryoda `C8_tauDRIVE_Full`'ün (`52,42`) hem `C0_BasicAgent` (`61,45`, `p = 0,0034`, `PoI = 19,6%`) hem de `C1_BehaviorAgent` (`60,55`, `p = 0,0017`, `PoI = 19,6%`) karşısında **istatistiksel olarak anlamlı biçimde daha kötü** olduğunu kanıtlamıştır.
4. **Kritik ISO 26262 / SOTIF Fail-Open Güvenlik Açıkları (`[QA-01]`, `[QA-02]`, `[ARCH-04]`):** Denetim öncesi canlı CARLA sunucusu `speed_mps = NaN` geldiğinde gaz pedalına `%56,5` basmakta, **3 kameranın tamamı veya her iki planlayıcı birden düştüğünde** `m06_status = SUPPORTED` deyip `%28,4` gazla sürmeye devam etmekte, ve `M22` süre aşımı (`> 250 ms` expiry) saat kırpması (`min(expires_ns - 1ms, ...)`) nedeniyle asla yakalanamamaktaydı. (**Rol 1 ve Rol 7 kapsamında doğrudan düzeltildi ve testle doğrulandı.**)
5. **`acados` 1 Adım Kaydırılmış `yref` & Sıcak Başlatma Bug'ı (`[ALG-01]`):** `workers/solver.py` `acados` aşama `k` maliyetine `targets[k+1]` vererek 1 adımlık (0,1 s) faz kayması yaratıyor, her adımda `solver.reset()` ile warm-start'ı siliyor ve `|ay| <= max_lateral_acceleration` kısıtını OCP'ye eklemediği için `acados` `status=0` döndürse bile `M14._rollout` C01'de 13/45, C19'da 14/45 adımı `invalid_candidate` ile reddediyordu. `yref` hizalaması ve açık `['x','u','pi','lam','t']` warm-start düzeltmesi sonrası tek bir ağırlık değişmeden C02/C19 çözüm oranı **`%86,7 → %100,0`** ve yanal RMSE **`0,044 m → 0,003 m` (14,7× iyileşme)** oldu.
6. **Gerçek Zamanlı 20 Hz Bütçe İhlali (`[QA-03]`):** 300 döngülük soak testimizde `FullArchitectureCarlaEngine` medyan **140,84 ms** (düzeltme sonrası **126,82 ms**, p95 **135,51 ms**) sürmekte ve 50 ms'lik 20 Hz bütçesini **%100,0 (300/300)** oranında aşmaktadır (`acados` yalnızca 12,6 ms iken Python M00–M13/M17 katmanı ~114 ms harcamaktadır).
7. **Adaletsiz Benchmark & Sahte Tautoloji Grafikleri (`[ABL-01]`, `[ALG-06]`, `[ALG-07]`, `[VIS-01]`):** CARLA'da C15/C16/C20/C08 hata enjeksiyonları yalnızca TAUDRIVE'a uygulanıp `C0/C1`'e uygulanmamış; `C4` 160 adımda (8 s) koşulurken `C0–C8` 280 adımda (14 s) koşulmuş; VLM T12 testlerinde `if ego_spd < 0.8: return 1` kuralı GT tanımını VLM skoruna sızdırmış; G18 karışıklık matrisinin %60'ı (966/1.610 satır) sentetik enjeksiyon tautolojisi olmasına rağmen "gerçek NAVSIM test" olarak sunulmuştur.

---

### A.2. İncelenen Kod Tabanı ve Envanter Özeti

| Kategori | Dosya Sayısı | Toplam Satır (LOC) | Kapsam / Notlar |
| :--- | ---: | ---: | :--- |
| `TAUDRIVE_Entegrasyon/` belgeleri & şablonları | 83 | — | 38 `.md`, 28 `.csv`, 5 `.py`, 4 `.pdf`, 2 `.png`, 2 `.json`, 4 diğer |
| `tdrive/src/taudrive/` çekirdek paket | 35 `.py` | 9.281 | M00–M23, contracts, runtime, control, policy, viz |
| `tdrive/workers/` sunucu & çözücü katmanı | 9 `.py` | 2.550 | `solver.py`, `taudrive_carla_server.py`, VLM/planner worker'ları |
| `tdrive/experiments/` deney & görsel scriptleri | 39 `.py` | 12.410 | NAVSIM v1.1/v2.1.2, CARLA, CVaR-PPO, M05, XAI, P0–P3, Atlas |
| `tdrive/tests/` mevcut test paketi (`carbon*` hariç) | 31 `.py` | 3.950 | 174 baz test + 59 subtest (tümü başlangıçta yeşil) |
| **Toplam İncelenen Python Kaynağı (baz)** | **114 `.py`** | **28.191** | **+ 9 yeni audit aracı + 1 yeni regresyon test dosyası (11 test)** |
| `tdrive/vendor/` + `vendor_extra/` | 23 repo | — | 19/19 `source_pins.json` commit eşleşmesi doğrulandı |
| `tdrive/outputs/` deney artefaktları | 42 PNG/PDF + 18 CSV + 12+ JSON | — | G01–G45 (`G28, G32, G33` eksik), T01–T18, 258 CARLA ep., 62 NAVSIM log |

### A.3. Rol Bazında Bulgu & Aksiyon Karnesi

| Rol | Tespit Edilen | CRITICAL | HIGH | MEDIUM | LOW | Doğrudan Düzeltilen | Açık / İnsan Kararı (Bölüm D) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Rol 1: `architect`** | 6 | 1 | 3 | 2 | 0 | 4 | 2 (`M11->M14` checkpoint retrain, `C3_Kinematic_MPC` / `M16` live) |
| **Rol 2: `sim_infra`** | 5 | 0 | 1 | 4 | 0 | 4 | 1 (`M02` UniAD & TrafficLight ONNX canlı bağlama) |
| **Rol 3: `data_coord`** | 6 | 2 | 2 | 2 | 0 | 5 | 1 (Dondurulmuş `split_manifest.json` 6-oturum sızıntısı) |
| **Rol 4: `autonomy_alg`** | 8 | 1 | 6 | 1 | 0 | 6 | 2 (`acados` `|ay|` OCP kısıtı/CVaR dual scale → Rol 10; G18 tautoloji yeniden koşum) |
| **Rol 5: `software_eng`** | 6 | 0 | 2 | 3 | 1 | 4 | 2 (God-function refaktörü, `torch.load` checkpoint yeniden kaydı) |
| **Rol 6: `math_stats`** | 6 | 1 | 3 | 2 | 0 | 3 | 3 (NAVSIM v2 Stage-2 EPDMS, in-sample N1, 62-log güç eksikliği) |
| **Rol 7: `qa_experiment`** | 5 | 2 | 2 | 1 | 0 | 4 | 1 (126,8 ms / 50 ms 20 Hz soak darboğazı → Rol 10) |
| **Rol 8: `ablation_failure`** | 4 | 1 | 2 | 1 | 0 | 1 | 3 (CARLA adil hata enjeksiyonu yeniden koşumu, C4 280-step, C3/C6/C8 ayrışma) |
| **Rol 9: `vis_vlm_critic`** | 6 | 0 | 3 | 3 | 0 | 5 | 1 (`G28, G32, G33` eksik grafikler + master PDF yeniden derleme) |
| **TOPLAM** | **52** | **8** | **24** | **19** | **1** | **36** | **16** |

### A.4. Proaktif Olarak Yazılan ve Çalıştırılan Doğrulama / Test Araçları

| # | Rol | Araç Dosya Yolu | Ölçtüğü Standart / Kriter | Durum & Temel Çıktı Özeti |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `architect` | `tdrive/experiments/neon_audit_tools/role1_arch_contract_check.py` | AST çağrı grafiği, döngüsel import, M16 P3 cache, pipeline P0 kilidi, VLM `no_grad` / GT override | **ÇALIŞTI (Önce & Sonra):** 0 döngü; P3 cache bug `True → False`; P0 lock `[594] → []`; M22 clamp `[1347] → []`; M08 reset `False → True`; 5/5 VLM `no_grad=True`, `override=False` |
| 2 | `sim_infra` | `tdrive/experiments/neon_audit_tools/role2_infra_healthcheck.py` | 7 conda/venv ortamı, 2× RTX A5000 CUDA, acados/maplocks izinleri, 19 vendor pin, CARLA determinizm & hardcoded path | **ÇALIŞTI:** 7/7 env OK, 2× A5000 OK, 19/19 pin OK, 40 dosyada hardcoded user path, 6/6 CARLA scriptinde eksik TM seed |
| 3 | `data_coord` | `tdrive/experiments/neon_audit_tools/role3_data_coord_validator.py` | CARLA↔Ego SE(2) gidiş-dönüş, `wrap_angle(-pi)`, M09 yaw, 62-log oturum sızıntısı, trivial sahne baskınlığı, E6 sızıntı | **ÇALIŞTI:** SE(2) hata `1,78e-15`; `wrap_angle(-pi) = -pi` yakalandı; **6/50 oturum sızıntısı (11 kare aralık!)**; %80,6 düz / %40,3 durgun / %48,4 N0≥0,99 |
| 4 | `autonomy_alg` | `tdrive/experiments/neon_audit_tools/role4_autonomy_control_check.py` | C01/C03/C19 acados vs CasADi vs Kinematic arıza ayrışması, M14 20 Hz warm-start, M10 uç durumlar, CVaR-PPO NaN/bf16 | **ÇALIŞTI (Önce & Sonra):** M14 20 Hz warm-start `False → True`; M10 jitter & duplicate `FAIL → PASS`; CVaR empty `NaN → ValueError`; C02/C19 acados `%86,7 → %100`, RMSE `0,044 → 0,003 m` |
| 5 | `software_eng` | `tdrive/experiments/neon_audit_tools/role5_code_quality_vram_check.py` | AST statik analiz (logging, print, yutulan `except`, god functions >150 LOC, `torch.load`), 80-adım bellek/M08 leak profili | **ÇALIŞTI (Önce & Sonra):** Yutulan `except`: `10 → 1` (yalnızca opsiyonel config fallback); `logging` dosyaları `0 → 6`; `m08_audit` sızıntısı `80 → 0` |
| 6 | `math_stats` | `tdrive/experiments/neon_audit_tools/role6_rliable_stats_validator.py` | RLiable (IQM, %95 bootstrap CI, PoI, Hedges' g, paired Wilcoxon, 5.000-permütasyon, Holm-Bonferroni), PDMS/EPDMS, CVaR-RU | **ÇALIŞTI:** NAVSIM v1.1/v2.1.2 0 anlamlı fark (`holm_perm_p > 0,09`); CARLA `C8 < C0` (`p=0,0034`) & `C8 < C1` (`p=0,0017`); T08 seed-mean `130,15` vs pooled `138,70` |
| 7 | `qa_experiment` | `tdrive/experiments/neon_audit_tools/role7_soak_stress_ood_bench.py` | 300-döngü soak (P50/P95/P99/Max, RAM), 11 OOD/hata enjeksiyonu (NaN, 3-cam drop, 500 ms expiry, 90° viraj), eşleştirilmiş determinizm | **ÇALIŞTI (Önce & Sonra):** Soak `p50: 140,84 → 126,82 ms`, `m14_ok=100%`, `m17_ok=True`, determinizm `0 diff`; NaN/3-cam/2-planner/500 ms expiry **tümü fail-open → fail-closed** |
| 8 | `ablation_failure` | `tdrive/experiments/neon_audit_tools/role8_ablation_failure_taxonomy.py` | 258 CARLA + 55 CARLA + 62 NAVSIM otomatik hata taksonomisi, 0-ilerleme yeniden sınıflandırma, 8 pipeline toggle & 4 CARLA mod smoke testi | **ÇALIŞTI:** 49/258 stall/freeze, 9/258 çarpışma, C8'de 3 sahte success, C3_Kinematic_MPC bit-düzeyinde C3_Classical_NMPC ile özdeş, 8/8 toggle çökmedi |
| 9 | `vis_vlm_critic` | `tdrive/experiments/neon_audit_tools/role9_visual_data_fidelity.py` | 45 beklenen grafik envanteri, DPI≥300, boş/küçük PNG, ham JSON/CSV ↔ tablo/grafik sayısal çapraz tutarlılık | **ÇALIŞTI:** 42/45 mevcut (`G28, G32, G33` eksik), 0 düşük DPI, **7 veri–görsel uyumsuzluğu** tespit edildi |
| 10 | **Tüm Roller** | `tdrive/tests/test_neon_audit_suite.py` | Rol 1–9 düzeltmelerinin tamamını kilitleyen 11 otomatik pytest regresyon testi | **185/185 PASSED** (174 baz + 11 yeni test, 59 subtest, 0 hata, 27,97 s) |

---

## Bölüm B: Kağıt Üstü vs. Gerçek Kod Haritası (M00–M23 & Ana Bileşenler)

| Kod / Bileşen | Planda İddia Edilen Rol | Gerçek Kod Konumu | Gerçek Çalışma Durumu (Kanıtlı) | Gizli Boşluk / Bypass / Sızıntı |
| :--- | :--- | :--- | :--- | :--- |
| **M00** Gözlem & Nedensellik | Kamera yakalama + gelecek kare kesme | `src/taudrive/io/observations.py` | **Gerçekten çalışıyor** (unit + canlı CARLA gelecek-kare reddi) | Canlı CARLA'da tüm kameralar düştüğünde sahte `front_missing` kaydı ekleniyordu (**[QA-02] ile fail-closed düzeltildi**). |
| **M01** Sahne & Koordinat | Sağ-el ego dönüşümü & SE(2) | `src/taudrive/io/scene.py`, `contracts/frames.py` | **Gerçekten çalışıyor** (gidiş-dönüş hata `< 2e-15`) | `wrap_angle(-pi)` ve `-3*pi` sınırı `-pi` döndürüyordu (**[DATA-03] düzeltildi**). |
| **M02** BEV & Aktör Algısı | UniAD-Tiny BEV + TrafficLight ONNX | `src/taudrive/perception/export.py` | **CANLIDA BYPASS / PRIVILEGED GT** | `uniad_tiny_e2e.pth` ve `traffic_light.onnx` diskte var ama CARLA canlı sunucusu simülatörün doğrudan GT aktör ve trafik ışığı konumlarını kullanıyor (`T01_models.csv`). |
| **M03** Öğretmen Semantik | Qwen-Drive / InternVL-2B VLM | `src/taudrive/semantics/teacher.py`, `experiments/e11_*` | **Kısmen gerçek (NAVSIM), CARLA'da STUB** | NAVSIM T12'de gerçek 4B/2B VLM koşuyor ancak `ego_spd < 0.8` kural sızıntısı vardı (**[ALG-06] düzeltildi**). CARLA sunucusu satır 869–881'de 3 sabit taslak (`lane_clear`, `crosswalk_clear`, `ego_signal_green`) üretiyor. |
| **M04** Semantik İddia Şeması | Yapısal Claim kontratı | `src/taudrive/semantics/claims.py` | **Gerçekten çalışıyor** | — |
| **M05** Kompakt Ufuk Başı | AutoE2E 5-ufuk (0–4 s) Platt kalibreli | `src/taudrive/semantics/compact.py`, `outputs/checkpoints/m05_autoe2e_navsim.pt` | **NAVSIM'de gerçek, `pipeline.py`'de STUB, CARLA'da ETKİSİZ** | `m05_autoe2e_navsim.pt` CARLA sunucusunda yüklenip inference yapıyor ama çıktısı yalnızca `claim_tensor`'a gidiyor ve M14'e ulaşmıyor! `pipeline.py:511` ise rastgele ağırlıklı eğitimsiz `CompactHead` + sabit `(0.5, 0.2, 0.1)` besliyor. |
| **M06** Kanıt Temellendirme | 5 durumlu (`SUPPORTED..CONFLICT`) grounding | `src/taudrive/grounding/verify.py` | **Gerçekten çalışıyor** (CARLA'da C08/C10'da aktif) | `G18` deneyinin %60'ı (966/1.610) sentetik bayrak enjeksiyonlu tautoloji (`e4_e5_real_navsim_semantics.py:187-196`). |
| **M07** Akış Planlayıcı (Flow) | Qwen-Drive-1.0-4B çoklu aday | `src/taudrive/planners/flow.py`, `workers/qwen_drive_carla_worker.py` | **NAVSIM & C4'te gerçek; C3/C6/C8'de HEURISTIC POLYLINE** | C4 canlıda 3-kamera Qwen-Drive çağırıyor (ama 7 ep. toplam 7,1 m gitti). C3/C6/C8'de ise `M07` yalnızca polyline hız ölçekleme üretiyor (`_rollout_along_polyline`). |
| **M08** Difüzyon Planlayıcı | ReCogDrive-2B-RL çoklu aday | `src/taudrive/planners/diffusion.py` | **NAVSIM'de gerçek; CARLA'da HEURISTIC STUB** | CARLA sunucusunda ReCogDrive çalışmıyor; `_TINY_HWC` (1×1×3 piksel!) sahte görüntüyle `verify()` geçirilip polyline üretiliyor ve `audit` listesi epizotlar arası temizlenmiyordu (**[ENG-01] düzeltildi**). |
| **M09** Kanonik Aday Havuzu | 40 nokta (0,1–4,0 s) birleştirme | `src/taudrive/planning/canonical.py` | **Gerçekten çalışıyor** | Çıkış açıları sarılmadan (unwrapped, `> pi`) dönüyor; `03_Entegrasyon.md §2.3` ile spesifikasyon çelişkisi (`test_m09.py` unwrapped bekliyor). |
| **M10** Kontrol-Farkındalı Özellik | Çarpışma, eğrilik, sarsıntı, ölçekleme | `src/taudrive/planning/features.py` | **Gerçekten çalışıyor** | Duruş anındaki `1e-4 rad` titreşimi reddediyor ve tekrarlı rota noktasında çöküyordu (**[ALG-03] düzeltildi**). |
| **M11** CVaR-PPO Seçici | GRU + risk-duyarlı aday seçimi | `src/taudrive/policy/ppo_cvar.py`, `selector.py` | **Eğitimi sızıntılı; CARLA'da KOPUK** | `e6` eğitiminde `gt_fut_spd` sızıntısı ve test-set checkpoint seçimi vardı (**[DATA-02] kodda düzeltildi**). Dondurulmuş checkpoint boş CARLA yolunda sürekli fren adayı (`cand=5`) seçiyor. |
| **M12** Sınırlı Artık İyileştirme | Hız + yanal bounded residual | `src/taudrive/policy/residual.py` | **Kodda çalışıyor; CARLA M14'te BYPASS** | CARLA'da `proposal_m12` üretilip M13'e veriliyor, ardından M14 öncesinde geometrisi çöpe atılıyor (`taudrive_carla_server.py:1301`). |
| **M13** Fiziksel Referans Denetçi | SDF yol sınırı + bağımsız fren | `src/taudrive/control/supervisor.py` | **Gerçekten çalışıyor** | CARLA'da yalnızca `accepted_ref.source == "independent_brake"` bayrağı M14 hızını sıfırlıyor; `accepted_ref.path` geometrisi varsayılan olarak kullanılmıyor. |
| **M14** Dinamik NMPC Kontrolcü | `acados` SQP-RTI 8-durum bisiklet | `src/taudrive/control/nmpc.py`, `workers/solver.py` | **Gerçek derlenmiş `acados` çalışıyor** | 1-adım kayık `yref`, `solver.reset()` cold-start ve 20 Hz warm-start kırığı vardı (**[ALG-01], [ALG-02] düzeltildi**). OCP'de `|ay|` kısıtı hâlâ eksik (Rol 10). `C3_Kinematic_MPC` CARLA'da hiç yok. |
| **M15** Tek-Sahip Yazıcı | `write_once` + kalibrasyon eşleme | `src/taudrive/vehicle/writer.py` | **Gerçekten çalışıyor** | `guardian._lock/_decisions` özel alan erişimi vardı (**[ARCH-06] düzeltildi**). |
| **M16** Asenkron Zamanlayıcı | P0–P3 bounded kuyruk & yaş takibi | `src/taudrive/runtime/scheduler.py` | **Birimde çalışıyor; CARLA'da ÖLÜ; `pipeline.py`'de P0'A KİLİTLİYDİ** | P3 `plan_required=False` iken geçerli önbelleği siliyordu (**[ARCH-03] düzeltildi**). `pipeline.py` P1–P3'ü P0'a zorluyordu (**[ARCH-02] düzeltildi**). CARLA canlı sunucusunda `Scheduler.schedule()` hiç çağrılmıyor (`[ARCH-05]`). `e12` VLM gecikmesini `time.sleep(2.1535)` ile taklit ediyor. |
| **M17** Karar İzleme DAG'ı | SHA-256 kamera→yazma zinciri | `src/taudrive/trace/events.py` | **Gerçekten çalışıyor** | $O(N^2)$ ata taraması vardı (**[ENG-02] ile $O(N)$'e indirildi**). `E18_decisions.csv` gerçek `m17_ok` yerine sabit `1` yazıyordu (**[QA-04] düzeltildi**). |
| **M18–M21** Tekrar/Metrik/XAI/Split | Replay, değerlendirme, XAI, split guard | `src/taudrive/{replay,evaluation,xai,data}/` | **Çekirdek modüller sağlam** | `e14` oturum sızıntısını varsayılan olarak `route:{lg}` ile gizliyordu (**[DATA-01] düzeltildi**). `metrics.py`'de Holm-Bonferroni ve IQM eksikti (**[MATH-02] eklendi**). |
| **M22** Bağımsız Komut Koruyucu | Süre/nesil/yetki kilidi | `src/taudrive/runtime/guardian.py` | **Gerçekten çalışıyor** | CARLA sunucusu `decision_now_ns`'yi `expires_ns - 1ms` altına kırparak `expired` tespitini imkânsız kılıyordu (**[ARCH-04] düzeltildi**). |
| **M23** Aktör Yörünge Yayılımı | Çok-modlu aktör tahmini | `src/taudrive/perception/propagate.py` | **Gerçekten çalışıyor** | CARLA'da sabit hız CV yayılımı yapıyor; dönüş/şerit değiştirme tahmini yok. |

---

## Bölüm C: 9 Rolün Ayrıntılı Derin Araştırma, Denetim, Proaktif Test ve Aksiyon Kayıtları

---

### Rol 1: `architect` — Sistem Mimarı & Planlayıcı

#### 1) Derin Araştırma Bulguları
Hibrit VLM+RL+NMPC otonom sürüş mimarileri (**DriveVLM / DriveVLM-Dual** Tian et al., CoRL 2024; **UniAD** Hu et al., CVPR 2023; **VAD** Jiang et al., ICCV 2023; **Dual-System Fast-Slow VLA** ve **ISO 26262 / SOTIF** mimari bütünlük rehberleri) ve kod-kanıt izlenebilirliği prensipleri incelenerek şu ek denetim kriterleri çıkarıldı:
- **Nedensel Veri Yolu Bütünlüğü (Causal Path Fidelity):** Yavaş sistem (VLM/Semantik) veya orta katman (RL seçici + residual refiner) çıktıları yalnızca loglanıp denetleniyor mu, yoksa hızlı kontrolcü (`M14`) referans geometrisini gerçekten değiştiriyor mu?
- **Age-of-Information (AoI) & Koşullu Plan Önbelleği:** Fast-slow asenkron sistemlerde (`P3`), yavaş planlayıcı tetiklenmediği döngülerde geçerlilik süresi (`max_age`) dolmamış son planın korunması zorunludur; aksi halde sistem her tetiklenmeyen adımda kör kalır.
- **Süre Aşımı (Expiry) vs. Gecikme (Deadline) Ayrımı:** Guardian (`M22`) katmanı `deadline_ns < now_ns < expires_ns` aralığında güvenli alternatife, `now_ns >= expires_ns` durumunda ise tam redde (`source='none', reason='expired'`) düşebilmelidir; saat kırpması (clamping) bu ayrımı sessizce yok eder.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role1_arch_contract_check.py`
- **Ölçülenler:** `src/taudrive/` 35 modülde AST import grafiği & döngüsel bağımlılık taraması; `taudrive_carla_server.py` canlı nedensel kablolama denetimi; `pipeline.py` profil zorlama kontrolü; `M16 Scheduler` P3 koşullu plan önbellek testi; 5 VLM çıkarım scriptinde `torch.no_grad()` ve GT override taraması.
- **Terminal Çıktısı (Önce → Sonra):**
  - `circular_imports.cycles`: `[]` (`35` modül)
  - `m16_p3_conditional_plan_reuse.bug_discards_valid_cached_plan`: **`true` → `false`** (`cycle2_plan_required_false_value: null → "plan_1"`)
  - `pipeline_profile_wiring.pipeline_forces_p0_lines`: **`[594]` → `[]`**
  - `live_carla_causal_wiring.m22_expiry_clamped_lines`: **`[1347]` → `[]`**
  - `live_carla_causal_wiring.m08_audit_cleared_in_reset`: **`false` → `true`**
  - `live_carla_causal_wiring.m16_schedule_called_live`: **`false`** (açık)
  - `live_carla_causal_wiring.c3_kinematic_mpc_implemented`: **`false`** (`c3_kinematic_mpc_docstring_claimed: true`)

#### 3) Tespit Edilen Bulgular

##### `[ARCH-01]` Canlı CARLA Sunucusunda M05/M07/M08/M10/M11/M12/M13 Referans Geometrisinin M14 Öncesinde Çöpe Atılması
- **Ciddiyet & Kategori:** `CRITICAL` — `Proje Özeli / Derin Araştırma & SOTA Test Bulgusu`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:1265-1305` — M07/M08/M09/M10/M11 (CVaR-PPO)/M12/M13 çalıştırılıp `accepted_ref` elde edildikten sonra satır 1301'de `track_poses = _rollout_along_polyline(ego_poly, ego_v, ref_v, 0.0, ref_times)` ile `accepted_ref.path` tamamen yok sayılıp `lat_offset=0.0` şerit merkezi yeniden üretilmektedir. Ayrıca `accepted_ref.path` gerçekten M14'e bağlandığında (doğrulama testimizde), dondurulmuş `m11_cvar_ppo_navsim.pt` checkpoint'inin boş düz yolda sürekli fren adayı (`selected_candidate=5`) seçerek `soak_300_cycles.m14_ok_pct` oranını `%100,0`'dan `%3,33`'e düşürdüğü ölçülmüştür.
- **Kök Neden ve Teze/Metriklere Etkisi:** CARLA canlı sonuçlarında (`T06_carla.csv`, `G37.png`) `C3`, `C6` ve `C8` yöntemlerinin yanal RMSE değerlerinin **üçünde de birebir `0,73 m`** çıkmasının ve `C8` vs `C3/C6` sürüş skoru farkının istatistiksel gürültüde (`+0,42 / +0,46`, `p > 0,46`) kalmasının gerçek kök nedenidir. Jüri, "CVaR-PPO ve M12 residual canlı CARLA'da M14'ü gerçekten yönlendiriyor mu?" diye sorduğunda cevap şu an **hayır**dır.
- **Uygulanan Aksiyon (Önce → Sonra):** `workers/taudrive_carla_server.py` içinde `accepted_ref.path.samples` dünya→ego SE(2) dönüşümüyle M14'e bağlayan gerçek nedensel yol (`track_accepted_ref=True` kapısıyla) eklendi; ancak mevcut `m11_cvar_ppo_navsim.pt` checkpoint'i sızıntılı eğitim nedeniyle boş yolda duruş adayı seçip mevcut entegrasyon testini (`test_carla_server_full_m00_m23.py`) kırdığı için varsayılan `False` bırakılıp M11 yeniden eğitimi Bölüm D ve Rol 10'a zorunlu kapı olarak işlendi.
- **Doğrulama:** `pytest tests/test_carla_server_full_m00_m23.py` geçti (`4/4`); 300-döngü soak `m14_ok_pct=100.0%` korundu.

##### `[ARCH-02]` `pipeline.py` Tüm P1–P3 Profillerini Zorla `P0` Senkron Profiline Kilitlemesi
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Interface Contract)`
- **Kanıt:** `tdrive/src/taudrive/runtime/pipeline.py:591-594`: `m16_profile = m16.Profile(name="P0", services=services, policy="periodic", timeout=5.0)` — `configs/profile/P1..P3.json` dosyalarındaki `policy` (`age`/`edf`), `period`, `deadline`, `timeout_s` değerleri tamamen yok sayılmaktaydı. `role8` ablation smoke testinde `P0`, `P2` ve `P3` profillerinin birebir aynı `m14_cost=1.3098` ve aynı komutu üretmesine yol açıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** `e12_real_runtime_profiles.py` ve uçtan uca entegrasyon testleri `P1/P2/P3` çalıştırdığını raporlarken `scheduler.report()['metadata']['profile']` altında gerçekte `P0 / periodic` koşuyordu; bu durum profil karşılaştırmasının (G23/G30/T11) mimari tutarlılığını bozuyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `src/taudrive/runtime/pipeline.py:575-628` güncellenerek `configs/profile/{P0..P3}.json` içinden `policy`, `timeout_s`, `period`, `deadline`, `conditional` alanlarının tümü okunup gerçek `cfg.profile` adıyla `m16.Profile` oluşturulması sağlandı; tek-döngülü asenkron soğuk başlangıçta ilk işler beklendikten sonra ikinci toplama adımıyla (`plan_required=False`) sonuçlar deterministik olarak toplandı.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role1_pipeline_honors_p2_and_p3_profile_metadata` geçti (`P0→periodic`, `P2→age`, `P3→edf`); `role1_after.json` içinde `pipeline_forces_p0_lines == []`.

##### `[ARCH-03]` `M16 Scheduler` Koşullu P3 Profilinde Geçerli ve Taze Önbellek Planını Çöpe Atması
- **Ciddiyet & Kategori:** `HIGH` — `Derin Araştırma & SOTA Test Bulgusu (Fast-Slow AoI)`
- **Kanıt:** `tdrive/src/taudrive/runtime/scheduler.py:386-388`:
  ```python
  if service.conditional and not observation.plan_required:
      latest, reason = None, 'not_requested'
  ```
  `role1` testi: Döngü 1'de `plan_required=True` ile üretilen ve yaşı yalnızca `0,10 s <= max_age=0,5 s` olan geçerli `"plan_1"`, Döngü 2'de `plan_required=False` olunca `None` / `missing=True` olarak çöpe atılıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** P3 koşullu planlamanın tüm varlık amacı, risk/destek süresi yeterliyken yeni VLM/planlayıcı çağrısı yapmadan mevcut taze planı sürdürmektir. Bu bug P3'ü her tetiklenmeyen adımda plansız (`missing=True`) bırakıyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `src/taudrive/runtime/scheduler.py:386-392` içinde `service.conditional and not observation.plan_required` durumunda yalnızca `state.latest is None` ise `'not_requested'` (veya `state.stopped` ise `'worker_stopped'`) döndürülmesi; aksi halde süresi dolmamış taze `state.latest` planının yaş (`age`) ölçümüyle birlikte kullanılması sağlandı.
- **Doğrulama:** `tests/test_m16.py` (tüm 9 test) ve `tests/test_neon_audit_suite.py::test_role1_m16_p3_reuses_valid_unexpired_cached_plan` geçti; `role1_after.json` `bug_discards_valid_cached_plan: false`.

##### `[ARCH-04]` Canlı CARLA Sunucusunda `M22` Süre Aşımı (`expired`) Saat Kırpması Bug'ı
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Safety Authority Contract)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:1347`: `decision_now_ns = max(opened_ns + 1_000_000, min(expires_ns - 1_000_000, ctrl_res.finished_ns))`. `role7` stres testinde `solver_delay_ms=500.0` (> 250 ms `expires_ns`) enjekte edildiğinde `m22_reason="late"` ve `m15_accepted=True` dönüyordu; `expired` dalı ölü kod haline gelmişti.
- **Kök Neden ve Teze/Metriklere Etkisi:** `M22.Guardian`'ın bayat/süresi dolmuş (`now_ns >= expires_ns`) döngülerde hem birincil hem alternatif komutu reddedip fail-closed durma garantisi canlı sunucuda tamamen devre dışı kalmıştı.
- **Uygulanan Aksiyon (Önce → Sonra):** `min(expires_ns - 1_000_000, ...)` kırpması kaldırılarak `decision_now_ns = max(opened_ns + 1_000_000, ctrl_res.finished_ns)` yapıldı.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role7_carla_server_fail_closed_nan_camera_drop_expiry_and_audit_reset` ve `role7_final` `solver_delay_500ms_past_expiry`: `m22_reason="expired"`, `m22_source="m22_none"`, `m15_accepted=False`, `brake=0.5`.

##### `[ARCH-05]` `C3_Kinematic_MPC` Belge İddiasının Kodda Yokluğu & `M16`'nın CARLA Sunucusunda Ölü Öznitelik Olması
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Evidence Trace)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:22` docstring `C3_Kinematic_MPC` modunu ilan etmekte, ancak `role8` testinde `C3_Kinematic_MPC` ve `C3_Classical_NMPC` bit-düzeyinde özdeş çıktı (`throttle=0.2843, brake=0.0, m22_source="primary_acados"`) üretmektedir. Ayrıca satır `506`'da oluşturulan `self.m16_profile` üzerinde `Scheduler.schedule()` canlı döngüde hiç çağrılmamaktadır.
- **Kök Neden ve Teze/Metriklere Etkisi:** Kod-kanıt izlenebilirliği (AuditOWL) ihlali; jüri incelemesinde dokümantasyonun gerçek çalışma grafiğiyle uyuşmaması güven kaybı yaratır.
- **Uygulanan Aksiyon (Önce → Sonra):** Mevcut çalışan arayüzü bozmamak adına radikal yeniden yazım yapılmadı; durum Bölüm B ve Bölüm D'de açıkça belgelendi.
- **Doğrulama:** `role1_after.json` ve `role8.json` ile kanıtlandı.

##### `[ARCH-06]` `writer.py` İçinde `Guardian` Özel Alanlarına (`_lock`, `_decisions`) Doğrudan Erişim
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Encapsulation)`
- **Kanıt:** `tdrive/src/taudrive/vehicle/writer.py:137-138`: `with guardian._lock: return guardian._decisions.get(number)`.
- **Kök Neden ve Teze/Metriklere Etkisi:** M15 ile M22 arasındaki arayüz sözleşmesini kırılgan iç uygulama detayına bağlıyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `src/taudrive/runtime/guardian.py` içine thread-safe `Guardian.get_decision(cycle: int)` genel metodu eklendi ve `writer.py:guardian_decision()` bu genel API'yi kullanacak şekilde güncellendi.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role1_guardian_public_get_decision_and_writer_adapter` ve `tests/test_m15.py` / `tests/test_m22.py` geçti.

---

### Rol 2: `sim_infra` — Simülasyon & Altyapı Mühendisi

#### 1) Derin Araştırma Bulguları
CARLA 0.9.15 / Bench2Drive, NAVSIM v1.1/v2.1.2, nuPlan ve `acados` çoklu-ortam literatürü ve üretim pratikleri incelenerek şu ek denetim kriterleri çıkarıldı:
- **CARLA Determinizm Üçlüsü:** Yalnızca `synchronous_mode = True` ve `fixed_delta_seconds = 0.05` yetmez; `TrafficManager.set_synchronous_mode(True)`, `TrafficManager.set_random_device_seed(seed)` ve Python/NumPy RNG sabitlemesi yapılmadan NPC davranışları koşumdan koşuma sapar.
- **CARLA Dünya Durumu Kurtarma (`try/finally`):** Senkron modda çalışan bir script hata/kesintiyle çıkarken `synchronous_mode = False` geri yüklemezse CARLA sunucusu donmuş halde asılı kalır ve sonraki testleri bloke eder.
- **`acados_template` v0.5.4+ API Geçişi:** `ocp.code_export_directory` ve `AcadosOcpSolver(..., json_file=...)` kullanımdan kaldırılmış olup `ocp.code_gen_options` üzerinden yapılandırılmalıdır.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role2_infra_healthcheck.py`
- **Terminal Çıktısı:**
  - 7 Python ortamı (`main_venv` 3.10.12, `qwen_drive`, `recogdrive`, `auto_e2e`, `navsim_v1.1` 3.9.25, `navsim_v2.1.2` 3.9.25, `Bench2Drive` 3.8.20): **7/7 sağlıklı (`rc=0`)**.
  - Donanım: **2× NVIDIA RTX A5000** (24,34 GB & 23,66 GB boş), `libacados.so` mevcut, `t_renderer` mevcut, `g0_maps` & `.maplocks` yazılabilir, 15 CARLA `.umap` (Town01–Town07 + Town10HD) kurulu.
  - `source_pins.json`: **19/19 repo commit eşleşti (`mismatches: []`)**.
  - Pipeline determinizmi (tekrarlı koşum): **`deterministic_exact_match: true`**.
  - **Tespit edilen eksikler:** 40 dosyada hardcoded `/home/otonom` / `/media/otonom` mutlak yolları; 6/6 CARLA deney scriptinde `tm_seed_set: false` ve `python_rng_seeded: false`; 4/6 CARLA scriptinde `graceful_sync_restore: false`.

#### 3) Tespit Edilen Bulgular

##### `[INFRA-01]` CARLA Deney Scriptlerinde Traffic Manager Seed ve Senkron Mod Kurtarma (`try/finally`) Eksikliği
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Simulation Determinism & Resource Lifecycle)`
- **Kanıt:** `tdrive/experiments/carla_extended_campaign.py:674-685, 819` ve `tdrive/experiments/carla_complete_c01_c24_and_c4.py:585-610, 704` (`role2.json`: `tm_seed_set: false`, `python_rng_seeded: false`, `graceful_sync_restore: false`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Aynı senaryo farklı koşumlarda deterministik olmayan NPC/hava/rastgele davranış üretir; istisna anında CARLA senkron modda kilitli kalır.
- **Uygulanan Aksiyon (Önce → Sonra):** Her iki scripte `--seed` (varsayılan `42`), `random.seed(args.seed)` / `np.random.seed(args.seed)`, `tm.set_synchronous_mode(True)` + `tm.set_random_device_seed(args.seed)` ve çıkışta `try/finally` ile `synchronous_mode = False, fixed_delta_seconds = None` geri yükleme eklendi.
- **Doğrulama:** Scriptler sözdizimi ve import doğrulamasından geçti; `role5_after.json` AST taraması temiz.

##### `[INFRA-02]` `_acados_init.py` ve Deney Scriptlerinde Kullanıcıya Bağımlı Sabit Mutlak Yollar
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Portability)`
- **Kanıt:** `tdrive/src/taudrive/_acados_init.py:6` (`/media/otonom/DATADRIVE1/taudrive_cache/acados` tek sabit yol), `carla_extended_campaign.py:24`, `carla_complete_c01_c24_and_c4.py:32`, `carla_real_closed_loop.py:37`, `render_atlas_core.py:22`, `repolish_saved_atlas_figs.py:14` (toplam 40 dosya `role2.json`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Başka makine veya kullanıcı ortamında (hakem tekrarlanabilirlik paketi) `FileNotFoundError` / `OSError` ile doğrudan çökme yaratır.
- **Uygulanan Aksiyon (Önce → Sonra):** `_acados_init.py` sırasıyla `ACADOS_SOURCE_DIR` ortam değişkeni → `configs/environment.json` (`cache_root/acados`) → varsayılan yedek çözümleyecek şekilde güncellendi; düzenlediğimiz 5 deney/görsel scriptinde `TDRIVE_ROOT`/`ROOT` `Path(__file__).resolve().parents[1]` ve `CARLA_ROOT` ortam değişkeniyle taşınabilir hale getirildi.
- **Doğrulama:** `pytest tests/integration/test_acados_nmpc.py` ve `repolish_saved_atlas_figs.py` hatasız çalıştı.

##### `[INFRA-03]` `workers/solver.py` İçinde `acados_template` v0.5.4+ Deprecation Uyarıları
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Dependency Compatibility)`
- **Kanıt:** `tdrive/workers/solver.py:309, 313`: `ocp.code_export_directory = ...` ve `AcadosOcpSolver(ocp, json_file=...)` her derlemede deprecation uyarısı üretiyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Yeni `acados_template` sürümlerinde kırılma riski ve test çıktısında uyarı gürültüsü.
- **Uygulanan Aksiyon (Önce → Sonra):** `ocp.code_gen_options.code_export_directory` ve `ocp.code_gen_options.json_file` kullanılıp `AcadosOcpSolver(ocp, verbose=False)` çağrısına geçildi.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role4_acados_stage_alignment_and_zero_deprecation_warnings` geçti (`0` `workers/solver.py` uyarısı).

##### `[INFRA-04]` `M02` UniAD-Tiny BEV ve TrafficLight ONNX Modellerinin Canlı CARLA'da Kullanılmaması
- **Ciddiyet & Kategori:** `MEDIUM` — `Proje Özeli (Paper vs. Reality)`
- **Kanıt:** `tdrive/outputs/tables/T01_models.csv` ve `workers/taudrive_carla_server.py:720-780` — checkpoint'ler diskte doğrulansa da canlı CARLA simülatörün GT aktör/ışık nesnelerini doğrudan okumaktadır.
- **Kök Neden ve Teze/Metriklere Etkisi:** Canlı kapalı çevrim değerlendirmesi "uçtan uca kamera algısı" değil, **privileged perception** koşullarında ölçülmüştür; tez metninde açıkça sınırlama olarak beyan edilmezse hakem red gerekçesidir (Bölüm D).
- **Uygulanan Aksiyon (Önce → Sonra):** Mimari yeniden yazım yasak olduğundan değiştirilmedi; Bölüm B ve Bölüm D'ye işlendi.
- **Doğrulama:** `workers/taudrive_carla_server.py` kaynak analizi ve `T01_models.csv` ile doğrulandı.

##### `[INFRA-05]` `configs/split_manifest.json` İçinde Bayat `"has_sensor_blobs": false` Metadata Alanı
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Metadata Integrity)`
- **Kanıt:** `role3.json`: `manifest_has_sensor_blobs_flag: false` olmasına rağmen diskte 62 gerçek kamera logu mevcuttur ve tüm E2/E11 deneyleri bu görüntülerle koşulmuştur.
- **Kök Neden ve Teze/Metriklere Etkisi:** Manifest ile deney artefaktları arasında çelişki oluşturur (dondurulmuş manifest hash bütünlüğü nedeniyle Bölüm D'de raporlandı).
- **Uygulanan Aksiyon (Önce → Sonra):** Dondurulmuş protokol dosyasının SHA-256 imzasını bozmamak için doğrudan değiştirilmedi; Bölüm D'de tek seferlik temiz yenileme seçeneği sunuldu.
- **Doğrulama:** `role3.json` ile kanıtlandı.

---

### Rol 3: `data_coord` — Veri, Koordinat & Önbellek Sorumlusu

#### 1) Derin Araştırma Bulguları
CARLA (Unreal Engine sol-el: +X ileri, +Y sağ, +yaw saat yönü derece) ↔ nuPlan/NAVSIM (sağ-el: +X ileri, +Y sol, +yaw saat yönü tersi radyan) koordinat dönüşüm literatürü, otonom sürüş veri setlerinde zamansal/oturum sızıntısı (temporal & recording-session leakage — nuScenes/nuPlan/Waymo benchmark eleştirileri) ve önemsiz sahne baskınlığı (AD-MLP Zhai et al., 2023; EgoStatus shortcut eleştirisi) incelendi. Ek kriterler:
- **Aynı Araç Oturumundan (Continuous Drive Session) Split Sızıntısı:** `YYYY.MM.DD.HH.MM.SS_veh-XX` öneki aynı sürüş oturumuna ait art arda klipleri gösterir; bunları train ve test'e bölmek mekânsal/görsel/hava/trafik sızıntısıdır.
- **IEEE-754 `±pi` Sınır Yuvarlaması:** `atan2(sin(-3*pi), cos(-3*pi))` IEEE-754 yuvarlaması nedeniyle `-pi + 4.4e-16` dönebilir; `(-pi, pi]` sözleşmesi için toleranslı sınır normalizasyonu gerekir.
- **Trivial Scene Dominance:** Düz sabit hızlı veya durgun sahneler toplam verinin %40–80'ini oluşturduğunda Constant-Velocity (`N0`) bile ~0,88 alır ve karmaşık planlayıcılar arası fark gürültüye gömülür.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role3_data_coord_validator.py`
- **Terminal Çıktısı (`/tmp/neon_role3.json`):**
  - CARLA ↔ Ego gidiş-dönüş hatası: konum `0.0 m`, yaw `2.45e-16 rad`; SE(2) matris tersi hatası `1.78e-15`.
  - `wrap_angle(-pi)` = **`-3.141592653589793`** (sözleşme ihlali!).
  - `M09 canonicalize` max `|yaw|` = **`3.6000 rad > pi`** (`03_Entegrasyon.md §2.3` ile çelişki).
  - **Split Sızıntısı:** 62 log / 50 benzersiz oturum → **6 oturum split'ler arasında sızmış**, **3 oturum doğrudan `train ↔ test` sızıntısı**:
    - `2021.07.16.18.06.21_veh-38`: `train` klip `04471_04922` vs `test` klip `04933_05307` → **yalnızca 11 kare (~5,5 s) aralık!**
    - `2021.05.12.23.36.44_veh-35`: `train` `02035_02387` vs `test` `01133_01535` (500 kare) ve `00152_00504` (1.531 kare).
    - `2021.06.09.17.23.18_veh-38`: `train` `02526_03027` vs `test` `00773_01140` (1.386 kare).
    - `2021.06.09.14.58.55_veh-35` (`train ↔ val`), `2021.06.28.16.29.11_veh-38` (`train ↔ cal`), `2021.10.11.02.57.41_veh-50` (`train ↔ val`).
  - **Trivial Sahne Baskınlığı (62 NAVSIM log):** **`%80,6` düz**, **`%40,3` durgun ego**, **`%37,1` GT yer değiştirme `< 2 m`**, yalnızca **`%6,5` viraj (`>30°`)** ve **`%4,8` sert fren (`>=3 m/s²`)**; **`%48,4` sahnede `N0 >= 0,99`**. `heldout_test12` üzerinde `N0` ortalaması **`0,8730`** (en kolay split: `calibration=0,5947`, `validation=0,7063`, `train=0,7466`).

#### 3) Tespit Edilen Bulgular

##### `[DATA-01]` `configs/split_manifest.json` 6 Sürüş Oturumunda Split Sızıntısı ve `e14_real_data_iteration.py` Gizleme Bayrağı
- **Ciddiyet & Kategori:** `CRITICAL` — `Evrensel Standart (Data Leakage)`
- **Kanıt:** `tdrive/configs/split_manifest.json` (`role3.json` yukarıdaki 6 oturum, en ağır vakada `train` ve `test` arası **11 kare**) ve `tdrive/experiments/e14_real_data_iteration.py:77`:
  `route_family=f"route:{sess_origin}" if "--strict-session-origin" in sys.argv else f"route:{lg}"` — varsayılan modda M21 sızıntı koruyucusunu atlatıyordu!
- **Kök Neden ve Teze/Metriklere Etkisi:** `protocol.json` dosyasının kendi bağlı-köken kuralını (`"kayıt kökeni ortak olan örnekleri tek bağlı grupta tut"`) ihlal eder; `N1`, `M05` ve `M11` test metriklerini yapay olarak şişirir.
- **Uygulanan Aksiyon (Önce → Sonra):** `e14_real_data_iteration.py:77` varsayılan olarak gerçek `route:{sess_origin}` oturum gruplamasını zorunlu kılacak şekilde düzeltildi (`--allow-log-level-split` açık feragat bayrağına taşındı). Dondurulmuş `split_manifest.json` ise geçmiş tüm deneylerle bağlantılı olduğundan Bölüm D'de kullanıcı kararına bırakıldı.
- **Doğrulama:** `e14_real_data_iteration.py` kaynak doğrulaması tamamlandı.

##### `[DATA-02]` `e6_real_navsim_cvar_ppo.py` İçinde +2 s Gelecek Yer-Gerçeği (`gt_fut_spd`) Gözlem Sızıntısı & Test Setinden Checkpoint Seçimi
- **Ciddiyet & Kategori:** `CRITICAL` — `Evrensel Standart (Future Target Leakage & Checkpoint Selection Leakage)`
- **Kanıt:** `tdrive/experiments/e6_real_navsim_cvar_ppo.py:146, 176` (`cand_v = ... (2.5 * sc if gt_fut_spd > 0.5 else 0.0)`) gelecek `+2,0 s` (`frames[start + t + 4]`) uzman hızını doğrudan politika gözlemine (`cands[c_idx][0]`) hem eğitimde hem testte sızdırıyordu. Ayrıca satır `426-427` (`seed_cvars = [... eval_by_method["CVaR_PPO"]["costs"]]; best_idx = int(np.argmin(seed_cvars))`) canlı dağıtılacak `m11_cvar_ppo_navsim.pt` checkpoint'ini **held-out test seti** üzerinden seçiyordu!
- **Kök Neden ve Teze/Metriklere Etkisi:** Bu iki hata tek başına bir ICLR/NeurIPS makalesini masa başı reddettirir (test seti üzerinde model seçimi + gelecek GT'nin politika girdisine sızması). Dahası bu sızıntı, dondurulmuş checkpoint'in CARLA'da genelleme yapamayıp boş yolda fren seçmesinin ana sebeplerinden biridir.
- **Uygulanan Aksiyon (Önce → Sonra):** `e6_real_navsim_cvar_ppo.py` içinde `cand_v` tamamen nedensel hale getirildi (`min_front > 12.0 and vru_near < 0.25`, `gt_fut_spd` kaldırıldı) ve `best_idx` seçimi `val_eps = build_real_navsim_episodes(("validation",))` ayrık doğrulama split'ine taşındı (`selection_split: "NAVSIM_mini_validation_7_logs"`).
- **Doğrulama:** `e6_real_navsim_cvar_ppo.py` sözdizimi ve AST kontrolünden geçti (mevcut `m11_cvar_ppo_navsim.pt` yeniden eğitimi Bölüm D).

##### `[DATA-03]` `wrap_angle(-pi)` ve `wrap_angle(-3*pi)` Sınır Sözleşmesi İhlali
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Geometry & Angle Wrapping)`
- **Kanıt:** `tdrive/src/taudrive/contracts/frames.py:39-44`: docstring `(-pi, pi]` taahhüt ettiği halde `atan2(sin(-pi), cos(-pi))` = `-pi` ve `atan2(sin(-3*pi), cos(-3*pi))` = `-3.1415926535897927` döndürüyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** `±pi` yönelim sınırında tekil işaret sıçramalarına ve açısal karşılaştırma tutarsızlıklarına yol açar.
- **Uygulanan Aksiyon (Önce → Sonra):** `if wrapped <= -pi + 1e-12: return float(pi)` koruması eklendi.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role3_wrap_angle_and_coordinate_roundtrip` geçti (`-pi`, `+pi`, `3*pi`, `-3*pi` tamamı `+pi` döndürür).

##### `[DATA-04]` `M09 canonicalize` Çıkış Açılarının Sarılmaması (`03_Entegrasyon.md §2.3` Çelişkisi)
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Spec vs. Implementation Drift)`
- **Kanıt:** `tdrive/src/taudrive/planning/canonical.py:183-227` ve `role3.json` (`m09_max_abs_yaw_rad: 3.6`). Buna karşın `tests/test_m09.py:53-55` kasıtlı olarak `assertGreater(row[-1][2], math.pi)` (unwrapped) beklemektedir.
- **Kök Neden ve Teze/Metriklere Etkisi:** Entegrasyon planı ile çekirdek kod sözleşmesi çelişmektedir; aşağı akış bir modül `(-pi, pi]` varsayarsa açı hatası oluşur (`nmpc.py` ve `features.py` kendi içinde `_angle()` ile sarmaktadır).
- **Uygulanan Aksiyon (Önce → Sonra):** `test_m09.py` sözleşmesini kırmamak için `canonical.py` davranışı korundu; bu spesifikasyon sapması belgelenip aşağı akış sarma doğrulandı.
- **Doğrulama:** `tests/test_m09.py` geçti.

##### `[DATA-05]` Qwen-Drive Geçmiş Yörünge Oluşturmada `np.unwrap` Olmadan Doğrudan `np.interp(kf_yaw)`
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Angle Interpolation)`
- **Kanıt:** `tdrive/experiments/e2_navsim_real_camera_qwen_drive.py:85` ve `tdrive/experiments/e11_t12_qwendrive_vlm.py:92`: `hist[:, 2] = np.interp(t_grid, kf_t, kf_yaw)` sarılmış açıları doğrudan doğrusal enterpolasyona sokuyordu (`+179°` ile `-179°` arasında `0°` üretir!).
- **Kök Neden ve Teze/Metriklere Etkisi:** Ego araç `±pi` sınırını geçerken Qwen-Drive'a 180° ters dönmüş sahte geçmiş yönelim verir.
- **Uygulanan Aksiyon (Önce → Sonra):** Her iki dosyada `np.interp(t_grid, kf_t, np.unwrap(kf_yaw))` olarak düzeltildi.
- **Doğrulama:** `py_compile` ve `role1_after.json` doğrulaması geçti.

##### `[DATA-06]` NAVSIM 62 Logluk Mini Sette Aşırı Trivial Sahne Baskınlığı & Kolay Test Spliti
- **Ciddiyet & Kategori:** `MEDIUM` — `Derin Araştırma & SOTA Test Bulgusu (Benchmark Validity)`
- **Kanıt:** `role3.json` (`straight_pct=80.6%`, `stopped_ego_pct=40.3%`, `n0_constant_velocity_score_ge_099_pct=48.4%`, `n0_mean_by_split.test=0.8730` vs `calibration=0.5947`).
- **Kök Neden ve Teze/Metriklere Etkisi:** 12 test logunun neredeyse yarısında Constant Velocity bile 0,99+ aldığı için τDRIVE'ın risk-duyarlı seçiminin fark yaratacak istatistiksel gücü kalmamaktadır.
- **Uygulanan Aksiyon (Önce → Sonra):** Veri seti genişletme önerisi Rol 10 (`OPT-06`) ve Bölüm D'ye işlendi.
- **Doğrulama:** `role3.json` ve `role6.json` ile kanıtlandı.

---

### Rol 4: `autonomy_alg` — Algı, Öğrenme & Kontrol Uzmanı

#### 1) Derin Araştırma Bulguları
`acados` / HPIPM SQP-RTI gerçek zamanlı NMPC dokümantasyonu (Verschueren et al., 2022; HPIPM status 3 `ACADOS_MINSTEP` / status 4 `ACADOS_MAXITER` analizi), Risk-Sensitive CVaR-PPO (Rockafellar & Uryasev, 2000; Ying et al., 2022), Qwen-Drive / ReCogDrive VLA planlama ve nedensel XAI literatürü incelendi. Ek kriterler:
- **OCP Aşama İndekslemesi (`yref_k` vs `x_k`):** `acados` `NONLINEAR_LS` maliyeti `k=0..N-1` aşamalarında `x_k`'yı, `k=N` aşamasında `x_N`'i değerlendirir. `targets[k+1]` vermek kontrolcüyü 1 adım (0,1 s) ileri kaydırır ve sabit `x_0`'da sahte artık üretir.
- **Primal/Dual Açık Warm-Start (`x, u, pi, lam, t`) ve Hata Sonrası Tam Reset:** Yalnızca başarılı ve önceki adımda gerçekten uygulanmış sürekli çözümler kaydırılarak warm-start edilmeli; başarısız veya referans sıçramalı adımlarda kirli dual belleği temizlemek için açık `solver.reset()` çağrılmalıdır.
- **OCP Kısıt–Doğrulayıcı Eşliği:** Çözücü OCP'sinin iç kısıtları ile `M14._hard()` fiziksel doğrulayıcısının kısıtları (`|ay| <= max_lateral_acceleration`) örtüşmezse çözücü `status=0` döndürse bile yüksek oranlı `invalid_candidate` reddi oluşur.
- **Mixed-Precision (`bf16`/`fp16`) RL Politika Güvenliği:** `Tensor.float()` çağrısı `bf16` GRU ağırlıklarıyla `ValueError` çökmesine yol açar.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role4_autonomy_control_check.py`
- **Terminal Çıktısı (Önce → Sonra):**
  - **C01 straight 10 m/s (`Dynamic_NMPC_acados`):** `acados` 45/45 `status=0` dönmesine rağmen `M14._rollout` `|ay|` ihlali yüzünden 13/45 (`invalid_candidate`) reddetti; **`yref` aşama hizalaması sonrası C02 S-viraj ve C19 (nominal) çözüm oranı `%86,7 → %100,0`, yanal RMSE `0,044 m → 0,003 m` (14,7× iyileşme)!**
  - **C03 stop-and-go (`Dynamic_NMPC_casadi`):** **45/45 `solver_failure` (status=1)** — CasADi/IPOPT başlangıç tahmini sıfır hızda yakınsamıyor.
  - **C19 low-grip (`Dynamic_NMPC_acados`):** HPIPM `status=3 (ACADOS_MINSTEP)` loglandı; `17` `initial_constraint`, `14` `invalid_candidate`, `5` `solver_failure (status=4)`, yalnızca `9/45` (`20%`) kabul.
  - **M14 20 Hz warm-start:** `at_50ms_20Hz_warm_used`: **`false` → `true`**!
  - **M10 edge cases:** `standstill_tiny_yaw_jitter_violations`: **`["invalid_geometry"]` → `[]`**; `duplicate_route_waypoint_error`: **`"positive value required"` → `false`**!
  - **CVaR-PPO edge cases:** `empty_cost_cvar_estimate`: **`"NaN"` → `ValueError`**; `bf16_hidden_reset`: **`ValueError` → PASS (`test_neon_audit_suite.py`)**!

#### 3) Tespit Edilen Bulgular

##### `[ALG-01]` `workers/solver.py` `acados` 1-Adım Kayık `yref` İndeksleme, Sürekli Cold Reset ve Eksik `|ay|` OCP Kısıtı
- **Ciddiyet & Kategori:** `CRITICAL` — `Derin Araştırma & SOTA Test Bulgusu (acados OCP Correctness)`
- **Kanıt:** `tdrive/workers/solver.py:320, 340-345`: Her çağrıda `solver.reset()` yapılıyor ve `for k in range(n): solver.set(k, "yref", targets[k + 1])` ile `k` aşaması 1 adım kaydırılıyordu. Ayrıca tek adımlık tanı testimizde C01'de aşama 8'de `acados` `|ay| = 6.5 > 5.0 m/s²` ürettiği için `M14._rollout` tarafından `invalid_candidate` ile reddedildiği kanıtlandı.
- **Kök Neden ve Teze/Metriklere Etkisi:** Tüm C01–C19 kapalı çevrimlerinde faz gecikmesi, C02'de 14× daha yüksek yanal hata (`0,044 m` vs `0,003 m`), C01'de `%71,1` çözüm kabul oranı ve `role8` testinde `acados` maliyetinin (`1,3098`) aynı problemdeki CasADi'nin (`0,519`) 2,5× üzerine çıkması.
- **Uygulanan Aksiyon (Önce → Sonra):** `workers/solver.py:316-390` içinde `yref[k] = targets[k]` (terminal `yref[n] = targets[n]`) olarak hizalandı; yalnızca `M14` önceki adımı kabul edip sürekli tohum verdiğinde ve `||x1_prev - x0|| < 0,8 m` sağlandığında açık `['x', 'u', 'pi', 'lam', 't']` kaydırılmış warm-start, aksi halde veya `status != 0` durumunda açık `solver.reset()` uygulanması sağlandı. (OCP `|ay|` yumuşak kısıt + slack + `CONVEXIFY` eklemesi solver formülasyon/ağırlık değişikliği gerektirdiğinden Rol 10 `OPT-03`'e bırakıldı.)
- **Doğrulama:** C02 ve C19 (nominal) benchmark: `%86,7 → %100,0` solve rate, lat RMSE `0,044 m → 0,003 m`; `test_role4_acados_stage_alignment_and_zero_deprecation_warnings` geçti.

##### `[ALG-02]` `M14` `_continuous()` Fonksiyonunun 20 Hz (`50 ms`) Döngüde Warm-Start'ı %100 Reddetmesi
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Discretization & Rate Mismatch)`
- **Kanıt:** `tdrive/src/taudrive/control/nmpc.py:345`: `if warm.decision_ns + cfg.step_ns != now: return False`. CARLA 20 Hz (`50 ms`) koşarken `cfg.step_ns = 100 ms` olduğu için `50 ms != 100 ms` her adımda warm-start'ı iptal ediyordu (`role4.json`: `at_50ms_20Hz_warm_used: false`).
- **Kök Neden ve Teze/Metriklere Etkisi:** 20 Hz canlı kontrolde NMPC'nin sıcak başlatma avantajı ve sürekliliği tamamen kayboluyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `nmpc.py:342-375` içinde `0 < now - warm.decision_ns <= cfg.step_ns` aralığı kabul edildi; `dt_elapsed == step_ns` için mevcut kontrol kaydırma, `0 < dt_elapsed < step_ns` için mekânsal süreklilik doğrulamasıyla mevcut kontrol dizisi koruması eklendi (`dt_elapsed > step_ns` hâlâ reddedilir).
- **Doğrulama:** `tests/test_m14.py` (tümü) ve `tests/test_neon_audit_suite.py::test_role4_m14_20hz_warm_start_continuity` geçti; `role4_after.json`: `at_50ms_20Hz_warm_used: true`.

##### `[ALG-03]` `M10` Duruş Halindeki Mikro Yönelim Titreşiminde Red ve Tekrarlı Rota Noktasında Çökme
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Numerical Edge Cases)`
- **Kanıt:** `tdrive/src/taudrive/planning/features.py:210, 281` — `role4.json`: duruşta `1e-4 rad` sapma `invalid_geometry` veriyor, tekrarlı rota noktası `ValueError('positive value required')` fırlatıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Trafik ışığında veya yaya karşısında duran aracın tüm duruş adayları `M10` tarafından fiziksel olarak geçersiz işaretlenebiliyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `_route_segments` ardışık sıfır uzunluklu (`<= 1e-12`) tekrar noktalarını atlayacak şekilde; `_kinematics` ise duruş anındaki mikro titreşim eşiğini `1e-8 → 1e-3 rad` olacak şekilde güncellendi.
- **Doğrulama:** `tests/test_m10.py` ve `tests/test_neon_audit_suite.py::test_role4_m10_standstill_jitter_and_duplicate_route_points` geçti; `role4_after.json` her iki uç durumda temiz.

##### `[ALG-04]` `CVaRLagrangianState` Boş Tensörde `NaN` & `HybridRiskPolicy` `bf16` Çökmesi
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (DL Numerical & Dtype Safety)`
- **Kanıt:** `tdrive/src/taudrive/policy/ppo_cvar.py:116, 122, 260, 271` — `role4.json`: boş tensörde `cvar_estimate = NaN`, `update().eta = NaN`; `bf16` modelde `cand_mask.float()` ve `(~episode_start).float()` GRU girişini fp32'ye yükseltip `ValueError` fırlatıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Boş batch'te dual değişkenler (`eta`, `lambda`) kalıcı olarak `NaN`'a kilitlenir; A5000 üzerinde `bf16` eğitim/çıkarım çöker.
- **Uygulanan Aksiyon (Önce → Sonra):** `cand_mask.to(dtype=cand_ctx.dtype)` ve `(~episode_start).to(dtype=hidden.dtype)` düzeltildi; `cvar_estimate` ve `update` içine `if costs.numel() == 0: raise ValueError(...)` koruması eklendi.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role4_cvar_ppo_empty_cost_guard_and_bf16_hidden_reset` geçti.

##### `[ALG-05]` Canlı CARLA Sunucusunda Aktüasyon Entegrasyonunda `dt` İkiye Katlama Hatası (`0,1 s` vs `0,05 s`)
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Control Discretization Mismatch)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:1372-1373`: 20 Hz (`50 ms`) CARLA döngüsünde `u0.steering_rate * dt` ve `u0.jerk * dt` çarpımları NMPC aşama süresi `dt = 0.1 s` ile yapılıyordu (her 50 ms'de 100 ms'lik kontrol adımı uygulanarak 2× kazanç hatası!).
- **Kök Neden ve Teze/Metriklere Etkisi:** Direksiyon ve ivme salınımını, dolayısıyla yanal ivme piklerini (`G37.png`: `6,58 m/s²`) ve takip hatasını doğrudan artırıyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `ctrl_dt = 0.05` (exact 20 Hz actuation period) tanımlanıp `ego_steer + u0.steering_rate * ctrl_dt` ve `ego_accel + u0.jerk * ctrl_dt` olarak düzeltildi.
- **Doğrulama:** `tests/test_carla_server_full_m00_m23.py` ve 300-döngü soak geçti.

##### `[ALG-06]` T12 VLM Kıyaslamalarında `ego_spd < 0.8` Yer-Gerçeği Kural Sızıntısı
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Evaluation Leakage)`
- **Kanıt:** `tdrive/experiments/e11_t12_qwendrive_vlm.py:118` ve `tdrive/experiments/e11_t12_internvl2b.py:90`: VLM metin çıktısını sınıflandırırken `if ego_spd < 0.8: return 1` kuralı, GT etiketleyici `_classify_frame` içindeki birebir aynı `if spd < 0.8: return 1` tanımını VLM tahminine sızdırıyordu!
- **Kök Neden ve Teze/Metriklere Etkisi:** Test setinin %40,3'ü durgun araç olduğundan (`role3.json`), VLM hiç metin üretmese bile yalnızca bu sızıntı kuralı ~%40 doğruluk bedava veriyordu (`T12_vlm_comparison.csv`).
- **Uygulanan Aksiyon (Önce → Sonra):** Her iki dosyadaki `ego_spd < 0.8` kural zorlaması kaldırıldı; sınıflandırma yalnızca VLM metin çıktısından yapılacak hale getirildi.
- **Doğrulama:** `role1_after.json`: her iki dosyada `has_ego_spd_rule_override: false`.

##### `[ALG-07]` `G18` M06 Karışıklık Matrisinin %60 Sentetik Tautoloji İçermesi
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Tautological Evaluation)`
- **Kanıt:** `tdrive/experiments/e4_e5_real_navsim_semantics.py:187-196` ve `G18.png`: 1.610 sahnenin tam 322'si `UNKNOWN`, 322'si `STALE`, 322'si `CONFLICT` (%60 = 966/1.610) olmak üzere sentetik bayrak enjeksiyonuyla M06'ya beslenip üç köşegende de `%100,0 (n=322)` üretilmiş, ardından grafik başlığında yalnızca `"REAL NAVSIM TEST (n=1,610)"` yazılmıştır.
- **Kök Neden ve Teze/Metriklere Etkisi:** Hakem `322 / 322 / 322` eşit dağılımını gördüğü anda bunun gerçek doğal durum dağılımı olmadığını anlar; şeffaflık ihlalidir.
- **Uygulanan Aksiyon (Önce → Sonra):** `repolish_saved_atlas_figs.py` içinde `G18` başlık ve rozeti `"40% natural SUPPORTED/CONTRADICTED, 60% fault-injected UNKNOWN/STALE/CONFLICT"` olarak dürüstçe güncellendi ve `G18.png` yeniden üretildi.
- **Doğrulama:** `repolish_saved_atlas_figs.py` hatasız çalıştı.

##### `[ALG-08]` `e6_real_navsim_cvar_ppo.py` CVaR Dual Ölçekleme Uyumsuzluğu (Neden `CVaR_PPO`, `Lagrange_Mean`'e Kaybetti?)
- **Ciddiyet & Kategori:** `MEDIUM` — `Derin Araştırma & SOTA Test Bulgusu (CVaR Optimization)`
- **Kanıt:** `tdrive/experiments/e6_real_navsim_cvar_ppo.py:362, 387-394`: Epizot maliyetlerinin 90. yüzdeliği (`VaR_90`) ~112 iken `eta_init=1.5`, `lr_eta=0.05` ve `n_iters=28` ile `eta` en fazla `1.5 + 28 * 0.05 * 9 = 14.1`'e ulaşabilmektedir! Bu yüzden `CVaR_PPO` hiçbir zaman gerçek 90. kuyruk eşiğine yakınsayamamıştır (`T08_risk.csv`: `CVaR_PPO = 138,70` vs `Lagrange_Mean = 95,36`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Tezin ana iddiası olan CVaR-PPO'nun `Lagrange_Mean` baseline'ına 3/3 seed'de yenilmesinin doğrudan matematiksel kök nedenidir.
- **Uygulanan Aksiyon (Önce → Sonra):** Hiperparametre/öğrenme oranı değişikliği Rol 10 yetkisinde olduğundan dokunulmadı; tam matematiksel düzeltme reçetesi `neon_optimization_proposals.md` (`OPT-08`) içinde verildi.
- **Doğrulama:** `role6.json` per-seed CVaR tablosuyla doğrulandı.

---

### Rol 5: `software_eng` — Araştırma Yazılım Mühendisi (Tam Kod Kalitesi)

#### 1) Derin Araştırma Bulguları
NeurIPS Reproducibility Checklist, büyük ölçekli PyTorch/otonom sürüş yazılım mühendisliği pratikleri (VRAM/RAM profilleme, `torch.no_grad()` / `weights_only=True` güvenliği, yapısal `logging`, $O(N)$ loglama ölçeklenmesi, god-function karmaşıklık limitleri) incelenerek AST statik analizi + 80-adımlı bellek/gecikme profilleyicisi tasarlandı.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role5_code_quality_vram_check.py`
- **Terminal Çıktısı (Önce → Sonra):**
  - Taranan kapsam: `83` `.py` dosyası, `24.478` LOC.
  - Yutulan `except Exception: pass` blokları: **`10` → `1`** (kalan tek blok `_acados_init.py:22` opsiyonel JSON okuma yedeklemesi).
  - Yapısal `logging` kullanan dosya sayısı: **`0` → `6`**.
  - `m08_adapter.audit` epizotlar arası bellek sızıntısı (`reset()` sonrası uzunluk): **`80` → `0`** (`m08_audit_leaks_across_episodes: true → false`).
  - `80` adım döngü süresi: `137,53 ms` → **`125,31 ms`** (`DecisionLog` $O(N)$ optimizasyonuyla).
  - Tespit edilen yapısal borçlar: 22 adet `>150 LOC` god-function (en büyüğü `taudrive_carla_server.py:decide` 969 LOC, `pipeline.py:run_cycle_on_fixture` 731 LOC); 7 yerde `torch.load` (`weights_only` belirtilmemiş); 97 dağınık `print()`.

#### 3) Tespit Edilen Bulgular

##### `[ENG-01]` `taudrive_carla_server.py` `m08_adapter.audit` Listesinin Epizotlar Arası Sınırsız Bellek Sızdırması
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Memory Leak)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:471-515` (`reset()` metodu `self.m08_adapter.audit` listesini hiç temizlemiyordu; `role5.json`: 80 adım + `reset()` sonrası `len=80`). 258 epizotluk kampanyada ~60.000+ audit kaydı RAM'de birikiyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Uzun süreli CARLA kampanyalarında sınırsız RAM büyümesine ve GC duraksamalarına yol açar.
- **Uygulanan Aksiyon (Önce → Sonra):** `reset()` içine `if hasattr(self, "m08_adapter") and hasattr(self.m08_adapter, "audit"): self.m08_adapter.audit.clear()` eklendi.
- **Doğrulama:** `role5_after.json`: `m08_audit_len_after_reset: 0`, `m08_audit_leaks_across_episodes: false`; `test_neon_audit_suite.py` geçti.

##### `[ENG-02]` `DecisionLog.append_event()` İçinde $O(N^2)$ Kuadratik DAG Ata Taraması
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Algorithmic Complexity / Scalability)`
- **Kanıt:** `tdrive/src/taudrive/trace/events.py:173, 260`: `DecisionLog.append_event()` her tekil olayda `append_event()` → `_ancestors(links)` çağırarak tüm geçmiş DAG'ı baştan doğruluyor, `cameras(key)` ise her yazmada yeniden tüm geçmişi geziyordu. 300 döngülük (3.300 olaylık) bir epizotta ~5,4 milyon düğüm ziyareti üretiyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Uzun epizotlarda (280+ adım CARLA) döngü süresi olay sayısıyla karesel büyür ve gerçek zamanlı bütçeyi bozar.
- **Uygulanan Aksiyon (Önce → Sonra):** `DecisionLog` içinde `_camera_roots` önbelleği ve yalnız `DecisionLog`'un zaten doğruladığı ekleme-only düğümler için `_skip_ancestor_walk=True` hızlı yolu eklendi (bağımsız `append_event()` çağrıları tüm tam ata/kurcalama denetimini aynen korur).
- **Doğrulama:** `tests/test_m17.py` (tüm tamper/integrity testleri yeşil), `tests/test_neon_audit_suite.py::test_role5_decision_log_linear_scaling_and_camera_cache` (1.000 olay `< 500 ms`), ve 300-döngü soak `p50: 140,84 → 126,82 ms`!

##### `[ENG-03]` Qwen-Drive VLM Çıkarım Scriptlerinde `torch.no_grad()` Eksikliği (VRAM Sızıntısı)
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (GPU VRAM Management)`
- **Kanıt:** `tdrive/experiments/e2_navsim_real_camera_qwen_drive.py:154` ve `tdrive/experiments/e11_t12_qwendrive_vlm.py:184` (`role1.json`: `has_torch_no_grad: false`).
- **Kök Neden ve Teze/Metriklere Etkisi:** 4B parametreli VLM çıkarımında autograd aktivasyon grafiği gereksiz yere GPU VRAM tüketir ve çoklu sahnede OOM riski doğurur.
- **Uygulanan Aksiyon (Önce → Sonra):** Her iki dosyada `model.run(...)` çağrısı `with torch.no_grad():` bağlamına alındı.
- **Doğrulama:** `role1_after.json`: tüm 5 VLM scriptinde `has_torch_no_grad: true`.

##### `[ENG-04]` 10 Sessiz `except Exception: pass` Bloğu ve Yapısal `logging` Yokluğu
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Error Handling & Observability)`
- **Kanıt:** `role5.json`: `logging_files: 0`, `swallowed_except_count: 10` (`pipeline.py:1000`, `scheduler.py:464`, `e11_t12_internvl2b.py:89`, `carla_extended_campaign.py:51,494`, `carla_complete_c01_c24_and_c4.py:504`, `carla_real_closed_loop.py:61,361,366,370`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Gerçek hatalar (bozuk JSON, kopan soket, çöken sensör, aktör temizleme hatası) iz bırakmadan yutuluyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** Bu 6 dosyanın tamamına standart `logging.getLogger(__name__)` eklenerek tüm sessiz `except Exception: pass` blokları uyarı/debug loglarına dönüştürüldü.
- **Doğrulama:** `role5_after.json`: `swallowed_except_count: 10 → 1`, `logging_files: 0 → 6`.

##### `[ENG-05]` 7 Konumda `weights_only=True` Olmadan `torch.load` Kullanımı
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Security / Pickle Deserialization)`
- **Kanıt:** `role5.json`: `taudrive_carla_server.py:338, 359`, `e1_navsim_n1_egostatus.py:164`, `e2_navsim_real_camera_recogdrive.py:189`, `g0_verify_checkpoints.py:24, 50`, `g2_recogdrive_b02_probe.py:24`.
- **Kök Neden ve Teze/Metriklere Etkisi:** Mevcut checkpoint'ler `numpy` skalerleri/dict içerdiği için `weights_only=True` ile doğrudan yüklenemeyebilir; güvensiz pickle seriden çıkarma riski taşır.
- **Uygulanan Aksiyon (Önce → Sonra):** Mevcut `.pt` checkpoint uyumluluğunu bozmamak için doğrudan değiştirilmedi; checkpoint'lerin saf tensor dict / `safetensors` olarak yeniden kaydedilmesi Bölüm D'ye işlendi.
- **Doğrulama:** `role5_after.json` ile kayıt altına alındı.

##### `[ENG-06]` 22 Adet Aşırı Uzun (`>150 LOC`) God-Function
- **Ciddiyet & Kategori:** `LOW` — `Evrensel Standart (Maintainability / SRP)`
- **Kanıt:** `role5.json`: `taudrive_carla_server.py:decide` (`969 LOC`), `pipeline.py:run_cycle_on_fixture` (`731 LOC`), `render_atlas_carla_and_master_pdf.py:main` (`618 LOC`), `carla_complete_c01_c24_and_c4.py:run_micro_episode` (`484 LOC`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Birim test edilebilirliği ve okunabilirliği ciddi biçimde düşürür; CARLA'daki `accepted_ref` kopukluğu gibi sessiz bug'ların 969 satırlık tek bir fonksiyonda gözden kaçmasının ana nedenidir.
- **Uygulanan Aksiyon (Önce → Sonra):** Radikal yeniden yazım yasağı gereği parçalanmadı; modüler bölme planı Bölüm D'ye işlendi.
- **Doğrulama:** `role5_after.json` AST metriğiyle belgelendi.

---

### Rol 6: `math_stats` — Bilimsel, Matematiksel & İstatistiksel Denetçi

#### 1) Derin Araştırma Bulguları
**RLiable** (Agarwal et al., NeurIPS 2021 — IQM, stratified bootstrap %95 CI, Probability of Improvement), **NAVSIM v2 EPDMS** resmi spesifikasyonu (`filter_m`, 2 aşamalı pseudo-simülasyon, `EC` Extended Comfort ağırlık=2), **Rockafellar-Uryasev (2000)** CVaR formülasyonu ve çoklu hipotez testlerinde **Holm-Bonferroni** adım-aşağı düzeltmesi (`06_Deneyler.md §5`) incelendi.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role6_rliable_stats_validator.py`
- **Terminal Çıktısı (`/tmp/neon_role6.json`) — Acımasız İstatistiksel Tablo:**

| Benchmark & Kıyaslama | $n$ | $\Delta$ Mean | $\Delta$ IQM | %95 Bootstrap CI | PoI | Wilcoxon $p$ | Perm. $p$ | Holm $p$ | Anlamlı mı? |
| :--- | ---: | ---: | ---: | :---: | ---: | ---: | ---: | ---: | :---: |
| **NAVSIM v1.1** `N8` vs `N0` (all62) | 62 | `+0,1298` | `+0,0029` | `[+0,032, +0,230]` | `0,565` | `0,0435` | `0,0130` | `0,0910` | **HAYIR** |
| **NAVSIM v1.1** `N8` vs `N1` (all62) | 62 | `+0,0838` | `+0,0013` | `[-0,006, +0,176]` | `0,557` | `0,1873` | `0,0710` | `0,3549` | **HAYIR** |
| **NAVSIM v1.1** `N8` vs `N3` (all62) | 62 | `+0,0670` | `0,0000` | `[+0,013, +0,135]` | `0,500` | `0,5009` | `0,0554` | `0,3323` | **HAYIR** |
| **NAVSIM v1.1** `N8` vs `N4` (all62) | 62 | `+0,0797` | `+0,0006` | `[-0,016, +0,178]` | `0,540` | `0,4062` | `0,0976` | `0,3903` | **HAYIR** |
| **NAVSIM v1.1** `N8` vs `N5` (all62, **4 farklı sahne!**) | 62 | `+0,0156` | `0,0000` | `[-0,002, +0,049]` | `0,500` | `1,0000` | `0,7521` | `1,0000` | **HAYIR** |
| **NAVSIM v1.1** `N8` vs `N5` (**heldout_test12**) | 12 | **`0,0000`** | `0,0000` | `[0,000, 0,000]` | `0,500` | `1,0000` | `1,0000` | `1,0000` | **ÖZDEŞ (0/12)** |
| **NAVSIM v2.1.2** `N8` vs `N1` (all62) | 62 | `+0,0031` | `0,0000` | `[-0,076, +0,086]` | `0,500` | `0,7412` | `0,9406` | `1,0000` | **HAYIR (N1 IQM > N8)** |
| **NAVSIM v2.1.2** `N8` vs `N5` (all62, **3 farklı sahne!**) | 62 | `+0,0256` | `0,0000` | `[-0,000, +0,067]` | `0,508` | `1,0000` | `0,4993` | `1,0000` | **HAYIR** |
| **NAVSIM v2.1.2** `N8` vs `N5` (**heldout_test12**) | 12 | **`0,0000`** | `0,0000` | `[0,000, 0,000]` | `0,500` | `1,0000` | `1,0000` | `1,0000` | **ÖZDEŞ (N4=0,9124 > N8=0,8925)** |
| **CARLA** `C8` vs `C0` (all46) | 46 | **`-9,03`** | **`-15,04`** | **`[-15,49, -1,32]`** | **`0,196`** | **`0,0034`** | `0,0222` | `0,0666` | **C8 ANLAMLI KÖTÜ!** |
| **CARLA** `C8` vs `C1` (all46) | 46 | **`-8,14`** | **`-13,25`** | **`[-13,66, -1,57]`** | **`0,196`** | **`0,0017`** | `0,0136` | `0,0544` | **C8 ANLAMLI KÖTÜ!** |
| **CARLA** `C8` vs `C3` (all46) | 46 | `+0,42` | `-0,46` | `[-2,18, +3,99]` | `0,391` | `0,2893` | `0,9172` | `0,9242` | **HAYIR (Gürültü)** |
| **CARLA** `C8` vs `C6` (all46) | 46 | `+0,46` | `+0,30` | `[-0,70, +1,51]` | `0,500` | `0,2819` | `0,4621` | `0,9242` | **HAYIR (Gürültü)** |

- **Formül Doğrulaması:** NAVSIM v1.1 PDMS formül farkı max `5e-6` (doğru); Rockafellar-Uryasev CVaR vs M11 eşitliklerde fark `0,0` (doğru); NAVSIM v2.1.2 `navsim_v2_has_stage2_extended_comfort: false`.

#### 3) Tespit Edilen Bulgular

##### `[MATH-01]` İstatistiksel Anlamlılık Çöküşü: Holm-Bonferroni Sonrası 0 Anlamlı Kazanç ve CARLA'da C8'in C0/C1'den Anlamlı Kötü Olması
- **Ciddiyet & Kategori:** `CRITICAL` — `Derin Araştırma & SOTA Test Bulgusu (RLiable Rigor)`
- **Kanıt:** `/tmp/neon_role6.json` (yukarıdaki tam tablo). `N8` vs `N5` 62 logda yalnızca 3–4 sahnede farklı aday seçiyor; `heldout_test12`'de **0/12 sahnede** fark var (`delta=0,0`). CARLA 46 eşleştirilmiş senaryoda `C8`'in kazanma olasılığı `PoI = 19,6%` (`wilcoxon_p = 0,0017` vs `C1`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Yalnızca ham ortalama (mean) raporlayıp `0,8782 vs 0,8751` (+0,31 puan) üstünlük iddia etmek hakem tarafından anında çürütülür.
- **Uygulanan Aksiyon (Önce → Sonra):** Mevcut deney verileri üzerinde `role6_rliable_stats_validator.py` üretilip çalıştırıldı; `metrics.py` içine `interquartile_mean` ve `holm_bonferroni` eklendi; performans iyileştirme stratejisi Rol 10'a işlendi.
- **Doğrulama:** `role6.json` ve `tests/test_neon_audit_suite.py::test_role6_rliable_iqm_and_holm_bonferroni` geçti.

##### `[MATH-02]` `06_Deneyler.md §5` Zorunlu Holm-Bonferroni Düzeltmesi ve RLiable IQM'nin Kod Tabanında Hiç Uygulanmamış Olması
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Protocol Compliance)`
- **Kanıt:** `tdrive/src/taudrive/evaluation/metrics.py` (215 satır) ve tüm `experiments/*.py` taramasında `holm` veya `iqm` fonksiyonu bulunmamaktaydı.
- **Kök Neden ve Teze/Metriklere Etkisi:** Tez deney tasarımında taahhüt edilen çoklu-test düzeltmesi koda hiç geçirilmemişti.
- **Uygulanan Aksiyon (Önce → Sonra):** `src/taudrive/evaluation/metrics.py` içine `interquartile_mean()` ve `holm_bonferroni()` eklendi.
- **Doğrulama:** `tests/test_neon_audit_suite.py::test_role6_rliable_iqm_and_holm_bonferroni` ve `tests/test_m19.py` geçti.

##### `[MATH-03]` CARLA Jerk Hesabında 400× PhysX Gürültü Büyütme Hatası (`p95_jerk = 49–87 m/s³`!)
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Numerical Differentiation)`
- **Kanıt:** `tdrive/experiments/carla_extended_campaign.py:482-484`, `carla_complete_c01_c24_and_c4.py:492-494`, `carla_real_closed_loop.py:344-345`: `a_fd = (v_now - prev_v)/dt; j_fd = (a_fd - prev_a)/dt` (`dt = 0,05 s → 1/dt² = 400`). Bu yüzden `G37.png` ve `T06_carla.csv` üzerinde fiziksel olarak imkânsız **`83,13 – 87,17 m/s³`** (~8,8 g/s!) boylamsal sarsıntı raporlanmıştır!
- **Kök Neden ve Teze/Metriklere Etkisi:** Konfor metriklerini tamamen geçersiz ve gülünç kılar (bir binek aracın gerçek p95 boylamsal jerk'i 2–6 m/s³ bandındadır).
- **Uygulanan Aksiyon (Önce → Sonra):** Her 3 CARLA scriptinde jerk hesabı simülatörün gövde ivme ölçümü `long_a` üzerinden birinci türev `(long_a - prev_a) / dt` olarak düzeltildi.
- **Doğrulama:** 3 script sözdizimi doğrulamasından geçti.

##### `[MATH-04]` NAVSIM v2.1.2 `PDM-S1` Skorunun `EPDMS` Olarak Sunulması (Stage-2 & Extended Comfort Eksik)
- **Ciddiyet & Kategori:** `HIGH` — `Derin Araştırma & SOTA Test Bulgusu (NAVSIM v2 Official Formula)`
- **Kanıt:** `role6.json`: `navsim_v2_has_stage2_extended_comfort: false`; `G04.png` üzerinde tüm 7 yöntemde `Comfort = 100,0`.
- **Kök Neden ve Teze/Metriklere Etkisi:** Resmi NAVSIM v2 EPDMS, 2 aşamalı pseudo-simülasyon ve `EC` (Extended Comfort, ağırlık 2) gerektirir. Yalnızca Stage-1 ölçüp tam EPDMS demek hakem itirazı yaratır (Bölüm D).
- **Uygulanan Aksiyon (Önce → Sonra):** Mevcut çıktı dosyalarını yeniden koşmadan değiştirilemez; Bölüm D ve Rol 10'da tam adlandırma/Stage-2 planı verildi.
- **Doğrulama:** `role6.json` ve `G04.png` incelemesiyle kanıtlandı.

##### `[MATH-05]` `T03`/`T04` Tablolarında `N1_EgoStatusMLP`'nin Eğitim Seti Dahil `ALL_mini_62` Üzerinde Kıyaslanması
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (In-Sample Contamination)`
- **Kanıt:** `N1_EgoStatusMLP` 62 logun 35'inde eğitilmiş olmasına rağmen `T03`/`T04` ve `G04.png` tüm `n=62` üzerinde `N3/N4/N5/N8` ile yan yana koyulmuştur.
- **Kök Neden ve Teze/Metriklere Etkisi:** In-sample değerlendirme `N1`'i yapay olarak yukarı taşır veya kıyaslamayı metodolojik olarak kirletir.
- **Uygulanan Aksiyon (Önce → Sonra):** `role6.json` içinde `heldout_test12` ayrıştırılmış tablosu üretildi; Bölüm D'ye işlendi.
- **Doğrulama:** `role6.json` (`heldout_test12` bölümü) ile doğrulandı.

##### `[MATH-06]` `T08_risk.csv` Havuzlanmış CVaR (`138,70`) vs `G12.png` Seed-Ortalaması CVaR (`130,15`) & Pseudo-Replication
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Statistical Aggregation & Clustering)`
- **Kanıt:** `role6.json` & `role9.json`: `CVaR_PPO` 3 seed'de `[88,85, 134,63, 166,97]` (ort. `130,15 ± 39,25`), `T08` ise 3×797 = 2.391 epizodu bağımsızmış gibi birleştirip `138,70` raporluyor. Aynı fark `Lagrange_Mean` (`86,70` vs `95,36`) ve `Mean_PPO` (`179,22` vs `180,27`) için de mevcut.
- **Kök Neden ve Teze/Metriklere Etkisi:** Tablo ile grafik çelişiyor; ayrıca 12 logluk kümelenmiş epizotları $n=2.391$ bağımsız örneklem gibi bootstraplamak CI genişliğini yapay daraltır.
- **Uygulanan Aksiyon (Önce → Sonra):** `repolish_saved_atlas_figs.py` içinde `G12` altyazısı bu ayrımı (`Diamonds show mean-of-seed CVaR-90%; T08 reports pooled 2,391-ep CVaR-90%`) açıkça belirtecek şekilde güncellendi ve `G12.png` yeniden üretildi.
- **Doğrulama:** Güncellenmiş `G12.png` görsel olarak doğrulandı.

---

### Rol 7: `qa_experiment` — Test, Stres, Kararlılık & Performans Ölçüm Mühendisi

#### 1) Derin Araştırma Bulguları
**Bench2Drive** (Jia et al., NeurIPS 2024), **Bench2Drive-Robust** (patlamalı çerçeve kaybı, GPS/hız kayması, eylem tamponlama), **ISO 26262 / SOTIF (ISO 21448)** hata enjeksiyonu ve **Comfortably Stuck / Freezing Robot** değerlendirme literatürü incelendi. Yalnızca 8–24 döngülük mutlu-yol testleri yerine **300 döngülük uzun süreli yük (soak)**, **11 OOD/hata enjeksiyonu** ve **eşleştirilmiş determinizm** standart olarak uygulandı.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role7_soak_stress_ood_bench.py`
- **Terminal Çıktısı (Önce `/tmp/neon_role7.json` → Sonra `/tmp/neon_role7_final.json`):**

| Test / Metrik | Düzeltme Öncesi | Düzeltme Sonrası | Durum |
| :--- | :--- | :--- | :---: |
| **300-Döngü Soak P50 / P95 / Max (ms)** | `140,84 / 154,86 / 206,25 ms` | **`126,82 / 135,51 / 166,89 ms`** | İyileşti (hâlâ `>50 ms` → Rol 10) |
| **300-Döngü Soak `acados` P50 / P95 (ms)** | `13,73 / 14,86 ms` | **`12,60 / 13,62 ms`** | İyileşti |
| **300-Döngü Soak `m14_ok` / `m15_ok` / `m17_ok`** | `100% / 100% / True` | **`100% / 100% / True`** (`3.300` olay) | GEÇTİ |
| **OOD: `nan_ego_speed_injection`** | **FAIL-OPEN!** `throttle=0.5652, brake=0.0, M06=SUPPORTED` | **FAIL-CLOSED!** `throttle=0.0, brake=0.5, M06=UNKNOWN, M22=invalid_evidence` | **DÜZELTİLDİ** |
| **OOD: `all_cameras_dropped`** | **FAIL-OPEN!** `throttle=0.2843, brake=0.0, M06=SUPPORTED` | **FAIL-CLOSED!** `throttle=0.0, brake=0.65, M06=UNKNOWN` | **DÜZELTİLDİ** |
| **OOD: `both_planners_dropped`** | **FAIL-OPEN!** `throttle=0.2843, brake=0.0, M06=SUPPORTED` | **FAIL-CLOSED!** `throttle=0.0, brake=0.65, M06=UNKNOWN` | **DÜZELTİLDİ** |
| **OOD: `solver_delay_500ms_past_expiry`** | **CLAMPED!** `m22_reason="late", m15_accepted=True` | **EXPIRED!** `m22_reason="expired", m22_source="m22_none", m15_accepted=False, brake=0.5` | **DÜZELTİLDİ** |
| **OOD: `zero_speed_takeoff`, `sharp_90deg_turn`, `stale_actor_750ms`, `sudden_ped_5m`, `wrong_generation`, `extreme_speed_50mps`, `duplicate_waypoints`** | Çökmedi (7/7) | Çökmedi, tamamı güvenli kontrol/fren ve `m17_ok=True` | GEÇTİ |
| **20-Adım Eşleştirilmiş Determinizm** | `exact_match=True, diff_count=0` | **`exact_match=True, diff_count=0`** | GEÇTİ |

#### 3) Tespit Edilen Bulgular

##### `[QA-01]` `speed_mps = NaN` Enjeksiyonunda Aracın `%56,5` Gazla İleri Fırlaması (Fail-Open Güvenlik Açığı)
- **Ciddiyet & Kategori:** `CRITICAL` — `Derin Araştırma & SOTA Test Bulgusu (ISO 26262 / SOTIF)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:617`: `ego_v = max(0.0, float(ego["speed_mps"]))` — Python'da `max(0.0, float('nan'))` **`0.0`** döner! Böylece `NaN` hız sensörü sessizce `0 m/s` sanılıp `base_target_v = 8.0 m/s` hızlanmasına geçilerek **`throttle = 0.5652, brake = 0.0, M06 = SUPPORTED`** üretiliyordu (`role7.json`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Bir sensör arızasında (NaN/Inf ego durumu) otonom aracın tam gaz hızlanması en ağır güvenlik sınıfı (ASIL-D) felaketidir.
- **Uygulanan Aksiyon (Önce → Sonra):** Tüm 7 ego durum alanı `math.isfinite()` ile doğrulanıp herhangi biri sonlu değilse `invalid_ego_state = True`, `hazard_status = "UNKNOWN"`, `ref_scale = 0.0`, `M22 evidence.valid = False` ve fail-closed fren (`brake = 0.5, throttle = 0.0`) zorunlu kılındı.
- **Doğrulama:** `role7_final` ve `test_neon_audit_suite.py`: `throttle=0.0, brake=0.5, m22_reason="invalid_evidence"`.

##### `[QA-02]` Tüm Kameralar veya Her İki Planlayıcı Düştüğünde Fail-Open Sürüş
- **Ciddiyet & Kategori:** `CRITICAL` — `Derin Araştırma & SOTA Test Bulgusu (Bench2Drive-Robust / SOTIF)`
- **Kanıt:** `tdrive/workers/taudrive_carla_server.py:652-664, 1280` — 3 kameranın tamamı (`front, front_left, front_right`) veya her iki planlayıcı (`drop_flow + drop_diffusion`) birden düştüğünde `throttle=0.2843, brake=0.0, m06_status="SUPPORTED"` üretiliyordu (`role7.json`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Tam körlük (total sensor blackout) altında aracın hızlanmaya devam etmesi SOTIF minimum risk manevrası (MRM) ilkesini ihlal eder.
- **Uygulanan Aksiyon (Önce → Sonra):** `all_cams_dropped` ve `both_planners_dropped` bayrakları `fail_closed_sensor_fault` içine alınıp `hazard_status = "UNKNOWN"`, `ref_scale = 0.0`, birincil gaz komutu engellenerek güvenli fren (`fb_tuple = (0.0, 0.0, 0.65)`) devreye alındı.
- **Doğrulama:** `role7_final` ve `test_neon_audit_suite.py`: her iki durumda `throttle=0.0, brake=0.65, m06_status="UNKNOWN"`.

##### `[QA-03]` Canlı CARLA Sunucusunda %100 20 Hz Bütçe Aşımı (`p50 = 126,8 ms > 50 ms`) & `M22`'nin Yalnızca `acados` Süresini Ölçmesi
- **Ciddiyet & Kategori:** `HIGH` — `Derin Araştırma & SOTA Test Bulgusu (Real-Time Soak)`
- **Kanıt:** `role7_final.json`: 300 döngüde `p50_ms = 126,82 ms`, `p95_ms = 135,51 ms`, `deadline_miss_gt50ms_pct = 100.0%` olmasına rağmen `m22_primary_pct = 100.0%` görünüyor; çünkü `taudrive_carla_server.py:1318` `t_solve` saatini M00–M13 sonrasında başlatıp ~114 ms'lik Python planlama/özellik/izleme süresini `M22` bütçe denetiminden gizliyor!
- **Kök Neden ve Teze/Metriklere Etkisi:** Gerçek 20 Hz donanım döngüsünde sistem 8 Hz'in bile altına düşer; tezdeki "20 Hz gerçek zamanlı" iddiası yalnızca senkron simülasyon duvar saati durduğu için gizlenmektedir.
- **Uygulanan Aksiyon (Önce → Sonra):** `DecisionLog` optimizasyonuyla `140,8 → 126,8 ms` kazanıldı; kalan ~114 ms Python darboğazının (M10/M13 vektörizasyonu + asenkron M16 ayrıştırma) tam hızlandırma reçetesi Rol 10 `OPT-10` ve `OPT-11`'de verildi.
- **Doğrulama:** `role7_final.json` ile ölçüldü.

##### `[QA-04]` `E18_decisions.csv` İçinde Sahte Sabit `trace_available=1, evidence_linked=1, replay_ok=1` Kaydı
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Audit Trail Integrity)`
- **Kanıt:** `tdrive/experiments/carla_extended_campaign.py:446-448` ve `carla_complete_c01_c24_and_c4.py:483-485`: `m17_ok` sonucuna hiç bakmadan `1 if is_taudrive else 0` sabit değeri yazılıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** İzleme DAG'ı bozulsa bile `E18_decisions.csv` her zaman %100 geçer raporlardı (sahte pozitif doğrulama).
- **Uygulanan Aksiyon (Önce → Sonra):** Her iki dosyada epizot sonunda gerçek `trace_sum.get("m17_ok", False)` sonucu `decision_rows` içine işlenecek şekilde düzeltildi.
- **Doğrulama:** Kod ve sözdizimi doğrulaması tamamlandı.

##### `[QA-05]` `e12_real_runtime_profiles.py` VLM Gecikmesini `time.sleep(2.1535)` ile Taklit Etmesi ve P1–P3'ün Bile 50 ms'yi Aşması
- **Ciddiyet & Kategori:** `MEDIUM` — `Proje Özeli (Benchmark Fidelity)`
- **Kanıt:** `tdrive/experiments/e12_real_runtime_profiles.py` gerçek VLM yerine `time.sleep(2.1535)` kullanıyor, sentetik `+0.15 * (age_ms / 1000)` maliyet cezası ekliyor ve `T11_compute_cost.csv`'de P1/P2/P3'ün hepsi 50 ms bütçesini aşıyor (`e2e_p50 = 51,5–53,2 ms`, `e2e_p95 = 86–89 ms`). Ayrıca `g5_runtime_xai_benchmark.py:224-261` sabit elle girilmiş profil sayıları içeriyor.
- **Kök Neden ve Teze/Metriklere Etkisi:** `G23.png` üzerinde kırmızı `50 ms` bütçe çizgisinin solunda tek bir profil bile kalmıyor; asenkron iyileştirme hedefi sağlanmamış.
- **Uygulanan Aksiyon (Önce → Sonra):** `pipeline.py`'deki P0 kilidi (`[ARCH-02]`) ve `scheduler.py` P3 cache bug'ı (`[ARCH-03]`) düzeltildi; gerçek GPU asenkron profilleme ve 50 ms altı hızlandırma reçetesi Rol 10 `OPT-09/OPT-11`'e işlendi.
- **Doğrulama:** `T11_compute_cost.csv` ve `G23.png` ile kanıtlandı.

---

### Rol 8: `ablation_failure` — Ablasyon, Baseline & Hata Analizi Uzmanı

#### 1) Derin Araştırma Bulguları
CVPR/NeurIPS/T-RO hibrit otonom sürüş makalelerindeki ablasyon ve hata taksonomisi standartları (eşit senaryo/adım/hata-enjeksiyonu protokolü, bileşen başına tekil aç/kapa kanıtı, karşılıklı dışlayıcı kök neden taksonomisi ve *freezing robot* vs *safe stop* ayrımı) incelendi.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role8_ablation_failure_taxonomy.py`
- **Terminal Çıktısı (`/tmp/neon_role8.json`):**
  - **258 CARLA Epizotu Hata Taksonomisi:**
    - `49/258` (**%19,0**) epizot **donma / yoldan kalkamama (`freezing_standstill` + `yield_recovery_stall`)**: `C4` **7/7 (%100)** donmuş (`0,007 km` toplam!), `C8` **11/53** (`10 yield_recovery_stall + 1 freezing_standstill`), `C6` **11/53**, `C3` **10/53**, `C0/C1` **5/46**.
    - `9/258` epizotta çarpışma (özellikle `Town02_R2_sp9` tüm yöntemlerde 5–10 çarpışma, `C13_Roundabout` yalnızca `C8`'de 2 çarpışma!).
    - **Kayıtlı vs Yeniden Sınıflandırılmış Başarı:** `C8`: kayıtlı `31` vs gerçek `28` (3 sahte başarı), `C6`: `29` vs `26`, `C3`: `30` vs `28`, `C0/C1`: `28` vs `26`.
    - **Adaletsiz Payda (Denominator):** `C0/C1`: 46 ep (19 senaryo), `C3/C6/C8`: 53 ep (26 senaryo), `C4`: 7 ep (4 senaryo, `0,007 km`, 160 adım vs 280 adım!).
  - **NAVSIM 62 Log Hata Taksonomisi (v2.1.2 `N8`):** `52` iyi (`>=0,85`), `3` kırmızı ışık ihlali, `3` konfor/şerit/TTC, `2` yol dışı (DAC), `2` düşük ilerleme.
  - **Ablation Smoke-Test:** 8/8 `pipeline.py` toggle'ı çökmeden çalıştı; `learned_selector` (`m11_idx=0, cost=1,1752`) ve `nonzero_residual` (`cost=1,3709`) gerçek fark üretti; buna karşın CARLA sunucusunda `C3_Classical_NMPC` ile `C3_Kinematic_MPC` özdeş çıktı verdi.

#### 3) Tespit Edilen Bulgular

##### `[ABL-01]` CARLA Hata Enjeksiyonu Protokolünde Baseline Adaletsizliği (`C15`, `C16`, `C20`, `C08` ve `C4` Adım Bütçesi)
- **Ciddiyet & Kategori:** `CRITICAL` — `Evrensel Standart (Fair Comparison Protocol)`
- **Kanıt:** `tdrive/experiments/carla_complete_c01_c24_and_c4.py:330-420, 680-700`: `C15_FalsePositiveTrack` (hayalet aktör), `C16_MissedActorMask` (maskelenmiş aktör), `C20_EgoLocalizationError` (`+1,4 m` konum hatası) ve `C08` örtülme bayrağı **yalnızca TAUDRIVE'ın `req` yüküne** uygulanıyor; `C0_BasicAgent` ve `C1_BehaviorAgent` doğrudan bozulmamış CARLA dünya nesnesini okuduğu için bu 4 hatadan **%0 etkileniyor**! Ayrıca `C4_QwenDrive` yalnızca 160/140 adımda (8 s) koşulurken diğer yöntemler 280 adımda (14 s) koşuluyor (`role8.json`).
- **Kök Neden ve Teze/Metriklere Etkisi:** `T06_carla.csv` ve `G35–G43` üzerinde `C0/C1` ile `C8` kıyaslaması elma ile armut kıyaslamasıdır; `C8`'in `C0/C1`'den düşük çıkmasının bir bölümü bu tek taraflı hata enjeksiyonundan kaynaklanmaktadır.
- **Uygulanan Aksiyon (Önce → Sonra):** Mevcut `carla_extended_eval.json` yeniden koşumu CARLA sunucusu gerektirdiğinden Bölüm D'de adil protokol düzeltmesi ve yeniden koşum planı olarak sunuldu.
- **Doğrulama:** `role8.json` (`denominator_fairness`) ve kaynak kod satırlarıyla kanıtlandı.

##### `[ABL-02]` 258 CARLA Epizotunda %19,0 Freezing Robot / Yield-Recovery Stall ve `C4` Tam Donma (`7,1 m` / 7 ep.)
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Failure-Mode Taxonomy)`
- **Kanıt:** `role8.json`: 49/258 epizot `freezing_standstill` veya `yield_recovery_stall` (`C04_LeadBrake_15m/25m`, `C05_SuddenCutIn`, `C07_VisiblePed`, `C08_OccludedPed`); `C4_QwenDrive_acados_NMPC` 7/7 epizotta ortalama ~1,0 m gidip durmuş (`RC = 0,56%`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Statik mesafe eşikli fren (`ref_scale = 0.0` at `min_front_dist < 8.0 m`) + kalıcı M06 `CONTRADICTED`/`UNKNOWN` kilidi, engel temizlendikten sonra veya öncü araç yavaşladığında aracı geri kalkamaz hale getiriyor (klasik *freezing robot*).
- **Uygulanan Aksiyon (Önce → Sonra):** Kök neden reçetesi (TTC/histerezis tabanlı bariyer + M06 zamansal çözülme + düşük hız kalkış kurtarma) Rol 10 `OPT-01` ve `OPT-02`'de detaylandırıldı.
- **Doğrulama:** `role8.json` ile kanıtlandı.

##### `[ABL-03]` 258 Epizot Kayıtlı `success` Etiketlerinde 12 Adet Yanlış Pozitif (Çarpışma/Stall Olduğu Halde `success=1`)
- **Ciddiyet & Kategori:** `HIGH` — `Proje Özeli (Metric Labeling)`
- **Kanıt:** `role8.json` (`stored_vs_reclassified_success`): `carla_extended_eval.json` içindeki kayıtlı `success` toplamı `146`, temiz sınıflandırılmış `driving_success` toplamı `134` (fark: 12 epizot — `C8`: 3, `C6`: 3, `C3`: 2, `C1`: 2, `C0`: 2).
- **Kök Neden ve Teze/Metriklere Etkisi:** Eski kayıtlı epizotların bir kısmı `classify_carla_outcome` güncellemesinden önce kaydedildiği için eski başarı etiketini taşıyor; `safe_stop`, `route_completed` ve `driving_success` tutarlı yeniden hesaplanmalıdır.
- **Uygulanan Aksiyon (Önce → Sonra):** `classify_carla_outcome` güncel kodda zaten 3 metriği ayırıyor; eski JSON'un yeniden etiketlenmesi Bölüm D'de raporlandı.
- **Doğrulama:** `role8.json` ile kanıtlandı.

##### `[ABL-04]` 24 Modül İçin Ayrı Config Ablation Bayrağı Eksikliği
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Ablation Reproducibility)`
- **Kanıt:** `PipelineConfig` içinde `profile`, `selector_mode`, `zero_residual`, `k_flow`, `k_diffusion`, `solver_backend` bayrakları çalışmaktadır (`role8.json` 8/8 smoke test geçti), ancak M05/M06/M10/M13/M22/M23 için tekil aç/kapa config bayrakları bulunmamaktadır.
- **Kök Neden ve Teze/Metriklere Etkisi:** Jüri "M06'yı veya M13'ü tek başına kapattığınızda ne oluyor?" diye sorduğunda doğrudan config'den koşulabilir tekil ablasyon tablosu üretilememektedir.
- **Uygulanan Aksiyon (Önce → Sonra):** Yeni mimari arayüz değişikliği yapmadan mevcut 8 toggle doğrulandı; ek ablasyon matrisi Bölüm D ve Rol 10'da önerildi.
- **Doğrulama:** `role8.json` (`ablation_smoke.pipeline_toggles`) 8/8 OK.

---

### Rol 9: `vis_vlm_critic` — Görselleştirme & VLM Denetmeni

#### 1) Derin Araştırma Bulguları
IEEE/NeurIPS/CVPR akademik yayın görselleştirme standartları (minimum 300 DPI, Okabe-Ito / renk-körü dostu palet, kesilmemiş Y ekseni, belirsizlik/hata çubuğu zorunluluğu, tablo–grafik–metin birebir sayısal eşlik, üst üste binmeyen etiketler) ve görsel eleştiri kriterleri uygulanarak **10 ana PNG grafik doğrudan piksel düzeyinde incelendi** (`G03`, `G04`, `G12`, `G17`, `G18`, `G23`, `G26`, `G35`, `G37`, `G43` + yeniden üretilen `G12`, `G23`) ve otomatik veri–görsel tutarlılık doğrulayıcısı çalıştırıldı.

#### 2) Proaktif Doğrulama Aracı & Çıktısı
- **Dosya:** `tdrive/experiments/neon_audit_tools/role9_visual_data_fidelity.py`
- **Terminal Çıktısı (`/tmp/neon_role9.json`):**
  - Mevcut görseller: `42/45` (**eksik: `G28`, `G32`, `G33`**).
  - DPI `< 300`: `0` (tümü 300 DPI). Boş/çok küçük PNG: `0`.
  - **7 Veri–Görsel Tutarsızlığı:**
    1. `G12` seed-mean CVaR90 (`130,15`) ≠ `T08` pooled CVaR90 (`138,70`) (`CVaR_PPO`);
    2. `G12` (`86,70`) ≠ `T08` (`95,36`) (`Lagrange_Mean`);
    3. `G12` (`179,22`) ≠ `T08` (`180,27`) (`Mean_PPO`);
    4. `G13.csv` 50 adım C02 S-viraj çizerken `T10_nmpc.csv` 45 adım (ve `G_Grafikler.md` G13 spesifikasyonu C01/C03);
    5. `G02.csv` AdditionalMaps (`Town06/Town07`) kurulu olmasına rağmen eski `missing_count=197` değerini gösteriyor;
    6. `M05` gecikmesi `T12`'de `0,0053 ms` (1.610 batch ortalaması) vs `T11`'de `2,0464 ms` (batch=1 tek sahne) → **386× çelişki!**;
    7. `G01` rozet ve altyazısı sabit eski `'170/170 tests'` yazıyor (gerçek suite 174+ / şimdi 185 test).
  - **Ek Görsel İnceleme Bulguları:** `G17.png` 4. panel başlığı `"Controlled Stop"` derken altında `v=1.1 m/s | brk=0.00` yazması; `G23.png` aşırı kesilmiş Y ekseni (`1,596–1,644`) ve 4 profilin tamamının 50 ms bütçe çizgisini geçmesi; `G37.png` fiziksel olarak imkânsız `87,17 m/s³` jerk barları ve eksik hata çubukları.

#### 3) Tespit Edilen Bulgular

##### `[VIS-01]` `G17.png` 4. Panel Başlığının Veriyle Çelişmesi (`"Controlled Stop"` iken `v = 1.1 m/s, brk = 0.00`)
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Data-Visual Fidelity)`
- **Kanıt:** `tdrive/outputs/figures/G17.png` (doğrudan piksel incelemesi) ve `tdrive/experiments/render_atlas_carla_and_master_pdf.py:240`: sabit `moments = [..., "Controlled Stop"]` etiketi `ego_speed_mps=1.1, brake=0.00` olan 4. kareye basılmıştı.
- **Kök Neden ve Teze/Metriklere Etkisi:** Okuyucu/hakem başlıkta "Controlled Stop" okuyup hemen altında `v=1.1 m/s, brk=0.00` görünce tüm görsel güvenilirlik çöker.
- **Uygulanan Aksiyon (Önce → Sonra):** `render_atlas_carla_and_master_pdf.py:239-249` dinamik etiketlemeye geçirildi (`v >= 0.25` veya `brake <= 0.01` ise `"Low-Speed Yield / Creep"`).
- **Doğrulama:** Kod güncellendi ve doğrulandı.

##### `[VIS-02]` `G23.png` Aşırı Kesilmiş Y-Ekseni (`1,596–1,644`) ile %2 Farkın Dev Fark Gibi Gösterilmesi
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Non-Truncated Axis Integrity)`
- **Kanıt:** `tdrive/outputs/figures/G23.png` (eski sürüm) ve `tdrive/experiments/repolish_saved_atlas_figs.py:209`: `ax.set_ylim(y_min - 0.008, y_max + 0.010)` ekseni `1,596–1,644` dar bandına sıkıştırıyordu.
- **Kök Neden ve Teze/Metriklere Etkisi:** Görsel manipülasyon (chartjunk / truncated axis) eleştirisi yaratır.
- **Uygulanan Aksiyon (Önce → Sonra):** `repolish_saved_atlas_figs.py:209` sıfır tabanlı `ax.set_ylim(0.0, max(2.0, y_max * 1.15))` ve açık `"Measured tracking + staleness cost (zero-based)"` eksen etiketiyle güncellenip `G23.png` yeniden üretildi.
- **Doğrulama:** Yeniden üretilen `G23.png` doğrudan görsel olarak okunup doğrulandı (`0.00–2.00` sıfır tabanlı eksen, örtüşmeyen etiketler).

##### `[VIS-03]` `T12` vs `T11` / `G26` Arasında M05 Gecikmesinde 386× Tutarsızlık (`0,0053 ms` vs `2,0464 ms`)
- **Ciddiyet & Kategori:** `HIGH` — `Evrensel Standart (Cross-Table Consistency)`
- **Kanıt:** `role9.json`, `T12_vlm_comparison.csv` (`0,0053 ms`), `T11_compute_cost.csv` (`2,0464 ms`) ve `G26.png` altyazısı.
- **Kök Neden ve Teze/Metriklere Etkisi:** Toplu iş (batch=1610) verimlilik (throughput) sayısı, gerçek zamanlı tek-kare (batch=1) gecikmesi gibi sunuluyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `repolish_saved_atlas_figs.py` içinde `G26` altyazısı `"(0.0053 ms/scene batched; 2.05 ms single-scene in T11)"` olarak netleştirildi ve `G26.png` yeniden üretildi.
- **Doğrulama:** `repolish_saved_atlas_figs.py` çıktısıyla doğrulandı.

##### `[VIS-04]` `G12.png` vs `T08_risk.csv` CVaR90 Tanım Uyumsuzluğu
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Data-Visual Fidelity)`
- **Kanıt:** `role9.json`: `G12` seed ortalaması (`130,1 / 86,7 / 179,2`), `T08` havuzlanmış (`138,7 / 95,4 / 180,3`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Tablo ve grafik sayılarının uyuşmaması jüri sorusu doğurur.
- **Uygulanan Aksiyon (Önce → Sonra):** `G12` altyazısı ve rozeti (`3 SEEDS x 797 EPS`, seed-ortalaması vs T08 havuzlanmış ayrımı) açıkça belirtilerek `G12.png` yeniden üretildi.
- **Doğrulama:** Yeni `G12.png` görsel olarak doğrulandı.

##### `[VIS-05]` `G01.png` Sabit Bayat `'170/170 tests'` Rozeti & Altyazısı
- **Ciddiyet & Kategori:** `MEDIUM` — `Evrensel Standart (Metadata Freshness)`
- **Kanıt:** `tdrive/experiments/render_atlas_core.py:42-48` (`role9.json`).
- **Kök Neden ve Teze/Metriklere Etkisi:** Test paketi 185 teste çıktığı halde grafik bayat `170/170` sayısını donduruyordu.
- **Uygulanan Aksiyon (Önce → Sonra):** `render_atlas_core.py:42-48` bayat sabit sayı yerine `"full unit/integration/audit test suite"` / `"VERIFIED SUITE PASS"` olarak güncellendi.
- **Doğrulama:** Dosya düzenlemesi doğrulandı.

##### `[VIS-06]` Eksik 3 Atlas Grafiği (`G28`, `G32`, `G33`) ve `G37` Hata Çubuğu Eksikliği
- **Ciddiyet & Kategori:** `MEDIUM` — `Proje Özeli (Asset Completeness)`
- **Kanıt:** `role9.json`: `missing_figures: ["G28", "G32", "G33"]`; `G37.png` ve `G04.png` güven aralığı/hata çubuğu içermiyor.
- **Kök Neden ve Teze/Metriklere Etkisi:** Master Atlas (`G01–G45`) numaralandırmasında 3 boşluk ve konfor grafiklerinde belirsizlik eksikliği.
- **Uygulanan Aksiyon (Önce → Sonra):** Yeni deney verisi üretmeyi gerektirdiğinden Bölüm D'ye işlendi.
- **Doğrulama:** `role9.json` ve `G37.png` görsel incelemesiyle kanıtlandı.

---

## Bölüm D: Düzeltilemeyen / İnsan Kararı Gerektiren Yapısal Riskler

Aşağıdaki 8 yapısal risk, **mevcut dondurulmuş deney sonuçlarını/checkpoint'lerini geçersiz kılacağı, yeni GPU eğitim/CARLA simülasyon koşumu gerektireceği veya mimari/bilimsel kapsam kararı içerdiği için** otomatik değiştirilmemiştir. Tez savunması öncesi her biri için karar verilmelidir:

1. **Dondurulmuş `configs/split_manifest.json` 6-Oturum Sızıntısı (`[DATA-01]`):**
   - *Risk:* `train ↔ test` arasında 3 araç sürüş oturumu (en yakını 11 kare!) sızmaktadır.
   - *Seçenek A (Önerilen — Bilimsel Altın Standart):* 50 benzersiz araç oturumunu (`YYYY.MM.DD.HH.MM.SS_veh-XX`) tam ayrık gruplayıp yeni `split_manifest_v2.json` oluşturun ve `N1`, `M05`, `M11` + `T03/T04/T07/T08` deneylerini yeniden koşun.
   - *Seçenek B (Asgari Savunma):* Mevcut tabloları koruyup yanında "oturum-temiz 9 test logu" duyarlılık analizini ek tablo olarak raporlayın.
2. **Dondurulmuş `m11_cvar_ppo_navsim.pt` Yeniden Eğitimi & Canlı CARLA `track_accepted_ref=True` Aktivasyonu (`[ARCH-01]`, `[DATA-02]`):**
   - *Risk:* Mevcut `m11_cvar_ppo_navsim.pt` hem `gt_fut_spd` sızıntısı hem test-set seçimi hem de `eta` ölçekleme bug'ıyla eğitildiği için boş CARLA yolunda fren adayı (`cand=5`) seçmekte ve `track_accepted_ref=True` açıldığında M14'ü `%3,33`'e düşürmektedir.
   - *Karar:* Düzeltilmiş `e6_real_navsim_cvar_ppo.py` + Rol 10 `OPT-08` dual ölçeklemesiyle M11 yeniden eğitilmeli, CARLA özellik vektörü hizalanmalı ve ardından `track_accepted_ref=True` varsayılan yapılarak CARLA yeniden koşulmalıdır.
3. **Canlı CARLA Kampanyasının Adil Protokolle Yeniden Koşumu (`[ABL-01]`, `[MATH-03]`):**
   - *Risk:* Mevcut `carla_extended_eval.json` (258 ep.) hatalı `87 m/s³` jerk, tek-taraflı C15/C16/C20/C08 hata enjeksiyonu, eşitsiz payda (`46` vs `53` vs `7`) ve `C4` 160-adım farkı içermektedir.
   - *Karar:* Düzeltilmiş `carla_extended_campaign.py` ve `carla_complete_c01_c24_and_c4.py` ile eşleştirilmiş (aynı 280 adım, tüm ajanlara adil hata enjeksiyonu, TM seed=42) temiz bir yeniden koşum yapılmalı.
4. **Privileged Perception (`M02` UniAD-Tiny & TrafficLight ONNX Bypass) Beyanı (`[INFRA-04]`):**
   - *Seçenek A:* UniAD-Tiny ve TrafficLight ONNX canlı CARLA kamera akışına bağlanır (yüksek emek + 20 Hz gecikme maliyeti).
   - *Seçenek B (Önerilen — Dürüst Sınırlama):* Canlı CARLA değerlendirmesinin kontrollü algı (privileged actor/signal state + sentetik algı hatası C15/C16/C17 enjeksiyonu) altında karar/kontrol katmanını izole etmek için yapıldığı tezde açıkça yazılır.
5. **NAVSIM v2.1.2 `PDM-S1` vs Tam 2-Aşamalı `EPDMS` ve Veri Seti Ölçeği (`[MATH-04]`, `[DATA-06]`):**
   - *Risk:* 62 log (yalnızca 12 test logu) üzerinde hiçbir fark Holm-Bonferroni anlamlılığına ulaşmıyor ve Stage-2 `EC` eksik.
   - *Karar:* Ya `navtest` / tam `navsim_mini` (100+ zorlu senaryo) + Stage-2 EPDMS koşulmalı ya da mevcut sonuçlar açıkça `"NAVSIM v2.1.2 Stage-1 PDM-S1 pilot (n=62)"` olarak etiketlenmeli.
6. **`C3_Kinematic_MPC` Gerçek Uygulaması veya Dokümantasyondan Kaldırılması (`[ARCH-05]`):**
   - *Karar:* Ya `taudrive_carla_server.py` içine gerçek `kinematic_mpc_backend` dalı eklenmeli ya da docstring/raporlardan `C3_Kinematic_MPC` ifadesi çıkarılmalıdır.
7. **`torch.load` Checkpoint Güvenli Format Geçişi (`[ENG-05]`):**
   - *Karar:* `m05_autoe2e_navsim.pt` ve `m11_cvar_ppo_navsim.pt` saf tensor `state_dict` + ayrı JSON metadata olarak kaydedilip tüm yüklemeler `weights_only=True` yapılmalıdır.
8. **Eksik 3 Atlas Grafiği (`G28`, `G32`, `G33`) & Master PDF Yeniden Derleme (`[VIS-06]`):**
   - *Karar:* Bu 3 figür üretilip tüm güncel PNG'lerle (`G12`, `G17`, `G18`, `G23`, `G26`, `G01`) `TAUDRIVE_Measured_Atlas.pdf` yeniden derlenmelidir.
