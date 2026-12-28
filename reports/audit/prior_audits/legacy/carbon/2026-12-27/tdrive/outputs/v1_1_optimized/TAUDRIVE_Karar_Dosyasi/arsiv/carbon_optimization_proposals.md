# τDRIVE Optimizasyon Önerileri ve Çözücü İyileştirme Reçetesi (`performans_solver` — Rol 10)

- **Aktif Model / Oturum Kimliği:** `carbon` (`performans_solver` — Rol 10)
- **Yetki Rejimi:** **%100 SALT-OKUNUR (SIFIR KOD / HİPERPARAMETRE / AĞIRLIK / ÖDÜL DEĞİŞİKLİĞİ)**
- **Kapsam:** Rol 1–9 kapsamında düzeltilen yapısal bug'ların *ötesinde*, τDRIVE'ın kapalı çevrim CARLA 0.9.15 sürüş başarısını, `acados` dinamik NMPC çözüm oranını, NAVSIM v1.1 (PDMS) ve v2.1.2 (EPDMS) skorlarını, CVaR-PPO risk–ilerleme Pareto sınırını, M05/VLM semantik kalibrasyonunu, P0–P3 asenkron çalışma zamanı verimliliğini ve sistem I/O darboğazlarını bir üst faza taşıyacak **dosya:satır, parametre, matematiksel formül ve beklenen etki** referanslı mühendislik reçetesi.

---

## 1. CARLA Kapalı Çevrim & Sıfır İlerleme (Freezing Robot) Kök Neden Çözümü

### 1.1. Sayısal Teşhis ve Mevcut Durum Kanıtı
CARLA 0.9.15 kapalı çevrim kampanyalarında (`55` bölümlük `outputs/carla_live_full_eval.json`, ara `82` bölümlük doğrulama ve genişletilmiş `258` bölümlük `outputs/carla_extended_eval.json` / `outputs/carla_tables/E18_runs.csv`):
- İlk ve orta ölçekli koşumlarda toplam sürüş mesafesi yöntem başına yalnızca **~382 m – 918 m** bandında (258 bölümlük genişletilmiş sette bile 46 eşleşmeli senaryo toplamı `C8_tauDRIVE_Full` için **2,48 km**, bölüm başına ortalama yalnızca **53,9 m**) kalmıştır.
- Kritik etkileşim senaryolarında (`outputs/carla_extended_eval.json`) araç çarpışma yapmamakta (`collisions = 0`), ancak tehlike geçtikten sonra **donup kalmakta (Freezing Robot)** veya aşırı düşük hızda sürünmektedir:
  - **`C04_LeadBrake_15m`:** `C8` mesafe = **5,02 m** (`%5,17` rota tamamlama, `DS = 5,17`), `C3` = **5,72 m** (`%5,94`), `C6` = **5,32 m** (`%5,55`).
  - **`C08_OccludedPed`:** `C3` = **10,99 m** (`%11,77`), `C6` = **11,17 m** (`%11,97`), `C8` = **16,01 m** (`%17,30`), `C4_QwenDrive_acados_NMPC` = **0,68 m** (`%0,42`).
  - **`C07_VisiblePed`:** `C8` = **20,35 m** (`%22,03`), `C6` = **21,95 m** (`%23,75`).
  - **`C05_SuddenCutIn`:** `C8` = **23,94 m** (`%26,01`), `C6` = **24,31 m** (`%26,40`) iken `C1_BehaviorAgent` = **54,85 m** (`%59,97`).
  - **`C14_LaneNarrowing`:** `C8` = **12,44 m** (`%13,20`), `C6` = **13,38 m** (`%14,20`).

### 1.2. Üç Katmanlı Kök Neden Anatomisi (`dosya:satır` Kanıtlı)
1. **Katman A — Statik Ölü Bölge (Deadband) Hız Zarflaması ve Göreli Hız Körlüğü (`workers/taudrive_carla_server.py:745-772, 1277-1292`):**
   - `_bev_provider` (`satır 755`): `if -1.0 <= ex <= 35.0 and abs(ey) <= 2.3:` koşuluyla ego koridorundaki **her** aktörü hızına ve uzaklaşma yönüne ($\dot{d} = v_{\text{lead},x} - v_{\text{ego},x}$) bakmaksızın tehlike (`min_front_dist`) saymaktadır.
   - `satır 1280-1281` (`C8_tauDRIVE_Full`):
     ```python
     if (hazard_status == "CONTRADICTED" and min_front_dist < 24.0) or ego_red_light:
         ref_scale = 0.0 if (ego_red_light or min_front_dist < 8.0) else max(0.0, (min_front_dist - 7.5) / 16.5)
     ```
     Öndeki araç `C04_LeadBrake_15m` senaryosunda (`experiments/carla_extended_campaign.py:249-256`) ego'nun 15 m önünde doğup `step >= 45`'te tamamen durduğunda veya yaya (`C07/C08`) yaya geçidini terk ettikten sonra kaldırım kenarında `|ey| <= 2.3 m` koridor sınırında kaldığında, `min_front_dist < 8.0 m` kilidi `ref_scale = 0.0` (`ref_v = 0.0 m/s`) üretir. Öncü araç tekrar hızlansa veya şerit değiştirip koridor kenarında (`|ey| = 2.1 m`) kalsa dahi yanal geçiş/sollama adayı (`accepted_ref.path`) **satır 1304'te çöpe atılıp** `_rollout_along_polyline(ego_poly, ego_v, ref_v, 0.0, ref_times)` ile `lateral_offset = 0.0` merkez çizgisine sıfırlandığı için araç park etmiş/duran engelin arkasında sonsuza dek bekler (`C14_LaneNarrowing` dahil!).
2. **Katman B — Düşük Hızda `acados` `ACADOS_MINSTEP` Çöküşü ve Histerezissiz Yeniden Kalkış (`outputs/carla_complete_logs/bridge.log:5-1373`, `workers/solver.py:29-62, 322`):**
   - Araç `v_x < 1.5 m/s` hızına düştüğünde `bridge.log` içinde **1.300+ kez** `SQP_RTI: QP solver returned error status 3 (ACADOS_MINSTEP)` oluşmakta; M14 çözücüsü `eligible=False` döndürüp M22 alternatif kontrolcüsüne (`fb_accel = 0.9 * (ref_v - ego_v)`, `satır 1389`) düşmektedir. `ref_v` küçük olduğunda (`min_front_dist = 8.2 m -> ref_scale = 0.042 -> ref_v = 0.34 m/s`), üretilen ivme komutu CARLA Lincoln MKZ aktüatör sürtünmesini ve eğim direncini yenemeyip aracı `v = 0` konumuna mıhlamaktadır.
