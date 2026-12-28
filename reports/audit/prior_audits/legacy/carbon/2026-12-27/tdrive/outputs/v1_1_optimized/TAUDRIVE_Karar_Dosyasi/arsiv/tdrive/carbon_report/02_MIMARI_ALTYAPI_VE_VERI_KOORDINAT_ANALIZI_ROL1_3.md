# τDRIVE `carbon` Raporu — Bölüm 2: Mimari (`architect`), Altyapı (`sim_infra`) ve Veri/Koordinat (`data_coord`) Derin Denetimi (Rol 1–3)

---

## 1. ROL 1 (`architect`) — Sistem Mimarı & Planlayıcı Derin Bulguları

### 1.1. M15 Tek-Yazıcı ve M22 Yetki Sonrası Komut Mutasyonu (`workers/taudrive_carla_server.py`)
- **Mimari Kural (`05_Kontrol_Runtime.md` & `M15.md` & `M22.md`):** Araç aktüatörüne gönderilen `(throttle, steer, brake)` üçlüsü **yalnızca** `M22.authorize()` tarafından imzalanan jetonla `M15.Writer.write_once()` kapısından geçebilir ve `M17.DecisionLog` içine SHA-256 özetiyle mühürlenir. Kapıdan çıktıktan sonra hiçbir kod aktüatör komutunu değiştiremez.
- **Tespit Edilen İhlal (Denetim Öncesi `taudrive_carla_server.py:1460-1464`):**
  ```python
  carla_throttle, carla_steer, carla_brake = applied.sent
  if carla_throttle > 0.01 and carla_brake == 0.0:
      carla_throttle = min(0.85, 0.22 + 0.78 * carla_throttle)
  ```
  Örneğin `M14` küçük bir pozitif ivme ürettiğinde `M22` ve `M15` `(0.0500, 0.0, 0.0)` komutunu onaylayıp `M17`'ye bu değeri kaydediyor, fakat hemen alt satırda CARLA'ya `(0.2590, 0.0, 0.0)` (**5,18 kat daha yüksek gaz!**) gönderiliyordu. Bu durum hem `M17` kriptografik tekrar-oynatma (replay) sadakatini hem de `M22` bağımsız güvenlik denetimini delmekteydi.
- **Uygulanan Kesin Düzeltme:** Lincoln MKZ ölü-bölge telafisi `_apply_carla_throttle_deadzone()` yardımcı fonksiyonuna alınarak `primary_m22` ve `alt_m22` oluşturulmadan **önce** uygulandı; `write_once()` sonrasındaki mutasyon silindi. Yeni regresyon testi `test_m15_carla_single_writer_no_post_write_mutation` ile `resp["throttle"] == round(applied.sent[0], 4)` bit-birebir doğrulandı.

### 1.2. Çok İş Parçacıklı TCP Sunucularında Paylaşılan Global Durum Yarışı
- `workers/taudrive_carla_server.py` (`ReusableTCPServer(socketserver.ThreadingTCPServer)`) ve `workers/qwen_drive_carla_worker.py` her gelen bağlantı için ayrı bir Python iş parçacığı (`Thread`) başlatırken modül düzeyindeki tekil `ENGINE` ve `WORKER` nesnelerine kilitsiz erişiyordu. Eşzamanlı bir `ping`/`trace_summary` ile `decide`/`reset` çağrısı çakıştığında `self.dlog` zincirinde ebeveyn özeti bozulması veya `deque` mutasyon hatası riski taşıyordu. Her iki sunucuya `threading.RLock()` (`ENGINE_LOCK`, `WORKER_LOCK`) eklendi.

### 1.3. `audit_architecture_conformance.py` `0/0` Repo Hatası ve Sembol Yanılsaması
- `TAUDRIVE_Entegrasyon/05_Sablonlar/source_pins.json` dosyası `{"Qwen-Drive-1.0": {"url": ..., "commit": "28091c15..."}, ...}` şeklinde 19 anahtarlı bir sözlüktür. `audit_architecture_conformance.py:104` `pins.get("repositories", [])` çağrısı yaptığı için boş liste alıyor ve rapora `0/0` basıyordu. Hem sözlük hem liste şemasını destekleyecek ve her `vendor/<repo>` altında `git rev-parse HEAD` çalıştırıp beklenen commit SHA-1 özetiyle karşılaştıracak şekilde düzeltildi (**`19/19 klonlu, 19/19 SHA-1 eşleşmeli`**).
- Ayrıca salt metin araması (`"m03.ClaimDraft" in text`) ile gerçek VLM çalışıyormuş izlenimi veren matris, 8. sütun olarak açık **`Canlı Çalışma Sadakati (Audit)`** sınıflandırmasıyla şeffaflaştırıldı.

