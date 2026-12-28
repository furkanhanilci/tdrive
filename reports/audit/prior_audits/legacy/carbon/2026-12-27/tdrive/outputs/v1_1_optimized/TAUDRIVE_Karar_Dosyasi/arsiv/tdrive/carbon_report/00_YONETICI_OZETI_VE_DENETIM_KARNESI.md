# τDRIVE `carbon` Derin Denetim ve Optimizasyon Külliyatı — Yönetici Özeti ve Denetim Karnesi

Bu klasör (`carbon_report/`), τDRIVE otonom sürüş yüksek lisans tezi projesinin (`/home/otonom/Desktop/FH/Academic/Thesis/TAUDRIVE_Entegrasyon` şartnamesi ve `/home/otonom/Desktop/FH/Academic/Thesis/tdrive` entegre kod/deney deposu) **10 bağımsız uzmanlık rolü** ile uçtan uca, kör nokta bırakmadan incelenmesi sonucunda hazırlanmış uzun ve teknik derinliği yüksek rapor setidir.

## Rapor Klasörü İçindekiler (`carbon_report/`)

1. **[00_YONETICI_OZETI_VE_DENETIM_KARNESI.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/00_YONETICI_OZETI_VE_DENETIM_KARNESI.md)** *(Bu dosya)* — Genel denetim karnesi, kırmızı çizgi uyum matrisi, kritik bulguların yönetici özeti ve tüm düzeltmelerin doğrulama tablosu.
2. **[01_PROJE_ENVANTERI_M00_M23_GERCEKLIK_VE_SEMBOL_SOZLUGU.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/01_PROJE_ENVANTERI_M00_M23_GERCEKLIK_VE_SEMBOL_SOZLUGU.md)** — Klasör/varlık envanteri, CARLA 55 / 82 / 258 deney setlerinin soykütüğü, `M00–M23` modüllerinin gerçekte ne çalıştırdığının (Gerçek GPU Ağırlığı vs Derlenmiş Solver vs Ayrıcalıklı Simülatör GT Adaptörü vs Kinematik Vekil vs Statik Stub) satır satır anatomisi, bağımlılık DAG şeması ve sembol/birim sözlüğü.
3. **[02_MIMARI_ALTYAPI_VE_VERI_KOORDINAT_ANALIZI_ROL1_3.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/02_MIMARI_ALTYAPI_VE_VERI_KOORDINAT_ANALIZI_ROL1_3.md)** — `Rol 1 (architect)`, `Rol 2 (sim_infra)` ve `Rol 3 (data_coord)` derin analizleri: `M15` tek-yazıcı sonrası gaz mutasyonu, `ThreadingTCPServer` yarış durumu, `0/0` repo hatası, `ReCogDrive/transformers 5.x` uyumluluğu, `split_manifest.json` içindeki **6 araç oturumunun train/test veri sızıntısı kanıt tablosu** ve CARLA sol-el $\leftrightarrow$ sağ-el `yaw_rate` / hız koordinat dönüşüm türetmeleri.
4. **[03_ALGORITMA_YAZILIM_VE_MATEMATIK_ISTATISTIK_ANALIZI_ROL4_6.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/03_ALGORITMA_YAZILIM_VE_MATEMATIK_ISTATISTIK_ANALIZI_ROL4_6.md)** — `Rol 4 (autonomy_alg)`, `Rol 5 (software_eng)` ve `Rol 6 (math_stats)` derin analizleri: `Qwen-Drive-1.0-4B` `nav_command` vs `driving_command` tersliğinin tüm NAVSIM ve CARLA deneylerine etkisi, `Kinematic_MPC` düz yol `%0 -> %100` IPOPT sınır gevşemesi kanıtı, `C04` hayalet engel çarpışması, `AcadosNMPCBackend` parametre yoksayma ve `ERK` düşük hız özdeğer sertlik ($\lambda$) patlaması, `CVaR-PPO` içinde unutulan `tail_cost_target` ve sıfırlanan GRU `hidden` durumunun matematiksel ispatı.
5. **[04_TEST_ABLASYON_HATA_TAKSONOMISI_VE_VLM_GORSEL_DENETIMI_ROL7_9.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/04_TEST_ABLASYON_HATA_TAKSONOMISI_VE_VLM_GORSEL_DENETIMI_ROL7_9.md)** — `Rol 7 (qa_experiment)`, `Rol 8 (ablation_failure)` ve `Rol 9 (vis_vlm_critic)` derin analizleri: CARLA 0-ilerleme `success=1` hatasının `safe_stop` / `route_completed` / `driving_success` olarak ayrıştırılması, `C11` kör `brake=0.75` baseline handikapı, 258 CARLA ve 62 NAVSIM koşusunun tam hata taksonomisi ve `G01–G45` PNG görsellerinin piksel düzeyinde VLM denetimi (`G15`, `G16`, `G29`, `G35`, `G37`, `G40`, `G43` düzeltmeleri).
6. **[05_PERFORMANS_SOLVER_DERIN_OPTIMIZASYON_EL_KITABI_ROL10.md](file:///home/otonom/Desktop/FH/Academic/Thesis/carbon_report/05_PERFORMANS_SOLVER_DERIN_OPTIMIZASYON_EL_KITABI_ROL10.md)** — `Rol 10 (performans_solver)` salt-okunur optimizasyon el kitabı: sıfır kod/hiperparametre değişikliğiyle üretilmiş 7 ana optimizasyon bölümü ve P0/P1/P2 puanlı uygulama yol haritası.

---

## Denetim Karnesi (10 Uzmanlık Rolü Özeti)

| Rol | Uzmanlık Alanı | Yetki Rejimi | Tespit Edilen Kritik/Orta Bulgu | Doğrudan Düzeltilen Hata | Açık / İnsan Kararı Bekleyen |
|---|---|---|---:|---:|---:|
| **Rol 1** | `architect` — Sistem Mimarı | Kontrol + Düzeltme | 6 | 4 | 2 (`C6/C8` yanal referans & gerçek M07/M08 canlı geçişi) |
| **Rol 2** | `sim_infra` — Simülasyon & Altyapı | Kontrol + Düzeltme | 4 | 3 | 1 (UniAD MMCV / Autoware ROS2 / SimLingo dış varlıkları) |
| **Rol 3** | `data_coord` — Veri & Koordinat | Kontrol + Düzeltme | 4 | 4 | 1 (`split_manifest.json` sızıntısız yeniden eğitim kararı) |
| **Rol 4** | `autonomy_alg` — Algı, Öğrenme & Kontrol | Kontrol + Düzeltme | 5 | 4 | 1 (`Qwen-Drive` NAVSIM öneri JSON'unun GPU'da yeniden üretimi) |
| **Rol 5** | `software_eng` — Araştırma Yazılım Müh. | Kontrol + Düzeltme | 5 | 3 | 2 (Boş kök `.git` başlatımı, `M17` disk akışı) |
| **Rol 6** | `math_stats` — Matematik & İstatistik | Kontrol + Düzeltme | 6 | 4 | 2 (`m11_cvar_ppo_navsim.pt` yeniden eğitimi, v2.1.2 eşli GA) |
| **Rol 7** | `qa_experiment` — Test & Deney Müh. | Kontrol + Düzeltme | 3 | 3 | 0 (`182/182` test `PASS`) |
| **Rol 8** | `ablation_failure` — Ablasyon & Hata | Kontrol + Düzeltme | 4 | 2 | 2 (CARLA 3-seed koşumu ve `C18` görüş+sürtünme ayrımı) |
| **Rol 9** | `vis_vlm_critic` — Görsel & VLM Denetmeni | Kontrol + Düzeltme | 7 | 7 | 0 (`G28/G32/G33` dürüstçe kapsam dışı işaretli) |
| **Rol 10** | `performans_solver` — Çözücü & Performans | **SALT-OKUNUR** | 7 Ana Darboğaz | **0 (Yasak)** | 7 Detaylı P0/P1/P2 Optimizasyon Paketi (`OPT-01..OPT-07`) |
| **TOPLAM** | **10 Bağımsız Uzmanlık Rolü** | **Tam Uyum** | **44 Bulgu + 7 Darboğaz** | **34 Doğrudan Düzeltme** | **Tamamı Kanıtlı ve İzlenebilir** |
