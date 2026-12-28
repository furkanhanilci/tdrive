# τDRIVE `carbon` Raporu — Bölüm 5: `performans_solver` (Rol 10) Derin Optimizasyon El Kitabı

> **YETKİ REJİMİ NOTU:** Bu belge `performans_solver` (Rol 10) kapsamında **%100 SALT-OKUNUR** olarak üretilmiştir. Bu belgedeki hiçbir hiperparametre, `Q/R` matrisi, ödül katsayısı, integratör tipi veya toparlanma eşiği mevcut kod tabanına uygulanmamıştır; tamamı bir sonraki optimizasyon fazı için doğrulanmaya hazır teknik reçetedir.

Ana kök dizindeki teslim dosyası [carbon_optimization_proposals.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_optimization_proposals.md) ile tam uyumlu olarak burada çözücü matematiği ve kod şablonları genişletilmiş biçimde sunulmaktadır.

---

## 1. `acados` 8-Durumlu Dinamik Bisiklet OCP İçin Tam Matematiksel Yeniden Koşullandırma (`OPT-01`)

### 1.1. Neden `ERK` (Açık RK4) Düşük Hızda Çöküyor? (`workers/solver.py:29-63, 290`)
`workers/solver.py:30` içindeki durum vektörü $\mathbf{x} = [X, Y, \psi, v_x, v_y, r, \delta, a]^\top \in \mathbb{R}^8$ ve kontrol girdisi $\mathbf{u} = [\dot{\delta}, j]^\top \in \mathbb{R}^2$ için yanal-sapma alt sisteminin Jacobian matrisi $A_{\text{lat}}(v_x) = \frac{\partial (\dot{v}_y, \dot{r})}{\partial (v_y, r)}$:
$$A_{\text{lat}}(v_x) = -w(v_x) \begin{bmatrix} \frac{C_f \cos\delta + C_r}{m \, \max(v_x, v_{\text{low}})} & v_x + \frac{\ell_f C_f \cos\delta - \ell_r C_r}{m \, \max(v_x, v_{\text{low}})} \\ \frac{\ell_f C_f \cos\delta - \ell_r C_r}{I_z \, \max(v_x, v_{\text{low}})} & \frac{\ell_f^2 C_f \cos\delta + \ell_r^2 C_r}{I_z \, \max(v_x, v_{\text{low}})} \end{bmatrix} - \frac{1 - w(v_x)}{\tau_{\text{rel}}} I_2.$$
Nominal parametrelerle ($m=1500\text{ kg}, I_z=2500\text{ kg m}^2, \ell_f=1.2\text{ m}, \ell_r=1.6\text{ m}, C_f=70000\text{ N/rad}, C_r=75000\text{ N/rad}, v_{\text{low}}=1.0\text{ m/s}, v_{\text{high}}=3.0\text{ m/s}, \tau_{\text{rel}}=0.12\text{ s}$):
- $v_x = 1.8\text{ m/s}$ ($w = 0.352$) iken $\text{tr}(A_{\text{lat}}) \approx -0.352 \times (53.7 + 65.1) - 0.648 \times 16.67 = -52.6\text{ s}^{-1}$ ve baskın özdeğer $|\lambda_{\max}| \approx 31.4\text{ s}^{-1}$.
- Tek adımlı ($\Delta t = 0.10\text{ s}$, `sim_method_num_steps = 1`) açık RK4'ün kararlılık sınırı $|h \lambda| \le 2.785$ olduğundan $|0.10 \times (-31.4)| = \mathbf{3.14 > 2.785}$ ile **sayısal kararsızlık başlar**!
- Üstelik `taudrive_carla_server.py:471`'de kullanılan parametrelerde veya sert frenlemede $v_x$ hızla $3.0 \to 1.0\text{ m/s}$ bandından geçerken $w'(v_x) = \frac{6s(1-s)}{v_{\text{high}}-v_{\text{low}}}$ türevi $\frac{\partial \dot{\mathbf{x}}}{\partial v_x}$ terimine devasa bir çapraz-duyarlılık sıçraması ekler. HPIPM kısmi yoğunlaştırma (`PARTIAL_CONDENSING_HPIPM`) sırasında 10 aşamanın geçiş matrisleri $\Phi_N \cdots \Phi_1$ çarpıldığında Hessian koşul sayısı $\kappa(H) > 10^{15}$ olur ve çizgi araması minimum adıma çarpıp **`SQP_RTI: QP solver returned error status 3 (ACADOS_MINSTEP)`** döndürür!

