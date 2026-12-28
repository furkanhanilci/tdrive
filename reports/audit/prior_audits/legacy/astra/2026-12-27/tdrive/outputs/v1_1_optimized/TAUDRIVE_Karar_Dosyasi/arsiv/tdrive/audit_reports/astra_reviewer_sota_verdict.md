# τDRIVE V1.1 · Bağımsız bilimsel hakem kararı

## A · [VETO] REJECT

Karar, bugün eldeki kanıtlarla kamera tabanlı, gerçek zamanlı ve genellenebilir üstünlük iddiasına ilişkindir. Savunulabilir dar katkı, aday seçimini izlenebilir yetki denetimiyle birleştiren deney düzeneği ve bunun hata analizidir. T03–T04 kamera adaylarını puanlıyor. T06'nın C8 satırında sunucu aktör listesi kullanıyor. C4 gerçek kamera ile aynı başarıyı göstermiyor. Üç kanıtı tek başarılı sistem gibi sunmak ölçülen görevi değiştirir.

Bu metinde T ve G numaraları sırasıyla outputs/tables ve outputs/figures altındaki özgün CSV'leri, S = scripts/audit_astra ve F = outputs/figures/audit_astra yeni ölçümleri gösterir. E4 = experiments/e4_e5_real_navsim_semantics.py, E6 = experiments/e6_real_navsim_cvar_ppo.py, Sunucu = workers/taudrive_carla_server.py. Sürüm belirtilmeyen T/G satırları tarihî kayıttır.

## B · Ekip 11

### 11.1 [REVIEW] Bilimsel katkının sınırı

1. **Aday tavanı.** T03:11–12'de N8 87,68 ile Oracle 93,76. En iyi adayı sonradan seçmek puanlayıcının gelecekteki sonucunu gerektirir. Aynı satırlarda Oracle ADE 1,0278 m ve N8 ADE 0,7681 m. PDMS tavanını yakalama hedefi, uzman yoluna yaklaşmayı garanti etmez. İlave deneyde PDMS, ADE ve felaket kuyruğunu aynı token bazında eşleştirin.
2. **Gözlenen fark.** F/atlas_stats.csv:6'da v2 N8−EgoMLP +0,3095 puan, eşli %95 aralık [−7,4772, 8,2769], standartlaştırılmış fark 0,00962. 14 kazanım, 34 beraberlik, 14 kayıp. Eşli kazanım olasılığı 0,50 ve permütasyon p=0,94172. Holm p=1. Tek tek iki aralığın örtüşmesiyle karar verilmedi. Eşdeğerlik marjı ve yeterli güç olmadan eşdeğerlik de ileri sürülemez.
3. **İç karşılaştırma.** F/atlas_stats.csv:11,13'te C8−C1 DS −1,862 ve C8−C6 +1,286. İkincinin aralığı [0,176, 2,419] iken işaret permütasyonu p=0,0784, Holm p=0,7054. Bu testler farklı varsayımlar kullanıyor. Yalnız olumlu aralığı seçmek yanıltır. T06:3,5–6'da C1 DS 71,49, C6 ve C8'in yerel başarı oranı aynı. Hibritin her boyutta üstün olduğu savunulamaz.
4. **XAI.** experiments/g5_runtime_xai_benchmark.py:134–163 iki adaylı tek bir tehlike şablonuna tohum 123 ile gürültü ekliyor. T09:2–5'te boş müdahale Δ=0, alakasız silme 0,01013, etkili silme 0,1008 ve ters çevirme 0,18283. Sırasıyla %0, %0, %30 ve %53,33 aday değişimi var. Bu 30 sentetik varyasyon M11 duyarlılığını ölçer. M18 anlatımının gerçek sürüşte M15 kararına nedensel sadakati için aynı müdahalenin yetki, fren ve fiziksel sonuçlarına kadar iz sürmek gerekir.

### 11.2 [VETO] Deneysel geçerlilik

