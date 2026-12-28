# τDRIVE `carbon` Raporu — Bölüm 1: Tam Proje Envanteri, M00–M23 Gerçeklik Matrisi ve Sembol Sözlüğü

## 1. Proje Ağacı ve Varlık Envanteri

`/home/otonom/Desktop/FH/Academic/Thesis` kök dizini altında iki ana bileşen yer almaktadır:

### 1.1. Referans Şartname Paketi (`TAUDRIVE_Entegrasyon/`)
- **`01_Dokuman/` & `02_Mimari/`**: Sistem mimarisi PDF ve kavramsal tasarım belgeleri.
- **`03_Plan/01..07.md`**:
  - `01_Yol_Haritasi.md`: Faz 0–10 geliştirme kapıları (`G0–G7`).
  - `02_Kaynaklar.md`: Dış model ve veri kaynakları kataloğu.
  - `03_Entegrasyon.md`: Üç dallı (`M02+M23` fiziksel kanıt, `M03..M06` semantik doğrulama, `M07..M10` heterojen aday havuzu) hibrit mimari sözleşmeleri.
  - `04_Ogrenme.md`: M05 beş ufuklu semantik başlık, Platt kalibrasyonu, M11 hibrit kategorik + sıkıştırılmış-Gauss (`tanh`) CVaR-PPO ve Rockafellar-Uryasev dual güncelleme denklemleri.
  - `05_Kontrol_Runtime.md`: 8 durumlu dinamik/kinematik harmanlı bisiklet NMPC (`M14`), fiziksel denetçi (`M13`), bağımsız yetki bekçisi (`M22`), tek yazıcı (`M15`), asenkron çalışma profilleri (`P0–P3`, `M16`) ve SHA-256 karar izi (`M17`).
  - `06_Deneyler.md` & `07_Karar_Analizi.md`: `E1–E18` deney protokolleri, `T01–T18` tabloları ve `G01–G45` yayın grafikleri şartnamesi.
- **`04_Moduller/M00.md..M23.md`**: 24 modülün her biri için girdi/çıktı, kabul testi ve hata ayırma kuralları.
- **`05_Sablonlar/source_pins.json`**: 19 açık kaynak reponun (`Qwen-Drive-1.0`, `recogdrive`, `auto_e2e`, `acados`, `navsim_v1.1`, `navsim_v2.1.2`, `Bench2Drive`, `UniAD` vb.) tam SHA-1 commit pinleri.

### 1.2. Entegre Uygulama Deposu (`tdrive/`)
- **`src/taudrive/` (`29` Python dosyası)**: 24 modülün (`M00–M23`) saf sözleşme, veri şeması, fiziksel kontrol, kriptografik iz ve değerlendirme gerçeklemeleri.
- **`workers/` (`9` Python dosyası)**:
  - `solver.py`: Derlenmiş `AcadosNMPCBackend` (`SQP_RTI` + `PARTIAL_CONDENSING_HPIPM`) ve `casadi_nmpc_backend` (`IPOPT`).
  - `taudrive_carla_server.py`: Port `9105` üzerinde çalışan canlı CARLA `TAUDRIVE_FULL_M00_M23_ACADOS` TCP karar sunucusu (`1.570+` satır).
  - `qwen_drive_carla_worker.py`: Port `9106` üzerinde `envs/qwen_drive` ortamında gerçek `Qwen-Drive-1.0-4B` (`planner-rl`, `bfloat16`) koşturan canlı 3-kamera CARLA `C4` işçisi.
  - `auto_e2e_bridge.py`: `AutowareFoundation/auto_e2e` ağırlıkları ve `HorizonReasoningHead` (`M05`) köprüsü.
  - `bev.py`, `flow.py`, `diffusion.py`, `teacher.py`: Çevrimdışı fixture/test vekil işçileri.
