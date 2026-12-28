# TAUDRIVE M00–M23 Mimari Uyumluluk Denetimi

- **Denetim zamanı:** `2026-12-25 17:33:36 UTC`
- **Referans mimari:** `TAUDRIVE_Entegrasyon/02_Mimari/TAUDRIVE_Sistem_Mimarisi.pdf`, `03_Plan/03_Entegrasyon.md`, `03_Plan/05_Kontrol_Runtime.md`, `04_Moduller/M00.md..M23.md`
- **Kod modülleri (`M00`–`M23`):** `24/24 PASS`
- **Canlı CARLA kapalı çevrim sunucusu (`workers/taudrive_carla_server.py`) sembol referansı:** `20/20` (eksik: `[]`)
- **Vendor kaynak repoları:** `19/19 klonlu` (`19/19 SHA-1 commit eşleşmeli`)
- **Gerçek eğitilmiş M05 AutoE2E checkpoint:** `PRESENT` (`outputs/checkpoints/m05_autoe2e_navsim.pt`)
- **Gerçek eğitilmiş M11 CVaR-PPO checkpoint:** `PRESENT` (`outputs/checkpoints/m11_cvar_ppo_navsim.pt`)
- **Derlenmiş acados C kütüphanesi (`libacados.so`):** `PRESENT`

## Modül Bazlı Denetim ve Gerçeklik Matrisi (`M00`–`M23`)

| Modül | Görev | Dosya | Kod & API | Birim Test | Pipeline (`pipeline.py`) | Canlı CARLA Sembol | Canlı Çalışma Sadakati (Audit) |
|---|---|---|---|---|---|---|---|
| **M00** | Gözlem ve veri kökeni | `src/taudrive/io/observations.py` | PASS | PASS | PASS | REFERENCED (m00.read_batch) | `REAL_CONTRACT (causal cutoff & SHA-256 provenance)` |
| **M01** | Zaman ve koordinat hizalama | `src/taudrive/io/scene.py` | PASS | PASS | PASS | REFERENCED (m01.align) | `PARTIAL_STUB (_TINY_HWC 2x2 placeholder image in C3/C6/C8; 3-cam JPEG in C4 worker)` |
| **M02** | Bağımsız görsel kanıt | `src/taudrive/perception/export.py` | PASS | PASS | PASS | REFERENCED (m02.forward_test) | `PRIVILEGED_GT_ADAPTER (CARLA world actor poses via _bev_provider; UniAD-Tiny ckpt-only)` |
| **M03** | Görsel dil modeli | `src/taudrive/semantics/teacher.py` | PASS | PASS | PASS | REFERENCED (m03.ClaimDraft) | `STATIC_STUB_BYPASS (3 hardcoded JSON ClaimDrafts in live CARLA; real VLM offline only)` |
| **M04** | Yapılandırılmış gerekçe | `src/taudrive/semantics/claims.py` | PASS | PASS | PASS | REFERENCED (m04.parse_claims) | `REAL_CONTRACT (taxonomy parsing & region binding)` |
| **M05** | Beş ufuklu kompakt anlam modeli | `src/taudrive/semantics/compact.py` | PASS | PASS | PASS | REFERENCED (m05_autoe2e, HorizonReasoningHead) | `REAL_NEURAL_GPU (HorizonReasoningHead ckpt on GT-rasterized 14x8x2 grid; scalar to M11)` |
| **M06** | İddia ve kanıt eşleştirme | `src/taudrive/grounding/verify.py` | PASS | PASS | PASS | REFERENCED (m06.ground) | `REAL_CONTRACT (5-status grounding on M04 claims + M23 evidence)` |
| **M07** | Akış eşleme ile plan üretimi | `src/taudrive/planners/flow.py` | PASS | PASS | PASS | REFERENCED (m07.generate_flow) | `KINEMATIC_SURROGATE_C6_C8 (_rollout_along_polyline; real Qwen-Drive-1.0-4B only in C4)` |
| **M08** | Difüzyon ile plan üretimi | `src/taudrive/planners/diffusion.py` | PASS | PASS | PASS | REFERENCED (m08.generate_diffusion) | `KINEMATIC_SURROGATE (_LiveDiffusionBackend ignores pixels in CARLA; real ReCogDrive offline NAVSIM)` |
| **M09** | Ortak aday havuzu | `src/taudrive/planning/canonical.py` | PASS | PASS | PASS | REFERENCED (m09.canonicalize) | `REAL_CONTRACT (40-step @ 0.1 s canonical resampling)` |
| **M10** | Kontrol duyarlı aday değerlendirme | `src/taudrive/planning/features.py` | PASS | PASS | PASS | REFERENCED (m10.score) | `REAL_CONTRACT (clearance, TTC, curvature, road-corridor SDF features)` |
| **M11** | Bellekli risk duyarlı seçici | `src/taudrive/policy/selector.py` | PASS | PASS | PASS | REFERENCED (HybridRiskPolicy, m11.Selector) | `PARTIAL_BYPASS (HybridRiskPolicy runs on GPU, but chosen_idx overridden by rule distance in C6/C8)` |
| **M12** | Sınırlı yörünge düzeltmesi | `src/taudrive/policy/residual.py` | PASS | PASS | PASS | REFERENCED (m12.refine) | `BYPASSED_DOWNSTREAM (m12.refine runs, but accepted_ref.path is regenerated before M14 in C6/C8)` |
| **M13** | Fiziksel uygulanabilirlik ve alternatifler | `src/taudrive/control/supervisor.py` | PASS | PASS | PASS | REFERENCED (m13.check_reference) | `REAL_CONTRACT (check_reference physical corridor & collision supervisor)` |
| **M14** | Dinamik doğrusal olmayan MPC | `src/taudrive/control/nmpc.py` | PASS | PASS | PASS | REFERENCED (m14.Controller, AcadosNMPCBackend) | `REAL_COMPILED_SOLVER (acados SQP-RTI / HPIPM 8-state dynamic bicycle NMPC)` |
| **M15** | Tek araç komut yazıcısı | `src/taudrive/vehicle/writer.py` | PASS | PASS | PASS | REFERENCED (m15.Writer, write_once) | `REAL_CONTRACT (Writer.write_once single-owner actuator command gate)` |
| **M16** | Asenkron çalışma ve bilgi yaşı | `src/taudrive/runtime/scheduler.py` | PASS | PASS | PASS | REFERENCED (m16.Profile) | `BYPASSED_IN_CARLA_SERVER (m16_profile instantiated in reset(); Scheduler.schedule not called live)` |
| **M17** | Karar izi ve yeniden üretim | `src/taudrive/trace/events.py` | PASS | PASS | PASS | REFERENCED (m17.DecisionLog, integrity_report) | `REAL_CONTRACT (SHA-256 DAG integrity_report verified every episode)` |
| **M18** | Karşıolgusal açıklama | `src/taudrive/explain/replay.py` | PASS | PASS | OFFLINE/AUX | OFFLINE_EVAL_MODULE | `OFFLINE_EVAL_MODULE (counterfactual XAI replay)` |
| **M19** | Değerlendirme ve belirsizlik | `src/taudrive/evaluation/metrics.py` | PASS | PASS | OFFLINE/AUX | OFFLINE_EVAL_MODULE | `OFFLINE_EVAL_MODULE (bootstrap CI & protocol metrics)` |
| **M20** | Karşılaştırma adaptörleri | `src/taudrive/baselines/registry.py` | PASS | PASS | OFFLINE/AUX | OFFLINE_EVAL_MODULE | `OFFLINE_EVAL_MODULE (baseline registry & fairness protocol)` |
| **M21** | Veri üretimi ve alan aktarımı | `src/taudrive/data/iteration.py` | PASS | PASS | OFFLINE/AUX | OFFLINE_EVAL_MODULE | `OFFLINE_EVAL_MODULE (dataset iteration & SplitLeakage guard)` |
| **M22** | Bağımsız komut yetkilendirme | `src/taudrive/runtime/guardian.py` | PASS | PASS | PASS | REFERENCED (m22.Guardian, m22.authorize) | `REAL_CONTRACT (Guardian.authorize deadline & generation token enforcement)` |
| **M23** | Kanıtın karar anına taşınması | `src/taudrive/perception/propagate.py` | PASS | PASS | PASS | REFERENCED (m23.propagate) | `REAL_CONTRACT (temporal track propagation & uncertainty envelope)` |