---

## 2. ROL 2 (`sim_infra`) — Simülasyon & Altyapı Mühendisi Derin Bulguları

### 2.1. Veri Kök Dizini Ayrışması (`DATASET_ROOT` vs `DATADRIVE1`)
- `ResearchLab/.state/dataset` içinde yalnızca `maps/` (nuPlan GPKG haritaları) ve `navsim_logs/mini/` (`62` `.pkl` log dosyası) yer almakta; `sensor_blobs/mini/` (`64` klasör gerçek çok-kameralı OpenScene JPEG kareleri) `/media/otonom/DATADRIVE1/taudrive_datasets/openscene/openscene-v1.1/sensor_blobs/mini` üzerinde bulunmaktadır.
- `configs/environment.json` dosyasına `"sensor_blobs_root"` anahtarı eklendi; `e2_score_navsim_hetero_dual.py`, `faz0_lock_protocol.py` ve `g2_recogdrive_b02_probe.py` bu merkezi yolu tanıyacak biçimde güncellendi.

### 2.2. `ReCogDrive` ve `transformers 5.x` Yalıtılmış Ortam Tanısı
- `envs/recogdrive` (`Python 3.10.12`) içinde `transformers 5.x` kurulu olduğundan:
  1. `ReCogDriveDiffusionPlannerConfig` miras aldığı `PretrainedConfig` alanlarının varsayılan değerlerinden sonra varsayılansız dataclass alanları tanımladığı için Python 3.10 `dataclasses` modülü `TypeError: non-default argument follows default argument` fırlatmaktadır (`cls.__name__.startswith("ReCogDrive")` için `kw_only=True` dekoratör sarmalayıcısı gerekir — dikkat: genel `dataclasses.dataclass` yaması `torch._library.opaque_object._OpaqueTypeInfo` ve `triton.backends.Backend` sınıflarını bozar!).
  2. `InternVLChatModel` (`models/recogdrive_vlm_2b`) `PreTrainedModel.all_tied_weights_keys` özelliğini beklemektedir.
- `g2_recogdrive_b02_probe.py` bu yalıtılmış ortam kontrolünü hedefli `ReCogDrive*` `kw_only=True` yamasıyla doğrulayacak şekilde düzeltildi ve `outputs/g2_recogdrive_b02_probe.json` güncellendi.

---

## 3. ROL 3 (`data_coord`) — Veri, Koordinat & Önbellek Sorumlusu Derin Bulguları

### 3.1. `split_manifest.json` İçindeki 6 Oturumluk Train/Cal/Val/Test Veri Sızıntısının Tam Kanıtı
OpenScene / nuPlan mini veri setindeki `62` `.pkl` dosyası aslında **51 benzersiz araç sürüş oturumundan** (`YYYY.MM.DD.HH.MM.SS_veh-XX`) kesilmiş alt-kliplerdir (`_başlangıçKaresi_bitişKaresi`). `faz0_lock_protocol.py` SHA-256 sıralamasını oturum kimliği yerine tam dosya adına uyguladığı için aşağıdaki **6 kesintisiz sürüş oturumu** birden fazla bölüme dağılmıştır:

| # | Araç Kayıt Oturumu (`session_origin`) | `train` Bölümündeki Klipler | `calibration` / `validation` / `test` Bölümündeki Klipler | Sızıntı Şiddeti |
|---|---|---|---|---|
| **1** | `2021.07.16.18.06.21_veh-38` | `_03231_03712`, `_04471_04922` | **`test`:** `_04933_05307` | **KRİTİK:** Eğitim klibi bitişi (`04922`) ile test klibi başlangıcı (`04933`) arasında **yalnızca 11 kare (~5,5 s)** var! Aynı yol, aynı hava, aynı trafik akışı! |
| **2** | `2021.05.12.23.36.44_veh-35` | `_02035_02387` | **`test`:** `_00152_00504`, `_01133_01535` | **YÜKSEK:** Aynı sürüş oturumundan 1 klip eğitimde, 2 klip testte (`E1/E4/E5/E6`). |
| **3** | `2021.06.09.17.23.18_veh-38` | `_02526_03027` | **`test`:** `_00773_01140` | **YÜKSEK:** Aynı sürüş oturumu `train` ve `test` arasında bölünmüş. |
| **4** | `2021.06.28.16.29.11_veh-38` | `_01189_01640`, `_03978_04426` | **`calibration`:** `_02299_02764` | **ORTA:** Eğitim oturumunun ortasındaki klip Platt kalibrasyon (`E5`) bölümünde. |
| **5** | `2021.06.09.14.58.55_veh-35` | `_01731_02184` | **`validation`:** `_00289_00718` | **ORTA:** `train` $\leftrightarrow$ `validation` oturum paylaşımı. |
| **6** | `2021.10.11.02.57.41_veh-50` | `_00606_01018` | **`validation`:** `_01522_01958` | **ORTA:** `train` $\leftrightarrow$ `validation` oturum paylaşımı. |