- **`models/` (`DATADRIVE1` sembolik bağları + SHA-256 `weights_manifest.json`)**:
  1. `qwen_drive_1_0_4b` (`Qwen/Qwen-Drive-1.0-4B`, `planner-rl` & `planner-sft`, 723 tensör) — **Gerçek GPU çıkarımında aktif (`NAVSIM N3/N5/N8`, `CARLA C4`, `T12`)**.
  2. `recogdrive_2b_rl` + `recogdrive_vlm_2b` (`ReCogDrive_Diffusion_Planner_2B_RL.ckpt`, 694 tensör + `InternVLChatModel`, 1536 gizli boyut) — **Çevrimdışı NAVSIM (`N4/N5/N8`) ve `T12` (`InternVL-2B`) GPU çıkarımında aktif; CARLA'da (`C5/C6/C8`) çalıştırılmıyor**.
  3. `auto_e2e` (`kitscenes-epoch-5`, `nuplan-epoch-5`, 639 tensör, 0 ön-eğitimli muhakeme anahtarı) + yerel eğitilmiş `outputs/checkpoints/m05_autoe2e_navsim.pt` — **NAVSIM `E4/E5` ve canlı CARLA `M05` üzerinde aktif (fakat GT-BEV öznitelikleriyle)**.
  4. `bench2drive_zoo/uniad_tiny_b2d.pth` (`2.021` tensör, `872,55 MB`) — **YALNIZCA CHECKPOINT DOĞRULANDI (`torch.load`); `mmcv/mmdet3d` çalışma ortamı olmadığı için hiçbir deneyde ileri besleme (forward pass) çalıştırılmadı**.
  5. `traffic_light_classifier` (`7` adet Autoware MobileNetV2 `.onnx` dosyası) — **YALNIZCA DOSYA DOĞRULANDI; canlı CARLA'da ONNX çıkarımı yerine simülatör trafik ışığı durumu kullanılıyor**.
- **`envs/` ve Benchmark Sanal Ortamları (`6` yalıtılmış Python ortamı + ana `.venv`)**:
  - `tdrive/.venv` (`Python 3.10.12`, PyTorch+CUDA, CasADi, `acados_template`, `pytest`),
  - `tdrive/envs/{qwen_drive, recogdrive, auto_e2e}` (`Python 3.10.12`),
  - `ResearchLab/.../envs/{navsim_v1.1, navsim_v2.1.2}` (`Python 3.9.25`),
  - `ResearchLab/.../envs/Bench2Drive` (`Python 3.8.20`).

---

## 2. CARLA Deney Setlerinin (55, 82 ve 258 Bölüm) Tam Soykütüğü

Denetim sırasında diskteki JSON/CSV kayıtları ve geçmiş denetim dokümanları çapraz kontrol edilerek üç CARLA deney setinin tam ilişkisi ortaya çıkarılmıştır:

