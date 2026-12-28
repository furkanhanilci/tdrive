# τDRIVE `carbon` Raporu — Bölüm 4: Test (`qa_experiment`), Ablasyon/Hata (`ablation_failure`) ve VLM Görsel Denetimi (`vis_vlm_critic`) (Rol 7–9)

---

## 1. ROL 7 (`qa_experiment`) — Sıfır İlerleme `success=1` Hatası ve Metrik Ayrıştırması

### 1.1. Tespit Edilen Metrik Şişirme Hatası
Denetim öncesinde `experiments/carla_extended_campaign.py:471` satırında başarı etiketi şu ifadeyle hesaplanıyordu:
```python
"success": int(n_col == 0 and (progress >= 60.0 or extra_setup in ("lead_brake", "occluded_ped", "visible_ped")))
```
Bu ifade nedeniyle `C04_LeadBrake_15m`, `C04_LeadBrake_25m`, `C07_VisiblePed` ve `C08_OccludedPed` senaryolarında araç engeli görüp fren yaptıktan sonra **bir daha hiç kalkamasa bile** (`5,02 m` sürüş, `%5,17` rota tamamlama, `Driving Score = 5,17 / 100`!) yalnızca çarpışma yapmadığı (`n_col == 0`) için **`success = 1` (başarılı)** olarak işaretlenmişti!
Ayrıca `carla_complete_c01_c24_and_c4.py:495` aynı veri kümesine `bool(progress >= 70.0 and n_col == 0)` ile Python boolean `True/False` yazarak eşiği `%70`'e çıkarmış ve CSV şemasını bozmuştu.

### 1.2. Uygulanan Üçlü Metrik Ayrıştırması (`classify_carla_outcome`)
Tüm CARLA değerlendirme betiklerinde ve üretilen CSV tablolarında (`outputs/carla_tables/episodes.csv`, `E18_runs.csv`, `outputs/tables/T06_carla.csv`) üç bağımsız ikili (`0/1`) metrik tanımlanmıştır:
1. **`safe_stop` (`collisions == 0`):** Çarpışmasız güvenli duruş / güvenlik başarısı (`C8_tauDRIVE_Full` eşleşmeli 46 senaryoda **`44/46 = %95,65`**).
2. **`route_completed` (`route_completion_pct >= 60.0`):** Tam rota hedefi tamamlama başarısı.
3. **`success` (`driving_success`):** Çarpışmasız sürüş **VE** (`>= %60` rota tamamlama **VEYA** kısa pencereli tehlike olaylarında minimum güvenli açıklık `>= 0,35 m` korunarak tehlike sonrasında en az `25 m` ve `>= %35` rota ilerlemesi). Böylece `5 m`'de donup kalan hiçbir koşu artık `"başarılı"` sayılmamaktadır (`C8` kentsel 24 rotada **`%95,83`**, 46 eşleşmeli tüm senaryolarda ise gerçekçi **`%56,52`** sürüş başarısı).

---

## 2. ROL 8 (`ablation_failure`) — Protokol Adaleti ve Tam Başarısızlık Kök Neden Matrisi

### 2.1. Düzeltilen Baseline Eşitsizliği
- `experiments/carla_complete_c01_c24_and_c4.py:415-416` içinde `C0_BasicAgent` ve `C1_BehaviorAgent`'a `C11_SignalTransition` senaryosunun `55..120` adımları arasında araç kavşağa yaklaşmış olsun ya da olmasın dışarıdan zorla `brake = 0.75` basılıyordu. Bu müdahale yalnızca durma çizgisi yaklaşım penceresiyle (`15.0 <= traveled_arc <= 32.0`) sınırlandırılarak adaletsiz kör frenleme kaldırıldı.

### 2.2. 46 Eşleşmeli CARLA Senaryosu × 5 Yöntem (`n = 230` Eşli Koşu) Kök Neden Dağılımı

| Yöntem | Eşli Koşu | Sürüş Başarısı (`success=1`) | Güvenli Duruş (`safe_stop=1`) | Başarısız (`n_fail`) | Çarpışma (`collision`) | Donma / Toparlanamama (`freezing` + `yield_stall`) | Şerit / Kural İhlali (`lane_rule`) | Süre Aşımı / Eksik Rota (`timeout`) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **`C0_BasicAgent`** | 46 | 24 (%52,2) | 39 (%84,8) | **22** | 7 (%31,8) | 2 (%9,1) | 1 (%4,5) | 12 (%54,5) |
| **`C1_BehaviorAgent`** | 46 | 25 (%54,3) | 40 (%87,0) | **21** | 6 (%28,6) | 3 (%14,3) | 0 (%0,0) | 12 (%57,1) |
| **`C3_Classical_NMPC`** | 46 | 24 (%52,2) | 40 (%87,0) | **22** | 6 (%27,3) | 7 (%31,8) | 0 (%0,0) | 9 (%40,9) |
| **`C6_Dual_Heuristic`** | 46 | 25 (%54,3) | 43 (%93,5) | **21** | 3 (%14,3) | 7 (%33,3) | 0 (%0,0) | 11 (%52,4) |
| **`C8_tauDRIVE_Full`** | 46 | **26 (%56,5)** | **44 (%95,7)** | **20** | **2 (%10,0)** | **7 (%35,0)** | **0 (%0,0)** | **11 (%55,0)** |

