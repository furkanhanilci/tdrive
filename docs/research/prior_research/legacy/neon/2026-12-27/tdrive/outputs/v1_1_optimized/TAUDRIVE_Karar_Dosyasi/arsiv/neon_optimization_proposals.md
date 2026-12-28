# τDRIVE Yüksek Lisans Tezi — Rol 10 (`performans_solver`) Salt-Okunur SOTA Performans & Çözücü Optimizasyon Reçetesi

**Aktif Model:** `neon` (Gemini Neon High)  
**Rol:** Rol 10 — `performans_solver` (**%100 SALT-OKUNUR**; bu rolde tek bir satır kod, hiperparametre, ağırlık matrisi, ödül fonksiyonu veya mimari değişiklik yapılmamıştır.)  
**Kör İnceleme Beyanı:** Diğer modellerin rapor/öneri dosyaları (`carbon_*`) kesinlikle okunmamıştır. Tüm reçeteler yalnızca proje kaynak kodları, Rol 1–9 denetim ve stres/kararlılık/RLiable ölçüm çıktıları ile güncel SOTA literatüre dayanmaktadır.

---

## Bölüm A: SOTA Literatür Taraması & Sistem Geneli Performans/Kararlılık Teşhisi

### A.1. Sistem Geneli Acımasız Performans Teşhisi
Rol 1–9 kapsamında çalıştırılan 9 proaktif doğrulama ve stres aracının sayısal çıktıları, τDRIVE'ın mevcut performans tıkanıklıklarının rastgele değil, **6 belirgin kök neden darboğazından** kaynaklandığını kanıtlamıştır:

