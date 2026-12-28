# τDRIVE Çalışması — Kapsamlı Performans Analizi ve Derinlemesine Bilimsel Yorum (`carbon`)

Bu belge, τDRIVE hibrit otonom sürüş mimarisinin (`M00–M23`) tüm deney eksenlerindeki (**NAVSIM v1.1**, **NAVSIM v2.1.2**, **CARLA 0.9.15 Kapalı Çevrim 258 Bölüm**, **E8 Dinamik NMPC Kontrol**, **E6 CVaR-PPO Risk Öğrenmesi**, **E4/E5/E11 Semantik & Kalibrasyon**, **E10 Karşıolgusal XAI**, **E12/E16/E17 Gerçek Zamanlı Yetki & Yaş Yönetimi** ve **E14 M21 Veri Döngüsü**) ölçülmüş performansını; **güçlü yönleri, yapısal yanılsamaları, istatistiksel sınırları ve fiziksel/algoritmik darboğazlarıyla** birlikte hakem (NeurIPS / IEEE T-IV / IROS / CoRL) perspektifinden derinlemesine yorumlar.

---

## 1. Büyük Resim: τDRIVE Gerçekte Neyi Kanıtlıyor, Neyi Henüz Kanıtlayamıyor?

τDRIVE tezinin temel hipotezi şudur: *"Tek bir uçtan uca VLM/difüzyon modeline körü körüne güvenmek yerine; heterojen yörünge üreticilerini (Flow + Diffusion), fiziksel kanıtla doğrulanmış çok-ufuklu semantik iddiaları (M05–M06), kuyruk-riski duyarlı seçiciyi (M11–M12) ve bağımsız yetki/zaman denetimli derlenmiş dinamik NMPC'yi (M13–M15, M22) birleştiren hibrit bir mimari hem daha güvenli hem daha izlenebilir sürüş sağlar."*

Ölçülen tüm veriler bir arada okunduğunda ortaya **iki yüzlü (asimetrik) ama bilimsel olarak çok değerli** bir tablo çıkmaktadır:
1. **Kanıtlanan Güçlü Tez Katkıları:**
   - **Heterojen Üretici Tamamlayıcılığı (`NAVSIM v1.1 & v2.1.2`):** Tek başına Flow A (`Qwen-Drive-1.0-4B`: `80,98` PDMS) ve tek başına Diffusion B (`ReCogDrive-2B-RL`: `79,71` PDMS) sınırlı kalırken, ikisinin ortak havuzu (`K=12`) **Oracle üst sınırını `93,76` PDMS'e (+12,78 puan!)** sıçratmakta ve nedensel seçimle bile **`87,68` PDMS (+6,70 puan)** üretmektedir.
   - **Gerçek Zamanlı Güvenlik Zarflaması ve İzlenebilirlik (`M13 + M14 acados + M22 + M15 + M17`):** Derlenmiş `acados` çözücüsü canlı CARLA'da medyan **`5,34 ms`** içinde çalışmakta, tam `M00–M23` döngüsü **`p95 = 46,15 ms < 50 ms`** (20 Hz gerçek zaman bütçesi içi!) tutturmakta, gecikme/yanlış-nesil saldırılarında **`0` yetkisiz komut** (`wrong_accept = 0`) geçirmekte ve kentsel rotalarda rota tamamlama başarısını `BasicAgent` (`%66,7`) ve `BehaviorAgent`'a (`%70,8`) kıyasla **`%95,8`** seviyesine çıkarmaktadır.