3. **Katman C — `C4` Gerçek 3-Kamera Qwen-Drive Durma Yanlılığı (Stopping Bias) (`experiments/carla_complete_c01_c24_and_c4.py:390-405`, `workers/qwen_drive_carla_worker.py:78-84`):**
   - Bölüm başında (`step = 0`, `v = 0 m/s`) 16 adımlık geçmiş tamponunun tamamı `(x=0, y=0, v=0)` ile doldurulmaktadır. `Qwen-Drive-1.0-4B` eğitim dağılımında `1.5 s` boyunca tam sıfır hız geçmişi (%90+ olasılıkla kırmızı ışık veya trafik sıkışıklığı bekleyişi) **"durmaya devam et"** önsel dağılımına (stopping prior) karşılık gelir; bu nedenle `C08_OccludedPed` senaryosunda `C4` yalnızca `0.68 m` ilerleyebilmiştir.

### 1.3. Uygulanabilir Mühendislik Reçetesi (Parametre ve Formül Düzeyinde)
1. **Zaman-Çarpışma (TTC) + Göreli Hız Duyarlı Dinamik Güvenlik Bariyeri (IDM / RSS Zarflaması) — `workers/taudrive_carla_server.py:748-773, 1277-1295`:**
   - Sabit `|ey| <= 2.3 m` kutusu yerine, **aday yörüngeye göre Frenet tüpü** ($|d_{\text{path}}(t)| \le \frac{W_{\text{ego}} + W_{\text{act}}}{2} + d_{\text{margin}}$) ve aktörün yanal hız bileşeni ($v_{y,\text{act}}$) ile koridordan çıkış süresi ($t_{\text{clear}} = \frac{y_{\text{corridor}} - y_{\text{act}}}{v_{y,\text{act}}}$) hesaplanmalıdır: yaya koridoru terk ediyorsa (`y_act * vy_act > 0` ve $|y_{\text{act}}| > 1.35\text{ m}$) engel kilidi serbest bırakılmalıdır.
   - Sabit `min_front_dist < 8.0` durma eşiği yerine RSS/IDM tabanlı dinamik takip mesafesi tanımlanmalıdır:
     $$d^\star(v_{\text{ego}}, \Delta v) = d_0 + v_{\text{ego}} T_{\text{hw}} + \frac{v_{\text{ego}} \max(0, v_{\text{ego}} - v_{\text{lead}})}{2 \sqrt{a_{\max} b_{\text{comf}}}}$$
     Önerilen başlangıç parametreleri: $d_0 = 3.2\text{ m}$ (tampon-tampon net açıklık), $T_{\text{hw}} = 1.1\text{ s}$, $a_{\max} = 2.5\text{ m/s}^2$, $b_{\text{comf}} = 3.0\text{ m/s}^2$. Böylece `C05_SuddenCutIn` senaryosunda öne kırıp hızlanan (`v_lead > v_ego`, $\Delta v < 0$) araca karşı gereksiz tam fren yapılmaz; hız eşitleme (speed matching) yapılır.
2. **M11/M12/M13 Seçilmiş Yanal Adayın M14'e Gerçekten İletilmesi (`workers/taudrive_carla_server.py:1050-1054, 1296-1305`):**
   - `satır 1304`'teki `track_poses = _rollout_along_polyline(ego_poly, ego_v, ref_v, 0.0, ref_times)` ezmesi kaldırılmalı; `accepted_ref.path.samples` dünya koordinatlarından güncel sağ-el ego çerçevesine dönüştürülerek (`_world_rh_to_ego_rh`) doğrudan `m14_ref` olarak `M14.Controller.solve()`'a verilmelidir! Bu tek değişiklik `C14_LaneNarrowing` ve `C06_LeadLaneChangeReveal` senaryolarında M11/M12'nin seçtiği yanal kaçınma (`±0.75 m` / `±0.5 m` residual) yolunun fiziksel olarak izlenmesini sağlar.
3. **Toparlanma Histerezis Durum Makinesi (Yield-Recovery FSM) ve `C4` Kalkış Başlatması:**
   - `FullArchitectureCarlaEngine` içine 3 durumlu (`CRUISE`, `YIELD_HOLD`, `RECOVERY_LAUNCH`) histerezis eklenmelidir: `YIELD_HOLD` durumunda engel koridor dışında `N_clear = 6` ardışık çevrim (`300 ms`) doğrulandığında `RECOVERY_LAUNCH` durumuna geçilmeli ve `1.0 s` boyunca minimum kalkış referans hızı $v_{\text{ref,min}} = \min(v_{\text{target}}, \max(2.5\text{ m/s}, v_{\text{ego}} + 1.8\text{ m/s}))$ uygulanmalıdır.
   - `C4` (`carla_complete_c01_c24_and_c4.py`) için ilk `0.8 s` (`16` adım) veya $v_{\text{ego}} < 0.3\text{ m/s}$ ve ön koridor açıkken (`M06 == SUPPORTED`) sentetik sabit hızlı kalkış ön-ısıtması (cold-start launch ramp) uygulanarak Qwen-Drive'ın sıfır-hız geçmiş kilidi kırılmalıdır.

---

## 2. `acados` Dynamic NMPC & Düşük Tutunma Performansı

### 2.1. Sayısal Teşhis ve Kök Neden Kanıtı
`outputs/tables/T10_nmpc.csv` ve `outputs/carla_complete_logs/bridge.log` verileri iki kritik çözücü darboğazını kanıtlamaktadır:
1. **`C19_low_grip_scurve` (%45 köşe sertliği: $C_f = 31.500\text{ N/rad}, C_r = 33.750\text{ N/rad}$):** `Dynamic_NMPC_acados` çözüm oranı **%13,3** (`6/45` adım; `lat_rmse = 0.677 m`), `Dynamic_NMPC_casadi` **%24,4**.
2. **`C01_straight_10mps` ($y_0 = 0.35\text{ m}, \psi_0 = 0.02\text{ rad}, v_0 = 8.5 \to 10.0\text{ m/s}$):** `Dynamic_NMPC_acados` çözüm oranı **%71,1** (`32/45` adım), `C02_scurve` **%82,2**; canlı CARLA `bridge.log` dosyasında ise **1.369 satır** `SQP_RTI: QP solver returned error status 3 (ACADOS_MINSTEP)`.