- **Bölünme.** S/rl_validated.txt:1'de 50.895 tekil kare tokeni, sıfır ortak token ve altı ortak oturum kökü var. Üçü eğitim ve test, ikisi eğitim ve doğrulama, biri eğitim ve kalibrasyon arasında. Aynı güzergâh ve ışık koşullarının kullanılması mümkündür. Aynı kareyi ezberleme ispatlanmadı. E4:280–289 ve E6:349–358'deki yeni koruma eski ağırlıklara geriye dönük bağımsızlık kazandırmaz.
- **Seçim.** S/rl_validated.txt:20 tarihî ağırlıkta best_seed_idx=0 ve G12:11–13 ile aynı üç test değerini içeriyor. En küçük değer 88,8481. Sadece bu eşleşme seçim algoritmasını kanıtlayamaz. E6:437–465'in yeni doğrulama alanları, eski modelin nasıl seçildiğine dair eksik günlüğün yerine geçmez. Bu ağırlığın bağımsız test iddiasına veto.
- **Karşılaştırılabilirlik.** T06:2–7'de C4 yedi kısa bölüm, C8 53 bölüm ve 46 ortak koşul içeriyor. C4 ortalama 8 s ve C8 14 s. T06:8–10'un ölçülmemiş yöntemleri sıralamaya giremez. T10:18–21'de aynı 45 adımda P95 süreleri 108,13 / 8,90 / 1896,74 / 337,74 ms. Aynı adım sayısı eşit hesap bütçesi sağlamaz.
- **Sürüm ayrımı.** Original skorları korunur. Audited için düzeltilmiş giriş, yetki ve zamanlama ile yeniden ölçülen alt kümeler ayrı tutulur. S/camera.py:24–40, S/score.py:19–33 bir doğrulama müdahalesidir. Eski 62 örneğin yerine geçirilemez. Optimized tahminlerine sonuç tablosunda yer verilmez.

### 11.3 [ARBITRATE] Çelişki kararları

|Olay|Öncelikli kanıt|Hüküm ve eksik ölçüm|
|---|---|---|
|C13|outputs/carla_extended_eval.json:10302–10348, F/atlas_carla.csv:252|İki temas karesi. Aktör tipi belirsiz. Eski çarpışmayı yeni bir başarılı koşuyla silmek de bordür veya araç atamak da geçersiz. Olay anında actor.id, type_id, frame ve impulse gerekli.|
|Town02|F/atlas_carla.csv:94–98|Aynı başlangıçta beş yöntem etkileniyor. Ortak rota veya geometri etkisini inceleyin. Kaldırım hipotezi açık.|
|Jerk|S/frames.py:9–16 ve S/frames.log:1–6|C13a kaynak değişen 43 aralıkta mutlak jerk P95 160,788, diğer 156 aralıkta 50,235 m/s³. C13b 39 ve 160 aralıkta 114,284 ve 64,936. Fark ivme örneklerinden hesaplandı. Ortak tehlike hem geçişi hem sert frenlemeyi tetikleyebilir. Aynı durumdan dallanan kontrol deneyi ve bağımsız IMU olmadan fiziksel pay tanımlanamaz.|
|C19|T10:19, outputs/carla_extended_eval.json:2290–2328, F/control_solves.csv|Düşük tutunma S eğrisinde tarihî 9/45 ve tekrar 8/45. Canlı C8 %72,5. Bitki katsayılarını değiştirmek ve simülatör sürtünmesini değiştirmek farklı müdahalelerdir.|
|Donma|Sunucu:1275–1282, F/atlas_carla.csv:2–259|C8 kırmızı ışıkta veya CONTRADICTED ve mesafe 8 m altındayken sıfır ölçek uygular. 11/18 bileşik duraklama payından statik mesafe kuralının neden olduğu vaka sayısı elde edilemez.|
|M22|experiments/carla_extended_campaign.py:429–435, experiments/carla_complete_c01_c24_and_c4.py:479–480,590|Bir sayaç enjekte edilen gecikme ve yanlış nesli, diğeri M13, M14 ve token tutarlılığını kontrol ediyor. İkisinin de sıfır olması kamera yakalamadan komuta kadar 50 ms garantisi vermez.|
|CVaR|G12:11–13, T08:5, S/rl_validated.txt:21–29|Tohum başına kuyrukların ortalaması 130,1495. Birleştirilmiş tarihî kuyruk 138,7023. Düzeltilmiş sabit ağırlık tekrarı 136,8177. Tekil tekrar ve eğitim etkisi ayrılmalı.|

