# τDRIVE `carbon` Raporu — Bölüm 3: Algoritma (`autonomy_alg`), Yazılım (`software_eng`) ve Matematik/İstatistik (`math_stats`) Derin Denetimi (Rol 4–6)

---

## 1. ROL 4 (`autonomy_alg`) — Algı, Öğrenme & Kontrol Uzmanı Derin Analizi

### 1.1. `Qwen-Drive-1.0-4B` `nav_command` vs. `driving_command` Kelime Dağarcığı Tersliğinin Matematiksel ve Kod Kanıtı
`vendor/Qwen-Drive-1.0/src/qwen_drive/scene.py` (`satır 48` ve `148–180`) ile `vendor/Qwen-Drive-1.0/docs/data.md` (`satır 62–63`) incelendiğinde modelin aynı anda **iki farklı navigasyon temsili** tükettiği görülmektedir:
1. **Planlama Uzmanı (Flow Matching Action Expert) Sayısal Girdisi (`ego_status` — 8 Boyutlu Vektör):**
   $$\mathbf{e} = [v_x, v_y, a_x, a_y, c_{\text{left}}, c_{\text{straight}}, c_{\text{right}}, c_{\text{unknown}}] \in \mathbb{R}^8$$
   Burada one-hot indeksler: **`0 = SOL`, `1 = DÜZ`, `2 = SAĞ`, `3 = BİLİNMEYEN`**.
2. **Görsel-Dil Modeli (VLM Omurgası) Metin İstemi (`scene.instruction()`):**
   ```python
   NAV_COMMANDS = ("GO STRAIGHT", "TURN LEFT", "TURN RIGHT")
   command = NAV_COMMANDS[int(self.nav_command)]
   return f"{header}{lines}2. Active navigation command: [{command}]"
   ```
   Burada skaler indeksler: **`0 = "GO STRAIGHT"`, `1 = "TURN LEFT"`, `2 = "TURN RIGHT"`**!