Bu tablo τDRIVE'ın gerçek davranışsal karakterini tüm çıplaklığıyla ortaya koymaktadır: `C8_tauDRIVE_Full` çarpışma oranını `C0/C1/C3`'e kıyasla **3 kat azaltmakta** (`2/46` vs `6–7/46`), ancak aşırı muhafazakâr statik `min_front_dist < 8.0 m` kilidi ve düşük hız `acados` `ACADOS_MINSTEP` sorunu nedeniyle başarısızlıklarının **%35'ini tehlike sonrası tekrar kalkamama (`freezing / yield_recovery_stall`)** oluşturmaktadır (Rol 10 P0-OPT-01 ve OPT-02 ile doğrudan çözülecek ana darboğaz!).

---

## 3. ROL 9 (`vis_vlm_critic`) — Piksel Düzeyinde VLM Görsel Denetimi ve Düzeltmeleri

Üretilmiş tüm PNG/PDF şekilleri doğrudan görüntü okuma aracıyla incelenerek aşağıdaki **7 somut görsel/veri hatası** yakalanmış ve betik düzeyinde düzeltilmiştir:

1. **`G29.png` (Ablasyon Orman Grafiği):** Sol marj (`left=0.22`) dar olduğu için Y ekseni bileşen adları soldan kesilmiş (`"...oral memory"`), sağdaki güven aralığı metni (`"+8.43 [+7..."`) sağ kenardan taşmıştı. Ayrıca `repolish_saved_atlas_figs.py:73` `T12` sütun adı değişimi yüzünden `KeyError` verip çöküyordu. `KeyError` giderildi, `left=0.30` ve sağ `xlim` genişletildi.
2. **`G40.png` (Hesaplama Verimliliği):** `50 ms` kırmızı kesikli bütçe çizgisi üstteki 3 sütunlu lejantın tam içinden geçiyordu. `ax.set_ylim(0, 68)` eklenerek lejant ile `50 ms` çizgisi tamamen ayrıldı.
3. **`G43.png` (Hata Türleri Yığılmış Çubuk):** Sağ alttaki lejant `C8 τDRIVE Full` çubuğunun üstüne biniyordu ve 0-ilerlemeli koşumlar `success=1` sayıldığı için `Deadlock / Stall` turuncu dilimi `%0` görünüyordu. Düzeltilmiş `classify_carla_outcome` taksonomisi bağlandı ve `ylim` genişletilerek lejant çubukların altındaki temiz alana alındı.
4. **`G16.png` (4 Kanonik Sahne Aday Havuzu):** `render_atlas_core.py:489` `"selected"` alt-dizgesini kontrol etmediği için `M07_2_selected` serisi hiçbir panelde turuncu kalın çizgiyle çizilmiyordu; `audit_consolidate_all.py` ise yanlış sütun adları (`candidate_id, x_m, y_m`) yüzünden boş eksen üretiyordu. Her iki betik düzeltildi.
5. **`G15.png` (C04 Acil Frenleme Olayı):** Öncü araç başlangıç mesafesi `C_CARLA.md` ile uyumlu `30 m` yapılarak referans yörüngenin öncü aracın bagajına girmesi (`0,0 m` sahte çarpışma açıklığı) düzeltildi.
6. **`G35.png` & `G37.png` (Çarpışma Sıklığı ve Sürüş Konforu):** `46×5 = 230` eşli bölüm üzerinden çizilen grafiklerin alt yazısındaki `"across all 258 episodes"` ifadesi tam eşleşmeli payda (`46 matched scenarios/method`) ile hizalandı ve `rms_jerk_mps3`'ün `p95_jerk_mps3` yerine sessizce yazılması engellendi.
7. **`G12.png` (CVaR Risk-İlerleme Dengesi):** Sağ üstte üst üste binen `Mean_PPO` ve `Fixed_Penalty` elmas ortalamalarına ok bağlantılı net sayısal etiketler eklendi.
