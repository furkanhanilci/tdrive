# τDRIVE devreye alma durumu · 26 Aralık 2026

**Araştırma ortamı çalışıyor. Tam entegrasyon ve yayın kabulü beklemede.** İki NAVSIM sürümü, Qwen, CARLA ve acados için çalıştırma kanıtı var. C8 ayrıcalıklı aktör girdileri ve kinematik üreticiler kullanıyor. C4 gerçek kamera yolunda hareket sorunu sürüyor. Ana makinede Town06 ve Town07 mevcut. Kurulu haritalar ve depo sürümleri [manifest kaydında](../scripts/audit_astra/manifest.log).

[TEST] Özgün test envanteri 174 vaka. Güncel doğrulama için proje kökünde `bash scripts/audit_astra/check.sh tests/audit_astra` çalıştırılır. [Son test kaydı](../scripts/audit_astra/final.log). [Kare ölçümleri](../scripts/audit_astra/frames.log). Tarihsel tablolar yeni kodun performansı olarak kullanılamaz.

[GATE] Mevcut manifestte altı oturum birden fazla bölmede. Yeni eğitim kilitli ayrımlar üzerinde yapılamaz. Özgün dosyalar korunur. [Tanı](../scripts/audit_astra/split_diagnostic.json) etkin eğitim konfigürasyonu değildir.

---

## İlk kurulum kaydı · tarihsel bilgiler

**Çalışma dizini:** `/home/otonom/Desktop/FH/Academic/Thesis/tdrive`  
**Referans doküman:** `/home/otonom/Desktop/FH/Academic/Thesis/TAUDRIVE_Entegrasyon`

---

## 1. Python Ortamları ve Bağımlılıklar

| Ortam | Konum | Python | Kapsam / Doğrulama |
|---|---|---|---|
| **Ana τDRIVE** | `tdrive/.venv` | 3.10.12 | 21/21 çekirdek paket (`torch 2.14.1+cu130`, `torchrl`, `tensordict`, `casadi`, `acados_template 0.5.1` + `t_renderer v0.2.1`, `stable-baselines3`, `sb3-contrib`, `captum`, `filterpy`, `pyarrow`, `pydantic`, `transformers`, `diffusers`, `matplotlib`, `pandas`, `pytest`) · **CUDA aktif (2× RTX A5000)** |
| **Qwen-Drive** | `tdrive/envs/qwen_drive` | 3.10.12 | İzole ortam (`transformers==5.14.1`, `qwen_drive==1.0.0` editable) · **GPU 1 çıkarım geçti** |
| **ReCogDrive** | `tdrive/envs/recogdrive` | 3.10.12 | İzole ortam (`diffusers`, `timm`, `transformers`, `pyquaternion`, `shapely`, `vendor/recogdrive`) |
| **AutoE2E** | `tdrive/envs/auto_e2e` | 3.10.12 | İzole ortam (`HorizonReasoningHead` + `DEFAULT_TAXONOMY`, GPU 1 doğrulandı) |
| **NAVSIM v1.1** | `.state/setup/.../envs/navsim_v1.1` | 3.9.25 | Tek-sahne `PDMS` doğrulandı (`outputs/g0_measure_navsim_v1.1/`) |
| **NAVSIM v2.1.2** | `.state/setup/.../envs/navsim_v2.1.2` | 3.9.25 | Tek-sahne `PDM stage 1` doğrulandı (`outputs/g0_measure_navsim_v2.1.2/`) |
| **Bench2Drive** | `.state/setup/.../envs/Bench2Drive` | 3.8.20 | CARLA 0.9.15 + `LeaderboardEvaluator` import geçti · 23 yerel rota hazır (`outputs/g0_prepare_verified.json`) |

---

## 2. Sabitlenmiş GitHub Kaynakları ve Ek Referanslar

- **19/19 kilitli depo (`source_pins.json`)** birebir commit SHA doğrulaması ile `tdrive/vendor/` altında erişilebilir:
  `Qwen-Drive-1.0`, `recogdrive`, `auto_e2e`, `Bench2Drive`, `Bench2Drive-Robust`, `UniAD`, `acados`, `Bench2DriveZoo`, `simlingo`, `autoware_universe`, `rl`, `tensordict`, `Safe-Policy-Optimization`, `stable-baselines3`, `stable-baselines3-contrib`, `kitscenes`, `alpasim`, `navsim_v1.1`, `navsim_v2.1.2`.
- **`acados` C kütüphanesi (`7d43f571d8ea`)** tüm alt modülleri (`blasfeo`, `hpipm`, `osqp`, `qpoases`, `tera_renderer`) ile `/media/otonom/DATADRIVE1/taudrive_cache/acados` içinde derlendi ve `tdrive/.venv` içine bağlandı.
- **Ek referans repolar (`tdrive/vendor_extra/`):** `filterpy`, `CPPO`, `CaRL`, `carla-roach`.

---

## 3. HuggingFace Model Ağırlıkları (`tdrive/models/` → `/media/otonom/DATADRIVE1/taudrive_models/`)

Tüm indirilen ağırlıkların revizyon, lisans ve SHA-256 özetleri `tdrive/models/weights_manifest.json` içinde saklanır:

