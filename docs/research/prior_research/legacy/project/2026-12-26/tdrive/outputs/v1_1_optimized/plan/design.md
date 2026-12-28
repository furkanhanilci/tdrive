## B · Deney tasarımı ve karar sınırları

Referanslar açık tasarım gerekçeleridir. Dış yayının puanı yerel kazanım kabul edilmez. S = scripts/audit_astra, E = experiments, W = workers, D = outputs/v1_1_optimized. Optimizasyon kolunda geçmiş sonuç dosyası bir eğitim kaynağı olamaz.

### O1 · Görsel muhakeme

[Qwen-Drive](https://github.com/QwenLM/Qwen-Drive-1.0/blob/main/README.md) iki çıkarım kipine izin veriyor. [Ego durumunu algıdan ayırma](https://arxiv.org/abs/2511.13079) gerekçesiyle aynı görüş, seed ve komut altında gerçek geçmiş, geçmişi maskelenmiş kontrol ve aynı hızdaki dur/kalk olayları eşlenir. S/frames.log:7–9 medyan 0,068 m/s. Bu, fiziksel durma ile hatalı tahmini tek başına ayıramaz. Önce DIRECT ve REASONING uç nokta, ileri mesafe, yanlış kalkış ve ms ölçülür. Sonra yeterli bağımsız kalkış ve zorunlu durma varsa dengeli SFT. Köprü girdisi dört zamanlı üç RGB, 16×7 odometri, rota komutu ve ölçüm saati. Çıktı 50×3 yerel poz, kare kimliği ve zaman. Geç yanıt M06 desteği oluşturamaz. Hız alt sınırı reddedildi.

### O2 · Çeşitlilik

[ReCogDrive](https://arxiv.org/abs/2506.08052) görsel temsil ve üretici başlığı ayırır. E/e2_navsim_real_camera_recogdrive.py:195–211 eksik tensörleri raporluyor. Başlık tam yüklenmeden hız karşılaştırması yok. 42/43/44 ile aynı latentlerde DDIM 5,4,3,2 çalıştır. Her dal sesiz önbellek karışımını önlemek için model, görüş özeti, zaman ve seed ile ayrılır. Çıktı iki adet 6×8×3 sağ elli tensör. 0,25 m mod sayısını ve eşli ayrımı K12 tavanıyla birlikte değerlendir. Geçmiş rota ile koşullandırma sadece gözlem anındaki verilerden. Koşulsuz kol olmadan CFG, uyumsuz gürültü takviminde DPM reddedilir.

### O3 · Seçici

[NAVSIM v2](https://arxiv.org/abs/2506.04218) iki aşama gerektirir. E/e2_score_navsim_hetero_dual.py:81–145 yalnız tek aşama. M24 sıralama sözleşmesi adaylar, gözlem anına ait harita/BEV, hız ve M13 sert maskesini alır. Yalnız uygun indeks veya ret üretir. Aynı havuzda N8 ve önce doğrusal, sonra çiftli ve listeli kayıp. Oturum dışı tahminler, düşük hız eşiği 0,1 m/s, iki ayrı fark ve başarısızlık sayısı şart. Gelecek ekspertiz yalnız eğitim hedefi olabilir. Bir rejimde örnek yoksa küresel terfi yok. Sıralama öncesi filtre ile son fizik doğrulaması birlikte kalır.

### O4 · Anlam ve doğrulama

[Kalibrasyon yanlılığı](https://arxiv.org/abs/2405.15709) nedeniyle E4:315–349 başlığının 5×6 logitleri için sınıf F1, NLL, Brier, güvenilirlik ve yalnız ufku değiştiren negatif kontrol birlikte ölçülür. Eş bütçeli CE, ters karekök frekans, focal γ=2, kosinüs ve ısınma. Eğitim istatistikleri sabit. 4 s ve makro F1 düşerse veya ufuk karıştırma daha iyiyse yeni başlık terfi etmez. M06 ek girdileri kapsama sağlığı, kaynak kimliği ve zaman. Eksik kapsama UNKNOWN. Tekrarlı paket bağımsız gözlem sayılmaz. Yeni tehlikede gecikme 0.

### O5 · Risk politikası

[Risk duyarlı politika gradyanı](https://arxiv.org/abs/2405.14749) beklenen maliyet ve kuyruk tahminini ayırır. E6:226–338 adım öncesi gizli durumunu, ppo_cvar.py:240–327 iki çarpanı kontrol et. Bölüm maskeli 1/4/8 adım, 96/192 bölüm, 0,01 çift adım, üç seed. Girdi hareketli aktör geçmişi, geçerli aday maskesi ve nedensel geri besleme. Çıktı aday, sınırlı artık ve maliyet tahmini. Önce eş bütçeli kısa tarama, sonra doğrulamada kuyruk ve ilerlemenin birlikte iyileşmesi. Yalnız eğitim başarısızlığı yöntem değiştirme gerekçesi olamaz. GRU veya CVaR ancak çoklu başlangıçlarla doygunluk ve kapalı çevrim gerilemesi gösterilirse alternatif RL rolüyle kıyaslanır.

### O6 · Ayrım ve M21

[Etkin örnek seçimi](https://arxiv.org/abs/2503.11062) keşif ve örnek maliyetini birlikte ele alır. configs/split_manifest.json metadatasında kilitli Las Vegas ve Singapore one-north haritalarını, tüm test araçlarını ve oturum köklerini dışla. Boston beş eğitim, Pittsburgh dört doğrulama klibi. [nuScenes](https://www.nuscenes.org/tutorials/nuscenes_tutorial.html) trainval Singapore Queenstown ayrı kalibrasyon alanı. Veri kümesi dönüşüm yanlılığı ayrıca ölçülür, erişim başarısızsa aynı haritayı yeniden kullanma. M21 yalnız eğitim kayıpları ve önceki tur anlaşmazlığıyla 400/800/1200/2000 farklı örnek seçer. Kayıt sayısı yetersizse tekrarlarla bütçe doldurma. Görüş bozulmaları aynı sahne boyunca ortak parametreli. Kilitli yükleyici geliştirme yürütülebilirine bağlanmaz.

### O7 · Ortak risk

[Kalibrasyon](https://arxiv.org/abs/2405.15709) için her ufukta Platt, sıcaklık, izotonik seçimi kalibrasyon oturumları dışarıda bırakılarak yapılır. Doğru sınıf olayı ayrı. M24 temas girdisi aktör kimliği, 2 s ileri tam iz ve gözlem anındaki dört skor. Çıktı temas olasılığı veya eksik etiket. Kesilen son 40 kare sağ sansürlü. Doğrulanmış pozitif ve negatif örnek olmayan katmanda model üretme. Sahte temas vekili veto.