### 11.4 [GATE] Bağlayıcı ret ölçütleri

Aşağıdaki kapılar birlikte sağlanmalı. Bütün 10.1–10.8 önerileri geliştirme deneyi statüsündedir. Kilitli teste göre yeni eşik seçimi, yöntemler arasında farklı rota silme veya güvenlik sayacında bir hatalı kabul doğrudan veto nedenidir.

|Ölçüm|Gözlem|Hedef|Karar|
|---|---|---|---|
|PDMS v1.1|T03:11 87,68|89–91|Altında|
|v2.1.2|T04:7 87,82 ilk aşama|89–90|İlk aşama altında, tam skor eksik|
|Kentsel DS ve RC|T06:6 69,63 ve %74,84|73–76 ve ≥%85|İkisi de altında|
|Çarpışma|T06:6 sekiz kare, iki bölüm|≤5|Aynı kare sayacıyla başarısız, benzersiz temas sayısı açık|
|M22|T06:6 sıfır|0|Dar sayaç geçiyor, uçtan uca zaman yetkisi açık|
|Donma ve toparlanamama|F/atlas_carla.csv 1+10 ortak 46'da|≤5|Bileşik ölçümde başarısız|
|Yanal ivme|T06:6 ortalama tepe 6,575, JSON:3756 tepe 16,269 m/s²|≤4|Başarısız|
|Jerk|T06:6 bölüm P95 ortalaması 83,127 m/s³|≤50|Başarısız, toplu kare yüzdeliği eksik|
|Kuyruk ve ilerleme|T08:5 138,7023 ve %85,78|≤130,1 ve ≥%90|İki koşul da başarısız|
|P3|G23:5 24 çevrim 86,105 ms|≤50|Başarısız|
|Canlı|T06:6 ortalama P95 46,154 ms, S/frames.log:8 C4 1363,66 ms|≤25|İki zaman penceresinde de başarısız|
|Yazılım|S/complete.log son satırında 243 geçti, 59 alt test|Özgün test kaybı 0|Kayıtlı koşum başarılı. Canlı sürüş geçişi sağlamaz.|

[REVIEW] 10.1 ve 10.6 için kayıt kökü ayrımı ve seçim günlüğü, 10.2 için ilk durum ve aday fiziksel uygunluğu, 10.3 için örtülü yaya ve yeniden kalkış çarpışma testi, 10.4 için aynı kamera ve aday bütçesi, 10.5 ve 10.7 için aynı saat alanında P99, düşen istek ve yaş, 10.8 için koşulların ortak kesişimi zorunludur. Yalnız ortalama kazanım hiçbirini kaldırmaz.

### 11.5 [REVIEW] Savunmada 15 belirleyici soru

Derece, sorunun yanıtını doğrudan destekleyen kanıtın gücüdür. Olumsuz bir yanıt güçlü kanıta dayanabilir.