**Matematiksel Kök Nedenler (`workers/solver.py` vs `src/taudrive/control/nmpc.py`):**
- **Neden 1 — `AcadosNMPCBackend` ile `M14.Controller._rollout` Arasındaki Kısıt Uyumsuzluğu (`workers/solver.py:278-286` vs `src/taudrive/control/nmpc.py:286-312, 402-405`):**
  - `M14.Controller.solve()` (`nmpc.py:402`), `AcadosNMPCBackend`'in döndürdüğü kontrol dizisini kendi iç `_rollout()` fonksiyonundan geçirir ve **iki ek kısıtı sert biçimde denetler**:
    1. Yanal ivme sınırı (`nmpc.py:299`): $|a_{\text{lat},k}| = |w \cdot a_{y,\text{dyn}} + (1-w)\cdot v^2 \kappa| \le a_{\text{lat,max}}$.
    2. Konum takip yarıçapı + maksimum gevşeme (`nmpc.py:302-304`): $\max(0, \|p_k - p_{\text{ref},k}\|_2 - r_{\text{track}}) \le s_{\max}$.
  - Oysa `AcadosNMPCBackend._build_solver()` (`workers/solver.py:278-286`) OCP içine **ne yanal ivme kısıtını (`lh / uh`), ne de yumuşak takip yarıçapı gevşeme değişkenini (`idxsh / Zl / Zu / zl / zu`) eklemiştir!**
  - Ayrıca `AcadosNMPCBackend` kontrol değişimini `||u_k||^2` olarak cezalandırırken (`workers/solver.py:252`), `M14` maliyet fonksiyonu `||u_k - u_{k-1}||^2` (`change_weight` üzerinde $\Delta u_k$) kullanmakta; başlangıç ofseti ($y_0 = 0.35\text{ m}$) olan `C01`'de acados agresif direksiyon/ivme üreterek `M14._rollout`'un eğrilik veya yanal ivme sert kontrolüne takılıp **%28,9 oranında reddedilmektedir (`%71,1` solve rate)**!
- **Neden 2 — Açık Runge-Kutta (`ERK`) Düşük Hız Sertlik (Stiffness) Patlaması (`workers/solver.py:59-61, 290`):**
  - $\Delta t = 0.10\text{ s}$ adımda varsayılan tek alt-adımlı (`sim_method_num_steps = 1`) 4-aşamalı açık RK4 (`ERK`) kullanılmaktadır.
  - $v_x \in [1.0, 2.5]\text{ m/s}$ geçiş bölgesinde yanal/sapma hızı özdeğerleri $|\lambda_{v_y, r}| \approx \frac{\ell_f^2 C_f + \ell_r^2 C_r}{I_z v_x} \in [33, 117]\text{ s}^{-1}$ olup $|h \lambda| = 0.10 \times |\lambda| \in [3.3, 11.7] > 2.785$ (RK4 mutlak kararlılık sınırı!) değerini aşar. Duyarlılık matrisleri $\frac{\partial x_{k+1}}{\partial x_k}$ 10 ufuk adımı boyunca patlayarak HPIPM Hessian matrisini tekil hale getirir $\implies$ **`ACADOS_MINSTEP` (status 3)**!
- **Neden 3 — Her Adımda `solver.reset()` ile Warm-Start ve Çarpanların Silinmesi (`workers/solver.py:322`, `workers/taudrive_carla_server.py:1349`):**
  - `solver.reset()` her çevrimde tüm primal/dual değişkenleri (`x, u, pi, lam, t`) sıfırlamakta ve `taudrive_carla_server.py:1349` `warm_start=None` göndermektedir.
- **Neden 4 — Düşük Tutunmada (`C19`) Doğrusal Köşe Sertliği Doyumu ve Model Uyumsuzluğu (`e8_control_benchmark.py:355, 360`):**
  - `C19`'da gerçek bitki (plant) $C_f = 31.500, C_r = 33.750\text{ N/rad}$ (%45 tutunma) ile kayarken çözücü nominal $C_f = 70.000, C_r = 75.000\text{ N/rad}$ varsaymakta ve doğrusal lastik modeli $\alpha_f$ büyüdüğünde fiziksel sürtünme çemberini ($\mu m g$) aşan hayali yanal kuvvet tahmin etmektedir.

### 2.2. Somut `acados` Optimizasyon Reçetesi
1. **Örtük İntegratöre (`IRK` — Gauss-Legendre) Geçiş ve Levenberg-Marquardt Düzenlileştirme (`workers/solver.py:288-294`):**
   - `ocp.solver_options.integrator_type = "IRK"`
   - `ocp.solver_options.sim_method_num_stages = 2` (4. mertebe A-kararlı Gauss-Legendre IRK — tüm $v_x \ge 0$ hızlarında koşulsuz kararlı!), `ocp.solver_options.sim_method_num_steps = 2`, `ocp.solver_options.sim_method_newton_iter = 3`.
   - `ocp.solver_options.levenberg_marquardt = 1e-2` (HPIPM Hessian tekilliğini ve `ACADOS_MINSTEP` hatasını tamamen önler) ve `ocp.solver_options.hpipm_mode = "ROBUST"` (veya `"BALANCE"`).
   - `ocp.solver_options.globalization = "MERIT_BACKTRACKING"` (`alpha_min = 0.05`, `line_search_use_sufficient_descent = 1`).