**Uygulanan Düzeltme:** `faz0_lock_protocol.py` içine `extract_recording_session_id()` ve `audit_session_split_leakage()` fonksiyonları eklendi; `build_navsim_manifest(group_by_session=True)` artık 51 oturumu tek bağlı grup olarak bölerek **0 sızıntı** üretmektedir. Mevcut diskteki eğitilmiş checkpoint'lerin (`n1_egostatus_mlp.pt`, `m05_autoe2e_navsim.pt`, `m11_cvar_ppo_navsim.pt`) hangi bölünmeyle eğitildiğinin kanıtını bozmamak için mevcut `configs/split_manifest.json` korunmuş ve `test_session_origin_leakage_detector` testiyle bu 6 oturumluk sızıntı otomatik denetim altına alınmıştır.

### 3.2. CARLA Sol-El $\leftrightarrow$ τDRIVE / Qwen-Drive Sağ-El Koordinat Dönüşümü Doğrulaması
CARLA (Unreal Engine) koordinat sistemi sol-ellidir:
$$x_{\text{carla}} \text{ (ileri)}, \quad y_{\text{carla}} \text{ (sağ)}, \quad z_{\text{carla}} \text{ (yukarı)}, \quad \psi_{\text{carla}} \text{ (yukarıdan bakışta CW pozitif)}, \quad \omega_{z,\text{carla}} = \dot{\psi}_{\text{carla}} \text{ (CW pozitif)}.$$
τDRIVE (`src/taudrive/contracts/frames.py`) ve nuPlan/NAVSIM/Qwen-Drive sağ-el koordinat sistemini kullanır:
$$X_{\text{rh}} = x_{\text{carla}}, \qquad Y_{\text{rh}} = -y_{\text{carla}}, \qquad \psi_{\text{rh}} = -\psi_{\text{carla}}, \qquad r_{\text{rh}} = \dot{\psi}_{\text{rh}} = -\omega_{z,\text{carla}}.$$
- `taudrive_carla_server.py:567` içindeki `_ego_transform` fonksiyonu:
  $$dx = x_w - x_e, \quad dy = y_w - y_e, \quad x_{\text{local}} = dx\cos\psi_c + dy\sin\psi_c, \quad y_{\text{local,rh}} = -(-dx\sin\psi_c + dy\cos\psi_c)$$
  cebirsel olarak sağ-el dönüşümüyle **birebir özdeştir** ($\cos(-\psi_c)dx - \sin(-\psi_c)(-dy) = dx\cos\psi_c + dy\sin\psi_c$ ve $\sin(-\psi_c)dx + \cos(-\psi_c)(-dy) = dx\sin\psi_c - dy\cos\psi_c$ — **DOĞRU**).
- **Ancak** `taudrive_carla_server.py:615` satırında `ego_yaw_rate` negatiflenmediği için $r_{\text{rh}} = +\omega_{z,\text{carla}}$ olarak kalmıştı! Sağa virajda ($\psi_{\text{rh}} < 0, \delta_{\text{rh}} < 0$) `M14` dinamik bisiklet modeli (`nmpc.py:251`: $\alpha_f = \delta - \arctan((v_y + \ell_f r)/v_x)$) pozitif $r > 0$ görerek ön lastik kayma açısını yanlış hesaplıyordu. `-float(ego.get("yaw_rate_rps", 0.0))` ile kesin olarak düzeltildi.
- Benzer biçimde `qwen_drive_carla_worker.py`, `e2_navsim_real_camera_qwen_drive.py` ve `e11_t12_qwendrive_vlm.py` içinde geçmiş $t_i$ anındaki gövde hız/ivme vektörlerine $\Delta\psi_i = \psi_i - \psi_{\text{cur}}$ rotasyonu ($v_x' = v_x \cos\Delta\psi_i - v_y \sin\Delta\psi_i$, $v_y' = v_x \sin\Delta\psi_i + v_y \cos\Delta\psi_i$) eklendi.