1. **CARLA Kapalı Çevrimde *Freezing Robot* ve `C8 < C0/C1` Çöküşü:** 258 epizotluk CARLA kampanyasında **49/258 epizot (%19,0)** `freezing_standstill` veya `yield_recovery_stall` ile kilitlenmiştir (`C8` 11/53, `C6` 11/53, `C3` 10/53, `C4` **7/7 = %100**, toplam 7,1 m!). Eşleştirilmiş 46 senaryoda `C8` (`DS = 52,42`, `IQM = 58,90`) hem `C0` (`61,45`, `p = 0,0034`) hem `C1` (`60,55`, `p = 0,0017`) karşısında istatistiksel olarak anlamlı biçimde geridedir; üstelik `C8`'in `C3/C6` üzerindeki +0,42/+0,46 farkı saf gürültüdür (`p > 0,46`), çünkü `taudrive_carla_server.py` M11/M12/M13 geometrisini kullanmadan sabit mesafe eşikli (`24 m / 8 m`) fren uygulamaktadır.
2. **`acados` Dynamic NMPC Düşük Tutunma ve Kısıt-Uyumsuzluk Reddi:** Rol 4 tanısında `acados` backend'i C01'de 45/45 `status=0` döndürmesine rağmen **`|ay| <= 5,0 m/s²` kısıtı OCP içinde olmadığı için** `M14._rollout` tarafından `13/45` (%28,9) adımda `invalid_candidate` ile reddedilmiştir! Düşük tutunmalı C19 S-virajında ise (`cf=32k, cr=36k` lastik sertliği düşüşünde) HPIPM **status 3 (`ACADOS_MINSTEP`)** ve **status 4 (`ACADOS_MAXITER`)** vermekte, `17/45` adım `initial_constraint`, `14/45` adım `invalid_candidate`, `5/45` adım `solver_failure` ile toplam yalnızca **%20,0 (9/45)** çözüm oranına düşmektedir (`T10_nmpc.csv`'de `%13,3–%20,0`).
3. **NAVSIM v1.1 / v2.1.2 Ayrışma Güçsüzlüğü:** 62 logda (`role3.json`) **%80,6 düz**, **%40,3 durgun**, **%48,4 `N0 >= 0,99`** kolay sahne baskınlığı vardır. Üstelik `N8` ile `N5` 62 logun yalnızca **3–4 sahnesinde** farklı aday seçmekte, `heldout_test12`'de **0/12 sahnede** ayrışmakta (`delta = 0,0000`, `p = 1,0`) ve v2.1.2'de `N8` (`0,8782`, IQM `0,9812`) `N1` (`0,8751`, IQM `0,9848`) karşısında istatistiksel gürültü içindedir (`p = 0,941`, `PoI = 0,500`).
4. **CVaR-PPO Dual Ölçekleme Arızası:** `e6_real_navsim_cvar_ppo.py` içinde gerçek 90. kuyruk eşiği `VaR_90 ≈ 112` iken `eta_init = 1,5`, `lr_eta = 0,05` ve `28` iterasyonla `eta` en fazla **`14,1`** değerine tırmanabilmektedir! Bu yüzden `CVaR_PPO` (seed ort. `130,15 ± 39,25`, havuzlanmış `138,70`) 3/3 seed'de `Lagrange_Mean`'e (seed ort. `86,70`, havuzlanmış `95,36`) yenilmiş ve aşırı seed varyansı (ilerleme `%66,3–%96,0`) göstermiştir.
5. **20 Hz Gerçek Zamanlı Darboğazı (`126,8 ms > 50 ms`):** 300-döngü soak testimizde `acados` yalnızca **12,60 ms** (`p95 = 13,62 ms`) harcarken saf-Python `M00–M13/M17` katmanı **~114 ms** harcamakta ve 20 Hz bütçesini **%100 (300/300)** oranında aşmaktadır. `T11_compute_cost.csv` üzerinde P1/P2/P3 profillerinin tamamı da `p50 = 51,5–53,2 ms`, `p95 = 86–89 ms` ile 50 ms sınırını aşmaktadır.
6. **M05 Semantik Sınıf Dengesizliği (`Macro F1 = 0,533`) ve XAI Ölçeği (`n = 30`):** Nadir tehlike sınıfları (`VRU_HAZARD`, `LEFT_CONFLICT`, `RIGHT_CONFLICT`) cross-entropy kaybında ağırlıksız olduğu için 3–4 s ufukta `Macro F1 = 0,490`'a düşmekte, XAI müdahale seti ise yalnızca 30 sahneyle istatistiksel güçsüzlük yaşamaktadır.

### A.2. Temel SOTA Referans Çerçevesi
- **acados & HPIPM Gerçek Zamanlı NMPC:** Verschueren et al. (2022) *acados — modular open-source framework for fast embedded OCP*; Frey et al. (2024) *Real-time NMPC globalization with `SQP_RTI` + `CONVEXIFY` / `PROJECT` Hessian regularization + `levenberg_marquardt` + exact L1/L2 slack variables (`Zl, Zu, zl, zu`)*; Frison & Diehl (2020) *HPIPM interior-point solver tuning*.
- **Freezing Robot & Kapalı Çevrim Güvenlik Bariyeri:** Trautman & Krause (2010) *Freezing Robot Problem*; Ames et al. (2019) *Control Barrier Functions (CBF)*; Jia et al. (NeurIPS 2024) *Bench2Drive* & *Bench2Drive-Robust* (TTC/THW-tabanlı hız zarfı + creep recovery + hysteresis).
- **NAVSIM v1/v2 Hibrit Planlama & Yörünge Seçimi:** Dauner et al. (NeurIPS 2024) *NAVSIM*; Cao et al. (2025) *NAVSIM v2 Pseudo-Simulation & EPDMS*; Tian et al. (CoRL 2024) *DriveVLM-Dual*; *ReCogDrive* (DiffGRPO) ve *Qwen-Drive* (GRPO + Flow Matching).
- **CVaR-PPO & Risk-Duyarlı RL:** Rockafellar & Uryasev (2000) *Optimization of Conditional Value-at-Risk*; Ying et al. (ICML 2022) *Towards Safe RL via CVaR*; Chow et al. (JMLR 2017) *Risk-Constrained RL with Percentile Risk Criteria*; Agarwal et al. (NeurIPS 2021) *RLiable*.
- **Asenkron Dual-System Runtime & M05 Semantik:** *DriveVLM-Dual* asenkron fast-slow yürütme; Cui et al. (CVPR 2019) *Class-Balanced Focal Loss*; Guo et al. (ICML 2017) *Temperature / Platt Calibration*.

---

## Bölüm B: Detaylı Optimizasyon Reçeteleri (13 Somut Reçete)

---

### 1. CARLA Kapalı Çevrim & Sıfır İlerleme (Freezing Robot Çözümü)

#### `[OPT-01]` Mesafe-Eşikli Sert Frenden TTC / Time-Headway (THW) + Histerezis Güvenlik Bariyerine Geçiş
- **Hedef Dosya:Satır:** `tdrive/workers/taudrive_carla_server.py:1268-1290` (`ref_scale` hız zarfı) ve `tdrive/workers/taudrive_carla_server.py:880-950` (`M06` aktör/yaya tehlike penceresi)
- **Parametre / Formül:**
  - *Mevcut:* Sabit statik mesafe eşikleri: `C8: min_front_dist < 24.0 m → (d - 7.5)/16.5`, `< 8.0 m → ref_scale = 0.0`; `UNKNOWN & d < 24.0 → ref_scale = 0.50`; `STALE → 0.65`. Öncü araç `v_lead > 0` hızla uzaklaşsa veya yaya kaldırımda sabit dursa bile `d < 8,0 m` eşiğinde araç `0 m/s`'de kilitleniyor.
  - *Önerilen Formül (CBF / RSS-tarzı Bağıl Hız + Histerezis):*
    $$d_{\text{safe}}(v_e, v_l) = d_0 + \tau_{\text{react}} v_e + \frac{\max(0, v_e^2 - v_l^2)}{2 a_{\text{brake,nom}}}$$
    Parametre aralığı: $d_0 \in [3.5, 4.5]\text{ m}$, $\tau_{\text{react}} \in [0.8, 1.2]\text{ s}$, $a_{\text{brake,nom}} \in [3.5, 4.5]\text{ m/s}^2$, $v_{\text{rel}} = v_e - v_l$.
    $$\text{TTC} = \frac{d_{\text{front}} - d_0}{\max(v_{\text{rel}}, 0.1)}, \quad v_{\text{ref,cap}} = \begin{cases} 0 & d_{\text{front}} \le d_0 \text{ ve } v_l < 0.3 \\ \min\left(v_{\text{base}},\; v_l + \sqrt{2 a_{\text{comf}} \max(0, d_{\text{front}} - d_0 - \tau v_e)}\right) & \text{diğer} \end{cases}$$
    - `UNKNOWN` (örtülü yaya) için sabit `ref_scale = 0.50` yerine **görüş-mesafesi tabanlı sürünme hızı (occlusion creep speed)**: $v_{\text{occ}} = \max(2.2\text{ m/s},\; \sqrt{2 a_{\text{max}} \max(0, d_{\text{occ}} - 3.0)})$ — böylece araç kör noktaya kontrollü yavaşlayıp durur ama **görüş açıldığında 0 m/s'de donmaz**!
    - **Histerezis (Anti-Chatter):** Durma kilidi `d < 4.5 m` ile girip yalnızca `d > 6.5 m` VEYA `v_lead > 1.2 m/s` olduğunda çıkmalıdır (`+2.0 m` histerezis bandı).
- **SOTA Referansı:** Shalev-Shwartz et al. (2017) *RSS (Responsibility-Sensitive Safety)*; Ames et al. (2019) *CBF*; Bench2Drive *Comfortably Stuck* çözüm pratikleri.
- **Mevcut Sorun Kanıtı:** `role8.json`: 49/258 epizot (%19,0) `freezing_standstill` / `yield_recovery_stall` (`C04_LeadBrake_15m`: 5,02 m; `C04_LeadBrake_25m`: 15,23 m; `C07_VisiblePed`: 21–23 m; `C05_SuddenCutIn`: 23,9 m).
- **Adım Adım Uygulama Tarifi:**
  1. `taudrive_carla_server.py:720-780` içinde en yakın ön aktörün yalnızca `min_front_dist` değerini değil, boylamsal hızı `front_actor_vx` ve yanal geçiş süresi `t_clear_lat` bilgisini de çıkar.
  2. Satır `1268-1290` sabit mesafe tablosunu yukarıdaki RSS/TTC hız zarfı + `2.0 m` histerezis ile değiştir.
  3. Yaya şerit koridorundan (`|y| > 2.2 m` ve uzaklaşma yönünde `y * vy > 0`) çıktığında `CONTRADICTED` kilidini 2 döngüde (100 ms) serbest bırak.
- **Beklenen Metrik Etkisi:** CARLA `C8` `yield_recovery_stall + freezing_standstill` oranı `%20,8 (11/53) → <%4 (≤2/53)`; eşleştirilmiş 46 senaryoda `Driving Score`: `52,42 → 66–72` (`+14..+20 puan`, `C0/C1`'i geçer); toplam kat edilen mesafe `2,75 km → >3,8 km`.
- **Yan Etki Riski ve Koruma Önlemi:** $d_0$ çok küçük seçilirse ani sert frende çarpışma riski artar. Koruma: `M13` `min_clearance >= 0.35 m` hard-check ve `TTC < 1.2 s` acil bağımsız fren (`independent_brake`) katmanı değiştirilmeden tutulur.
- **Doğrulama Deneyi:** `C04_LeadBrake_15m/25m`, `C05_SuddenCutIn`, `C07_VisiblePed`, `C08_OccludedPed` üzerinde `C0/C1/C3/C6/C8` eşleştirilmiş 280-adım CARLA koşumu + `role8` hata taksonomisi.

#### `[OPT-02]` Düşük Hız Kalkış Kurtarma (Standstill Recovery) ve M11→M12→M13→M14 Nedensel Yörünge Bağlantısı
- **Hedef Dosya:Satır:** `tdrive/workers/taudrive_carla_server.py:1319-1335` (`track_accepted_ref`) ve `1045-1095` (`c_mat` M11 özellik vektörü)
- **Parametre / Formül:**
  - *Mevcut:* `track_accepted_ref` varsayılan `False`; açıldığında `m11_cvar_ppo_navsim.pt` boş yolda `cand=5` (fren) seçiyor çünkü `c_mat` (CARLA) ile `e6` (NAVSIM) özellik ölçekleri (`side_clear=0.8` sabit, `vru_near` ikili vs sürekli, `gt_fut_spd` sızıntısı) uyuşmuyor.
  - *Önerilen:* (a) `OPT-08` ile sızıntısız yeniden eğitilmiş M11 checkpoint'ini ortak 10-özellik normalizasyon şemasıyla (`src/taudrive/contracts/m11_features.py`) hem NAVSIM hem CARLA'da birebir aynı üret; (b) `track_accepted_ref=True` aç; (c) Aracın `ego_v < 0.3 m/s` halinde üst üste `> 40` adım (2,0 s) önü açıkken (`d_front > 10 m`, `ego_red_light == False`, `M06 == SUPPORTED`) beklemesi durumunda `recovery_boost` (minimum `2.5 m/s` ilk 1 s rampası) uygula.
- **SOTA Referansı:** Trautman & Krause (2010); DriveVLM-Dual hibrit seçici-kontrolcü entegrasyonu.
- **Mevcut Sorun Kanıtı:** `G37.png`: `C3/C6/C8` yanal RMSE üçünde de özdeş `0,73 m`; `role6.json`: `C8 vs C3` `p = 0,917`, `C8 vs C6` `p = 0,462`.
- **Adım Adım Uygulama Tarifi:**
  1. `e6_real_navsim_cvar_ppo.py` ve `taudrive_carla_server.py` 10-boyutlu `c_mat` özellik üretecini tek paylaşımlı fonksiyona çek.
  2. `OPT-08` sonrası temiz `m11_cvar_ppo_navsim.pt` üretip `test_carla_server_full_m00_m23.py` üzerinde boş yolda `chosen_idx ∈ {0, 1, 2}` (ileri seyir) seçtiğini doğrula.
  3. `track_accepted_ref=True` varsayılan yap ve 2,0 s bekleme kurtarma zamanlayıcısı ekle.
- **Beklenen Metrik Etkisi:** `C8` gerçekten `M11+M12+M13` yörüngesini takip eder; `C8` vs `C3/C6` ayrışması gerçek ve anlamlı hale gelir (`+5..+10 DS`, `C13_Roundabout` ve `C14_LaneNarrowing`'de yanal kaçınma aktifleşir).
- **Yan Etki Riski ve Koruma Önlemi:** M11 agresif şerit değişimi seçerse `M13` `road_margin` SDF kontrolü ve `M14` `max_lateral_acceleration` sınırı bunu fiziksel olarak filtreler.
- **Doğrulama Deneyi:** `role7_soak_stress_ood_bench.py` (`m14_ok_pct >= 98%`) + 46-senaryo CARLA eşleştirilmiş kampanya + `role6` RLiable testi.

---

### 2. acados Dynamic NMPC & Düşük Tutunma Çözücü Kararlılığı

#### `[OPT-03]` `acados` OCP'ye Yumuşak Yanal İvme Kısıtı (`|ay| <= a_y,max`) + Slack Değişkenleri Eklenmesi
- **Hedef Dosya:Satır:** `tdrive/workers/solver.py:288-303` (`AcadosNMPCBackend._build_solver`)
- **Parametre / Formül:**
  - *Mevcut:* `ocp.constraints` yalnızca `idxbu=[0,1]` ve `idxbx=[3,6,7]` (`vx, steering, acceleration`) içeriyor. **`|ay| <= lim.max_lateral_acceleration` (`5,0 m/s²`) ve takip koridoru slack'i OCP'de HİÇ YOK!** Bu yüzden `acados` `status=0` döndürüp `|ay| = 6,5 m/s²` üretiyor ve `M14._rollout` bunu `invalid_candidate` ile reddediyor!
  - *Önerilen:* Nonlineer yol kısıtı `ocp.model.con_h_expr = ca.vertcat(ay_expr)` tanımla (`ay_expr = f_expl[4] + x[3] * f_expl[2]` — `nmpc.py:258` ile birebir özdeş!):
    - Sert üst sınır: `lh = [-lim.max_lateral_acceleration * 0.95]`, `uh = [+lim.max_lateral_acceleration * 0.95]` (5% ayrıklaştırma güvenlik payı — RK4/ERK vs midpoint farkını kapatır!).
    - Yumuşak gevşetme (L1 + L2 exact penalty slack, `idxsh = np.array([0])`): `zl = zu = [1e2]`, `Zl = Zu = [1e3]` — böylece araç başlangıçta zaten `|ay| > 5.0` sınırında girse bile QP asla infeasible (`status 3/4`) olmaz, mümkün olan en hızlı şekilde güvenli banda geri çeker!
- **SOTA Referansı:** Verschueren et al. (2022) *acados exact L1/L2 soft constraints*; Kerrigan & Maciejowski (2000) *Soft constraints and exact penalty functions in MPC*.
- **Mevcut Sorun Kanıtı:** Rol 4 tanısı: C01'de `acados` 45/45 `status=0` iken 13/45 (%28,9) adım tam olarak stage-8 `|ay| = 6.5 > 5.0 m/s²` yüzünden `M14._rollout` tarafından `invalid_candidate` ile reddedildi!
- **Adım Adım Uygulama Tarifi:**
  1. `_build_solver` içinde `ay_expr = f_expl[4] + x[3] * f_expl[2]` ekle (`ocp.model.con_h_expr = ay_expr`).
  2. `ocp.constraints.lh = np.array([-0.95 * lim.max_lateral_acceleration])`, `uh = np.array([0.95 * lim.max_lateral_acceleration])` ve terminal/stage slack `idxsh = np.array([0])`, `Zl = Zu = np.array([1e3])`, `zl = zu = np.array([1e2])` ekle.
  3. Aynı şekilde `idxsbx = np.array([0, 1, 2])` üzerinde yüksek cezalı (`Zl=1e4, zl=1e3`) yumuşak durum sınırları tanımlayarak başlangıç taşmalarında QP çökmesini önle.
- **Beklenen Metrik Etkisi:** C01 `acados` kabul oranı **`%71,1 → %98–100`**; C02 `%100`; C19 `invalid_candidate` oranı **`%31,1 → <%5`**.
- **Yan Etki Riski ve Koruma Önlemi:** Çok düşük slack cezası `|ay|` sınırını gevşetebilir; `Zl >= 1e3` ve `M14._hard()` bağımsız doğrulaması güvenlik bariyerini %100 korur.
- **Doğrulama Deneyi:** `experiments/e8_control_benchmark.py` (C01–C04, C19) + `role4_autonomy_control_check.py`.

#### `[OPT-04]` Düşük Tutunmalı C19 İçin Hessian Düzenlileştirme (`CONVEXIFY`), Levenberg-Marquardt & HPIPM Ayarı + Kademeli `SQP` Fallback
- **Hedef Dosya:Satır:** `tdrive/workers/solver.py:302-310` (`solver_options`) ve `365-372` (`solve` döngüsü)
- **Parametre / Formül:**
  - *Mevcut:* `qp_solver="PARTIAL_CONDENSING_HPIPM"`, `hessian_approx="GAUSS_NEWTON"`, `nlp_solver_type="SQP_RTI"`, `nlp_solver_max_iter=20`, **`regularize_method` varsayılan `NO_REGULARIZE`, `levenberg_marquardt=0.0`, `qp_solver_iter_max` varsayılan `50`**.
  - *Önerilen:*
    - `ocp.solver_options.regularize_method = "CONVEXIFY"` (veya `"MIRROR"`) — düşük tutunmada (`cf=32k, cr=36k`) kayma açısı büyüyüp Hessian belirsiz/kötü koşullu hale geldiğinde HPIPM `status 3 (ACADOS_MINSTEP)` çökmesini engeller.
    - `ocp.solver_options.levenberg_marquardt = 1e-2` (düşük tutunma / kayma rejiminde `1e-2..1e-1`).
    - `ocp.solver_options.qp_solver_iter_max = 100`, `ocp.solver_options.qp_solver_warm_start = 1` (primal warm-start; dual değil — HPIPM'de dual warm-start infeasibility'de `MINSTEP` tetikleyebilir).
    - `ocp.solver_options.integrator_type = "IRK"` (2-stage Gauss-Legendre implicit RK, `sim_method_num_stages=2, sim_method_num_steps=2`) — düşük hız (`v → 0`) ve düşük tutunmadaki sert (stiff) lastik kuvveti $F_y \propto C_\alpha \cdot (v_y / v_x)$ ODE'sinde `ERK` sayısal kararsızlığını ortadan kaldırır!
    - **Globalization Fallback:** `SQP_RTI` status `3` veya `4` döndüğünde, ikincil derlenmiş bir `nlp_solver_type = "SQP"` + `globalization = "MERIT_BACKTRACKING"` (max 8 iterasyon, `alpha_min = 0.05`) veya `shooting_backend` hızlı kurtarma çağrısı yap (**Not:** `MERIT_BACKTRACKING` yalnızca `SQP` ile çalışır, `SQP_RTI` ile desteklenmez!).
- **SOTA Referansı:** Frey et al. (2024) *acados globalization & regularization*; Frison & Diehl (2020) *HPIPM*; Rajamani (2012) *Vehicle Dynamics and Control* (stiff tire slip ODE at low speed/mu).
- **Mevcut Sorun Kanıtı:** `role4.json` terminal çıktısı: `SQP_RTI: QP solver returned error status 3 (ACADOS_MINSTEP) QP iteration 20..25`; `T10_nmpc.csv`: `C19` çözüm oranı yalnızca `%13,3–%20,0`!
- **Adım Adım Uygulama Tarifi:**
  1. `_build_solver` içine `regularize_method="CONVEXIFY"`, `levenberg_marquardt=1e-2`, `qp_solver_iter_max=100`, `integrator_type="IRK"` (`num_stages=2, num_steps=2`) ekle.
  2. `C19` düşük tutunma başlangıç durumu (`initial_constraint` 17/45 adım!) için `e8_control_benchmark.py` ve `nmpc.py` başlangıç hız/direksiyon sınır uyumunu (veya `OPT-03` yumuşak `|ay|` kısıtını) doğrula.
  3. `status in (3, 4)` durumunda `solver.reset()` + tek seferlik yüksek `levenberg_marquardt` retry veya `shooting_backend` kurtarma ekle.
- **Beklenen Metrik Etkisi:** `C19_low_grip_scurve` çözüm oranı **`%13,3–%20,0 → %85–95+`**, HPIPM `status 3` sıfıra yakın, `p50` çözüm süresi `< 6 ms`.
- **Yan Etki Riski ve Koruma Önlemi:** `IRK` `ERK`'ye göre adım başına ~0,5–1,0 ms ekler; 10 aşamada hâlâ `< 6 ms` (50 ms bütçesinin %12'si). `levenberg_marquardt > 0.5` takibi yavaşlatabilir, `1e-2` ile sınırlandırılmalıdır.
- **Doğrulama Deneyi:** `e8_control_benchmark.py` C19 (`mu=0.35`, `cf=32k, cr=36k`) + `role4_autonomy_control_check.py`.

#### `[OPT-05]` `Q/R` Ağırlık Ölçeklemesi & Kontrol-Hız Değişimi (`change_weight`) Koşullandırması
- **Hedef Dosya:Satır:** `tdrive/workers/solver.py:265-282` (`ocp.cost.W`, `W_e`) ve `tdrive/src/taudrive/control/nmpc.py:32-45` (`Settings` varsayılan ağırlıkları)
- **Parametre / Formül:**
  - *Mevcut:* `change_weight` çok küçük (`0,05`, `W_u = diag(0,1, 0,1)`) iken konum ağırlığı yüksek olduğundan çözücü küçük 0,35 m yanal hatayı tek adımda kapatmak için bang-bang `steering_rate = ±0,60 rad/s` ve `jerk = ±8,0 m/s³` vuruyor!
  - *Önerilen:* Bryson kuralıyla normalize edilmiş ağırlık oranı:
    $$W_u = \text{diag}\left(\frac{w_{\dot\delta}}{\dot\delta_{\max}^2},\; \frac{w_j}{j_{\max}^2}\right), \quad w_{\text{pos}} \in [1.5, 3.0],\; w_{\psi} \in [4.0, 8.0],\; w_v \in [1.0, 2.0],\; w_{\dot\delta} \in [0.8, 2.0],\; w_j \in [0.3, 0.8]$$
    Ayrıca `W_e = 3.0 * W_x` (terminal kararlılık ağırlığı).
- **SOTA Referansı:** Bryson & Ho (1975) *Applied Optimal Control* scaling; Rawlings, Mayne & Diehl (2017) *Model Predictive Control: Theory, Computation, and Design*.
- **Mevcut Sorun Kanıtı:** Rol 4 C01 adım-0 incelemesi: `u = [(-0.6, 8.0), (-0.6, 8.0), (+0.07, 8.0), (+0.6, 8.0)]` tam bang-bang direksiyon ve jerk salınımı!
- **Adım Adım Uygulama Tarifi:** `Settings` içinde `change_weight` yerine ayrı `steering_rate_weight` (`1.2`) ve `jerk_weight` (`0.4`) tanımlayıp hem `nmpc.py:_rollout` hem `solver.py:W` içinde birebir eşleştir.
- **Beklenen Metrik Etkisi:** Direksiyon salınımı ve yanal ivme pikleri `%40–60` düşer (`G37` peak lateral accel `6,58 → <3,5 m/s²`), `C01` ilk adım `|ay|` aşımı ortadan kalkar.
- **Yan Etki Riski ve Koruma Önlemi:** Aşırı büyük `w_{\dot\delta}` keskin virajda geç tepki doğurabilir; `C02` S-viraj ve `C04` acil fren RMSE `< 0,15 m` kapısıyla doğrulanmalıdır.
- **Doğrulama Deneyi:** C01/C02/C03/C04/C19 kapalı çevrim konfor (jerk RMS, peak `|ay|`, tracking RMSE) taraması.

---

### 3. NAVSIM v1.1 & v2.1.2 Hibrit Karar Mekanizması & Veri Ölçeği

#### `[OPT-06]` NAVSIM Veri Setinin 62 Logluk Mini Sınırından `navtest` / `navtrain` + Oturum-Temiz Split + Stage-2 EPDMS'ye Genişletilmesi
- **Hedef Dosya:Satır:** `tdrive/configs/split_manifest.json`, `tdrive/experiments/g0_navsim_multi_eval.py`, `tdrive/experiments/e2_score_navsim_hetero_dual.py`
- **Parametre / Formül:**
  - *Mevcut:* Yalnızca 62 log (`test=12` log, 3 oturum sızıntılı, %80,6 düz, %48,4 `N0 >= 0,99`) ve NAVSIM v2.1.2'de yalnızca Stage-1 `PDM-S1` (`EC` yok).
  - *Önerilen:* (a) `YYYY.MM.DD.HH.MM.SS_veh-XX` düzeyinde sıfır sızıntılı grup spliti; (b) `navhard_two_stage` / `navtest` (veya en az `n >= 200` zorlu dönüş/kavşak/etkileşim senaryosu, `N0 < 0,85` alt kümesi ayrı raporlanarak); (c) NAVSIM v2.1.2 resmi 2-aşamalı pseudo-simülasyon ve `EC` (Extended Comfort, ağırlık 2) aktifleştirilmesi; (d) `N1_EgoStatusMLP` yalnızca strictly held-out test splitinde değerlendirilmelidir.
- **SOTA Referansı:** Dauner et al. (NeurIPS 2024) *NAVSIM*; Cao et al. (2025) *NAVSIM v2 EPDMS*; Agarwal et al. (NeurIPS 2021) *RLiable*.
- **Mevcut Sorun Kanıtı:** `role3.json` (6 oturum sızıntısı, 11 kare aralık) ve `role6.json` (`heldout_test12`'de `N8 == N5` 0/12 fark, 62 logda 0 Holm-anlamlı kıyaslama).
- **Adım Adım Uygulama Tarifi:**
  1. `e14_real_data_iteration.py`'deki yeni varsayılan `sess_origin` gruplamasıyla temiz `split_manifest_v2.json` üret.
  2. Zorlu alt küme (`N0_PDMS < 0,85` veya viraj/fren/etkileşim) üzerinde ayrı RLiable (IQM + %95 CI + Holm-Bonferroni) raporu ekle.
  3. `navsim_v2.1.2` ortamında Stage-2 `extended_comfort` skorlayıcısını açarak gerçek EPDMS ölç.
- **Beklenen Metrik Etkisi:** İstatistiksel güç (power) `0,15 → >0,80`; zorlu sahnelerde `N8` vs `N1/N5` farkı gerçek anlamlılık (`holm_p < 0,05`) kazanma şansı yakalar; jüri sızıntı itirazı %100 kapanır.
- **Yan Etki Riski ve Koruma Önlemi:** Daha zorlu senaryolarda ham ortalama PDMS düşebilir (0,88 → ~0,78–0,83); bu bilimsel olarak **daha dürüst ve ayrıştırıcı** bir sonuçtur.
- **Doğrulama Deneyi:** `role3_data_coord_validator.py` (`leaked_sessions_any_split == 0`) + `role6_rliable_stats_validator.py`.

#### `[OPT-07]` Heterojen Havuz (`K=12`) Risk-Tabanlı Aday Seçim Maliyet Kalibrasyonu (`N8` vs `N5` & `N1` Ayrışması)
- **Hedef Dosya:Satır:** `tdrive/experiments/e2_score_navsim_hetero_dual.py` (`score_and_select`)
- **Parametre / Formül:**
  - *Mevcut:* `Oracle_K12` (`0,9376` v1.1 / `0,9174` v2.1.2) ile `N8` (`0,8768` / `0,8782`) arasında **+6,1 / +3,9 puan** yakalanmamış potansiyel var, ancak mevcut kural-tabanlı `N8` risk seçicisi `N5_DualHeur`'den 62 sahnenin **58–59'unda birebir aynı adayı** seçiyor! Özellikle v2.1.2'de `N8`'in `3` kırmızı ışık ihlali ve `2` yol dışı (DAC) hatası `N4_ReCogDrive` havuzunda güvenli alternatif mevcutken kaçırılıyor (`role8.json`).
  - *Önerilen:* Tekil el-ayarlı eşikler yerine `calibration` spliti (8 ayrık log) üzerinde lojistik / ranking kaybıyla kalibre edilmiş **çok-faktörlü risk puanlayıcı (M10+M05+M06)**:
    $$J_{\text{sel}}(c_k) = w_{\text{dac}} \mathbb{I}_{\text{offroad}}(c_k) + w_{\text{tl}} \mathbb{I}_{\text{red\_cross}}(c_k) + w_{\text{ttc}} \exp(-\text{TTC}_k / \tau) + w_{\text{con}} \|c_k - \bar{c}_{\text{cross-model}}\|_2^2 - w_{\text{prog}} \text{prog}(c_k) + w_{\text{curv}} \kappa_{\max}^2$$
    Burada **cross-model consensus terimi** ($\|c_k - \bar{c}_{\text{cross-model}}\|_2^2$ — Flow A ile Diffusion B arası anlaşma) yalnızca bir modelin halüsinasyon ürettiği aykırı (outlier) yörüngeleri anında bastırır; `w` katsayıları **yalnızca `train/calibration` loglarında** L2-düzenli cross-validation ile öğrenilir (sıfır test sızıntısı).
- **SOTA Referansı:** Hydra-MDP (Li et al., 2024) multi-target trajectory scorer; ReCogDrive DiffGRPO + Qwen-Drive ensemble consensus.
- **Mevcut Sorun Kanıtı:** `role6.json`: `N8` vs `N5` `n_nonzero_pairs = 4/62` (v1.1) ve `3/62` (v2.1.2), `Oracle_K12` ise `+6,08` / `+3,92` puan yukarıda!
- **Adım Adım Uygulama Tarifi:**
  1. Her 12 aday için drivable-area SDF marjı, trafik ışığı durma çizgisi kesişimi, aktör minimum TTC, cross-family (QwenDrive ↔ ReCogDrive) L2 mesafesi ve kinematik jerk özelliklerini çıkar.
  2. `calibration` spliti üzerinde pairwise Bradley-Terry / ListNet sıralama kaybıyla ağırlıkları fit et; `heldout_test` üzerinde donmuş ağırlıkları ölç.
- **Beklenen Metrik Etkisi:** `N8` v1.1 PDMS `0,8768 → 0,90–0,92`; v2.1.2 `0,8782 → 0,895–0,905` (`N1` ve `N5` üzerinde anlamlı fark, kırmızı ışık + DAC hataları `5 → ≤1`).
- **Yan Etki Riski ve Koruma Önlemi:** 8 logluk kalibrasyon setinde aşırı öğrenme (overfitting) riski → L2 düzenlileştirme ($\lambda = 1,0$) ve en fazla 6 ağırlık parametresiyle sınırla.
- **Doğrulama Deneyi:** `role6_rliable_stats_validator.py` üzerinde `N8 vs N5` ve `N8 vs N1` `PoI > 0,60` ve `holm_perm_p < 0,05`.

---

### 4. CVaR-PPO Risk–Verimlilik Dengesi & Pareto Eğrisi

#### `[OPT-08]` Rockafellar-Uryasev CVaR Dual Ölçekleme Düzeltmesi + İki-Zaman-Ölçekli Güncelleme + Pareto Taraması
- **Hedef Dosya:Satır:** `tdrive/experiments/e6_real_navsim_cvar_ppo.py:362, 387-394` ve `tdrive/src/taudrive/policy/ppo_cvar.py:240-290`
- **Parametre / Formül:**
  - *Mevcut:* Epizot maliyeti `C ∈ [0, 220]` (`VaR_90 ≈ 112`) iken `eta_init = 1.5`, `lr_eta = 0.05`, `n_iters = 28`, `cost_limit_d = 2.5`, `lam ∈ [0, 2.0]`. 28 adımda `eta` yalnızca `14,1`'e ulaşabiliyor (gerçek `VaR_90`'ın 1/8'i!) — dolayısıyla `CVaR_PPO` kuyruk riski yerine bozuk kaydırılmış ortalama optimize ediyor!
  - *Önerilen (İki-Zaman-Ölçekli + Ölçek-Bağımsız CVaR-PPO):*
    1. **Maliyet Normalizasyonu:** Adım maliyetini $c_t \leftarrow c_t / C_{\text{scale}}$ (`C_scale = 20.0`) ölçekle ki epizot maliyeti $C \in [0, 10]$ bandında olsun ve $d \in \{0.5, 1.0, 2.0, 4.0\}$ fiziksel olarak anlamlı olsun.
    2. **Kapalı-Form Örneklem VaR İzleme (EMA Quantile Tracker):** Sabit küçük `lr_eta = 0.05` yerine her batch'te:
       $$\eta_{k+1} = (1 - \beta_\eta)\,\eta_k + \beta_\eta \cdot \text{Quantile}_\alpha(C_{\text{batch}}), \quad \beta_\eta \in [0.2, 0.35]$$
       ve ilk iterasyonda $\eta_0 = \text{Quantile}_\alpha(C_{\text{batch},0})$ sıcak başlatması! Böylece $\eta$ **1. iterasyondan itibaren** gerçek 90. yüzdelikte kilitlenir (Rockafellar-Uryasev iç minimizasyonu $\arg\min_\eta = \text{VaR}_\alpha$ tam sağlanır!).
    3. **Dual Çarpan ($\lambda$) Sınırı & PID-Lagrangian Sönümleme:** `lam_max = 2.0` yerine `lam_max = 10.0` + Stooke et al. (ICML 2020) *PID-Lagrangian* türev sönümlemesi ($\lambda_{k+1} = [\lambda_k + K_p (\widehat{\text{CVaR}}_\alpha - d) + K_d (\widehat{\text{CVaR}}_{\alpha,k} - \widehat{\text{CVaR}}_{\alpha,k-1})]_+$) — seed'ler arası salınımı (`±39,25` std!) bastırır.
    4. **Eğitim Bütçesi & Pareto Taraması:** `n_iters: 28 → 120`, `seeds: 3 → 5` ve $(\alpha, d) \in \{0.75, 0.90, 0.95\} \times \{0.5, 1.5, 3.0\}$ taramasıyla gerçek CVaR–İlerleme Pareto cephesi çıkarılır.
- **SOTA Referansı:** Rockafellar & Uryasev (2000); Stooke, Achiam & Abbeel (ICML 2020) *Responsive Safety in RL by PID Lagrangian Methods*; Ying et al. (ICML 2022) *CVaR-PPO*.
- **Mevcut Sorun Kanıtı:** `T08_risk.csv` ve `role6.json`: `CVaR_PPO` (`130,15 ± 39,25`, prog `%85,8`, seed0 `%66,3`!) her 3 seed'de `Lagrange_Mean`'e (`86,70`, havuzlanmış `95,36`) kaybetti.
- **Adım Adım Uygulama Tarifi:**
  1. `e6_real_navsim_cvar_ppo.py` içinde (Rol 3'te sızıntıdan temizlenen) `cand_v` ile maliyet ölçeklemesini + `eta` EMA-Quantile izleyiciyi + PID-Lagrangian `lam` güncellemesini uygula.
  2. 5 seed × 120 iterasyon + validation checkpoint seçimiyle `m11_cvar_ppo_navsim.pt` yeniden eğit ve Pareto cephesini (`G12`, `G24`, `T08`) güncelle.
- **Beklenen Metrik Etkisi:** Aynı ilerleme seviyesinde (`~%90–93`) `CVaR_PPO` `CVaR_90` kuyruk maliyetini `Lagrange_Mean`'in **`%20–35` altına** indirir (`138,7 → ~55–70`), seed standart sapması `39,25 → <12` düşer, boş CARLA yolunda yanlış fren seçimi ortadan kalkar.
- **Yan Etki Riski ve Koruma Önlemi:** Çok sert $d$ eşiği politikayı tamamen durmaya (`progress → 0%`) itebilir; Pareto taramasında minimum `%80` ilerleme kısıtı raporlanmalıdır.
- **Doğrulama Deneyi:** 5-seed held-out NAVSIM test RLiable kıyaslaması (`CVaR_PPO` vs `Lagrange_Mean` / `Fixed_Penalty` / `Mean_PPO`, `holm_p < 0,05`).

---

### 5. VLM Semantik Tahmin (M05), XAI ve Asenkron Runtime (P0–P3)

#### `[OPT-09]` M05 AutoE2E Sınıf-Dengeli Focal Loss + Öğretmen Distilasyonu (`Macro F1: 0,533 → 0,68+`) ve XAI Ölçeği (`n=30 → 150`)
- **Hedef Dosya:Satır:** `tdrive/experiments/e4_e5_real_navsim_semantics.py:110-165` (`M05` eğitim döngüsü), `tdrive/src/taudrive/semantics/compact.py` ve `tdrive/experiments/e10_real_xai_interventions.py`
- **Parametre / Formül:**
  - *Mevcut:* 6-sınıf M05 eğitiminde standart ağırlıksız `CrossEntropyLoss` kullanılıyor; %80,6 düz / %40,3 durgun dengesizliği nedeniyle nadir `VRU_HAZARD` ve `LEFT/RIGHT_CONFLICT` sınıflarında F1 çöküyor (`0 s: 0,565 → 4 s: 0,490`, ortalama `0,533`). Ayrıca `pipeline.py:511` hâlâ eğitimsiz `CompactHead` kullanıyor.
  - *Önerilen:*
    1. **Class-Balanced Focal Loss:** $\mathcal{L}_{\text{CB-Focal}} = -\frac{1 - \beta}{1 - \beta^{n_y}} (1 - p_t)^\gamma \log(p_t)$, $\beta = 0.999$, $\gamma = 2.0$.
    2. **Ufuk-İndirgenmiş Öğretmen Distilasyonu (M03 → M05):** Gerçek Qwen-Drive / InternVL-2B öğretmen olasılık dağılımlarından KL-divergence ($\tau = 2,0, \lambda_{\text{KD}} = 0,3$) ile bilgi damıtımı.
    3. **Gerçek Kamera Gömme (Frozen DINOv2 / SigLIP-tiny 2 ms) + BEV Füzyonu:** Yalnızca 14×8 kaba ızgara yerine ön kamera görsel özniteliğiyle yaya/ışık görünürlüğü ayrımı.
    4. **XAI Genişletmesi:** `e10_real_xai_interventions.py` sahne sayısını `n=30 → n=150` (tüm 12 test logundan tabakalı örnekleme + 4 müdahale ailesi: yaya silme, öncü araç kaydırma, ışık çevirme, kör nokta gizleme) çıkararak %95 CI daraltma.
- **SOTA Referansı:** Cui et al. (CVPR 2019) *Class-Balanced Loss*; Hinton et al. (2015) *Knowledge Distillation*; AutoE2E (2024).
- **Mevcut Sorun Kanıtı:** `G26.png` (`mean Macro F1 = 0,533`, 4 s ufukta `0,490`); `T12_vlm_comparison.csv` (Qwen-Drive ve InternVL-2B sızıntısız gerçek F1'i yeniden ölçülmeli); `T14_xai.csv` (yalnızca 30 sahne).
- **Adım Adım Uygulama Tarifi:**
  1. `e4_e5_real_navsim_semantics.py` kayıp fonksiyonunu `CB-Focal` ($\gamma=2.0$) + cosine LR schedule ile değiştir.
  2. `pipeline.py:511` içindeki `compact_worker`'a `m05_autoe2e_navsim.pt` checkpoint yüklemesini bağla.
  3. `e11_t12_qwendrive_vlm.py` ve `e11_t12_internvl2b.py`'yi (Rol 4'te `ego_spd < 0.8` sızıntısı kaldırılmış haliyle) yeniden koşup dürüst `T12` üret.
- **Beklenen Metrik Etkisi:** M05 6-sınıf `Macro F1`: **`0,533 → 0,66–0,72`**, nadir `VRU_HAZARD` recall `+25..+35 puan`, tek-sahne GPU gecikmesi `< 2,5 ms` korunur; XAI CI yarı-genişliği `2,2×` daralır.
- **Yan Etki Riski ve Koruma Önlemi:** Focal loss kalibrasyonu (ECE) bir miktar bozabilir → eğitim sonrası ayrık 8-log `calibration` splitinde Platt/Temperature scaling zorunlu olarak yeniden fit edilir (`ECE < 0,04` hedefi).
- **Doğrulama Deneyi:** `G09` kalibrasyon + `G26` 5-ufuk Macro F1 + `T12` sızıntısız VLM karşılaştırması.

#### `[OPT-10]` Gerçek GPU Asenkron P0–P3 Profilleyici (`time.sleep` Yerine Gerçek Çok-Süreçli / CUDA Stream VLM) & P3 Koşullu Tetikleme
- **Hedef Dosya:Satır:** `tdrive/experiments/e12_real_runtime_profiles.py:52-240` ve `tdrive/configs/profile/P1..P3.json`
- **Parametre / Formül:**
  - *Mevcut:* `e12` gerçek VLM çağırmak yerine `time.sleep(2.1535)` yapıyor, sentetik `+0.15 * age_s` maliyeti ekliyor ve P1–P3'te bile `e2e_p50 = 51,5–53,2 ms > 50 ms`!
  - *Önerilen:* İki fiziksel RTX A5000 GPU'yu (GPU 0: VLM Qwen-Drive/ReCogDrive ayrı süreçte; GPU 1: M05 Compact + M11 + kontrol döngüsü) ayırarak gerçek GPU bellek/çekirdek çekişmesi altında ölçüm yap; P3 tetikleme koşulunu sabit periyot yerine **risk + destek süresi tabanlı** yap:
    $$\text{plan\_required} = (\text{remaining\_support} < 2.0\text{ s}) \lor (\text{M06} \neq \text{SUPPORTED}) \lor (P_{\text{M05}}(\text{hazard}) > 0.35)$$
    (Rol 1'de düzeltilen `scheduler.py` P3 önbellek yeniden kullanımı artık taze planı koruyacaktır!).
- **SOTA Referansı:** DriveVLM-Dual (CoRL 2024) fast-slow asynchronous runtime; Real-Time Systems EDF/Age-of-Information scheduling.
- **Mevcut Sorun Kanıtı:** `T11_compute_cost.csv` ve `G23.png`: P1 (`89,0 ms`), P2 (`86,5 ms`), P3 (`86,2 ms`) — **hiçbiri 50 ms bütçesinin altında değil!**
- **Adım Adım Uygulama Tarifi:**
  1. `e12_real_runtime_profiles.py` içinde `time.sleep` yerine gerçek `qwen_drive_carla_worker` (GPU 0) ve `m05_head` (GPU 1) asenkron worker'larını `M16.Scheduler` ile çalıştır (en az `n = 200` döngü).
  2. `OPT-11` sonrası kritik yol `< 20 ms` olduğunda P1–P3 `e2e_p95` değerinin 50 ms bütçe çizgisinin açıkça soluna geçtiğini doğrula.
- **Beklenen Metrik Etkisi:** P2/P3 kritik yol `e2e_p50`: `51,5 ms → 14–18 ms`, `e2e_p95`: `86,2 ms → 22–28 ms` (**%0 deadline miss**); P3 VLM/planlayıcı çağrı sayısı P1'e göre `%60–75` azalır.
- **Yan Etki Riski ve Koruma Önlemi:** Yüksek hızda bayat semantik bilgisi risk yaratabilir → `max_age = 0.5 s` + `M06 STALE` koruması aktif kalır.
- **Doğrulama Deneyi:** 200-döngü gerçek çift-GPU `e12` koşumu + `G23` & `G30` yeniden çizimi.

---

### 6. Genel Sistem Performans & Verimlilik Fırsatları (20 Hz Gerçek Zamanlıya İndirme)

#### `[OPT-11]` Saf-Python M10/M13 Geometri & Çarpışma Kontrolünün NumPy Vektörizasyonu (`126,8 ms → < 22 ms`)
- **Hedef Dosya:Satır:** `tdrive/src/taudrive/planning/features.py:180-290` (`_clearance`, `_route_position`, `_kinematics`), `tdrive/src/taudrive/control/supervisor.py` (`check_reference`), `tdrive/workers/taudrive_carla_server.py:980-1255`
- **Parametre / Formül:**
  - *Mevcut:* 300-döngü soak testimizde (`role7_final.json`) `acados` yalnızca **`12,60 ms`** sürerken toplam döngü **`126,82 ms`** (`p95 = 135,51 ms`, %100 50 ms bütçe aşımı!) sürüyor. Kalan **~114 ms** saf-Python iç içe döngülerden geliyor:
    1. `M10` `_clearance()` 6 aday × 40 zaman adımı × aktörler × 4×4 SAT çokgen projeksiyonu (~35–45 ms saf Python);
    2. `M13` `check_reference()` tüm adaylar + alternatifler için tek-nokta Python `_route_road_margin` ve OBB kontrolü (~35–45 ms);
    3. `M07/M08` `_rollout_along_polyline` + `M09` 40 nokta enterpolasyon (~15–20 ms);
    4. `taudrive_carla_server.py` her adımda `m14.Controller(...)` yeniden nesne oluşturması ve JSON SHA-256 hash serileştirmesi (~10 ms).
  - *Önerilen:*
    - `M10._clearance` ve `_route_position` içine **NumPy vektörleştirilmiş SAT / 2-disk yaklaşımı** (`[K, T, M]` tek tensör işlemi, önceden AABB bounding-circle elemesi: `dist > r_ego + r_obs + clearance_cap` ise SAT atlanır → ~15× hızlanma!).
    - `M13._route_road_margin(pts)` tekil nokta yerine `[T, 2]` vektörlü segment uzaklığı hesaplasın (~20× hızlanma!).
    - `_rollout_along_polyline` NumPy vektörize edilsin ve `m14.Controller` `reset()` içinde bir kez örneklenip yeniden kullanılsın.
    - `M22` saat başlangıcı `t_solve` yerine **döngü başlangıcı `t_start`**'a bağlansın (dürüst uçtan uca 50 ms denetimi!).
- **SOTA Referansı:** Gerçek zamanlı gömülü planlama (Apollo EM Planner / Autoware Universe AABB-prefiltered vectorized footprint checking).
- **Mevcut Sorun Kanıtı:** `role7_final.json`: `p50_ms = 126,82 ms`, `acados_p50_ms = 12,60 ms`, `deadline_miss_gt50ms_pct = 100,0%`.
- **Adım Adım Uygulama Tarifi:**
  1. `cProfile` ile 50 döngü profili alıp en pahalı 5 fonksiyonu kesinleştir.
  2. `features.py` içinde AABB ön-eleme + NumPy vektörlü `_clearance_batch` ve `_route_position_batch` ekle (mevcut skaler imzayı koruyarak `test_m10.py`'yi %100 yeşil tut).
  3. `taudrive_carla_server.py` içinde `_route_road_margin` vektörizasyonu + `m14.Controller` önbellekleme + `M22` saatini `t_start`'a bağlama.
- **Beklenen Metrik Etkisi:** 300-döngü soak `p50_ms`: **`126,82 ms → 16–22 ms`**, `p95_ms`: **`135,51 ms → 24–30 ms`**, `deadline_miss_gt50ms_pct`: **`%100,0 → %0,0`**! Gerçek 20 Hz (hatta 35–40 Hz) kapalı çevrim kazanılır.
- **Yan Etki Riski ve Koruma Önlemi:** AABB ön-eleme yarıçapı yanlış hesaplanırsa çarpışma kaçabilir; muhafazakâr yarıçap `r = 0.5 * hypot(L, W) + margin` kullanılarak tam SAT ile birebir 0 hata (`max_diff < 1e-12`) birim testiyle kilitlenir.
- **Doğrulama Deneyi:** `role7_soak_stress_ood_bench.py` (300 döngü: `p95 < 35 ms`, `deadline_miss == 0%`) + `test_m10.py` + `test_m13.py`.

#### `[OPT-12]` Uzun Süreli RAM Büyümesinin Sınırlandırılması (`RingBuffer` / Disk Flush — `+8 MB / 300 döngü → ~0 MB`)
- **Hedef Dosya:Satır:** `tdrive/workers/taudrive_carla_server.py:488-505` (`dispatched_controls`, `guardian._decisions`, `writer._records`, `dlog._events`) ve `tdrive/src/taudrive/runtime/scheduler.py:210-240` (`timeline`, `dropped`, `ages`)
- **Parametre / Formül:**
  - *Mevcut:* 300 döngüde RAM `+7,98 MB` (~26,6 KB/döngü) büyüyor (`role7_final.json`). 1 saatlik (72.000 döngü) gerçek sürüşte ~1,9 GB saf Python nesnesi birikir ve GC duraksamaları (>100 ms) üretir.
  - *Önerilen:* Opsiyonel `max_in_memory_events: int = 4096` + arka plan JSONL/Parquet streaming sink (M17 `DecisionLog` ve M16 `Scheduler` için tamamlanan döngüleri akışa döküp RAM'de yalnızca son 512 döngüyü + kriptografik özet zincirini tutma).
- **SOTA Referansı:** ROS 2 MCAP / Autoware streaming telemetry ring-buffer standardı.
- **Mevcut Sorun Kanıtı:** `role7_final.json`: 300 döngüde `ram_growth_kb = 7.983,5 KB` (~26,6 KB/döngü doğrusal büyüme).
- **Adım Adım Uygulama Tarifi:** `DecisionLog`, `Guardian`, `Writer` ve `Scheduler` sınıflarına varsayılanı `None` (mevcut testlerle %100 uyumlu) olan `ring_capacity: int | None = None` parametresi ekle; canlı CARLA sunucusunda `ring_capacity = 2048` + JSONL sink aktif et.
- **Beklenen Metrik Etkisi:** 300+ döngü kararlı durumda RAM büyümesi **`+8 MB → < 0,5 MB`**, GC kuyruk gecikme sıçramaları (`max_ms`) elimine edilir.
- **Yan Etki Riski ve Koruma Önlemi:** `DecisionLog.cameras()` eski silinen kökleri isteyebilir → `_camera_roots` zaten her düğümde kök ID kümesini sakladığı için ($O(1)$) geçmiş düğümler güvenle diske aktarılabilir.
- **Doğrulama Deneyi:** 2.000-döngü soak testi (`ram_growth_kb` plato yapmalı).

---

### 7. Ek Keşfedilen Darboğaz: `C4_QwenDrive` Canlı Donma & `CasADi` C03 %0 Çözüm Oranı

#### `[OPT-13]` `C4_QwenDrive_acados_NMPC` 7,1 m Donma Kök Nedeni Çözümü & `CasADi` C03 Sıfır-Hız Başlatma Düzeltmesi
- **Hedef Dosya:Satır:** `tdrive/workers/qwen_drive_carla_worker.py` + `tdrive/experiments/carla_complete_c01_c24_and_c4.py:420-455` (`C4`) ve `tdrive/workers/solver.py:140-170` (`casadi_nmpc_backend`)
- **Parametre / Formül:**
  - *Mevcut:* (a) `C4_QwenDrive_acados_NMPC` 7/7 CARLA epizodunda toplam yalnızca **7,1 m** gidip donmuş (`RC = %0,56`, `role8.json`)! Kök neden: başlangıçta araç dururken (`v = 0`) Qwen-Drive geçmişi `hist = 0` görünce VLM "durmaya devam et" (`p_end ≈ 0,1 m`) üretiyor ve `taudrive_carla_server.py:1309` `ref_v = hypot(p_end)/(n*dt) ≈ 0,1 m/s` okuyarak aracı sonsuz sıfır-hız döngüsüne (open-loop covariate shift / inertia problem — Codevilla et al., ICCV 2019!) kilitliyor! (b) `casadi_nmpc_backend` `C03_stop_and_go`'da **45/45 (%100)** `solver_failure` veriyor çünkü başlangıç tahmini `x_guess[3, k]` sıfır hızda `atan2(vy, denom)` IPOPT bariyerini tekilleştiriyor ve `max_iter=80` yetersiz kalıyor.
  - *Önerilen:*
    - `C4` için: (1) İlk 1,0 s kalkışta (`ego_v < 1.0 m/s` ve yol açıkken) VLM prompt'una açık `"GO STRAIGHT / ACCELERATE FROM STANDSTILL"` bağlamı + minimum ilk kalkış hedef hız tabanı (`max(ref_v, 3.0 m/s)` ilk 20 adım) uygula; (2) `carla_complete_c01_c24_and_c4.py` içinde `C4`'ü diğer ajanlarla birebir aynı `280` adımda (14 s) koş.
    - `CasADi` için: `x_guess[3, k] = max(0.25, tspeed)` başlangıç tahmini, `ipopt.max_iter = 200`, `ipopt.mu_strategy = "adaptive"`, ve `S` slack için `max_slack` yumuşak üst sınırı.
- **SOTA Referansı:** Codevilla et al. (ICCV 2019) *Exploring the Limitations of Behavior Cloning for Autonomous Driving* (Inertia Problem); Wächter & Biegler (2006) *IPOPT adaptive barrier*.
- **Mevcut Sorun Kanıtı:** `role8.json`: `C4` 7/7 `freezing_standstill`, `total_km = 0.007 km`; `role4.json`: `C03_stop_and_go__Dynamic_NMPC_casadi`: `45/45 solver_failure`.
- **Adım Adım Uygulama Tarifi:**
  1. `qwen_drive_carla_worker.py` geçmiş tamponunu 20 Hz'den 10 Hz'e doğru örnekleyip `nav_command` eşlemesini (`0=STRAIGHT, 1=LEFT, 2=RIGHT`) doğrula; `taudrive_carla_server.py:1311`'de açık yolda kalkış inertia kilidini kır.
  2. `workers/solver.py:150-165` içinde CasADi başlangıç hız tahminini `max(0.25, tspeed)` ve `ipopt.mu_strategy = "adaptive"` yap.
- **Beklenen Metrik Etkisi:** `C4` rota tamamlama `%0,56 → %40–65`, mesafe `7,1 m → >300 m`; `CasADi` C03 çözüm oranı **`%0,0 → >%90`**.
- **Yan Etki Riski ve Koruma Önlemi:** Kalkış hız tabanı yalnızca `M06 == SUPPORTED` ve `min_front_dist > 12 m` ve `not ego_red_light` iken aktif olmalıdır.
- **Doğrulama Deneyi:** `role4_autonomy_control_check.py` (CasADi C03) + `carla_complete_c01_c24_and_c4.py --phase c4_live` (280 adım).

---

## Bölüm C: P0 / P1 / P2 Önceliklendirme ve Uygulama Sırası Matrisi

| Öncelik | Öneri ID | Hedef Dosya:Satır & Parametre | Mevcut Durum | Önerilen Değişiklik | Beklenen Metrik Artışı | Uygulama Zorluğu | Yan Etki Riski | Doğrulama Protokolü |
| :---: | :---: | :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **P0** | **`OPT-03`** | `workers/solver.py:288-303` (`con_h_expr`, `lh/uh`, `idxsh`, `Zl/Zu`) | OCP'de `\|ay\|` kısıtı yok → C01 %28,9, C19 %31,1 `invalid_candidate` | `\|ay\| <= 0.95*a_y,max` + L1/L2 slack (`Zl=1e3, zl=1e2`) | C01 kabul `%71 → %99+`; C19 `invalid_cand` `%31 → <5%` | Orta | Düşük (M14 `_hard` korur) | `e8_control_benchmark.py` + `role4` |
| **P0** | **`OPT-04`** | `workers/solver.py:302-310` (`regularize_method`, `LM`, `IRK`, `SQP` fallback) | C19 low-grip `%13,3–%20`, HPIPM `status 3` (`MINSTEP`) | `CONVEXIFY`, `LM=1e-2`, `IRK(2,2)`, `qp_iter=100`, `SQP` retry | C19 çözüm oranı `%20 → %85–95+`, 0 `MINSTEP` | Orta | Düşük (`+0,8 ms` CPU) | `e8` C19 (`mu=0.35`) + `role4` |
| **P0** | **`OPT-01`** | `workers/taudrive_carla_server.py:1268-1290` (`ref_scale`, histerezis) | Sabit `24m/8m` fren → %19 stall, `C8 DS=52,42 < C0/C1` | RSS/TTC bağıl hız zarfı + `2m` histerezis + occlusion creep | Stall `%21 → <4%`; `C8 DS: 52,4 → 66–72` (`>C0,C1`) | Orta | Orta (yakın mesafede M13 korur) | 46-senaryo CARLA + `role6` + `role8` |
| **P0** | **`OPT-08`** | `experiments/e6_real_navsim_cvar_ppo.py:362,387` (`eta`, `lam`, `n_iters`) | `eta≤14` (`VaR≈112`), `CVaR_PPO 138,7 > Lagrange 95,4` | Maliyet ölçekleme + EMA-Quantile `eta` + PID-Lagrange + 120 iter | `CVaR90: 138,7 → 55–70` (Lagrange'ı geçer), std `<12` | Orta | Düşük (Pareto taraması) | 5-seed NAVSIM test + `role6` RLiable |
| **P0** | **`OPT-02`** | `workers/taudrive_carla_server.py:1319` (`track_accepted_ref=True`, M11 hiza) | M11/M12/M13 geometrisi M14'te kullanılmıyor; C3/C6/C8 özdeş | Temiz M11 checkpoint + ortak özellik + `track_accepted_ref=True` | `C8` vs `C3/C6` gerçek ayrışma (`+5..+10 DS`) | Orta | Orta (M13 SDF + M14 guard) | `test_carla_server` + 46-senaryo CARLA |
| **P0** | **`OPT-11`** | `planning/features.py`, `control/supervisor.py`, `taudrive_carla_server.py` | 300-döngü soak `p50=126,8 ms` (%100 50 ms aşımı) | NumPy vektörlü AABB+SAT, vektörlü SDF, M22 `t_start` | `p50: 126,8 → 16–22 ms`; `deadline_miss: 100% → 0%` | Orta-Yüksek | Düşük (0-hata SAT birim testi) | `role7` 300-döngü soak + `test_m10/m13` |
| **P1** | **`OPT-06`** | `configs/split_manifest.json`, `g0_navsim_multi_eval.py` (v2 Stage-2) | 6 oturum sızıntısı, 62 kolay log, 0 Holm-anlamlı fark | Oturum-temiz split + `navtest`/200+ sahne + Stage-2 `EC` | Güç `0,15 → >0,80`; 0 sızıntı; resmi tam EPDMS | Yüksek | Düşük (daha dürüst skor) | `role3` (`0` sızıntı) + `role6` RLiable |
| **P1** | **`OPT-07`** | `experiments/e2_score_navsim_hetero_dual.py` (`score_and_select`) | `N8` vs `N5` yalnız 3–4/62 fark; `Oracle` `+6,1` yukarda | Kalibreli 6-özellik ranking + cross-model consensus | v1.1 `0,877 → 0,90+`; v2.1.2 `0,878 → 0,90+` | Orta | Düşük (L2 reg, cal-only fit) | `role6` (`N8 vs N5/N1` `holm_p<0,05`) |
| **P1** | **`OPT-05`** | `workers/solver.py:265`, `control/nmpc.py:32` (`W`, `W_e`, Bryson scaling) | Bang-bang `±0,6 rad/s`, `±8 m/s³`, peak `\|ay\|=6,6 m/s²` | Ayrı `w_steer_rate=1.2`, `w_jerk=0.4`, `W_e=3*W_x` | Peak `\|ay\|` ve jerk `%40–60` düşer | Düşük | Düşük (C02/C04 RMSE `<0,15 m`) | `e8_control_benchmark.py` konfor/RMSE |
| **P1** | **`OPT-10`** | `experiments/e12_real_runtime_profiles.py`, `configs/profile/P1..P3.json` | `time.sleep(2.15s)` sahte VLM; P1–P3 `p95=86–89 ms > 50 ms` | Çift-GPU gerçek asenkron VLM/M05 + risk-tetikli P3 | P2/P3 `p95: 86 → 22–28 ms` (`<50 ms`); `%60–75` az çağrı | Orta | Düşük (`max_age=0.5s` aktif) | 200-döngü çift-GPU `e12` + `G23/G30` |
| **P1** | **`OPT-13`** | `workers/qwen_drive_carla_worker.py`, `workers/solver.py:150` (`CasADi`) | `C4` 7/7 donma (`7,1 m`); `CasADi` C03 `%0` çözüm | `C4` standstill inertia kurtarma + 280 adım; `CasADi` adaptive mu | `C4 RC: 0,56% → 40–65%`; `CasADi C03: 0% → >90%` | Orta | Düşük (`M06=SUPPORTED` kapılı) | `role4` + `carla_complete --phase c4_live` |
| **P2** | **`OPT-09`** | `experiments/e4_e5_real_navsim_semantics.py`, `e10_real_xai_interventions.py` | M05 `Macro F1=0,533` (dengesiz CE); XAI yalnız `n=30` | CB-Focal Loss ($\gamma=2$) + VLM KD + Platt + XAI `n=150` | M05 `Macro F1: 0,533 → 0,66–0,72`; XAI CI `2,2×` dar | Orta | Düşük (cal-split Platt ECE`<0,04`) | `G09` + `G26` + sızıntısız `T12` + `T14` |
| **P2** | **`OPT-12`** | `trace/events.py`, `runtime/scheduler.py`, `taudrive_carla_server.py` | 300 döngüde `+8 MB` doğrusal RAM büyümesi | Opsiyonel `ring_capacity=2048` + JSONL streaming sink | Uzun koşumda RAM büyümesi `+8 MB → <0,5 MB` | Düşük | Çok düşük (varsayılan `None`) | 2.000-döngü soak bellek profili |

### Önerilen Uygulama Sırası (Bağımlılık Zinciri)
1. **Faz 1 (Kontrol & Çözücü Temeli — 1–2 gün):** `OPT-03` → `OPT-04` → `OPT-05` → `OPT-13 (CasADi)`. *Sonuç:* `acados` C01/C02/C03/C04/C19 tamamında `%85–100` çözüm, sıfır HPIPM `MINSTEP`, konforlu ivme.
2. **Faz 2 (Gerçek Zamanlı Hızlandırma — 1–2 gün):** `OPT-11` → `OPT-12` → `OPT-10`. *Sonuç:* Soak `p95 < 30 ms` (gerçek 20 Hz), P1–P3 gerçek çift-GPU asenkron profillemesi 50 ms bütçe altında.
3. **Faz 3 (Temiz Veri, CVaR-PPO & Semantik — 2–3 gün):** `OPT-06` → `OPT-08` → `OPT-09` → `OPT-07`. *Sonuç:* Sıfır oturum sızıntılı split, Lagrange'ı yenen temiz `m11_cvar_ppo_navsim.pt`, `M05 F1 > 0,66`, NAVSIM v1.1/v2.1.2 `N8` anlamlı üstünlüğü.
4. **Faz 4 (Canlı CARLA Birleşimi & Final Kampanya — 2 gün):** `OPT-01` → `OPT-02` → `OPT-13 (C4)` → tüm 5+1 yöntemle adil 280-adım CARLA yeniden koşumu + `G01–G45` Master Atlas güncellemesi.