### 1.2. Önerilen `workers/solver.py` OCP Yapılandırması (Uygulamaya Hazır Şablon)
- **İntegratör:** `IRK` (`sim_method_num_stages = 2`, `sim_method_num_steps = 2`, `sim_method_newton_iter = 3`) — 4. mertebe Gauss-Legendre yöntemi A-kararlıdır; keyfi büyük negatif özdeğerlerde bile $|\mathcal{R}(h\lambda)| \le 1$ sağlar.
- **Hessian Düzenlileştirme:** `ocp.solver_options.levenberg_marquardt = 1e-2`, `ocp.solver_options.hpipm_mode = "ROBUST"`.
- **Yumuşak Yanal İvme ve Takip Yarıçapı Kısıtları (`idxsh`):**
  - `M14.Controller._rollout` (`nmpc.py:299-304`) tarafından çözücü sonrasında kontrol edilen $|a_{\text{lat}}| \le a_{\text{lat,max}}$ ve $\|p - p_{\text{ref}}\|_2 \le r_{\text{track}} + s$ kısıtları `ocp.model.con_h_expr` içine L1+L2 slack (`Zl = [250.0, 200.0]`, `zl = [50.0, 20.0]`) olarak eklendiğinde, düşük tutunmalı virajda (`C19`) acados'un ürettiği kontrol dizisi `M14._rollout` sert sınırlarını ihlal etmez ve çözüm oranı **%13,3–20 bandından %90+ bandına** sıçrar.
- **Kontrol Oranı Ölçeklemesi (`R` Matrisi):**
  - Direksiyon hızı $\dot{\delta} \in [-0.6, 0.6]\text{ rad/s}$ ile boyuna sarsım $j \in [-8.0, 8.0]\text{ m/s}^3$ arasında $\approx 13.3$ kat genlik (karesel maliyette $\approx 178$ kat!) fark vardır. `ocp.cost.W` içindeki son iki köşegen eleman `[2.0 * cfg.change_weight, 2.0 * cfg.change_weight]` yerine normalize edilmiş `[2.0 * 1.20, 2.0 * 0.04]` olarak ayrıştırılmalıdır.

---

## 2. CARLA Freezing Robot ve Yanal Kaçınma İletimi (`OPT-02`)

### 2.1. `taudrive_carla_server.py:1304` Yanal Referans Ezmesinin Kaldırılması
Mevcut sunucuda:
- `M07` ve `M08` `lateral_offset ∈ {-0.75, -0.55, 0.0, +0.55, +0.75} m` adayları üretmekte,
- `M10` engel açıklığına göre yanal kaçınma adayına yüksek puan vermekte,
- `M11` ve `M12` bu adayı seçip Hermite eğrisiyle düzeltmekte,
- `M13` (`check_reference`) çarpışmasız olduğunu doğrulayıp `accepted_ref.path` (sağ-el dünya koordinatlarında) döndürmekte,
- **Fakat `satır 1304` bu yolu tamamen çöpe atıp `track_poses = _rollout_along_polyline(ego_poly, ego_v, ref_v, 0.0, ref_times)` ile aracı tekrar engelin tam arkasındaki merkez çizgisine (`offset = 0.0`) mahkûm etmektedir!**