- `qwen_drive_1_0_4b` (`Qwen/Qwen-Drive-1.0-4B`, 13.8 GB): **İndirildi ve RTX A5000 GPU'da `DIRECT_PLANNING` + `REASONING_PLANNING` (`[2, 50, 3]`) ile doğrulandı** (`outputs/g0_qwen_drive_probe.json`).
- `recogdrive_2b_rl` (`owl10/ReCogDrive-2B-RL`, 0.55 GB): **İndirildi ve `torch.load` ile 694 tensör doğrulandı** (`outputs/g0_checkpoints_probe.json`).
- `recogdrive_vlm_2b` (`owl10/ReCogDrive-VLM-2B`, 4.18 GB): **İndirildi ve `InternVLChatModel` + `safetensors` doğrulandı**.
- `bench2drive_zoo` (`rethinklab/Bench2DriveZoo`, 4.42 GB): **İndirildi; `uniad_tiny_b2d.pth` (2021 tensör: track/motion/occ/planning başlıkları), `vad_b2d_base.pth`, `bevformer_tiny_b2d.pth` doğrulandı**.
- `traffic_light_classifier` (`AutowareFoundation/traffic_light_classifier`, 0.06 GB): **İndirildi; 7 ONNX modeli + etiket listesi hazır**.
- `auto_e2e` (`AutowareFoundation/auto_e2e`, 16.02 GB, 450 dosya): **İndirildi ve doğrulandı** (`models/kitscenes-epoch-5/checkpoint.pt`, `models/nuplan-epoch-5/checkpoint.pt`; SHA-256 özetleri `weights_manifest.json` içinde).

---

## 4. Devreye Alınan Mimari Bileşenler (`03_Entegrasyon.md`)

- **Veri sözleşmeleri (`src/taudrive/contracts/`):** `schema.py` (12 Pydantic v2 paketi + `RunManifest`), `frames.py` (CARLA ↔ ego SE(2) dönüşümleri, eski plan taşıma, açı sarma/açma), `clocks.py` (simülasyon/duvar saati ayrımı ve yaş/kuyruk muhasebesi).
- **Yapılandırmalar (`configs/`):** `environment.json`, `profile/P0..P3.json`, `model/models.json`, `benchmark/benchmarks.json`, `experiment/defaults.json`.
- **İşçi adaptörleri (`workers/`):**
  - `workers/solver.py`: M14 için gerçek 8-durumlu dinamik bisiklet NMPC (**derlenmiş `acados` SQP-RTI/HPIPM** + **CasADi/IPOPT**).
  - `workers/flow.py` (M07), `workers/diffusion.py` (M08 B02 parite), `workers/bev.py` (M02 + trafik ışığı), `workers/teacher.py` (M03/M04), `workers/auto_e2e_bridge.py` (gerçek `HorizonReasoningHead`).
- **Gerçek PyTorch PPO-CVaR politikası (`src/taudrive/policy/ppo_cvar.py`):** Hibrit kategorik + sınırlı Gaussian (`a = b ⊙ tanh(z)` kararlı log-Jacobian) + GRU + ayrı ödül/kuyruk değer başlıkları + CVaRα(C) Lagrange (`η`, `λ`).
- **Uçtan uca çalışma zamanı ve CLI (`src/taudrive/runtime/pipeline.py`, `src/taudrive/cli.py`):** M00 → M01 → M16 (M02/M23 + M03/M04/M05/M06 + M07 + M08) → M09 → M10 → M11 → M12 → M13 → M14 → M22 → M15 → M17 tam çevrim + `manifest.json`, `events.parquet`, `events.csv`, `metrics.json`, `G16.csv` dışa aktarımı.

---

## 5. Doğrulama Sonuçları

- **Birim + bütünleştirme + parite + tekrar + acados + PPO-CVaR testleri:** `170 passed, 0 failed, 0 skipped, 59 subtests passed` (`pytest -q tests/`).
- **4 kanonik bütünleştirme senaryosu (`straight`, `curve`, `occluded_crosswalk`, `irrelevant_traffic_light`):** Hem `casadi` hem derlenmiş `acados` çözücüsüyle tam M17 kök-kamera iziyle geçti (`runs/e2e_fixtures_p0_casadi/`, `runs/e2e_fixtures_p0_acados/`).
- **İlk deney (`07_Uygulama/ilk_deney.py`):** `temel`, `kisa`, `gec`, `birlikte` koşulları + G16 PDF/SVG/PNG grafikleri üretildi (`outputs/ilk_deney_verified/`).

---

## 6. İlk kurulum sırasında bekleyenler (tarihsel)

1. Tam 220 Bench2Drive rotası için CARLA AdditionalMaps (`Town06`, `Town07`, `Town11`, `Town12`, `Town13`, `Town15`) kurulumu (şu an 6 haritada 23 rota hazır).
2. NAVSIM kamera görüntüleri (`sensor_blobs`) indirildiğinde `Qwen-Drive` + `ReCogDrive` ile tam E1/E2/E3 NAVSIM koşularının başlatılması.
3. CARLA 0.9.15 senkron sunucu ile kapalı çevrim C3–C8 pilot koşuları ve E6 CVaR-PPO eğitimi.
