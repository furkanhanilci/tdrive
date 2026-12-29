# M26 deney kesiti

İzole CARLA 0.9.15, 28940, tek InternVL, Qwen-Drive planlayıcısı, ReCogDrive DiT başlığı ve birleşik algı işçisi. Sinirsel ağırlıklar BF16. M11 ve komşuluk geometrisi FP32, gövde dönüşümleri FP64. Kuantizasyon yok. M26 aynı GPU 1 bağlamında. Karşılaştırma modelleri yüklenmez.

## Model seçimi ve sınır

[Argoverse](https://openaccess.thecvf.com/content_CVPR_2019/papers/Chang_Argoverse_3D_Tracking_and_Forecasting_With_Rich_Maps_CVPR_2019_paper.pdf) komşuluk temelli kestirimi, [Drive-OccWorld](https://arxiv.org/abs/2408.14197) eyleme koşullamayı motive ediyor. [WoTE](https://arxiv.org/abs/2504.01941) algı girdisi bu profilin LiDAR yasağıyla uyuşmuyor. Bu çalışmada özgün, parametrik olmayan bir aktör tepki modeli kuruldu. Sinirsel yoğun dünya modeli iddiası yok.

`scripts/world_memory.py` doğrulanmış NAVSIM mini günlüklerinin çevrimdışı etiketlerinden her dört karede bir, 4 sn boyunca izlenebilen aktörlerin hareketini aynı ego koordinatına çevirir. Kayıp izler dışarıda kaldığından seçim yanlılığı mümkündür. Çevrimiçi girişte yalnız kamera/radar izleri, ego hızı ve her adayın 2 sn konumu var. Her aktörün 32 komşusunun sabit hızdan sapması 8 ufka taşınır. Eksen hizalı yaklaşık gövde örtüşmesinin her ufukta aktörler arasındaki azami örnek payı hesaplanır. Bu pay kalibre edilmiş çarpışma olasılığı değildir. İlk deney maskesi 32 örnekte en az 16 örtüşme olan yolları M11 öncesinde ayırıyor. Bu deneyin sonuçları kesin fizik kısıtı olarak yorumlanmamalı. [Geçersiz eylem maskeleme](https://arxiv.org/abs/2006.14171) politika dağılımını değiştirir. Aile kotası yok.

[Ölçümler ve SHA-256](pre_session_split/world_fit.json) 35 eğitim günlüğünde 117599 iz penceresi, 8 kalibrasyon günlüğünde 27020 pencere, 7 doğrulama günlüğünde 18527 pencere. 12 test günlüğü açılmadı. Kalibrasyonda ortalama hata ile seçilen kazanç 0,5. Doğrulamada sabit hız → M26 ADE 0,7796 → 0,7326 m, FDE 1,7851 → 1,6762 m. CPU referansı gerçekleşmiş ego hareketine koşullu. Adayın farklı seçildiği gelecek için gözlem yok. Bu nedenle sonuç bir CARLA nedensellik veya kapalı çevrim üstünlük puanı taşımıyor.

## Kaynaklar ve hatalar

* [joint5](joint5/heads.error) ikinci CUDA akışına geçişte bellek taşması. [Bellek ayırıcısı](https://docs.pytorch.org/docs/stable/notes/cuda) nedeniyle ısınma ve eşzamanlı ölçüm ayrıldı. CUDA eşzamanlamasından sonra yalnız serbest önbellek bırakıldı. İşçi ve ağırlıklar korunuyor. CARLA'nın bellek yükü de koşular arasında değişti.
* [joint6](joint6/gpu.csv) iki aktörlü kayıtlı sahne, 90 eşzamanlı örnek. Kart tepeleri 16725 / 17324 MiB. [Zamanlar](joint6/timing.csv) içinde M26 18×8 için 12 tekrarda 23,22 ms P95. DINO ve SAM 2 eşzamanlı geçişte yalnız ilk olayda ölçüldü. Ön ısınma ayrıca vision.log içinde. Akış ayrımı GPU rekabetini kaldırmıyor. NVML örneklemesi kısa tepeleri kaçırabilir. CUDA ayırıcı istatistikleri süreç kapsamındadır.
* [live5](live5/vision.error) Flow hazır işareti ile sonuç dosyası aynı adı kullanınca ilk canlı okuma boş veri aldı. Komut gönderilmedi. Atomik sonuçlar artık ayrı .json dosyalarında.
* Deney soğuk ve tek nesillik P0. İlk kare tetiklemeli DINO/SAM ayrı akışta, M07 ayrı süreçte. Eski nesil tüketimi ve üretici eksikken gizli sürüş yok. P0 karar birleştirme noktası aynı karede sonucu bekler. Kesintisiz P1/P3, anahtar kareler arası maske taşıma ve 20 Hz kanıtı yok.

* [live6](live6.log) gerçek kuyruk karesinde 18 adayın 15'i M26 deney maskesini aşamadı. İlk seçimin −6,50 m/s² isteği sıfır dışı yanal ivme ile birleşince fizik zarfı veto etti. M11'in dışındaki geç kontrol, yeniden seçim fırsatını engelliyordu. Aynı zarf kontrolü her M11 denemesinin içine alındı. Öneri reddedilirse aynı GRU durumu korunur ve aday maskelenir. Karar süresinin başlangıcını M11 öncesine taşıdım.
* [live7](live7/intervention.json) rota 107 kuyruk, 42,53 km/sa, nesil 18186. M26 sonrası geometri 5 fizik vetosu → M11 geometri 4 → M22/M15 → 18187 geri okuma eşleşti. [Kartlar](live7/gpu.csv) 78 eşzamanlı örnekte dahil tüm tur için 16765 / 18383 MiB, bu turda OOM 0. [M26](live7/timing.csv) tek aktörde 6,644 ms P95. M11 ve fizik dahil gönderime kadar 37,350 ms, soğuk işlem toplam 41,220 s. Tek kareyle P95 kabulü yok. Devralma 4,439 → 3,114 m/s², jerk −26,512 m/s³. Süreç kapanışında envanter boş.

Üretim sırası, depo kökünde ayrı komutlarla `source scripts/env`, simülatör kapalıyken `CUDA_VISIBLE_DEVICES="" "$PY" scripts/world_memory.py`, ayrı terminalde `bash scripts/world`, ardından `CUDA_VISIBLE_DEVICES="" "$CPY" -u scripts/live_tick.py "$WORLD_PID" reports/astra/new_live` ve `"$PY" scripts/joint_summary.py reports/astra/new_live`. WORLD_PID sadece 28940 dünyasının işlem numarasıdır. Probe ölçüm tekrarları içerir. İlk maske, tek kare ve ilk anahtar kare deneyleri nihai sürüm değildir.

[Oturum ayrımı sonrası yeniden ölçüm](../../docs/research/emergent_research/session_split.md) bu ilk deneyin kapsamını günceller.