|#|Jüri sorusu|Kanıt ve derece|Açığı kapatacak deney veya grafik|
|---|---|---|---|
|1|Ego geçmişi varken kameralardan ne kazanıyorsunuz?|T04:3,7 Kısmi|Aynı model, aynı token, görüntü maskeleme ve ego ablasyonu|
|2|Yan kameralar doğru sırada mı?|S/camera.py:17–23 Kısmi|Her karede görünüm kimliği, kalibrasyon ve zaman farkı tablosu|
|3|Neden Qwen RL akıl yürütme kipinde ölçülmedi?|E2 Qwen:166–181 Eksik|SFT ve RL × doğrudan ve gerekçeli eşli bütçe|
|4|Oracle seçimini gerçek zamanda nasıl taklit edeceksiniz?|T03:11–12 Zayıf|Grup dışı sıralama, pişmanlık dağılımı ve süre|
|5|M05 zaman bilgisini gerçekten kullanıyor mu?|T07:4 Zayıf|Aynı sahnede yalnız ufuk permütasyonu|
|6|Eğitim görmediği yolculukta çalışıyor mu?|S/rl_validated.txt:1 Eksik|Oturum kökü bazında tamamen yeni bağımsız değerlendirme|
|7|M12 fiziksel teması azaltıyor mu?|E6:154–204 Zayıf|Dinamik aktörlerle eşlenmiş artık açık ve kapalı koşular|
|8|C8 24 rotanın kaçını bitirdi?|F/atlas_carla.csv Güçlü, sıfır|Süre sınırsız rota bitiş eğrisi ve sansür oranı|
|9|C13'te hangi nesneye çarptı?|JSON:10302–10348 Eksik|Senkron algılayıcı, olay kimliği, aktör ve video|
|10|8 m koşulu tüm duraklamaları açıklıyor mu?|Sunucu:1275–1282 Zayıf|Mesafe × durum × tahliye süresi, hata öncesi pencere|
|11|Çözücü durum sıfırsa tüm kısıtlar sağlanıyor mu?|F/control_solves.csv:182–226 Güçlü, hayır|Aşama başına en büyük ihlal ve ret nedeni|
|12|Jerk sıçramasını M22 mi yaratıyor?|S/frames.log:3,6 Kısmi|Aynı fizik durumu altında eşli dallanma ve ham IMU|
|13|Döngü bütçesine kamera süresi dahil mi?|S/frames.log:7–8 Güçlü, ayrı sayaç|Yakalama, kuyruk, çıkarım, gönderim ve uygulama su çizelgesi|
|14|İz bütünlüğü doğru açıklamayı kanıtlar mı?|T09:2–5 Zayıf|Yeniden oynatılan olay ve tek kanıt müdahalesinde fiziksel çıktı karşılaştırması|
|15|Herhangi bir harici liderlik iddiası savunulabilir mi?|T03, T04, T06 Eksik|Aynı resmî veri, sürüm ve değerlendirme sunucusu çıktısı|

**Major Revision** için kapsamı deney düzeneği ve sınırlarıyla sınırlamak, ölçüm tanımlarını düzeltmek, ölçülen alt kümeleri ayırmak ve tekrarlanabilirlik kayıtlarını sunmak gerekir. **Reject** gerekçeleri bağımsız test iddiasını koruyup seçim kökenini belgelememek, GT kullanırken yalnız RGB iddia etmek veya ilk aşamayı tam EPDMS diye sıralamaktır.

### 11.6 [REVIEW] Kestirme öğrenme ve seçim etkisi

F/atlas_nav.csv:2–125 üzerinde sürüm içinde gözlenen hız <0,1 m/s ayrımı betimsel olarak yapıldı. Eşik politika ayarı değildir. Her iki sürümde 50/62 N01_straight, 23/62 çok düşük hızlı. Tavan puanı v1'de 32/62 ve v2'de 35/62. Düşük hızlı dilim v2 ortalamasında **işaret değiştiriyor**.

|Sürüm|Hız grubu|n|N1|N8|N8−N1 puan|
|---|---|---:|---:|---:|---:|
|1.1|<0,1|23|90,7980|90,9333|+0,1353|
|1.1|≥0,1|39|72,5085|85,7568|+13,2483|
|2.1.2|<0,1|23|96,1453|83,7696|−12,3757|
|2.1.2|≥0,1|39|82,4225|90,2131|+7,7906|

Tekrar için tdrive kökünde aşağıdaki salt okunur sorgu yeterlidir.

```python
import pandas as pd
a = pd.read_csv("outputs/figures/audit_astra/atlas_nav.csv")
print(a.groupby(["v", a.speed < .1])[["N1","N8"]].agg(["mean","size"]))
print(a.groupby(["v","split"])[["N1","N8"]].mean())
print(a.loc[a.gap > .2, ["v","token","gap","speed","tags"]])
```

[ARBITRATE] 0,20 üzeri açık v1'de yedi, v2'de dört token. v2'de 25b870ba71555577 hız 0,0005 ve açık 1,0. f1adbcbb33e557de iki sürümde 0,95806 ve 0,42857 açık veriyor. N01 etiketinden gerçek kavşak topolojisi çıkmaz. Seçilen uç örnekler model ayarına girerse doğrulama yanlılığı oluşur. [2026 çapraz kıyas çalışması](https://arxiv.org/abs/2605.00066) yöntemler arası ilişkiyi inceliyor. Yerel 62 örnekteki işaret değişimi bu makalenin tekrarı sayılamaz.