## Mimari Değişmezler (Sistem Mimarisi §A–D)

1. **Tek Yazıcı Kuralı (`M15`):** Araç komutları yalnızca `M15.Writer.write_once()` üzerinden ve `M22.Authorization` jetonu ile gönderilebilir.
2. **Bağımsız Yetkilendirme (`M22`):** `M22.Guardian` çözücüden bağımsızdır; geç kalan (`finish_ns > deadline_ns`), yanlış nesilli (`generation != cycle.generation`), referans uyumsuz veya süresi dolmuş sonuçları reddeder.
3. **Fiziksel Denetçi (`M13`):** `M12` düzeltilmiş yörüngesi fiziksel yol sınırı/eğrilik/çarpışma denetiminden geçemezse önce özgün `M11` adayına, ardından `M10` alternatiflerine, sonra bağımsız güvenli duruş referansına düşer; `M11` eylem alanlarını geriye dönük değiştirmez.
4. **Beş Durumlu Kanıt Doğrulama (`M06`):** `SUPPORTED`, `CONTRADICTED`, `UNKNOWN`, `STALE`, `CONFLICT` ayrımı korunur; örtülü (görünürlüğü `False`) bölgeden yokluk çıkarımı (`SUPPORTED`) yapılamaz (`UNKNOWN` döner).
5. **Kriptografik Karar İzi (`M17`):** Her canlı çevrimde `camera -> observation -> evidence -> claims -> candidate -> reference -> solve -> authorization -> write` zinciri SHA-256 ebeveyn özetleriyle kaydedilir ve `integrity_report()['ok'] == True` doğrulanır.
6. **Gerçek Ağırlıklar & Gerçek Çözücü:** Canlı CARLA sunucusu NAVSIM üzerinde eğitilmiş `M05 AutoE2E HorizonReasoningHead`, `M11 HybridRiskPolicy (CVaR-PPO + GRU)` ve derlenmiş `acados SQP-RTI` 8-durumlu dinamik bisiklet NMPC çözücüsünü çalıştırır.