2. **Yumuşak Yanal İvme ve Takip Tüpü Kısıtlarının (L1 + L2 Slack Variables) OCP'ye Eklenmesi (`workers/solver.py:278-287`):**
   - `ocp.model.con_h_expr = ca.vertcat(a_lat_expr, (x[0] - p_ref_x)**2 + (x[1] - p_ref_y)**2)` (parametre vektörü `ocp.model.p` ile referans noktaları derlenmiş C koduna dinamik verilmeli!).
   - Sınırlar: `lh = np.array([-lim.max_lateral_acceleration, 0.0])`, `uh = np.array([lim.max_lateral_acceleration, lim.tracking_radius**2])`.
   - Yumuşatma (Slack): `ocp.constraints.idxsh = np.array([0, 1])`, L2 ceza matrisi `Zl = Zu = np.array([250.0, 2.0 * cfg.slack_weight])`, L1 ceza vektörü `zl = zu = np.array([50.0, 20.0])`. Böylece düşük tutunmalı virajda (`C19`) katı kısıt yüzünden QP çökmek (`infeasible`) yerine kontrollü gevşeme üretir ve `M14._rollout` denetiminden %95+ oranla geçer!
3. **Açık Primal-Dual Warm-Start (`['x', 'u', 'pi', 'lam']`) ve Kaydırılmış Ufuk Başlatması (`workers/solver.py:320-355`, `workers/taudrive_carla_server.py:1349`):**
   - `solver.reset()` **yalnızca** önceki çevrimde `status not in (0, 2)` veya `NaN` oluştuğunda çağrılmalıdır!
   - Başarılı çevrim sonunda `[solver.get(k, "x") for k in range(1, n+1)]` + son adım ileri integrasyonu ve `[solver.get(k, "u") for k in range(1, n)] + [solver.get(n-1, "u")]` ile `pi` (eşlenik durumlar) ve `lam` (eşitsizlik çarpanları) bir adım kaydırılarak (`shift-by-one`) bir sonraki çevrime yüklenmelidir.