[REVIEW] E4:69–74,110–120 hem etiket hem girdi için aktör anotasyonlarından yararlanıyor. Kısa ufukta kuralın yeniden üretilmesi ve hız kestirmesi daha doğrudan risklerdir. Aydınlatma yanlılığını incelemek için önce gerçekten RGB kullanan kolda gündüz ve gece ayrımı gerekir. E4:379–381 hem sahneyi hem ufku değiştiriyor. T07:4'teki 0,1586 bu iki etkinin toplamıdır. M05 için sadece aktör, sadece ego, yalnız geçmiş hız, aynı sahnede karıştırılmış zaman ve aynı ufukta karıştırılmış sahne kontrollerini ayırın.

[REVIEW] experiments/carla_extended_campaign.py:76–98'de safe_stop yalnız çarpışmasızlık, güncel route_completed ≥%100, başarı için çarpışmasızlık ve açıklıkla birlikte ≥%60 veya belirli tehlikelerde ≥%35 ve ≥25 m. Eksik açıklık kabul ediliyor. 14 saniyede 95 m rotanın %60'ına erişmek için 4,07 m/s ortalama yeterlidir. Tamamlama için 6,79 m/s gerekir. Bu aritmetik örnek, kısa pencerenin hız ve mesafeye bağımlılığını gösterir. Eski completed60 sütunu yeni bitiş koşulu olarak kullanılamaz.

## C · Ekip 12

### 12.1 [REVIEW] 2024–2026 karşılaştırma kayıtları

Ayrı satırların puanları birbirinden çıkarılamaz. Dış sonuçlar yazar veya tablo beyanlarıdır. Yerel tekrar yalnız yerel satırda vardır.