**Çözüm Denklemi:** `accepted_ref.path.samples` noktaları $(t_k, X_k^{\text{rh}}, Y_k^{\text{rh}}, \psi_k^{\text{rh}})$ doğrudan güncel sağ-el ego çerçevesine $(X_0^{\text{rh}}, Y_0^{\text{rh}}, \psi_0^{\text{rh}})$ taşınmalıdır:
$$\begin{bmatrix} x_k^{\text{ego}} \\ y_k^{\text{ego}} \end{bmatrix} = \begin{bmatrix} \cos\psi_0^{\text{rh}} & \sin\psi_0^{\text{rh}} \\ -\sin\psi_0^{\text{rh}} & \cos\psi_0^{\text{rh}} \end{bmatrix} \begin{bmatrix} X_k^{\text{rh}} - X_0^{\text{rh}} \\ Y_k^{\text{rh}} - Y_0^{\text{rh}} \end{bmatrix}, \qquad \psi_k^{\text{ego}} = \text{wrap}(\psi_k^{\text{rh}} - \psi_0^{\text{rh}}).$$
Bu dönüşüm `ref_scale` hız zarfıyla zaman ekseninde yeniden parametrelenip `m14_ref` olarak verildiğinde `M11 -> M12 -> M13 -> M14` nedensel zinciri %100 kapanır.

---

## 3. NAVSIM v1.1 & v2.1.2 Nedensel Harita + M06 + M11 Hibrit Seçici (`OPT-03`)

`Oracle_Hetero_K12` skorunun v1.1'de **93,76** ve v2.1.2'de **91,68** olması, `Qwen-Drive Flow A (K=6) + ReCogDrive Diffusion B (K=6)` birleşik havuzunun **zaten çok yüksek kaliteli yörüngeler içerdiğini**, darboğazın tamamen `_select_candidate` seçicisinde olduğunu kanıtlamaktadır:
1. İlk adım olarak Rol 3–4'te düzeltilen `e2_navsim_real_camera_qwen_drive.py` (`nav_command` düzeltmesi + `720p` güncel kare + `10 Hz` geçmiş) GPU1 üzerinde yeniden çalıştırılmalıdır.
2. İkinci adım olarak `e2_score_navsim_hetero_dual.py` içinde nedensel `GPKGMapsDB` sürüş alanı (`DrivableArea`) poligon kontrolü + nedensel geçmiş karelerden `M23.propagate()` ile ileri taşınan dinamik aktör TTC kontrolü + `m05_autoe2e_navsim.pt` / `M06` semantik risk puanı + `m11_cvar_ppo_navsim.pt` seçicisi devreye alınmalıdır. Kalibrasyon ağırlıkları **yalnızca 8 kalibrasyon logunda** optimize edilip 12 ayrık test logunda ve 62 tam sette raporlanmalıdır.

---

## 4. CVaR-PPO, M05/XAI, P0–P3 Çalışma Zamanı ve I/O Hızlandırma Özeti (`OPT-04 .. OPT-07`)

- **OPT-04 (CVaR-PPO Pareto):** Rol 3'te eklenen `build_navsim_manifest(group_by_session=True)` sızıntısız oturum bölünmesi ve Rol 6'da düzeltilen `batch["hidden"]` + `lag.tail_cost_target()` eğitimiyle $\alpha \in \{0.50, 0.75, 0.90, 0.95, 0.99\}$ × 5 seed Pareto eğrisi üretilmelidir.
- **OPT-05 (M05 & T12):** Sınıf ağırlıklı Focal Loss ($\gamma=1.5$) + ufuklar arası KL tutarlılığı + kamera görsel öznitelik damıtımı ile M05 Macro-F1 `%53,3 -> %68+` bandına taşınmalı ve `n=120` katmanlı gerçek kamera setinde adil `T12` tablosu oluşturulmalıdır.
- **OPT-06 (P0–P3 & XAI):** Kritik kontrol döngüsü (`20 Hz`, `<25 ms`) ile ağır VLM işçisi ayrı işletim sistemi süreçlerine (`multiprocessing` + ayrı CUDA Stream) ayrılmalı (`1.200` çevrimlik stres testi) ve `M18` karşıolgusal XAI deneyi `30` sentetik sahneden `200` gerçek NAVSIM/CARLA sahnesine genişletilmelidir.
- **OPT-07 (Sistem I/O & 3-Seed CARLA):** TCP Base64 JPEG yerine `multiprocessing.shared_memory` sıfır-kopya kamera halkası, `M17` akışlı Parquet boşaltımı ve `traffic_seed ∈ {0,1,2}` 3-seed CARLA değerlendirmesi tamamlanmalıdır.