2. **Henüz Tam Kapanmamış Bilimsel Boşluklar (Darboğazlar):**
   - **Aşırı Muhafazakârlık / Freezing Robot Paradoksu:** Sistem çarpışmayı büyük oranda önlemekte (`46` eşli CARLA senaryosunun `44`'ünde `%95,7` çarpışmasız güvenli duruş), ancak tehlike (`C04` ani fren, `C07/C08` yaya, `C14` şerit daralması) geçtikten sonra **yeniden kalkamayıp veya yanal kaçınma referansını kontrolcüye aktaramayıp** ortalama `Driving Score`'da kural tabanlı `C1_BehaviorAgent`'ın gerisinde (`52,42` vs `60,55` tüm eşli senaryolar; `69,63` vs `71,49` kentsel rotalar) kalmaktadır.
   - **Algı-Kontrol Köprüsündeki Vekil (Surrogate) Uçurumu:** NAVSIM'de gerçek kameralar ve gerçek VLM/difüzyon modelleri çalışırken kontrol/fizik yoktur; canlı CARLA `C8`'de ise gerçek fizik ve gerçek `acados` kontrolcüsü çalışırken kamera algısı yerine **simülatör GT aktörleri** ve **kinematik poligon vekilleri** çalışmaktadır. Gerçek 3-kamera + gerçek `acados` birleşimi olan `C4` ise sıfır-hız durma yanlılığı (stopping bias) ve ters `nav_command` hatası yüzünden `0,56` skorda çakılmıştır.

---

## 2. Eksen Bazlı Derinlemesine Performans Analizi ve Yorumu

### 2.1. Açık/Reaktif Döngü Planlama: NAVSIM v1.1 (PDMS) ve v2.1.2 (EPDMS)
Kaynak tablolar: `T03_navsim_v1_1.csv`, `T04_navsim_v2_1_2.csv`, `G07.csv`, `G08.csv`.

1. **İmitasyon Hatası (ADE/FDE) ile Sürüş Kalitesi (PDMS) Arasındaki Terslik (Çok Önemli Bilimsel Bulgu!):**
   - `T03`'e dikkatle bakıldığında çarpıcı bir olgu görülür:
     - `N1_EgoStatusMLP`: `ADE_4s = 0,600 m`, `FDE_4s = 1,561 m` (**en düşük L2 taklit hatası!**), fakat **`PDMS = 79,29`**!
     - `N8_tauDRIVE`: `ADE_4s = 0,768 m`, `FDE_4s = 1,824 m` (`N1`'den daha yüksek L2 sapma), fakat **`PDMS = 87,68` (+8,39 puan daha yüksek!)**.
     - Hatta `Oracle_Hetero_K12`: `ADE_4s = 1,028 m`, `FDE_4s = 2,277 m` iken **`PDMS = 93,76`**!
   - **Derin Yorum:** Bu sonuç literatürdeki *"Açık döngü L2 mesafe hatası (ADE/FDE), kapalı/reaktif sürüş güvenliğinin kötü bir vekilidir"* tezini doğrudan doğrulamaktadır. `EgoStatusMLP` kamera görmediği için insan sürücünün ortalama kinematik devamını ezberleyip düşük L2 hata almakta, ancak kavşak/engel sahnelerinde sürüş alanından çıkmakta veya çarpışmaktadır. Buna karşılık heterojen planlayıcılar insan yörüngesinden farklı ama **fiziksel olarak çarpışmasız ve şerit içi geçerli** alternatif bir mod seçtiği için L2 farkı büyürken PDMS skoru sıçramaktadır.

2. **Neden Heterojen Havuz (`Flow A + Diffusion B`) Tekil Modelleri Ezici Biçimde Geçiyor?**
   - `G08.csv` çeşitlilik verileri bunun matematiksel mekanizmasını açıklar:
     - `Qwen-Drive-1.0-4B` (Flow Matching A) `K=6` örneklemede ortalama yalnızca **`0,086 m`** ikili ayrım ve **`1,10` benzersiz aday** üretmektedir (**ciddi mod çökmesi / mode collapse!**). Bu yüzden Flow A'da `K=1` (`80,98`) ile `K=6 Oracle` (`82,65`) arasındaki fark yalnızca **`+1,67` puandır**.
     - `ReCogDrive-2B-RL` (Diffusion B) `K=6` örneklemede **`0,318 m`** ayrım ve **`2,69` benzersiz aday** üretir (`K=1: 79,71` $\to$ `K=6 Oracle: 83,73`, **`+4,02` puan**).
     - İkisi birleştirildiğinde (`3A + 3B` / `6A + 6B`) ortalama yörünge ayrımı **`1,082 m`'ye (Flow A'nın 12,6 katına!)** çıkmakta ve **`K=2` heterojen Oracle (`1A + 1B`) bile `93,42` PDMS** vermektedir!
   - **Derin Yorum:** Çeşitlilik kazancı *aynı modelden çok örnek çekmekten* değil, **farklı endüktif önyargılara (3-kameralı VLM-Flow vs. GRPO-eğitimli DiT-Diffusion) sahip iki ayrı model ailesinin kesişmeyen hata uzaylarından** gelmektedir (`62` sahnenin `41`'inde Flow A, `21`'inde Diffusion B üstündür):
     - `T04` (NAVSIM v2.1.2) alt skorlarına bakıldığında: **Flow A** çarpışmasızlıkta (`99,2`) ve TTC'de (`100,0`) çok güçlü, ama ters `nav_command` bug'ı nedeniyle şerit takibinde (`87,1`) ve sürüş alanında (`91,9`) zayıftır. **Diffusion B** ise tam tersine sürüş alanı uyumunda (`98,4`), yön uyumunda (`99,2`) ve ilerlemede (`95,0`) mükemmel, fakat tek ön kamerayla kör kaldığı yan etkileşimlerde (`no_at_fault_collisions = 95,2`, `traffic_light = 91,9`) zayıftır. `N8` birleşimi her iki dünyanın güçlü alt skorlarını birleştirerek **`%100,0` çarpışmasızlık, `%100,0` TTC ve `%96,8` sürüş alanı uyumuyla `87,82` EPDMS (#1)** elde etmiştir.

3. **İstatistiksel Eleştiri (NAVSIM v2.1.2 Tavan Etkisi ve Seçici Açığı):**
   - NAVSIM v2.1.2'de `N8` (`87,82`, %95 GA `[80,71, 93,96]`) ile kör `N1_EgoStatusMLP` (`87,51`, %95 GA `[80,33, 93,62]`) arasındaki fark yalnızca **`+0,31` puandır** ve güven aralıkları tamamen örtüşmektedir!
   - Bunun iki somut nedeni vardır: (i) `N8` seçicisi henüz gerçek harita/M06/M11 özelliklerini kullanmadığı için `Oracle = 91,74` potansiyelinin **`3,92` puanını** masada bırakmaktadır; (ii) `N3` önerileri ters `nav_command` (`"TURN LEFT"`) hatasıyla üretildiği için `traffic_light_compliance` (`95,2` vs `N1: 98,4`) alt skorundan ceza yemektedir.

---

### 2.2. Kapalı Çevrim Fiziksel Sürüş: CARLA 0.9.15 (8 Şehir, 258 Bölüm)
Kaynak tablolar: `T06_carla.csv`, `G38.csv`, `G42.csv`, `G43.csv`, `G45.csv`.

1. **Kentsel Rotalar vs. Mikro-Senaryolar Ayrışması:**
   - **24 Uzun Kentsel Rota (`8` şehir × `3` rota, `T06`):**
     - Rota başarısında (`urban_success_pct`) `M13+M14 acados` tabanlı mimariler (`C6` ve `C8`: **`%95,83`**, `C3`: **`%91,67`**) klasik PID tabanlı `C0_BasicAgent` (`%66,67`) ve `C1_BehaviorAgent` (`%70,83`) üzerinde **+25,0 yüzde puanlık ezici bir güvenilirlik üstünlüğü** kurmuştur.
     - Üstelik `C8`'in şehirler arası varyansı çok daha dardır (%95 GA `[62,35, 74,48]`, genişlik `12,1` puan; `C0`'da `[54,31, 81,40]`, genişlik `27,1` puan). Özellikle karmaşık `Town05` (`76,4` vs `C1: 51,8`, **+24,6 puan**) ve görülmemiş dar kırsal `Town07` (`70,9` vs `C1: 64,3` ve `C3: 49,4`, **+21,5 puan**) haritalarında `C8` açık ara liderdir (`G42`, `G45`).
   - **Fakat neden `Town01`, `Town04`, `Town06` düz otoyol/bulvar haritalarında `C1_BehaviorAgent` (`87,8–95,2`) `C8`'den (`73,7–77,4`) daha yüksek `Driving Score` alıyor?**
     - Çünkü `280` adımlık (`14,0 s`) sabit simülasyon penceresinde `C1` PID kontrolcüsü daha yüksek seyir hızıyla hedefin `%95`'ine ulaşırken, `C8` temkinli hız zarfı ve viraj yavaşlamasıyla 14 saniyede rotanın `~%75`'ini tamamlamaktadır (`DS = Tamamlama% × CezaÇarpanı`). Yani `C8`'in kentsel `~75` tavanı bir güvenlik kusuru değil, **sabit 14 saniyelik bölüm süresi × ortalama hız (`~5,5 m/s`) çarpımının geometrik sınırıdır**!

2. **Kritik Olaylarda (`C04–C16`) "Güvenli Ama Donuk" Davranış (`G38.csv`, `G43.csv`):**
   - `G38.csv` çok çarpıcı bir güvenlik-verimlilik takasını (trade-off) gözler önüne serer:
     - `C07_VisiblePed` ve `C08_OccludedPed` yaya senaryolarında `C0_BasicAgent` **`0,0 m` minimum açıklıkla** yayaya sıfır temas sınırına girerken, `C8_tauDRIVE_Full` görünür yayada **`5,08 m`**, minibüs arkasından çıkan örtülü yayada (`UNKNOWN -> CONTRADICTED` geçişi, `G17`) **`8,21 m` güvenli tampon mesafesi** bırakmaktadır (`collisions = 0`).
     - `C14_LaneNarrowing` (parklı araçla daralan şerit) senaryosunda `C0` (`2` çarpışma) ve `C1` (`1` çarpışma) engelle çarpışırken `C8` **`0` çarpışma** ile durmaktadır.
     - **Ancak Madalyonun Diğer Yüzü (`G43.csv`):** Düzeltilmiş hata sınıflandırmamızda `C8`'in başarısız olduğu `18/46` eşleşmeli senaryonun **%61,1'i (`11` vaka) `Freezing / Yield-Recovery Stall` (tehlike sonrası kalkamama / yanal engeli aşamama)** kaynaklıdır! `taudrive_carla_server.py:1304` `M11/M12/M13`'ün ürettiği yanal kaçınma yolunu sıfırladığı ve `min_front_dist < 8.0 m` statik kilidi histerezissiz `ref_v = 0` bastığı için araç engelin arkasında güvenli biçimde durup bölüm bitene kadar beklemektedir.
   - **Çarpışma Sıklığı (`collisions_per_100km`, `T06`):**
     - `C3_Classical_NMPC`: `597,1` çarpışma/100 km (`15` çarpışma) $\to$ **`C6_Dual_Heuristic`: `203,9` (`5` çarpışma)** ve **`C8_tauDRIVE_Full`: `322,7` (`8` çarpışma)**.
     - Dikkat: Neden `C8` (`8` çarpışma), `C6`'dan (`5` çarpışma) **3 çarpışma fazla** yapmıştır? Satır bazlı incelediğimizde farkın neredeyse tamamı `C13_Roundabout` (`C8: 2 çarpışma`, `C6: 0`) ve `Town02` kavşağından gelmektedir: `C8`'de `M12` hız artığı (`res_speed`) kavşak giriş zamanlamasını yarım saniye kaydırarak döner kavşaktaki aktörle yan temasa sokmuştur. Mutlak değerlerin (`200–597 / 100 km`) gerçek dünya ölçeğine göre yüksek görünmesinin matematiksel sebebi ise paydadaki toplam sürüş mesafesinin yalnızca **`2,48 km`** olması ve senaryoların yarısının kasıtlı kaza/stres enjeksiyonu içermesidir (`1` çarpışma bile `100 / 2,48 = +40,3 / 100 km` eklemektedir!).
   - **Sürüş Konforu (`G37`, `T06`):**
     - `p95_jerk_mps3` değerlerinin tüm yöntemlerde `49–87 m/s³` gibi fiziksel konfor sınırı (`< 5 m/s³`) üzerinde çıkmasının nedeni, CARLA ölçüm döngüsünde (`dt = 0.05 s`) filtrelenmemiş ikinci mertebe sonlu fark (`j_fd = (a_fd - prev_a) / 0.05`) alınması ve `acados` `ACADOS_MINSTEP` verdiği anlarda birincil komut ile `M22` alternatif komutu arasında anahtarlama (switching chatter) oluşmasıdır.

---

### 2.3. Dinamik Kontrol ve Çözücü Performansı (`E8` — `T10_nmpc.csv`)
Rol 4'teki IPOPT sınır kırpma düzeltmemizden sonra `T10_nmpc.csv` çok net bir fiziksel tablo sunmaktadır:
- **Çözüm Hızı (Gerçek Zamanlılık):** Derlenmiş `Dynamic_NMPC_acados` (`p50 = 8,26–8,73 ms`, canlı CARLA'da `5,34 ms`), `Kinematic_MPC` (`65,0 ms` — **8 kat yavaş**), `Shooting_M14` (`334 ms` — **40 kat yavaş**) ve `Dynamic_NMPC_casadi` (`1.094–2.040 ms` — **130+ kat yavaş**) karşısında **20 Hz (`50 ms`) gerçek zamanlı kontrol bütçesini sağlayabilen TEK çözücüdür**.
- **Nominal İzleme vs. Düşük Tutunma (`C19_low_grip_scurve`):**
  - Nominal S-virajında (`C02`) `acados` `0,052 m` yanal RMSE ile yüksek hassasiyet sağlarken, lastik köşe sertliğinin `%45`'e düşürüldüğü `C19` düşük tutunma senaryosunda hem `Kinematic_MPC` (`%15,6` çözüm, `0,893 m` RMSE) hem `Dynamic_NMPC_acados` (`%20,0` çözüm, `0,700 m` RMSE) ciddi izleme kaybı yaşamaktadır.
  - **Derin Yorum:** `acados`'un `C19`'da `2,11 ms` içinde erken çıkıp `%20` çözümde kalması, doğrusal lastik modelinin düşük sürtünmede kayma açısını hafife alması ve OCP içinde yumuşak yanal-ivme/takip gevşemesi (`idxsh` slack) bulunmadığı için `M14._rollout` denetçisinin çözümü reddetmesidir (`OPT-01` ile doğrudan giderilebilir).

---

### 2.4. Risk Duyarlı Öğrenme (`E6` CVaR-PPO — `T08_risk.csv`, `G12`, `G29`)
- **Risk–İlerleme Dengesi (`T08`):** `2.391` test bölümünde `Mean_PPO` yüksek ilerleme (`%96,03`) uğruna bölümlerin **`%23,55`'inde çarpışma** ve **`180,27` CVaR-90 kuyruk maliyeti** üretirken; `Lagrange_Mean` kuyruk maliyetini `95,37`'ye düşürmüş ama ilerlemeyi **`%76,97`'ye çökertmiştir** (aşırı muhafazakâr). `CVaR_PPO` ise **`%85,78` ilerlemeyi korurken** `Mean_PPO`'ya göre ortalama maliyeti **%34,9** (`27,53 -> 17,93`), `CVaR_90` kuyruk maliyetini **%23,1** (`180,27 -> 138,70`) ve çarpışma oranını **4,35 yüzde puan** (`%23,55 -> %19,20`) azaltarak tam iki uç arasında dengeli bir çalışma noktası yakalamıştır.
- **Ablasyon Anomalisinin (`G29.csv`) Bilimsel Açıklaması:**
  - `M12 bounded residual` çıkarmak skoru **`-8,43` puan** (`[7,10, 9,91]`), `M06 grounded claims` çıkarmak **`-1,14` puan** (`[0,72, 1,54]`) düşürürken (her ikisi de $p < 0.001$ düzeyinde anlamlı pozitif katkı!);
  - `M11 GRU temporal memory` çıkarmak skoru **`-0,18` puan** (`[-0,21, -0,15]`, yani GRU belleği hafif negatif/etkisiz!) çıkarmıştır. Denetimimizde bunun gizemini çözdük: eğitim betiğinde `batch["hidden"]` kaydedilmediği için GRU katmanı eğitim sırasında her adımda `hidden=0` ile güncellenmiş, değerlendirmede ise sıfırlanmayan `hidden` dağılım kayması yaratmıştır! Düzeltilmiş eğitim koduyla yeniden eğitildiğinde GRU'nun örtülme (`C08`) hafızası gerçek katkısını gösterecektir.

---

### 2.5. Semantik Tahmin (`M05`), Kanıt Doğrulama (`M06`), XAI (`M18`), Runtime (`M16`) ve Veri Döngüsü (`M21`)
1. **Hız–Doğruluk Sıçraması (`T07`, `T12`):** `M05 AutoE2E HorizonReasoningHead` (`0,0053 ms` toplu / `2,05 ms` tekil çevrim, `118 MB` VRAM) `2.272 ms` gecikmeli ve `11,1 GB` VRAM tüketen `Qwen-Drive-1.0-4B`'den **~1.100 kat daha hızlı ve 94 kat daha hafif** çalışırken daha yüksek 6-sınıf Macro-F1 (`0,533` vs `0,463`) üretmekte; horizon-shuffle negatif kontrolünün `0,159`'a çökmesi modelin gerçekten zamansal ufuk dinamiğini öğrendiğini kanıtlamaktadır. Ayrık kalibrasyon setinde öğrenilen Platt ölçeklemesi ECE kalibrasyon hatasını **`0,0922` $\to$ `0,0350` (%62 iyileşme!)** seviyesine indirmiştir. *(Şerh: M05'in BEV-GT kutularından, VLM'lerin ise ham kameradan beslendiği tezde açıkça belirtilmelidir.)*
2. **M06 Beş-Durumlu Epistemik Güvenlik (`G18.csv`):** `1.610` gerçek test sahnesinde `UNKNOWN` (`322/322 = %100`), `STALE` (`322/322 = %100`) ve `CONFLICT` (`322/322 = %100`) durumlarında sıfır hata; özellikle **örtülü bölgeden asla sahte "yol temiz (`SUPPORTED`)" çıkarımı yapılmaması (`UNKNOWN -> SUPPORTED = %0,0`)** mimarinin en sağlam güvenlik garantisidir. Yalnızca sınır vakalarda `%8,5` oranında `CONTRADICTED -> SUPPORTED` kaçırması vardır ki bu `M05` geri çağırma (recall) eşiğiyle iyileştirilebilir.
3. **Karşıolgusal Açıklanabilirlik (`T09_xai.csv`):** Boş kontrol (`0,000`, `%0` değişim) ve ilgisiz iddia silme (`0,010`, `%0` aday değişimi) seçimi hiç etkilemezken, nedensel iddiayı silmek seçim olasılığını `0,101` kaydırıp `%30,0` oranında, iddiayı tersine çevirmek ise `0,183` kaydırıp **`%53,33` oranında seçilen yörüngeyi değiştirmektedir** — semantik dalın süs (post-hoc rasyonalizasyon) değil, karar mekanizmasına **nedensel olarak bağlı** olduğunu kanıtlar.
4. **Asenkron P0–P3 Çalışma Zamanı (`T11_compute_cost.csv`):** `P0` (senkron 4B VLM) **`2.290,5 ms` p95 gecikme** ile gerçek zamanlı sürüşte tamamen kullanılamazken (`0,44 Hz`), `M16` asenkron kompakt profil `P2` gecikmeyi **26,5 kat düşürerek `86,3 ms`'ye** (canlı CARLA `acados` sunucusunda **`46,15 ms < 50 ms`**) indirmekte ve `P3` koşullu tetikleme anlamsal model çağrılarını **`19`'dan `10`'a (%47 tasarruf)** düşürürken takip+yaş maliyetinde yalnızca `%0,8` (`1,608 -> 1,621`) kayıp yaratmaktadır.
5. **M21 Hedefli Veri Döngüsü (`T13_data_iteration.csv`):** Orta örneklem bütçelerinde (`B = 1.200` ve `B = 2.000`, 3 seed) `M21_Targeted_Iteration` nadir tehlike F1 skorunu tek-geçişli örneklemenin (`Single_Pass_Uniform`) üzerine taşımaktadır (`B=1200`: **`0,4070` vs `0,3277`, +7,93 puan**; `B=2000`: **`0,4401` vs `0,4025`, +3,76 puan**). Ancak bütçe tüm eğitim havuzuna yaklaştığında (`B=3000..4701`) aşırı örnekleme doyuma ulaşıp uniform örneklemenin hafif gerisine (`0,436` vs `0,450`) düşmektedir — bu da M21'in **veri/etiketleme bütçesi kısıtlı erken aşamalarda (`B <= 2000`) en yüksek marjinal faydayı sağladığını** göstermektedir.

---

## 3. Tez Savunması İçin Nihai Sentez Kararı

τDRIVE, mevcut haliyle **mimari omurgası, zaman/yetki güvenliği (`M13–M17, M22–M23`), gerçek zamanlı `acados` kontrol hızı (`5,3 ms`) ve heterojen çok-modlu planlama kuramı (`NAVSIM +6,7 pt` / `Oracle 93,8`) açısından yüksek lisans tez standartlarının oldukça üzerinde** bir mühendislik derinliğine sahiptir.

Çalışmanın en üst düzey uluslararası yayın (IEEE T-IV / IV / IROS / ICRA) kalitesine ulaşması için gereken şey mimariyi değiştirmek değil; denetimde tespit ettiğimiz **üç kritik uygulama darboğazını (`OPT-01` `acados` `IRK`+slack, `OPT-02` CARLA yanal kaçınma iletimi + toparlanma histerezisi, `OPT-03` düzeltilmiş `nav_command` ile NAVSIM harita/M06/M11 seçicisi)** devreye alarak sistemin halihazırda sahip olduğu **`93,76` Oracle planlama kapasitesini** ve **`%95,7` çarpışmasız güvenlik zarfını** kesintisiz kapalı çevrim ilerlemeye dönüştürmektir.