|Kaynak|Görev ve yayınlanan sonuç|Yerel karşılık ve sınırlama|
|---|---|---|
|[NAVSIM 2024 ve v2 ölçütleri](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md)|Log tabanlı planlama, v1 ve genişletilmiş v2|T03:11 %87,68 ve T04:7 %87,82. İlkinde mini, ikincisinde ayrıca ikinci aşama eksik.|
|[DiffusionDrive CVPR 2025](https://github.com/hustvl/DiffusionDrive) ve [makale, Tablo 1](https://openaccess.thecvf.com/content/CVPR2025/papers/Liao_DiffusionDrive_Truncated_Diffusion_Model_for_End-to-End_Autonomous_Driving_CVPR_2025_paper.pdf)|Üç ön görünümle NAVSIM PDMS 88,1, ResNet-34|T03 havuzunda başka üreticiler ve K bütçesi kullanılıyor. Üç görüşün varlığı tek başına eşleşme sağlamaz.|
|[ReCogDrive 2025](https://arxiv.org/abs/2506.08052)|VLM ve RL ile geliştirilen difüzyon, PDMS 89,6|T04:5 N4 83,09 ilk aşama v2. Ağırlık ve skor sürümü farklı olduğundan temsil kaybı çıkarılamaz.|
|[GTRS, 2025 kazanan raporu](https://opendrivelab.github.io/challenge2025/E2E_NVIDIA.pdf#page=4)|Navhard tek model 45,3 ve topluluk 49,4 EPDMS|T04:7 tek aşama, mini. Sentetik ikinci kare dağılımı ve harita eşlemesi eksik.|
|[Qwen-Drive 1.0](https://github.com/QwenLM/Qwen-Drive-1.0/blob/main/README.md) ve [model kartı](https://huggingface.co/Qwen/Qwen-Drive-1.0-4B)|Planlama uzmanı akış eşleme kullanır. RL sürümü gerekçeli örneklerle optimize edilmiş.|experiments/e2_navsim_real_camera_qwen_drive.py:166–181 ve workers/qwen_drive_carla_worker.py:38,140 doğrudan kipte çağırıyor. Üretici protokolünü tekrar ettiği iddiası reddedilir.|
|[Bench2Drive 2024 veri protokolü](https://huggingface.co/datasets/rethinklab/Bench2Drive/blob/main/README.md) ve [0.0.3 tablosu, 11 Aralık 2026](https://github.com/autonomousvision/Bench2Drive-Leaderboard)|220 rota, 44 etkileşim. DS / başarı yüzdesi olarak ReCogDrive 71,36 / 45,45, Raw2Drive 71,36 / 50,24, TFv6 95,28 / 86,81, ActionTTT 97,07 / 89,60. Tablo öz bildirime dayalıdır.|T06:6 24 kentsel alt koşulda 69,63 / 95,83. Ortak tam koşulda 52,42 / 60,87. C8 aktör erişimi, rota ve bitiş tanımı ayrılıyor. Resmî sıralama yok.|

### 12.2 [METRIC] Denklem ve uygulama eşleşmesi

|Tanım ve kaynak|Yerel uygulama|Sonuç|
|---|---|---|
|[NAVSIM PDMS](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md) NC × DAC × ağırlıklı TTC, EP, C ortalaması|experiments/e2_score_navsim_hetero_dual.py:115–119,137–138 resmî score alanını çağırıyor|Yörünge 4 s, 0,5 s aralık. Bileşen ortalamalarını çarparak bileşik ortalama geri kurulamaz.|
|[EPDMS](https://github.com/autonomousvision/navsim/blob/main/docs/metrics.md) insan ihlali filtresiyle NC, DAC, DDC, TLC çarpımı ve TTC, EP, HC, LK, EC ağırlıklı ortalaması|Aynı dosya:120–136 reactive politika ve tek satır pdm_score, experiments/g0_navsim_measure.py:88|Eşleme, ikinci aşama ve ağırlıklı bileşim eksik. Tam eşleşme reddedilir.|
|[Rockafellar ve Uryasev](https://sites.math.washington.edu/~rtr/papers/rtr179-CVaR1.pdf) min η + E[(C−η)₊]/(1−α)|E6:66–74 ve src/taudrive/policy/ppo_cvar.py:258–277|Örnek kantilinde kesirli kuyruk. Eğitimde η iteratif olduğundan sabit η amaç değeri doğrudan minimum sayılamaz.|
|[PPO](https://arxiv.org/abs/1707.06347) ve [risk gradyanı](https://arxiv.org/abs/1502.03919)|src/taudrive/policy/ppo_cvar.py:292–325 kırpılmış oran ve Aödül−λAkuyruk|Özel birleşimdir. Kırpma tek başına kuyruk kısıtını sağlama teoremi vermez.|
|[Güven kalibrasyonu ve ECE](https://proceedings.mlr.press/v70/guo17a.html)|E4:200–213,384–397 logit(max p) üzerinde iki parametreli lojistik model, kutu payı × mutlak güven hatası|Doğruluk göstergesi kalibre ediliyor. Orijinal çok sınıflı dağılım düzeltilmiyor.|
|[Brier](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.brier_score_loss.html) ortalama karesel olasılık hatası|E4:420–421, T07:2–3 0,2024 → 0,1945|İkili hedef doğru sınıfı bilme. Çarpışma olasılığına aktarılmaz.|
|[acados SQP-RTI](https://docs.acados.org/python_interface/index.html)|workers/solver.py:311,391–409 ve src/taudrive/control/nmpc.py:402–427|RTI seçiminden NLP yakınsaması çıkmaz. Kalıntı ve fiziksel uygunluğu ayrı kaydedin.|

Bu tablo ana denklemleri kapsar. Her bağımlılıktaki her terimin orijinal makaleyle cebirsel özdeşliği doğrulanmış değildir.

### 12.3 [REVIEW] Katkı ve boşluk matrisi

|Bileşen|Bilinen yöntem|Savunulabilir yerel katkı|Açık iddia için gereken deney|
|---|---|---|---|
|Heterojen havuz|Qwen akış ve ReCogDrive difüzyon|T03:11–12 ortak seçim ve tavan|K12 tek aile karşısında 6+6 eş süre ve eş enerji|
|Epistemik iddia|Koşullu aday puanlama|T09 kontrollü M11 müdahalesi|M06 kanıtını tekil bozarak M15'e kadar ölçüm|
|Risk|PPO ve kuyruk cezası|T08 ilerleme ile risk arasındaki değiş tokuş|Bütçeyi sağlayan bağımsız tohumlar ve hareketli aktörler|
|Kontrol|acados RTI ve kinematik kıyas|T10 ve aday ret nedeni ayrımı|Aynı model, maliyet ve süreyle izole çözücü deneyi|
|Yetki|Ayrı kabul, ret ve yazma|Sunucu:1337–1340 ret bilgisini taşıyor|Yol kimliği ve örnek geometrisini birlikte doğrulama|
|Zamanlama|Koşullu kompakt çağrı|G23 semantik yaş ve gecikme|Gerçek kamera ve tam yük altında çoklu soğuk başlangıç|
|Veri döngüsü|Hedefli örnekleme|T13_data_iteration:2–4 örnek bütçesi taraması|Dış oturumlarda önceden belirlenmiş çok turlu politika|

### 12.4 [VETO] Protokol hizalaması

|Karşılaştırma|Veri|Algı|Döngü|Ölçüt|İzinli yorum|
|---|---|---|---|---|---|
|N8 ve N1|Aynı 62 karma log|Kamera adayları ve yalnız ego|Log tabanlı|Aynı sürüm içinde|Yerel eşli fark|
|N8 ve dış NAVSIM v1|Mini ve navtest|Görüş eşlemesi tarihî koşuda belirsiz|Log tabanlı|PDMS|Yöntem bağlamı|
|N8 ve Navhard|Mini ve iki aşamalı görev|Sentezlenmiş ikinci görünüm yok|Tek başlangıç ve iki aşama|Kısmi ve tam|Sayısal sıra yasak|
|C4 ve C8|7 ve 53 bölüm|Üç kamera ve aktör listesi|Kapalı|Farklı süre|Arıza tanısı|
|C8 ve Bench2Drive|Özel rota ve 220 rota|Ayrıcalıklı ve sensör tabanlı gruplar|Kapalı|Yerel ve resmî DS|Yalnız tasarım farkı|
|M05 ve kamera öğretmeni|T07 test kümesi|Anotasyon tabanlı geçmiş ve RGB|Çevrim dışı|Sınıf güveni|Özellik kaynağını açıklayan alt görev|

## D · [ARBITRATE] A/B/C/D anonim kanıt kartları

Her satır bağımsız değerlendirilir. A, B, C, D sütunlarında doğrulandı, çürütüldü veya veri yok kararlarından biri, dayanak satırı ve tekrar puanı istenir. Boş oylar uzlaşma sayılmaz. Yerel S ve F takma adları paylaşım öncesi dosya adlarını gizler.

|Kod ve önem|Dosya ve satır|Kayıt ve puan|Karar veya kapatma deneyi|A|B|C|D|
|---|---|---|---|---|---|---|---|
|01 P0|E4:280–289, E6:349–358|S/rl_validated.txt:1 üç train/test kökü|Grup dışı doğrulama|||||
|02 P0|E6:437–465|G12:11–13 en küçük 88,8481, S/rl_validated.txt:20 indeks 0|Ağırlık seçimi günlüğü|||||
|03 P0|Sunucu:1337–1340|S/control_after.log:29 ret ve eski birincil kabul|Ret sonrası yazma sıfır kalmalı|||||
|04 P0|Sunucu:1275–1282|F/atlas_carla.csv:2–259 ortak 11 duraklama|Tahliye ve çarpışmayı birlikte ölç|||||
|05 P0|S/frames.py:9–16|S/frames.log:8 10 geç birincil, 44 kare|Uçtan uca saat eşlemesi|||||
|06 P0|S/camera.py:24–38|S/score.log:29–30 v1 94,58 → 80,92|Yedi doğrulama örneği, yeni bağımsız tekrar|||||
|07 P0|outputs/carla_extended_eval.json:10302–10348|C13 iki kare|Aktör bilinmiyor|||||
|08 P1|workers/solver.py:311|T10:19 9/45, F/control_solves.csv:182–226 8/45|Eş süre ve kısıt kalıntısı|||||
|09 P1|E4:379–381|T07:4 0,1586|Sahne ve ufku ayrı boz|||||
|10 P1|S/frames.py:12–16|S/frames.log:3 160,788 ve 50,235|Aynı fizik durumundan dallan|||||
|11 P1|E6:171–179|S/rl_validated.txt:25,29 136,8165 → 136,8177|Yeni eğitim etkisi ölçülmedi|||||
|12 P1|S/atlas.py:21–46|F/atlas_stats.csv:6 Holm 1|Üstünlük reddedildi|||||
|13 P1|experiments/g5_runtime_xai_benchmark.py:134–163|T09:5 %53,33|Fiziksel müdahale eksik|||||
|14 P1|experiments/e2_score_navsim_hetero_dual.py:120–136|T04:7 0,8782|İkinci aşama yok|||||

### [ARBITRATE] P0 ve P1 önerilerinin kör değerlendirme eki

S ve F, değerlendiricilere verilecek anonim betik ve veri köklerini belirtir. Her satırdaki puan öneri önceliğidir. Kazanç deneyi henüz yapılmadı. Son dört sütun bağımsız hakemlerin destek, ret veya yetersiz kanıt kararı içindir.

|Kart|Kaynak|Gözlem|Öncelik puanı|Veto koşulu|A|B|C|D|
|---|---|---|---:|---|---|---|---|---|
|10.5a|S/control_profile.log:4–22|M13 P95 7,073 ms|100|Karar değişimi veya daha çok gecikme|||||
|10.2a|S/control_after.log:5–26|C19 kabul 8/45|97|Geçersiz adayın kabulü|||||
|10.4a|S/navsim_v1.1.json:1464–1750|Alan uygunluğu 1→0|97|Karma kamera önbelleği|||||
|10.1a|S/rl_validated.txt:19–29|Havuz 136,8177|95|Kilitli testle seçim|||||
|10.8c|S/complete.log son satır|243 geçti|94|Bir özgün test kaybı veya yeni temas|||||
|10.6c|S/rl_validated.txt:5–18|43/506 yanlış destek|92|Doğru sınıf olasılığını çarpışma riski sayma|||||
|10.7c|S/frames.log:7–9|C4 P95 1363,66 ms|90|Kamera süresini hariç bırakma|||||
|10.8a|S/resume.log:6|İkili M15 farkı +0,4|89|Kabul artışını ilerleme sayma|||||
|10.3a|S/resume.log:7|10 toparlanma, 1 donma|87|Yeni temas veya yetkisiz hareket|||||
|10.4c|F/atlas_stats.csv:6|Eşli fark +0,3095|87|Oracle özelliklerini çıkarımda kullanma|||||
|10.2c|S/frames.log:3|Geçiş P95 160,788|86|Fren cevabında gecikme|||||
|10.5b|F/rebuilt/T11_compute_cost.csv:5|P95 96,359 ms|86|Kayıp semantiği ortalamadan gizleme|||||
|10.2b|F/control_solves.csv:190–207|18 başlangıç reddi|85|Gerçek fizik sınırında ihlal|||||
|10.8b|outputs/tables/T09_xai.csv:2–5|İlgisiz müdahale 0,01013|85|Negatif kontrolün bozulması|||||
|10.3b|outputs/carla_extended_eval.json:10302–10348|C13 temas 2 kare|84|Nesne sınıfını varsayma|||||
|10.1c|S/frames.log:7–9|Hedef medyanı 0,068 m/s|81|Zorunlu duruşun ihlali|||||

**[GATE] Son kontrol.** S/resume.log:3–5 sunucunun kendi saatinde ölçülen M22 kabulü ile istemcinin geçen süresini ayırır. C13'te ana makine ölçümünde birincil komutların 192/192'si 50 ms üzerinde. Ayrıca 107/400 karede reddedilmiş M15 yanıtına rağmen uygulanan fren 0,5. S/boundary.log:4–8 yaş sınırını 500/501 ms olarak doğruladı. Tarihî temasın tarafı ve gecikmenin ne kadarının sensör beklemesi olduğu bu deneyle belirlenemiyor.