**Tespit Edilen Çapraz Terslik:**
- `experiments/e2_navsim_real_camera_qwen_drive.py:89`, `experiments/e11_t12_qwendrive_vlm.py:97` ve `workers/qwen_drive_carla_worker.py:98-100` dosyalarının tamamında `nav_cmd = int(np.argmax(cmd[:3]))` (CARLA `C4`'te ise sabit `"nav_command": 1`) yazılmıştır!
- Sonuç olarak:
  - Araç **DÜZ GİDERKEN** (`cmd = [0, 1, 0, 0]`): Planlama uzmanına `düz` vektörü giderken, 4 milyar parametreli VLM omurgasına **`"2. Active navigation command: [TURN LEFT]"`** metni verilmiştir!
  - Araç **SOLA DÖNERKEN** (`cmd = [1, 0, 0, 0]`): Planlama uzmanına `sol` vektörü giderken, VLM omurgasına **`"2. Active navigation command: [GO STRAIGHT]"`** metni verilmiştir!
- Bu çelişki VLM gizli durumları ile Flow Matching uzmanı arasında doğrudan iç çatışma yaratarak `T04_navsim_v2_1_2.csv` tablosunda `N3_QwenDrive_RL`'nin `lane_keeping = 87,1` (tüm yöntemlerin en düşüğü!) skoruna düşmesine yol açmıştır. Dört betiğin tamamında `{0: 1, 1: 0, 2: 2}` bijeksiyonu ile kesin olarak düzeltilmiştir.

### 1.2. Düz Yolda (`C01_straight_10mps`) `Kinematic_MPC` `%0` Çözüm Oranının Kök Nedeni ve `%100` Çözümü
- **Gözlem:** Denetim öncesi `outputs/tables/T10_nmpc.csv` tablosunda `C01_straight_10mps` ve `C03_stop_and_go` senaryolarında `Kinematic_MPC` için **`solve_rate = 0.0` (%0)** yazıyordu.
- **Kök Neden Kanıtı (`experiments/e8_control_benchmark.py:114-117` vs `src/taudrive/control/nmpc.py:282`):**
  1. `C01_straight_10mps` senaryosunda başlangıç hızı $v_0 = 8.5\text{ m/s}$, hedef hız ise $v_{\text{ref}} = 10.0\text{ m/s}$'dir (`C03_stop_and_go`'da ise $t=0$'da hemen frenleme başlar).
  2. Optimal kontrol ilk adımda sarsım üst sınırına ($j_{\max} = \pm 8.0\text{ m/s}^3$) oturur.
  3. CasADi üzerinden çağrılan **IPOPT** bir iç-nokta (interior-point) çözücüsüdür ve kutu kısıtlarını `constr_viol_tol = 1e-8` sayısal gevşemeyle sağlar; yani sınırda $u_{\text{jerk}} = 8.000000079$ döndürür.
  4. `workers/solver.py:167-170` (`casadi_nmpc_backend`) ve `workers/solver.py:356-357` (`AcadosNMPCBackend`) çıktıyı `np.clip` ile `[-lim.max_jerk, lim.max_jerk]` aralığına kırparken, `kinematic_mpc_backend` **kırpma yapmadan ham `float(u_opt[1, k])` döndürmekteydi!**
  5. `M14.Controller.solve()` içindeki `_hard()` denetçisi (`nmpc.py:282`: `abs(u.jerk) <= limits.max_jerk`) $8.000000079 \le 8.0$ eşitsizliğini `False` bulup **45 adımın 45'ini de `"hard_constraint"` gerekçesiyle reddediyordu!**
- **Doğrulanan Düzeltme Sonucu (`T10_nmpc.csv`):** Hiçbir ağırlık veya model parametresi değiştirilmeden yalnızca `np.clip` sınır kırpması ve `X` durum başlangıç tahmini eklendiğinde:
  - `C01_straight_10mps`: Çözüm oranı **`%0,0` $\to$ `%100,0`**, yanal RMSE **`0,378 m` $\to$ `0,115 m`**!
  - `C02_scurve`: Çözüm oranı **`%88,9` $\to$ `%100,0`**!
  - `C03_stop_and_go`: Çözüm oranı **`%0,0` $\to$ `%97,8`**, konum RMSE **`0,693 m` $\to$ `0,072 m`**!
  - `C04_hard_brake`: Çözüm oranı **`%51,1` $\to$ `%100,0`**!

### 1.3. `AcadosNMPCBackend` Parametre Yoksayma Hatası ve Düşük Hız `ERK` Özdeğer Sertliği
- `workers/solver.py:198` içinde `_build_solver` `p = problem.parameters` yerine `p = self.parameters` kullandığı için dışarıdan enjekte edilen tüm araç/lastik parametreleri yutulmaktaydı (`_param_signature` önbellek anahtarıyla düzeltildi).
- Canlı CARLA `bridge.log` dosyasındaki **1.369 adet `ACADOS_MINSTEP` (QP status 3)** hatasının matematiksel nedeni: $\Delta t = 0.10\text{ s}$ adımlı tek aşamalı açık RK4 (`ERK`) integratöründe $v_x \in [1.0, 2.5]\text{ m/s}$ harmanlama bölgesinde yanal/sapma dinamiği Jacobian özdeğerlerinin $|\lambda| \in [33.5, 117]\text{ s}^{-1} \implies |\Delta t \cdot \lambda| \in [3.35, 11.7] > 2.785$ ile RK4 kararlılık bölgesinin dışına çıkmasıdır.

---

## 2. ROL 5 (`software_eng`) — Araştırma Yazılım Mühendisi Derin Analizi

1. **Tekrarlanabilirlik ve Sürüm Sabitleme (`RunManifest.git_commits`):**
   - Kök dizindeki `.git` klasörü boş olduğundan `git rev-parse` çalışmamakta ve `pipeline.py` her `manifest.json` dosyasına `"git_commits": {}` yazmaktaydı. `_load_reproducibility_commits()` eklenerek 19 alt bileşenin tamamının SHA-1 commit kimlikleri, Python sürümü ve aktif `configs/profile/P*.json` içeriği her koşu manifestosuna otomatik kaydedildi.
2. **Kaynak ve Soket Yönetimi:**
   - `TaudriveBridgeClient.close()` içinde `makefile()` ile açılan `rfile` ve `wfile` tamponlarının kapatılmaması düzeltildi.
   - `repolish_saved_atlas_figs.py:73` satırında `T12_vlm_comparison.csv` şema değişimi (`latency_ms_per_scene` $\to$ `latency_p50_ms`) nedeniyle oluşan çalışma zamanı çökmesi (`KeyError: 'latency_ms_per_scene'`) giderildi.

---

## 3. ROL 6 (`math_stats`) — Bilimsel, Matematiksel & İstatistiksel Denetçi Derin Analizi

### 3.1. `CVaR-PPO` Eğitiminde Eksik Rockafellar-Uryasev Kuyruk Hedefi ve Sıfırlanan GRU `hidden` Durumu
`04_Ogrenme.md` §5–§7 uyarınca tekrarlayan (GRU) hibrit CVaR-PPO kaybı iki matematiksel değişmezi sağlamak zorundadır:
1. **Kuyruk Maliyeti Hedefi:**
   $$y_{\text{tail},e} = \frac{\max(C_e - \eta, 0)}{1 - \alpha}, \qquad \hat{A}_{\text{tail},t} = y_{\text{tail},e(t)} - V_{\text{tail}}(s_t)$$
   Denetim öncesi `experiments/e6_real_navsim_cvar_ppo.py:276-299,365-368` içinde `lag.update(...)` ile $\eta$ ve $\lambda$ güncelleniyor, **fakat `lag.tail_cost_target()` hiç çağrılmadan** `tail_return` ve `tail_adv` doğrudan adım bazlı ortalama maliyet toplamı $c_{\text{ret},t} = \sum_{k \ge t} \gamma^{k-t} c_k$ ile besleniyordu! Yani `CVaR_PPO`, dual çarpan hızı dışında aslında bir **Ortalama-Maliyet Lagrange PPO** olarak eğitilmişti!
2. **Tekrarlayan Önem Örneklemesi Oranı (Recurrent Importance Sampling Ratio = 1):**
   `HybridRiskPolicy.act()` her adımda bir önceki adımın GRU gizli durumunu $h_t \in \mathbb{R}^{1 \times 1 \times H}$ kullanarak $\log \pi_{\theta_{\text{old}}}(j_t, z_t \mid o_t, h_t)$ hesaplar. Ancak hem `e6_real_navsim_cvar_ppo.py` hem `e6_cvar_ppo_training.py` `batch` sözlüğüne `"hidden"` anahtarını eklemediği için `ppo_cvar_loss` içinde `policy.evaluate_actions(..., hidden=None)` çağrılıyor ve $t > 0$ adımlarının tamamında $h_t = \mathbf{0}$ sıfır vektörü kullanılıyordu! Bu nedenle ilk PPO güncelleme adımında bile $\frac{\pi_{\theta_{\text{old}}}(a_t \mid o_t, \mathbf{0})}{\pi_{\theta_{\text{old}}}(a_t \mid o_t, h_t)} \neq 1$ sapması oluşuyor ve GRU ağırlıklarına hatalı gradyan akıyordu.
- **Uygulanan Düzeltme ve İspat:** Her adımda GRU öncesi `pre_hidden` (`[1, 1, H]`) kaydedilip `dim=1` boyunca birleştirilerek `batch["hidden"]` içine eklendi ve `CVaR_PPO` kolunda `lag.tail_cost_target(b["ep_costs_per_step"]) - b["tail_values"]` bağlandı. `test_cvar_ppo_rollout_preserves_recurrent_hidden_unity_ratio` birim testinde `abs(metrics["mean_ratio"] - 1.0) < 1e-5` kesin olarak doğrulandı.

### 3.2. Kesikli Dağılımlarda Ampirik CVaR Formülü
`arr[arr >= q].mean()` tahmincisi, $q = \text{VaR}_\alpha(C)$ noktasında yığılma (ör. çok sayıda sıfır maliyetli bölüm) olduğunda kuyruk ortalamasını aşağı doğru saptırır. `e6_real_navsim_cvar_ppo.py:64-72` tam Rockafellar-Uryasev tahmincisiyle düzeltildi:
$$\widehat{\text{CVaR}}_\alpha(C) = \hat{q}_\alpha + \frac{1}{N(1-\alpha)} \sum_{i=1}^N \max(C_i - \hat{q}_\alpha, 0).$$