1. **55 Bölümlük İlk Canlı Kampanya ([outputs/carla_live_full_eval.json](file:///home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_live_full_eval.json)):**
   - `carla_real_closed_loop.py` tarafından `7` haritada (`Town01, Town02, Town04, Town05, Town06, Town07, Town10HD_Opt`) `140` adım (`7,0 s`) ufukla üretilmiştir.
   - Bu sette rota tamamlama paydası `min(max(route_len, 25.0), 45.0)` (`45 m` tavan!) olarak sınırlandığı için araç `41 m` gittiğinde `%91+` tamamlama almış; toplam sürüş mesafesi yöntem başına yalnızca **~382 m – 450 m** mertebesinde kalmıştır.
2. **82 Bölümlük Ara Kampanya ([docs/FULL_AUDIT_G0_G7.md:35](file:///home/otonom/Desktop/FH/Academic/Thesis/tdrive/docs/FULL_AUDIT_G0_G7.md#L35)):**
   - `carla_extended_campaign.py`'nin ilk koşusunda `8` şehirde tek rota + `Town04` özel senaryolarıyla üretilen **82 bölümlük** (`~918 m` toplam mesafeli) ara durumdur; `FULL_AUDIT_G0_G7.md` yazıldıktan sonra aynı çıktı dosyası (`outputs/carla_extended_eval.json`) üzerine `carla_balance_all_methods.py` ve `carla_complete_c01_c24_and_c4.py` ile eklemeler yapılarak 258 bölüme büyütülmüştür.
3. **258 Bölümlük Genişletilmiş Kampanya ([outputs/carla_extended_eval.json](file:///home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_extended_eval.json), [E18_runs.csv](file:///home/otonom/Desktop/FH/Academic/Thesis/tdrive/outputs/carla_tables/E18_runs.csv)):**
   - `8` şehir × `3` rota (`24` kentsel rota, `280` adım = `14,0 s`) + `Town04` hava durumu (`HeavyRain/Fog/Night` × 2 rota) + `C04..C20` kritik mikro-senaryolar:
     - `C0_BasicAgent`: `46` bölüm (`2,87 km`),
     - `C1_BehaviorAgent`: `46` bölüm (`2,81 km`),
     - `C3_Classical_NMPC`: `53` bölüm (`46` eşleşmeli = `2,51 km`),
     - `C6_Dual_Heuristic`: `53` bölüm (`46` eşleşmeli = `2,45 km`),
     - `C8_tauDRIVE_Full`: `53` bölüm (`46` eşleşmeli = `2,48 km`),
     - `C4_QwenDrive_acados_NMPC`: `7` bölüm (`0,24 km` — gerçek 3-kamera `Qwen-Drive-1.0-4B` @ 5 Hz + `acados`).

---

## 3. `TAUDRIVE_FULL_M00_M23_ACADOS` İçindeki Gerçek vs. Vekil (Surrogate) Ayrımları

Tez savunmasında hakemlerin en sert sorgulayacağı nokta, **hangi modülün gerçekten sinirsel/fiziksel çıkarım yaptığı, hangisinin simülatör GT verisiyle veya kinematik vekille beslendiğidir**:

1. **Canlı CARLA `C3`, `C6`, `C8` Koşumlarında Kamera Pikseli Kullanılmamaktadır:**
   - `M01` içine `_TINY_HWC` (`2×2` sabit gri piksel) verilmekte; `M02` içinde `UniAD-Tiny` yerine CARLA `world.get_actors()` listesinden çekilen simülatör GT konum ve hızları (`actors_payload`) kullanılmaktadır.
   - `M07` (`_LiveFlowWorker`) ve `M08` (`_LiveDiffusionBackend`) canlı CARLA `C6` ve `C8` modlarında **ne `Qwen-Drive-1.0-4B` ne de `ReCogDrive-2B-RL` çalıştırmaktadır**; her ikisi de `GlobalRoutePlanner` merkez çizgisi etrafında farklı hedef hız ve yanal ofsetlerle (`-0.75 m .. +0.75 m`) kinematik `_rollout_along_polyline` adayları üretmektedir.
   - Buna karşın **NAVSIM v1.1 ve v2.1.2 (`N3`, `N4`, `N5`, `N8`)** deneylerinde **gerçek `Qwen-Drive-1.0-4B` (3 kamera × 4 kare) ve gerçek `ReCogDrive-2B-RL` (ön kamera + InternVL-2B + DiT difüzyon başlığı)** 62/62 logun tamamında GPU üzerinde gerçekten koşturulmuştur!
2. **NAVSIM `N8` Koşumlarında İse Tersine `M02`, `M05`, `M06`, `M11`, `M12` Çağrılmamaktadır:**
   - `e2_score_navsim_hetero_dual.py` içinde gerçek Flow A (`K=6`) + gerçek Diffusion B (`K=6`) birleşik havuzu (`K=12`) oluşturulmakta, ancak seçim aşamasında `M05/M06/M11` yerine yalnızca yörünge sarsımı, ivmesi, hız sürekliliği ve havuz ortalamasına yakınlığı ölçen 6-terimli `_select_candidate(..., risk_aware=True)` fonksiyonu çalıştırılmaktadır.
3. **Gerçekten Her İki Dünyada veya Uçtan Uca Doğrulanan Çekirdek Bileşenler:**
   - `M00` nedensel zaman kesimi, `M04/M06` beş durumlu (`SUPPORTED/CONTRADICTED/UNKNOWN/STALE/CONFLICT`) kanıt doğrulama mantığı, `M09/M10` kanonik aday puanlama, `M13` fiziksel koridor/çarpışma denetçisi, `M14` derlenmiş `acados` 8-durumlu dinamik bisiklet çözücüsü, `M22` bağımsız süre/nesil yetki bekçisi, `M15` tek-yazıcı kapısı, `M23` iz ileri taşıma ve `M17` kriptografik SHA-256 karar izi DAG yapısı **%100 gerçek, deterministik ve `182/182` birim/entegrasyon testiyle doğrulanmış** durumdadır.
