# τDRIVE V2 • Devreye alma ve deney raporu

27 Aralık 2026 · [Mimari](TAUDRIVE_V2.md) · [53 önerinin kaynağı](TAUDRIVE_performans_envanteri.md) · [Deney çıktıları](tdrive/outputs/v2/)

**Karar.** Bölünmüş kontrolü yerel CARLA araştırma profiline aldım. Köprü yalnızca 127.0.0.1 üzerinde dinliyor. V1.1 varsayılanını korudum. Fiziksel araç bağlantısı yok. Runtime değişmedi ve hiçbir ağırlık yeniden eğitilmedi. Altı kamerayı ve dış öğrenilmiş sıralayıcıyı yalnızca deneylerde kullandım.

## 1. Araç modeli nasıl seçildi?

[CARLA araç fiziği](https://carla.readthedocs.io/en/0.9.15/python_api/) üzerinden Lincoln MKZ 2020 için 1.696 kg kütle ve tekerlek konumlarından 2,86 m dingil aralığı ölçtüm. [Kalibrasyon](tdrive/outputs/v2/calibration.json) 14 pedal seviyesi ve 2.266 örnek içeriyor. Hız başına ölçülen ivmelerden ters pedal haritası çıkardım. Direksiyon dönüşümünde 2, 5, 8 ve 11 m/s için sırasıyla 1,135 / 1,073 / 1,042 / 1,013 rad katsayıları arasında doğrusal interpolasyon kullanılıyor. Bunlar bu simülatör ve araç için geçerli.

[CommonRoad model ailesi](https://commonroad.in.tum.de/static/media/LA17.8f9d9dc3.pdf) ile [lastik sınırlarında model seçimi çalışması](https://arxiv.org/abs/1703.01225) karşılaştırmanın çerçevesini veriyor. Kinematik modellerde lastik kayması ayrı bir durum değil. Dinamik modeller yanal hız ve sapma hızını izliyor. Çok gövdeli model için süspansiyon, yük transferi ve lastik parametrelerini bağımsız tanımlamadığımızdan bu karmaşıklığı kontrol döngüsüne eklemedim.

Town04’te dört hedef hızda basamak, sinüs ve frenle dönüş girdileri uyguladım. 12 uyarlama ve ters yönlü direksiyon girdileri kullanan 12 kontrol koşusu toplam 5.880 kare üretti. Her koşuda 16 örtüşen pencere var. Bir saniye sonraki hataların kare ortalamasının karekökünü önce koşu içinde hesaplayıp 12 koşuyu eşit ağırlıkla ortaladım. Ölçülen ilerleme hızı ve kaydedilen komut dizisi sağlandığı için sınama yanal bileşeni ölçüyor. Sonuçlar yeni araç veya harita genellemesini göstermiyor.

|Yöntem|Yanal hız m/s|Sapma hızı rad/s|Konum cm|
|---|---:|---:|---:|
|[CARLA Garage](https://github.com/autonomousvision/carla_garage/blob/leaderboard_2/team_code/kinematic_bicycle_model.py) diğer araçlar işlevi|0,0850|0,0416|15,76|
|Kalibre kinematik bisiklet|0,0989|0,0303|15,49|
|[Geri Euler](https://arxiv.org/abs/2011.09612) doğrusal lastik uyarlaması|**0,0640**|0,0326|12,77|
|Pacejka yaklaşımı, doğrudan açı, 10 ms alt adım|0,0674|0,0339|**12,09**|
|Devredeki RK2, sınırlı direksiyon hedefi, 50 ms|0,0758|0,0460|15,38|

**Önemli ayrım.** Son satır [derlenmiş işlevi doğrudan](tdrive/scripts/v2/check_dynamics.py) çağırıyor. Kayıtlı komutu hedef olarak verdiğimizde kontrolün 0,65 rad/s hız sınırı ve 0,14 s zaman sabiti de devreye giriyor. Basamak ölçümünde bazı tekerlek açıları tek karede değişti. İki Pacejka satırında integratör de farklı. Aradaki farkı yalnızca aktüatöre bağlayamayız. Kontrolün konum kazancı kalibre kinematiğe göre yalnızca 1,1 mm ve sapma hızı hatası daha yüksek. Bu yüzden kapalı çevrim kazancını tek başına lastik modeline atfetmiyorum. Örtüşen pencereler bağımsız tekrar sayılmadı. [Ham hatalar](tdrive/outputs/v2/vehicle.json) ve [derlenmiş model sonuçları](tdrive/outputs/v2/compiled_check.json) saklandı.

## 2. Karar döngüsünde ne çalışıyor?

1. Üst katman M24 durum makinesi kırmızı ışık, öndeki araç, yaya, veri yaşı ve eksik algıdan hız sınırı çıkarıyor. Durma sonrası dört açık çevrim bekliyor. M11’de mevcut CVaR-PPO GRU geçerli adaylar arasında seçim yapıyor. Bu hiyerarşide öğrenilmiş politika orta katta. Üst katman kurallı, alt katman optimizasyon tabanlı.
2. CARLA C8 deneyi rota geometrisinden aday üretiyor. M05 donuk ağırlıklarla simülatör aktörlerinden üretilen ızgarayı işliyor. M09–12 ortak zamanlama, özellikler, maskeleme ve düzeltme sağlıyor. M13 referansı denetliyor. Kamera ağı ve canlı VLM bu sürenin dışında.
3. [TUM-CONTROL](https://github.com/TUM-AVS/TUM-CONTROL) yaklaşımından uyarlanan M14-A, 3–6 m/s arasında kinematik ve doğrusal olmayan tek izli modeli harmanlıyor. 24 × 50 ms ufukta 41 sabit direksiyon hedefini CasADi ile ileri simüle ediyor. Atalet, aks dağılımı ve lastik katsayıları yaklaşık. Bu sürüm TUM’un tam sağlam NMPC çözücüsünü çalıştırmıyor.
4. M14-B, [CommonRoad](https://github.com/CommonRoad/commonroad-velocity-planner) ileri ve geri jerk filtrelerini ve [openpilot](https://github.com/commaai/openpilot) takip mesafesi işlevlerini kullanıyor. Kaynak sürümleri ve lisanslar [kodun yanında](tdrive/src/taudrive/v2/) mevcut. Eğrilik ve takip sınırları altında 61 ivme hedefini deniyor. Planlanan jerk sınırı gerçek pedal cevabını garanti etmiyor.
5. Hız profili yanal yükle yeniden çözülüyor. M14-C ortak hareketi tekrar hesaplıyor. Normalize ivme elipsi, takip sapması ve ikinci M13 kontrolü geçmeden birincil komut kabul edilmiyor. M22 yetkiyi, M15 yazmayı denetliyor. Elips yaklaşık bir bütçe. M13 yol marjı rota çizgisine göre 5,5 m ve gerçek şerit sınırıyla aynı değil. Bu yüzden şerit sensörünü ayrıca raporluyoruz.
6. Cython ve CasADi C üretimi aynı Python ortamında çalışıyor. Derlenmiş direksiyon işlevi 256 girdide kaynakla karşılaştırıldı. M05’in kullanılmayan çıkışları atlanıyor. CPU kontrolü GPU çıkarımlarından ayrıldı. Bu profil yerel deney servisi olarak açıldı.

## 3. Üç ve altı kamera

[Bench2DriveZoo](https://github.com/Thinklab-SJTU/Bench2DriveZoo) yerleşimiyle [CARLA senkronizasyonunu](https://carla.readthedocs.io/en/0.9.15/foundations/) kullandım. Her kamera için aynı dünya karesini bekledim. İlk 12 kareyi ısınma için ayırdım. Süre dünya adımı, teslim ve bellekte birleştirmeyi içeriyor. Deneyde sinir ağı yok.

|Girdi|Düzen başına kare|3 kamera P95|6 kamera P95|
|---|---:|---:|---:|
|640 × 352 ham BGRA|144|35,42 ms|71,75 ms|
|800 × 450 RGB|144|45,44 ms|100,79 ms|
|1600 × 900 RGB|72|117,16 ms|226,06 ms|

Ayrı bir [NAVSIM deneyi](tdrive/scripts/v2/surround.py) 50 kayıtta F0/L0/R0 ile bunlara L1/R1/B0 eklendiğinde 35 m içindeki 2.023 kutu merkezinin izdüşümlerini karşılaştırdı. En az bir görüntüye düşen sayı 1.009’dan 1.876’ya çıktı (%49,9 → %92,7). Bu ölçü örtülme ve lens distorsiyonunu hesaba katmıyor. Nesne tespit başarısını göstermiyor. Dosyadan VoVNet özelliğine P95 51,35 → 115,03 ms, yalnız kodlayıcı 32,48 → 31,37 ms. Darboğazı anlamak için okuma ve kopyalama maliyeti önemli. Bu değerleri CARLA süreleriyle toplamadım.

**Karar.** [Qwen-Drive veri düzenindeki](https://github.com/QwenLM/Qwen-Drive-1.0/blob/main/docs/data.md) ön üçlü korundu. Altı kamerayı tam hızda kullanmak en hafif CARLA deneyinde bile 50 ms adımı aştı. [MVSelect](https://openaccess.thecvf.com/content/CVPR2024/papers/Hou_Learning_to_Select_Views_for_Efficient_Multi-View_Understanding_CVPR_2024_paper.pdf) görüş seçimi için araştırma dayanağı sağlıyor. Yan ve arka görüntüleri olay üzerine istemenin kapalı çevrim faydası henüz ölçülmedi. Altı kamera yalnızca test betiklerinde mevcut.

## 4. İki GPU ve hazır sıralayıcı

İki RTX A5000 üzerinde Qwen-Drive planner-rl ve ReCogDrive DDIM 5/2 çıkarımlarını ayırdım. Her kayıtta dört zaman adımı, üç ön kamera, üç tohum ve üç üreticinin her birinden altı aday kullanıldı. 35 eğitim, 8 kalibrasyon ve 7 doğrulama kaydında toplam 2.700 yörünge iki farklı puanlayıcıyla değerlendirildi. 12 nihai test kaydı dışarıda. Bu geliştirme deneyi için donuk modeller kullanıldı. Önceki eğitim verisiyle örtüşme olasılığı var.

[NVIDIA GTRS-Aug](https://github.com/NVlabs/GTRS) için [hazır ağırlıkların](https://huggingface.co/Zzxxxxxxxx/gtrs) öğretmen katmanını kullandım. 8.192 öğelik sözlük ve Flow + DDIM5’in 12 dış adayı, üç ön görüş ve 4 s / 10 Hz uyarlamasıyla ilk aşamada puanlandı. Açı uyarlaması ve ikinci aşama eksikliği aktarımı sınırlıyor. N8 yerel risk sezgiseli. Bu karşılaştırmada M11 politikası çalışmıyor. En iyi aday sütunu gelecekteki puanı bilen teorik üst sınır.

|Ölçüm|Kayıt|N8|GTRS|En iyi aday|
|---|---:|---:|---:|---:|
|NAVSIM v1.1 PDMS|50|87,37|79,48|94,29|
|v2.1.2 reaktif ilk aşama|50|91,80|81,18|95,87|
|v2 hareketli|32|89,19|93,57|94,50|
|v2 durgun, hız < 0,1 m/s|18|96,43|59,13|98,31|
|v2 doğrulama alt kümesi|7|97,13|97,84|98,87|

Önce her kaydın üç tohumunu ortaladım. Kayıt bazında 5.000 eşli bootstrap örneklemesinde v2 GTRS eksi N8 farkının %95 aralığı genelde [−21,34, −0,43], hareketli kayıtlarda [+0,52, +11,07]. Bu sonradan incelenen alt grup için çoklu karşılaştırma düzeltmesi yok. Durgun sahnelerdeki gerileme, ortalama 149,95 ms GTRS ve 2.366,51 ms Qwen süresi nedeniyle ikisine de hızlı döngüde komut yetkisi vermedim. Tam iki aşamalı EPDMS ölçülmedi. [Kayıt sonuçları](tdrive/outputs/v2/nav.csv) ve [özet](tdrive/outputs/v2/navsummary.txt) mevcut.

## 5. Kapalı çevrim sonuçları

Town04, açık hava, 50 ms simülasyon adımı. Açık rotalar en çok 620 adım, stres koşuları 320 adım. İlerleme hedefe kalan doğrusal uzaklıktan hesaplanan yerel oran. 5 m içinde deney sonlanıyor. Bu oran resmî Leaderboard tamamlama puanı değil. Süre, gözlem başlangıcından komutun uygulamasına kadar geçen duvar saati. Kontrol sütunu M14 alt süresi. [Kampanya CSV](tdrive/outputs/v2/campaign.csv) ayrı tekrarları koruyor.

|Koşu|Kare|İlerleme|5 m içinde|Şerit olayı|P95 süre ms|M14 P95 ms|50 ms aşımı|
|---|---:|---:|---:|---:|---:|---:|---:|
|V1.1, 4 rota|2.480|%83,91|0/4|2|55,95|7,59|726|
|V2 ilk, aynı 4 rota|1.711|%94,69|4/4|0|40,64|6,06|33|
|V2 ara hızlandırma, aynı 4 rota|1.599|%94,70|4/4|0|26,28|4,07|0|
|V2 son, eşzamanlı iş yükü, 6 rota|2.454|%94,42|6/6|8|25,58|3,81|0|
|V2 son, ayrı tekrar, 8 rota|3.385|%91,77|7/8|0|18,95|2,77|0|
|V2 ayrı stres, 6 bölüm|1.920|%39,14|0/6|0|22,47|3,48|0|

Son sekiz rotanın başlangıçtaki dört rota ile ortak alt kümesinde (1, 6, 11, 16) ilerleme %94,71, P95 19,43 ms. İlk ve son çalıştırmalar arasında makine yükü değişti. Gecikme farkının tamamını yazılıma atfetmek mümkün değil. 25 ms hedefi yoğun eşzamanlı yükte kaçıyor. Tablodaki koşularda çarpışma kaydı yok. Son iki satırda toplam 922,07 m ve 5.305 kare var. İz kontrolü 14/14 bölümde geçti. M15 kaynaklı her kararda kabul edilmiş M13, ortak hareket özeti, elips sınırı, birincil yetki, zaman sırası ve pedal ayrımı yeniden denetlendi.

**Rota 26.** İlk altılıda sekiz şerit olayı burada oluştu. Son tekrarda araç %71,15 ilerledi ve durdu. 286 karede kabul edilebilir referans yoktu. 271’i yeniden kalkış isteği sırasındaydı. Üst katmandaki istek tek başına ilerleme izni vermiyor. Son sekiz rotada 328, altı stres bölümünde 51 komut M15 dışından geldi. Açık rotalarda mutlak jerk P95 24,24 m/s³, tepe 404,18 m/s³. Stres koşullarında P95 36,60 m/s³. Bu değerler simülatör ivmesinin 50 ms sonlu farkından geliyor. Konfor ve komut geçişleri açık sorun.

**Stres.** İki öndeki araç frenlemesi ve iki araya girme koşusu %15,79–18,49 ilerlemeyle neredeyse durarak bitti. İki düşük tutunma koşusunda %83,34 ve %83,14 ilerleme ölçtüm. Son koşularda dört tekerleğin sürtünme parametresini 1,1 olarak geri okudum. Önceki release_stress kaydında bu doğrulama olmadığından tutunma sonucunu oradan çıkarmadım. Tek harita, kısa mesafe ve az sayıda dinamik aktör genel güvenlik çıkarımına yetmiyor.

## 6. Kullanım ve geri dönüş

Çalışma dizini tdrive. Köprü zaten açıksa yalnızca sağlık kontrolünü çalıştırın. Süreç kapanmışsa ilk komut aynı araştırma profilini ön planda açar. İşletim sistemi başlangıcına servis eklenmedi.

```bash
bash scripts/v2/serve_local.sh
python3 scripts/v2/health.py
```

Sağlık kontrolü ikinci terminalden çalışır. 127.0.0.1 port 19522 üzerinde TAUDRIVE_V2_SPLIT, m05_loaded ve m11_loaded doğrulandı. Bu sorgu aracın hareket etmesini sağlamaz. İstemci yan hız, gerçek direksiyon açısı, ivme ve sapma hızı göndermeli. Örnek [CARLA istemcisi](tdrive/experiments/carla_extended_campaign.py) içinde v2_inputs=True yolunda. Araştırma köprüsünü kapatmak için ön planda Ctrl+C yeterli. Mevcut V1.1 giriş noktası değişmedi.

Ayrı deney için önce 26280 portunun boş olduğundan emin olun. İlk komut ayrı terminalde kalır. İkinci terminaldeki kampanya geçici köprüleri 19520 ve 19521 üzerinde açıp kapatır. Deney adı daha önce kullanıldıysa mevcut JSON atlanır. Yeni koşuya yeni isim verin.

```bash
bash scripts/v2/sim.sh sim
```

```bash
RELOAD=Town04 ACCEL=1 bash scripts/v2/run.sh tekrar01 620 4 base,v2 clear
ACCEL=1 bash scripts/v2/run.sh stres01 320 2 v2 lead_brake cut_in low_grip
.venv/bin/python scripts/v2/check_dynamics.py
PYTHONPATH=.:src .venv/bin/python scripts/v2/navreport.py
bash scripts/v2/test.sh
```

Derlenmiş kitaplıklar bu makineye özgü. build.sh ve accelerate.sh kaynaklardan üretir. serve_local.sh ölçülen sürümün dosya özetlerini kontrol eder. Kaynak veya kalibrasyon değişirse yeni sürümü tekrar sınamadan profil özetini değiştirmeyin. [Test günlüğü](tdrive/outputs/v2/logs/tests_host) 327 test ve 59 alt testin geçtiğini, 189 uyarı olduğunu gösteriyor. Lastik geri okuma değişikliği ayrıca gerçek simülasyonda sınandı.

## 7. Önceki 53 önerinin izlenebilirliği

Numaralar [envanterle](TAUDRIVE_performans_envanteri.md) aynı. Kısmi ibaresi yalnızca belirtilen alt bileşenin çalıştığını ifade ediyor.

|No|Öneri|Bu sürümdeki kapsam|
|---|---|---|
|01|Üst katman, M24|Kısmi · kurallı M24|
|02|Orta katman, M10–M12|Etkin · donuk M11 ve maske|
|03|Alt katman, M14|Kısmi · sabit alt katman maliyetleri|
|04|C1 davranış tercihi|Kısmi · durum tabanlı hız sınırı|
|05|C2 NMPC ayarı|Kısmi · viraj ve düz izleme profilleri|
|06|C3 aday bütçesi|Deney · sabit 6+6 aday|
|07|C4 yardımcı eleştirmen|Açık · yardımcı eleştirmen|
|08|Yerel · M00–01, resmî okuyucular|Etkin · NAVSIM geçmiş ve görüntü denetimi|
|09|Yerel · M02, ışık sınıflandırıcı ve Bench2DriveZoo|Kısmi · simülatör ışık durumu|
|10|Yerel · [Qwen-Drive](https://github.com/QwenLM/Qwen-Drive-1.0) M03|Deney · donuk Qwen, komut yetkisi yok|
|11|Yerel · AutoE2E taksonomisi M04|Açık · taksonomi karşılaştırması|
|12|Yerel · M05|Kısmi · M05 çıkarım yolu hızlandı|
|13|Yerel · M06|Kısmi · eksik ve bayat kanıt kontrolü|
|14|Yerel · M23|Kısmi · mevcut M23 kullanıldı|
|15|Donuk · [WoTE](https://github.com/liyingyanUCAS/WoTE) M26|Açık · WoTE|
|16|Donuk · [FIERY](https://github.com/wayveai/fiery) M30|Açık · FIERY|
|17|Tasarım · M26/30|Açık · çoklu gelecek|
|18|Hazır · M32–33, scikit-learn ve [PyTorch-OOD](https://github.com/kkirchheim/pytorch-ood)|Açık · dağılım dışı ölçüm|
|19|Yerel · M07 Qwen Flow|Deney · gerçek kameradan Flow|
|20|Yerel · M08 [ReCogDrive](https://github.com/xiaomi-research/recogdrive)|Deney · ReCogDrive|
|21|Tasarım · davranış çeşitliliği|Kısmi · geometrik hız ve yanal seçenekler|
|22|Yerel · M09|Etkin · M09 kanonikleştirme|
|23|Donuk · [DiffusionDrive](https://github.com/hustvl/DiffusionDrive)|Açık · DiffusionDrive|
|24|Yerel · örnekleyici|Deney · DDIM 2 ve 5|
|25|Yerel · M10|Etkin · M10 toplu özellikler|
|26|Donuk · [NVIDIA GTRS-Aug](https://github.com/NVlabs/GTRS) M10|Deney · GTRS öğretmen ilk aşama|
|27|Yerel · M12|Kısmi · mevcut M12 düzeltmesi|
|28|Hazır · [Autoware](https://github.com/autowarefoundation/autoware_universe) M24/31|Açık · tam Autoware entegrasyonu|
|29|Tasarım · M34|Kısmi · bekleme ve yeniden kalkış|
|30|Yerel · M13/M22|Kısmi · TTC, takip mesafesi ve ortak denetim|
|31|Hazır · [CommonRoad Drivability Checker](https://github.com/CommonRoad/commonroad-drivability-checker) M25|Açık · bağımsız CommonRoad doğrulayıcı|
|32|Tasarım · iki aşamalı M13|Kısmi · aday maskesi ve ikinci M13|
|33|Yerel · M13→14→22→15|Etkin · yetki ve yazma sırası denetimi|
|34|Yerel · M14 durum kestirimi|Etkin · ölçülen yanal hız ve tekerlek açısı|
|35|Tasarım · M29 sistem tanılama|Etkin · pedal ve direksiyon tanılama|
|36|Tasarım · lastik modeli|Kısmi · dört model, Fiala açık|
|37|Hazır · Autoware Accel Brake Map Calibrator ve Raw Vehicle Cmd Converter M28|Kısmi · yerel ters pedal haritası|
|38|Yerel · M15 geri besleme|Kısmi · son yazılan pedalla sınırlama|
|39|Hazır · [CommonRoad Velocity Planner](https://github.com/CommonRoad/commonroad-velocity-planner) M27|Etkin · CommonRoad filtreleri|
|40|Hazır · [Autoware Velocity Smoother](https://github.com/autowarefoundation/autoware_core/tree/main/planning/autoware_velocity_smoother) ve [Ruckig](https://github.com/pantor/ruckig)|Açık · Autoware karşılaştırması|
|41|Yerel · acados/CasADi|Kısmi · CasADi üretimi ve başlangıç denetimi|
|42|Yerel · NMPC ayarları|Kısmi · elle ayarlı ağırlıklar|
|43|Tasarım · tahmin ufku|Açık · değişken zaman adımı|
|44|Tasarım · toparlanma|Kısmi · duruş ve kalkış, rota 26 açık|
|45|Yerel · M16|Kısmi · çevrim dışı VLM ve CPU kontrolü|
|46|Yerel · M10/M13/M17|Etkin · toplu geometri ve Cython|
|47|Yerel · M17/M18|Kısmi · iz ve yetki doğrulaması|
|48|Donuk · [CaRL ve Think2Drive](https://github.com/autonomousvision/CaRL), [TransFuser++](https://github.com/autonomousvision/carla_garage) M20/M35|Açık · CaRL ve Think2Drive|
|49|Yerel · M20|Açık · tam dış ajan kıyası|
|50|Tasarım · M21/M36|Kısmi · ret ve komut nedenleri|
|51|Hazır · [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust), [AlpaSim](https://github.com/NVlabs/alpasim) M36/38|Kısmi · dinamik aktör ve tutunma|
|52|Hazır · [Optuna](https://github.com/optuna/optuna) M37|Açık · Optuna taraması|
|53|Yerel · M19|Kısmi · kayıt bazlı aralıklar ve iki puanlayıcı|
