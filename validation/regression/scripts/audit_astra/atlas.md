## Ek kanıt defteri • Ekip 6, 8.3, 9.3–9.5

Üç komut da tdrive kökünde yalnızca ölçüm yapar. Çıktı kısaltmaları bu bölümde `outputs/figures/audit_astra/atlas_` önekini kullanır.

```bash
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas.py
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas_m05.py
MPLCONFIGDIR=/tmp/astra_atlas PYTHONPATH=.:src .venv/bin/python -B scripts/audit_astra/atlas_tail.py
```

### 6.1 • [METRIC] A61 • HIGH • Proje özeli

[CARLA collision sensor](https://carla.readthedocs.io/en/0.9.15/ref_sensors/#collision-detector) dokümantasyonu kare, aktör ve olay ayrımını gerektirir. `experiments/carla_complete_c01_c24_and_c4.py:517` benzersiz kareleri sayıyor. Bir temasın kaç kare sürdüğü bilinmiyor. `outputs/carla_extended_eval.json:3739-3774,10302-10348` C8 için Town02 6 ve C13 2 kare veriyor. C13'te minimum açıklık 11.25 m, DS 5.55, M06 SUPPORTED 200/200. Bu açıklık çarpılan nesnenin uzaklığı olarak yorumlanamaz. 258 satırın hiçbirinde collision_actor_types dolu değil. `outputs/carla_complete_logs/carla_c13_town03.log:1-3` yalnız çıkış bilgisi içeriyor. Mevcut kaydedici :134,550 aktör tipini toplasa da eski kayıt için bordür veya araç hükmü verilemez. Çözüm, yeni koşuda olay başına frame, aktör tipi, kimlik ve impuls kaydıdır.

[METRIC] A62 • CRITICAL • `experiments/render_atlas_carla_and_master_pdf.py:146-150` maksimumları ve yüzdelikleri ortalıyor. T06:6 kayıtlı 6.575 m/s² değeri yerine 46 ortak bölümün küresel tepe değeri **16.269** (JSON:3756). Jerk 83.12661 m/s³ ve 46.15413 ms döngü, bölüm P95 ortalamaları. 5.33828 ms çözücü ise bölüm P50 ortalaması. Bunlar çıkarılarak Python süresi türetilemez. 10/46 bölümün P95'i 50 ms üstünde. 52/52 RMS bulunan kayıtta RMS ve P95 birebir aynı, C13'te 86.973. Güncel :495,533,558-559 ivme farkı, yüzdelik ve RMS'yi ayrı hesaplıyor. JSON'daki ardışık kararların 2665/2665 aralığı 20 kare. 1 Hz örnekten 20 Hz jerk, anahtarlama anı veya gürültü payı çıkarılamaz. 20 Hz ham hız, ivme, kontrol kaynağı ve yol koordinatı eşzamanlı toplanmalı.

### 6.2 • [TEST] A63 • HIGH • SOTA testi

[RLiable](https://github.com/google-research/rliable) yaklaşımından IQM ve katmanlı bootstrap alındı. `atlas.py:21-46,77-82` bağımlı ölçümler için uyarlama kullanıyor. Aynı token ve log, CARLA için şehir/rota/senaryo/hava eşlendi. 20 bin tekrar split veya şehir içinde örnekleniyor. 50 bin iki yönlü işaret permütasyonu ve Wilcoxon için ayrı ayrı 12 karşılaştırmada Holm düzeltmesi uygulandı. PI eşli kazanım oranına yarım beraberlik ekliyor. d_z ortalama farkın fark standart sapmasına oranı. Şehir dışı genelleme ve eğitim rastgeleliği bu aralıklara dahil değil. stats.csv:2–13 tüm testleri içeriyor.

* v1.1 N8 87.6771, Oracle 93.7643, IQM 97.555. Test 12'de N8 88.1464 ve N1 88.1062. Karma 62'de N8−N1 permütasyon p=0.06814.
* v2.1.2 N8 87.8227, N1 87.5132. Fark +0.3095 puan, %95 aralık [−7.477,8.277], d_z 0.00962, 14 galibiyet, 34 beraberlik, 14 kayıp, PI 0.5, p=0.94172, düzeltilmiş p=1. Test 12'de 89.2545 ve 89.0927. [NAVSIM v2](https://vveicao.github.io/projects/NavsimV2/Cao2025_supp.pdf) tam protokolüyle mini token ortalaması eşlenemez.
* Kentsel C8−C1 DS −1.86208 [−10.27833,6.84211], PI 0.3333. C8−C6 +1.28625 [0.17623,2.41919], permütasyon p=0.07838, Holm 0.70541. Bootstrap aralığının sıfırı dışlaması çoklu sınamada üstünlük sağlamıyor.

### 6.3 • [TEST] A64 • MEDIUM • SOTA testi

[NeurIPS 2024 ECE](https://arxiv.org/abs/2405.15709) eşit genişlik ve eşit kütle yanlılığı nedeniyle 5/10/15/20/30 kutu sınandı. `atlas_m05.py:14-60` kayıtlı ağırlıkla 12 test logundan 1610×5 ufku CPU'da tekrar çıkardı. calibration.csv:2–61 ve calibration.png. ECE10 0.092225→0.034962, ACE10 0.092225→0.035585, Brier 0.202404→0.194516, ikili NLL 0.595615→0.567206. Platt ECE30 0.039626. 0–4 s F1 sırasıyla 0.564897, 0.557834, 0.541310, 0.511440, 0.489733. `experiments/e4_e5_real_navsim_semantics.py:357-378` doğru sınıfı tahmin etme güvenini kalibre eder. Bunlar çarpışma olasılığı veya altı sınıflı Brier ölçümü değildir.

[ARBITRATE] A65 • CRITICAL • `outputs/checkpoints/m11_cvar_ppo_navsim.pt` metadata alanları best_seed_idx=0, seed_cvar_90=[88.8481,134.6338,166.9667]. Bunlar `outputs/figures/G12.csv:11-13` test değerleriyle aynı ve seçilen indeks minimumda. `experiments/e6_real_navsim_cvar_ppo.py:437-465` güncel üreticideki val_seed_cvar_90 ve selection_split kayıtlı ağırlıkta yok. Özgün seçim işlemi kesinleşmiyor, doğrulama kaydı bulunana kadar bu ağırlıkla bağımsız test iddiası veto edilmeli.

[METRIC] A66 • HIGH • `atlas_tail.py:5-23` üç kayıtlı ağırlığı sabit seed 999, deterministic=True ve CPU ile yeniden değerlendirdi. tail.csv:2–2392, satır başına aynı bölüm ve tohumun maliyet, ilerleme ve çarpışma kaydı. Kayıtlı T08:5 ile sonuç ayrışması ölçüldü. Yeniden eğitim veya seçim yapılmadı.

| Tohum | n | VaR90 | CVaR90 | İlerleme % | Çarpışma % |
|---|---:|---:|---:|---:|---:|
|0|797|27.500|90.014|59.535|9.787|
|1|797|82.632|133.423|88.394|23.965|
|2|797|99.336|164.726|87.411|22.961|
|Havuz|2391|65.150|136.818|78.447|18.904|
|T08 kaydı|2391|69.093|138.702|85.780|19.200|

`experiments/e6_real_navsim_cvar_ppo.py:66-74` q + ortalama(max(C−q,0))/0.1 formülünü kullanıyor. Havuz için 240 örneğin koşullu ortalaması 136.549, kesirli kuyruk 136.818. Eski G12 üç CVaR değerinin aritmetik ortalaması 130.1495, havuzdaki T08 değeri ile eşdeğer değil. Aynı bölüm indeksleri üç tohumda ortak yeniden örneklenerek 2000 bootstrap tekrarında ortalama 135.898, standart sapma 8.369, yüzdelikler [119.707,151.837] bulundu. Aynı log içi bağımlılık hesaba katılmadığından bu aralık yalnız duyarlılık ölçümüdür. Kod ve eski ağırlığı üreten tam koşu eşleşmediğinden değişimin tek bir sebebe atfedilmesi reddedilir.

### 8.3 • [METRIC] A83 • HIGH • Proje özeli

`atlas.py:51-77` ve carla.csv:2–259. 258 bölüm, 8 şehir, 26 senaryo adı ve 22 kod var. C02 ve C03 bu canlı sette yok. `experiments/carla_extended_campaign.py:57-99` safe_stop koşulu sadece çarpışma yokluğu, route_completed koşulu RC≥60. C8 kentselde 23/24 başarı, DS 69.630, RC %74.841, RC≥99 oranı 0/24. Ortak 46 koşulda 28 başarı, 18 başarısızlık, DS 52.416, RC %55.498. Bunlardan 1 donma ve 10 toparlanma duraklaması 11/18=%61.11, 2 çarpışmalı bölüm ve 5 zaman aşımı. Tüm 53 C8 bölümünde zaman aşımı 12'ye, başarısızlık 25'e çıkıyor. Bu sınıflar sonuç etiketleridir. Aktör veya solver kök nedenini belirtmez. Town02 sp9 C0/C1/C3/C6/C8 sırasıyla 7/10/10/5/6 çarpışma karesi. C4 7 bölümün hız ortalaması 0.08757 m/s. C8 M14 ortalaması 46 ortakta %75.48, 53 toplamda %74.579. C19 canlı C8 %72.5 (JSON:2290–2328), T10 düşük tutunmalı S eğrisinde acados 9/45. `experiments/e8_control_benchmark.py:356-360` Cf, Cr değişimi ile `experiments/carla_extended_campaign.py:224,808-814` lastik sürtünmesi farklı koşullardır.

### 9.3 • [METRIC] A93 • HIGH • Proje özeli

nav.csv:2–125 Oracle açığı >0.20 v1 için 7, v2 için 4 kayıt. Tümü N1 kayıtlarında N01_straight etiketi taşıyor. Kavşak atfı için bağımsız harita geometrisi gerek. v1 Flow K6 ayrımı 0.08547 m, benzersiz mod 1.09677, Diffusion 0.32108 m ve 2.69355, K12 1.01452 m ve 3.79032. `atlas.py:35-50` ayrım ve tavanı birlikte gösteriyor. Dahili kıyas şemasında token, split, sürüm, tohum, aday indeksi, eşli fark ve payda birlikte tutulmalı. Henüz Optimized ölçümü yok.

### 9.4 • [TEST] A94 • MEDIUM • SOTA testi

`atlas.py:16-20,79-101` ve `atlas_m05.py` çıktı çözünürlüğünü PIL ile doğruladı. oracle.png, failure.png, runtime.png, risk.png, calibration.png 300 DPI. runtime.png eşit koşullardaki bölüm P95 dağılımını ve G23:2–5 kayıtlı P0–P3 yüzdeliklerini ayrı gösterir. P3 24 çevrim, P95 86.105 ms, semantik yaş P95 325.38 ms. Bu üç yüzdelikten çevrim CDF'si türetilemez. risk.png geçmiş T08'i gösterir, yeni CPU tekrarı tail.csv'dedir.

### 9.5 • [TEST] A95 • MEDIUM • Proje özeli

`atlas.py:102-126` G17.csv:2–5 karelerinden g17.png ve v1'de N8−Flow A₀ farkı en büyük sahnenin gerçek üç kamera görüntüsünden nav_bev.png üretti. İkisi de 300 DPI. Örnek seçimi uç durum gösterimi içindir. G17 ilk iki örnek UNKNOWN ve CONTRADICTED, fren ikisinde de 0. Sonraki örnekte 0.102. Çekim anları arasında nedensellik kurulamaz. C13/C19 için aynı nitelikte ham RGB dizisi mevcut envanterde bulunmadığından üretilmedi.