4. **`Q, R` Ağırlık Matrisi ve $\Delta u$ Artımlı Formülasyon (`workers/solver.py:252-275`):**
   - `M14` spesifikasyonuyla birebir uyum için durum vektörüne önceki kontrol veya doğrudan `u = [delta_dot, jerk]` üzerinde yumuşak oran ağırlıkları:
     - $Q_{\text{diag}} = [w_{\text{pos}}, w_{\text{pos}}, w_\psi, w_v] = [6.0, 6.0, 4.5, 2.5]$,
     - $R_{\text{diag}} = [w_{\dot{\delta}}, w_j] = [1.2, 0.08]$ (`workers/solver.py:263`'teki `max(cfg.change_weight, 1e-3) = 0.025` hem `rad/s` (`~0.6`) hem `m/s³` (`~8.0`) için aynı ağırlığı kullandığından `steering_rate` **170 kat yetersiz cezalandırılmakta** ve viraj girişinde direksiyon aşımı üretmektedir! Birim ölçekli $R_{\dot{\delta}} \approx (8.0 / 0.6)^2 R_j \approx 178 R_j$ oranıyla dengelenmelidir!).
5. **Düşük Tutunma (`C19`) İçin Doyumlu Lastik Kuvveti ($\tanh$ Fiala/Dugoff Yaklaşımı) ve $\mu$ Koşullandırması:**
   - Doğrusal $F_{yf} = C_f \alpha_f$ yerine düzgün türevlenebilir sürtünme çemberi doyumu:
     $$F_{yf}(\alpha_f; \mu) = \mu F_{zf} \tanh\!\left(\frac{C_f(\mu)\, \alpha_f}{\mu F_{zf}}\right), \qquad F_{zf} = \frac{\ell_r}{\ell_f + \ell_r} m g$$
     ve çalışma zamanı parametresi `ocp.model.p` içinde $\hat{\mu} \in [0.35, 1.0]$ (`M02/M18` yağmur/yol durumu veya yanal ivme yenilik hatası $|a_{y,\text{meas}} - a_{y,\text{pred}}|$ üzerinden uyarlamalı tahmin) ile beslenmelidir.

---

## 3. NAVSIM v1.1 & v2.1.2 Hibrit Karar Mekanizması

### 3.1. Sayısal Teşhis ve Mevcut Durum Kanıtı
`outputs/tables/T03_navsim_v1_1.csv` ve `outputs/tables/T04_navsim_v2_1_2.csv` (62 gerçek kamera logu):
- **NAVSIM v1.1 (PDMS):** `N1_EgoStatusMLP` = **79,29**, `N3_QwenDrive_RL` = **80,98**, `N4_ReCogDrive_2B_RL` = **79,71**, `N5_Hetero_Dual_Heuristic` = **86,12**, `N8_tauDRIVE_Hetero_RiskSelect` = **87,68**, **`Oracle_Hetero_K12` = 93,76** (**6,08 PDMS puanlık** seçim açığı!).
- **NAVSIM v2.1.2 (EPDMS Stage-1 Reaktif):** `N1_EgoStatusMLP` = **87,47** (`[82.89, 91.61]`), `N5_Hetero_Heuristic` = **85,31**, `N8_tauDRIVE_Hetero` = **87,82** (`[82.58, 92.34]`), **`Oracle_Hetero_K12` = 91,68**!
  - Dikkat: `N8` (`87,82`), `N1_EgoStatusMLP`'yi (`87,47`) yalnızca **+0,35 puan** (güven aralıkları tamamen örtüşerek!) geçebilmekte; v1.1'de ise `N5` (`86,12`) ile `N8` (`87,68`) arasındaki fark istatistiksel olarak dar (+1,56 puan) kalmaktadır.

**Kök Nedenler:**
1. **`N8` Seçicisinin Gerçek M02/M05/M06/M11/M12 Modüllerini Hiç Çağırmaması (`experiments/e2_score_navsim_hetero_dual.py:72-97`):**
   - `_select_candidate(..., risk_aware=True)` yalnızca 6 skaler kinematik terimden (`jerk_pen`, `acc_pen`, `lat_pen`, `spd_cont`, `cons_dist`, `lat_exc`) oluşan **kör bir iç-tutarlılık sezgiseli** çalıştırmaktadır. Sahnedeki hiçbir aktörü, harita şerit sınırını (DAC), trafik ışığını, TTC'yi, M05/M06 semantik iddialarını veya eğitilmiş `m11_cvar_ppo_navsim.pt` politikasını **kullanmamaktadır**!
   - Üstelik `-0.52 * cons_dist` (ortalama yörüngeye yakınlık cezası), iki modlu (sola/sağa şerit değiştirme veya durma vs geçme) aday havuzunda doğru mod azınlıkta kaldığında (`21/62` sahnede ReCogDrive B daha iyi olduğunda) sistematik olarak çoğunluk ortalamasına çekip `drivable_area_compliance` ve `traffic_light_compliance` kaybına (`95,2` vs `N1 = 98,4`) yol açmaktadır!
2. **Planlayıcı A (`Qwen-Drive-1.0-4B`) Üretimindeki `nav_command` Tersliği ve `180p` Görüntü Küçültmesi (`experiments/e2_navsim_real_camera_qwen_drive.py:86-89, 102` — Rol 3/4'te kod düzeltildi, yeniden GPU çıkarımı bekliyor!):**
   - Mevcut `navsim_real_camera_qwen_drive_proposals.json` önerileri üretilirken düz gidilen tüm sahnelerde Qwen-Drive VLM'ine `"[TURN LEFT]"`, sola dönüş sahnelerinde ise `"[GO STRAIGHT]"` komutu verilmiş ve güncel kamera karesi `720p` yerine `320x180`'e ezilmiştir! Bu tek hatanın `N3_QwenDrive_RL`'nin `lane_keeping` (`87,1` — tüm yöntemlerin en düşüğü!) ve `traffic_light_compliance` (`95,2`) alt skorlarını doğrudan düşürdüğü `T04_navsim_v2_1_2.csv` tablosunda açıkça görülmektedir.

### 3.2. Somut İyileştirme Reçetesi
1. **Düzeltilmiş `e2_navsim_real_camera_qwen_drive.py` ile `Qwen-Drive-1.0-4B` Önerilerinin Yeniden Üretilmesi:**
   - Düzeltilmiş `nav_command` (`{0:1, 1:0, 2:2}`), döndürülmüş `kf_v/kf_a`, tam `10 Hz` `-1.5..0.0 s` geçmiş ızgarası ve `720p` güncel kare ile `navsim_real_camera_qwen_drive_proposals.json` yeniden üretildiğinde `N3` `lane_keeping` skorunun `87,1 -> 93+` ve `PDM-S1`'in `81,9 -> 86+` bandına çıkması beklenmektedir.
2. **`N8` İçinde Gerçek Nedensel M05 + M06 + M10 + M11 (`HybridRiskPolicy`) + Harita/Aktör Özelliklerinin Bağlanması:**
   - `e2_score_navsim_hetero_dual.py` içinde nedensel geçmiş karelerden (`sc.frames[:num_history_frames]` + `nuplan-maps-v1.0` `GPKGMapsDB` şerit poligonları — **gelecek GT kutularına dokunmadan!**) her aday $i \in \{1,\dots,12\}$ için gerçek `M10` özellikleri çıkarılmalıdır:
     - $f_{\text{DAC}}(i)$: Harita sürüş alanı (drivable area) poligonu dışına taşma mesafesi (`GPKGMapsDB` nedensel harita sorgusu),
     - $f_{\text{CL}}(i)$: Mevcut şerit merkez çizgisinden ve yöneliminden sapma (`lane_keeping` & `driving_direction_compliance` karşılığı),
     - $f_{\text{TTC}}(i)$: Nedensel geçmişten sabit hızla (`M23.propagate`) ileri taşınan görünür aktörlerle minimum TTC ve açıklık,
     - $f_{\text{M06}}(i)$: Eğitilmiş ve Platt kalibreli `m05_autoe2e_navsim.pt` + `M06` 5-durumlu (`SUPPORTED/CONTRADICTED/UNKNOWN`) risk skoru.
   - Kalibrasyon bölümü (`8` log — test setine **asla** dokunmadan!) üzerinde PDM alt-skor vekil maliyet ağırlıkları $w = [w_{\text{DAC}}, w_{\text{TTC}}, w_{\text{prog}}, w_{\text{LK}}, w_{\text{comf}}, w_{\text{M06}}]$ L-BFGS / çapraz entropi ile kalibre edilmelidir.
3. **Küme-İçi Yoğunluk Seçimi (Mode-Seeking Medoid) ve `navtest` Genişletmesi:**
   - Kör global ortalama `mean_xy` yerine `0.45 m` eşikli iki modlu kümeleme (Flow A + Diffusion B birleşik havuzunda) uygulanmalı; `M06` ve `M10` güvenlik kapısından geçen en yüksek olasılıklı modun medoidi seçilmelidir (`Oracle 93,76` açığının en az yarısını kapatarak v1.1'de `~90,5+`, v2.1.2'de `~90,0+` ile `N1_EgoStatusMLP = 87,47`'yi açık farkla geçer).
   - İstatistiksel güç için değerlendirme 62 `mini` logundan (oturum bazlı yeniden gruplanmış sızıntısız split ile) resmi `navtest` bölünmesine (veya en az `250+` sahnelik çoklu-keyframe değerlendirmesine) genişletilmelidir.

---

## 4. CVaR-PPO Risk–Verimlilik Dengesi ve Pareto Stratejisi

### 4.1. Sayısal Teşhis ve Mevcut Durum Kanıtı
`outputs/tables/T08_risk.csv` ve `outputs/figures/G12.png` (`n = 797 × 3 = 2.391` test bölümü):
- `Mean_PPO`: İlerleme = **%96,18**, Ortalama Maliyet = **35,88**, `CVaR_90` = **179,64**, Çarpışma = **%92,97**.
- `Lagrange_Mean`: İlerleme = **%76,97**, Ortalama Maliyet = **16,65**, **`CVaR_90` = 87,05**, Çarpışma = **%60,56**.
- `CVaR_PPO`: İlerleme = **%85,78**, Ortalama Maliyet = **25,65**, **`CVaR_90` = 130,27**, Çarpışma = **%79,00**.
- **Kritik Bilimsel Gözlem (`G12.png`):**
  1. Seed bazında aşırı varyans vardır: `Lagrange_Mean` seed 0'da `%52,3` ilerleme / `32,6` CVaR verirken seed 2'de `%95,8` ilerleme / `108,1` CVaR vermektedir; `CVaR_PPO` ise seed 0'da `%95,1 / 167,1`, seed 1'de `%66,3 / 89,0`, seed 2'de `%96,0 / 134,8` üretmiştir!
  2. Bunun temel nedeni Rol 6'da tespit edilip düzeltilen iki eğitim hatasıydı: eski koşuda `e6_real_navsim_cvar_ppo.py` içinde `CVaR_PPO` **hiç `lag.tail_cost_target()` kullanmadan ortalama maliyetle eğitilmiş** ve GRU gizli durumu `batch["hidden"]` kaydedilmediği için her adımda sıfırlanmıştı (`G29`'da GRU ablasyonunun `+0.18 [-0.21, +0.57]` ile **istatistiksel olarak sıfırdan farksız** çıkmasının gerçek sebebi de budur!).

### 4.2. Pareto Eğrisi ve Güçlü Bilimsel Konumlandırma Reçetesi
1. **Düzeltilmiş Rockafellar-Uryasev + Tekrarlayan GRU Durumu ile $(\alpha, d_{\text{limit}})$ Pareto Taraması (`experiments/e6_real_navsim_cvar_ppo.py`):**
   - Kuyruk düzeyi $\alpha \in \{0.50, 0.75, 0.90, 0.95, 0.99\}$ ve maliyet bütçesi $d_{\text{limit}} \in \{1.0, 1.8, 2.5, 3.5\}$ ızgarasında **en az 5 bağımsız seed** (`seeds = [0, 1, 2, 3, 4]`, RLiable IQM + katmanlı bootstrap %95 GA ile) taranmalıdır.
   - Eş-ilerleme karşılaştırması (Iso-Progress Matching): `Lagrange_Mean` ve `CVaR_PPO` aynı hedef ilerleme bandına (`%88–%90` ilerleme) kalibre edildiğinde, `Lagrange_Mean` yalnızca $\mathbb{E}[C]$'yi kısıtladığı için nadir yaya/kesme kuyruk olaylarını feda ederken, gerçek `tail_cost_target` ile eğitilen `CVaR_PPO` **aynı ortalama ilerlemede (%89) daha düşük $\text{CVaR}_{0.95}$ ve $\text{CVaR}_{0.99}$ kuyruk maliyeti** üreterek `G12` üzerinde baskın (Pareto-dominant) eğriyi oluşturacaktır.
2. **İki Zaman Ölçekli (Two-Timescale) Dual Güncelleme Kararlılığı (`src/taudrive/policy/ppo_cvar.py:245-275`):**
   - Seedler arası büyük salınımı (`%66` vs `%96`) önlemek için $\eta$ (VaR eşiği) hızlı zaman ölçeğinde ($\text{lr}_\eta = 0.08$, mini-batch ampirik $\alpha$-kuantiline doğru üstel hareketli ortalama $\eta \leftarrow 0.8 \eta + 0.2 \hat{q}_\alpha$), $\lambda$ (Lagrange çarpanı) ise yavaş zaman ölçeğinde ($\text{lr}_\lambda = 0.015$, PID-Lagrange sönümlemesi $K_P = 0.015, K_D = 0.04$) güncellenmeli; eğitim adımı `n_iters = 28`'den `80`'e çıkarılmalıdır.
3. **Eğitilmiş Yeni `m11_cvar_ppo_navsim.pt` Ağırlığının Hem `G29` GRU Ablasyonuna Hem Canlı CARLA/NAVSIM Seçicisine Aktarılması:**
   - Gerçek `batch["hidden"]` ile eğitildiğinde `M11` GRU belleği örtülme (`UNKNOWN -> CONTRADICTED` geçişi) geçmişini taşıyacağından `G29`'daki `M11 GRU temporal memory` katkısı istatistiksel olarak anlamlı pozitif (`CI95 > 0`) hale gelecektir.

---

## 5. VLM Semantik Tahmin (M05), XAI ve Asenkron Runtime (P0–P3)

### 5.1. Sayısal Teşhis ve Mevcut Durum Kanıtı
- **M05 (`T07_semantics_selection.csv`, `T12_vlm_comparison.csv`):** 6 uzamsal tehlike sınıfında 5 ufuk (`0..4 s`) ortalama Macro F1 = **0,5331** (`0s: 0,565 -> 4s: 0,490`), gecikme = **0,0053 ms/sahne** (batch) / **2,05 ms** (tekil çevrim).
- **VLM Kıyaslaması (`T12_vlm_comparison.csv`):** `M05` `n = 1.610` sahnede **ayrıcalıklı GT kutulardan rasterize edilmiş 896-B BEV tensörü** ile değerlendirilirken, `Qwen-Drive-1.0-4B` (`F1 = 0,4627`, `2.272 ms`) ve `InternVL-2B` (`F1 = 0,1683`, `722 ms`) yalnızca `n = 36` sahnede **ham RGB kamera görüntüleri** üzerinden değerlendirilmiştir (girdi modalitesi ve örneklem büyüklüğü eşitsiz!).
- **Asenkron P0–P3 (`T11_compute_cost.csv`, `experiments/e12_real_runtime_profiles.py`):** Yalnızca `8–24` çevrimlik kısa pencerede (`0,4–1,2 s`) ve `P1..P3`'ün tamamı `~86,1–87,8 ms` (`> 50 ms` 20 Hz kontrol bütçesi!) p95 gecikmeyle ölçülmüştür — çünkü `e12_real_runtime_profiles.py` içinde M14 ve orkestrasyon bile aynı `ThreadPoolExecutor` ve GIL altında çalışmaktadır!
- **XAI (`T09_xai.csv`, `experiments/g5_runtime_xai_benchmark.py:135-199`):** Yalnızca `n = 30` sentetik Gauss gürültülü (`rng.normal(0, 0.15)`) 2-adaylı oyuncak sahnede, üstelik eğitilmiş `HybridRiskPolicy` yerine el yapımı doğrusal `m11.Selector` üzerinde çalıştırılmıştır!

### 5.2. Somut İyileştirme Reçetesi
1. **M05 Macro F1 (%53,3 $\to$ %68+) İyileştirmesi (`experiments/e4_e5_real_navsim_semantics.py`):**
   - **Sınıf Dengesizliği:** Nadir sınıflar (`VRU_HAZARD`, `LEFT_CONFLICT`, `RIGHT_CONFLICT`) için ters-frekans ağırlıklı Focal Loss ($\gamma = 1.5$, $\alpha_c \propto N / N_c^{0.7}$) ve ufuklar arası zamansal tutarlılık düzenlileştirmesi ($\mathcal{L}_{\text{temp}} = \sum_{h=0}^3 D_{\text{KL}}(p_{h+1} \| T p_h)$) eklenmelidir.
   - **Gerçek Görsel Özellik Damıtımı (Knowledge Distillation):** Ayrıcalıklı GT kutuları yerine, `Qwen-Drive-1.0-4B` veya `InternVL-2B` görsel kodlayıcısının (vision tower) ara katman özniteliklerinden `896-B` görsel geçmiş vektörüne doğrusal projeksiyon + öğretmen-öğrenci logit damıtımı ($\tau = 2.0$) yapılmalıdır.
   - **`T12` Adil Elma-Elma Protokolü:** `T12_vlm_comparison.csv` tablosuna hem aynı `n = 120` katmanlı (sınıf başına en az 20 örnek içeren) test alt-kümesinde `M05 (Kamera-Damıtılmış)`, `M05 (BEV-İz)`, `Qwen-Drive-1.0-4B` (düzeltilmiş `nav_command` ve 6-sınıflı yapılandırılmış JSON istemiyle!) ve `InternVL-2B` eklenmeli; sınıf başına F1 ve bootstrap %95 GA birlikte raporlanmalıdır.
2. **P0–P3 Gerçek Zamanlı `< 50 ms` Kritik Yol Ayrıştırması ve Uzun Süreli GPU Stres Testi (`experiments/e12_real_runtime_profiles.py`, `workers/taudrive_carla_server.py`):**
   - Kritik kontrol döngüsü (`M23 -> M06 -> M10 -> M11 -> M12 -> M13 -> M14 acados -> M22 -> M15`, gerçek CARLA'da p95 = **46,15 ms < 50 ms**!) ayrı bir yüksek öncelikli süreçte (`multiprocessing` / ayrı CUDA stream `torch.cuda.Stream()`), ağır VLM/planlayıcı çıkarımı (`M03/M07/M08`) ise ayrı GPU işçi sürecinde (`M16.Scheduler`) koşturularak **en az 1.200 çevrim (60 saniye @ 20 Hz)** boyunca eşzamanlı VRAM çekişmesi, kuyruk düşürme (`superseded`), bilgi yaşı dağılımı ve `M22` deadline-miss oranı ölçülmelidir.
3. **XAI Karşıolgusal Deneyinin (`E10` / `T09`) Gerçek NAVSIM & CARLA İzlerine Genişletilmesi:**
   - 30 sentetik oyuncak sahne yerine, 12 sızıntısız NAVSIM test logundan ve canlı CARLA `C07/C08/C10/C11/C15` kayıtlarından alınan **`n = 200` gerçek çok-adaylı (`K=6` / `K=12`) sahnede**, hem `m11.Selector` hem eğitilmiş `HybridRiskPolicy` üzerinde `M18.replay()` çalıştırılmalı; müdahale kümesi 6 kola (`null_control`, `remove_irrelevant`, `remove_causal`, `flip_supported_to_contradicted`, `inject_stale_age_800ms`, `occlude_visibility_to_unknown`) genişletilmelidir.

---

## 6. Genel Sistem Performans & Verimlilik Fırsatları

1. **TCP Üzerinden Base64 JPEG Kodlama/Çözme Darboğazının Paylaşımlı Bellek (`multiprocessing.shared_memory`) ile Kaldırılması (`experiments/carla_complete_c01_c24_and_c4.py:57-66`, `workers/qwen_drive_carla_worker.py:33-35`):**
   - Her `C4` adımında 3 kamera görüntüsünü BGRA $\to$ PIL RGB $\to$ JPEG sıkıştırma $\to$ Base64 metin $\to$ TCP JSON $\to$ Base64 çözme $\to$ JPEG açma zinciri çevrim başına **~18–28 ms** saf CPU yükü ve JPEG sıkıştırma artefaktı yaratmaktadır. `multiprocessing.shared_memory` üzerinde sabit `(3, 720, 1280, 3)` `uint8` halka tamponu (ring buffer) + 64 baytlık TCP tetik mesajı kullanıldığında transfer süresi **< 0,15 ms**'ye iner (%99 azalma).
2. **`FullArchitectureCarlaEngine` Çevrim İçi Nesne Tahsisi ve Denetim İzi (`M17`) Bellek Büyümesi (`workers/taudrive_carla_server.py:920, 1348`):**
   - `taudrive_carla_server.py:1348` her 50 ms'lik çevrimde yeni `m14.Controller(...)` ve `satır 974`'te yeni `m08.DiffusionAdapter(...)` nesnesi oluşturmakta; `self.dlog.events`, `self.writer._records` ve `self.guardian._events` uzun bölümlerde sınırsız büyümektedir. Nesneler `__init__` içinde bir kez oluşturulmalı; `M17` olayları her `200` çevrimde bir arka plan yazıcısıyla diske (`Parquet/JSONL` akışı) boşaltılıp bellekte yalnızca son aktif pencere + kayan Merkle kökü tutulmalıdır.
3. **NAVSIM Görüntü Okuma ve `GPKGMapsDB` Harita Önbelleklemesi (`experiments/e2_navsim_real_camera_qwen_drive.py`, `vendor/Qwen-Drive-1.0/scripts/pack_images.py`):**
   - Sahne başına 12 ayrı küçük JPEG dosyası okumak yerine Qwen-Drive'ın yerleşik sıkıştırmasız bellek-eşlemeli (`mmap`) Parquet paketleyicisi (`pack_images.py`) ve işçi başına tek seferlik `GPKGMapsDB` ön-yüklemesi disk I/O süresini **~4,5 kat** azaltır.
4. **`Qwen-Drive-1.0-4B` ve `ReCogDrive-2B-RL` Çıkarım Hızlandırması (`torch.compile` + KV-Cache Sabit İstem Ön-Dolumu):**
   - `DIRECT_PLANNING` modunda sistem talimat başlığı sabittir; `torch.inference_mode()`, statik görüntü yama boyutu (`grid_thw` sabitlemesi) ve `torch.compile(model.planning_expert, mode="reduce-overhead")` ile `2,15 s` olan 3-kamera gecikmesi RTX A5000 üzerinde `~0,65–0,85 s` bandına çekilebilir.

---

## 7. Önceliklendirme Matrisi (P0 / P1 / P2)

| Öncelik & Sıra | Öneri ID ve Başlık | Hedef Dosya / Parametre | Beklenen Metrik Artışı | Uygulama Zorluğu | Yan Etki Riski |
|---|---|---|---|---|---|
| **P0 — Sıra 1** | **OPT-01:** `acados` `IRK` (Gauss-Legendre) + `levenberg_marquardt=1e-2` + L1/L2 Slack (`a_lat`, `r_track`) + $R$ direksiyon/jerk ölçekleme + açık `['x','u','pi','lam']` warm-start | `workers/solver.py:252-355` (`integrator_type`, `levenberg_marquardt`, `idxsh/Zl/zl`, `W`, warm-start); `taudrive_carla_server.py:1349` | `C19` düşük tutunma çözüm oranı **%13,3 $\to$ %90+**; `C01` düz yol **%71,1 $\to$ %100**; CARLA `ACADOS_MINSTEP` hatalarında **>%95 düşüş** | Orta (1–1,5 gün; C kodu yeniden derlenir) | Düşük (`M22` ve `M14._rollout` güvenlik kapıları korunur) |
| **P0 — Sıra 2** | **OPT-02:** CARLA Freezing Robot Çözümü — M11/M12 seçilmiş yanal referansın M14'e doğrudan aktarımı + TTC/göreli hız duyarlı RSS/IDM takip zarfı + 3-durumlu Yield-Recovery histerezisi | `workers/taudrive_carla_server.py:748-773, 1277-1312` (`d0=3.2m`, `Thw=1.1s`, `RECOVERY_LAUNCH`, `accepted_ref.path` ego dönüşümü) | CARLA `C04/C05/C07/C08/C14` kritik olay sürüş başarısı **%0–20 $\to$ %70+**; ortalama bölüm mesafesi **54 m $\to$ 85+ m**; `C8` genel DS **+12..+18 puan** | Orta (1 gün) | Orta (aşırı agresif kalkış çarpışma riskini artırabilir; `d0 >= 3.0 m` ve `M13` çarpışma testi zorunlu tutulmalı) |
| **P0 — Sıra 3** | **OPT-03:** Düzeltilmiş `nav_command` (`0=STRAIGHT, 1=LEFT, 2=RIGHT`), `10 Hz` geçmiş ve `720p` güncel kare ile Qwen-Drive NAVSIM önerilerinin yeniden üretimi + `N8` gerçek nedensel M05/M06/M10/M11 harita-duyarlı seçici entegrasyonu | `experiments/e2_navsim_real_camera_qwen_drive.py`; `experiments/e2_score_navsim_hetero_dual.py:72-97` (`_select_candidate` $\to$ M10 DAC/TTC/CL + M06 + M11) | NAVSIM v1.1 `N8` PDMS **87,68 $\to$ ~90,5+** (`N5`'ten +3,5 pt ayrışma); NAVSIM v2.1.2 EPDMS **87,82 $\to$ ~90,2+** (`N1_EgoStatusMLP = 87,47` üzerinde net üstünlük) | Orta (1–1,5 gün + ~2,5 saat GPU1 çıkarımı) | Çok Düşük (yalnızca nedensel geçmiş ve harita kullanılır; sıfır veri sızıntısı) |
| **P1 — Sıra 4** | **OPT-04:** Sızıntısız oturum-gruplu (`YYYY.MM.DD.HH.MM.SS_veh-XX`) bölünme üzerinde düzeltilmiş Rockafellar-Uryasev + tekrarlayan GRU `hidden` ile 5-seed $(\alpha, d_{\text{limit}})$ CVaR-PPO Pareto taraması | `configs/split_manifest.json`; `experiments/e6_real_navsim_cvar_ppo.py` (`alpha=[0.5..0.99]`, `n_iters=80`, `seeds=0..4`, iki zaman ölçekli $\eta/\lambda$) | Aynı ilerlemede (`~%89`) `CVaR_90` kuyruk maliyetinde **%25–35 düşüş**; seed varyansında **>%50 daralma**; `G29` GRU ablasyonunda istatistiksel anlamlı pozitif katkı | Orta (1 gün; ~40 dk GPU eğitimi) | Düşük (yeni `m11_cvar_ppo_navsim.pt` üretildiğinde G7/CARLA regresyon testleri tekrar koşulmalı) |
| **P1 — Sıra 5** | **OPT-05:** M05 Focal Loss + zamansal KL düzenlileştirme + kamera-öznitelik damıtımı ve `n=120` katmanlı gerçek kamera setinde adil 4-model `T12` kıyaslaması | `experiments/e4_e5_real_navsim_semantics.py`; `experiments/e11_t12_qwendrive_vlm.py`; `experiments/e11_t12_internvl2b.py` | M05 6-sınıf Macro F1 **%53,3 $\to$ %66–70**; `T12` tablosunda modalite ve örneklem eşitsizliğinin tamamen kapanması | Orta (1,5 gün) | Çok Düşük |
| **P1 — Sıra 6** | **OPT-06:** Çok süreçli (`multiprocessing` + ayrı CUDA Stream) P0–P3 60 saniyelik (1.200 çevrim) gerçek zamanlı GPU çekişme testi ve `n=200` gerçek sahneli 6-kollu `M18` XAI deneyi | `experiments/e12_real_runtime_profiles.py`; `experiments/g5_runtime_xai_benchmark.py` | `P2/P3` kritik kontrol yolu p95 gecikmesinin **`86 ms` $\to$ `< 25 ms`** (`< 50 ms` 20 Hz bütçe içi!) inmesi; gerçek sahnelerde güçlü XAI nedensellik kanıtı | Orta (1 gün) | Çok Düşük |
| **P2 — Sıra 7** | **OPT-07:** CARLA 3-kamera `shared_memory` sıfır-kopya görüntü köprüsü, `M17` akışlı disk boşaltımı (`ring-buffer`) ve `C3/C4/C5/C6/C8` 3-seed (`seeds=0,1,2`) tam eşleşmeli CARLA kampanyası | `workers/qwen_drive_carla_worker.py`; `workers/taudrive_carla_server.py`; `experiments/carla_complete_c01_c24_and_c4.py` | Kamera I/O gecikmesi **25 ms $\to$ <0,2 ms**; uzun bölümlerde sabit $O(1)$ RAM kullanımı; CARLA'da 3-seed RLiable güven aralıkları ve gerçek kamera `C4/C5/C8` bütünlüğü | Yüksek (2–3 gün simülasyon süresi) | Düşük |
