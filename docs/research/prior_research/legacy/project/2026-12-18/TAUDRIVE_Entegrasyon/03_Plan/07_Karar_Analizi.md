# G6 ve G7 · Açıklanabilirlik, hata analizi ve teknik inceleme

## Kararın izini oluştur

Örnek bir zincir `obs_12 → A_2 → proposal_30 → reference_31 → solve_32 → auth_33 → write_34` şeklindedir. Her düğümden diğer ebeveynlerine de bağlantı ver. Örneğin proposal_30 hem A_2 hem M06 ve M10 sürümlerine bağlıdır. Sadece son yörüngeyi kaydetmek elenen adayları açıklamaya yetmez.

1. Karardan hemen önce aday tensörünü, maskeyi, iddiaları, kanıtı, GRU durumunu, RNG durumlarını ve NMPC sıcak başlangıcını sakla. Zamanlama olaylarını sıralı kaydet.
2. Müdahalesiz tekrar yap. Deterministik karşılaştırmada kimlikleri, diğer sayısal çıktılarda kaydedilen toleransı kontrol et. Eşleşme yoksa ilk sapmayı işaretle.
3. Bir iddiayı çıkar. Diğer tüm alanları geri yükle. Seçim olasılığının farkı, seçilen yol, hız düzeltmesi, M13 kararı, M22 yetkisi ve gönderilen komutu karşılaştır.
4. Aynı işlemi ilgisiz bir iddia için yap. İki müdahalenin etkisi benzerse açıklama özgüllüğü zayıf olabilir. Aday değişmemesi, dağılımın değişmediği anlamına gelmez.
5. Ortam deneyinde yalnız bir çevre unsurunu değiştir. Aynı başlangıç ve seed sonrasında gelecek gözlemler ayrışabilir. Bu etkiyi sabit aday müdahalesiyle karıştırma.
6. İnsan değerlendirmesi için vakaları başarı, hata, örtülme ve belirsizlik düzeyine göre örnekle. Doğru referans yanıtları bağımsız denetlet. İnsan katılımcı prosedürleri ve onam tamamlanmadan veri toplama.

## Hata sınıfları

| Belirti | İlk inceleme | Ayrıştırıcı test |
|---|---|---|
| İki planlayıcı ters yöne dönüyor | Yaw ve y ekseni | Aynı analitik sol virajı iki adaptörden geçir |
| B çıktısı ardışık karelerde sabit | Cache anahtarı ve omurga | Aynı ego ile tamamen farklı görüntü ver |
| Sürekli ani yavaşlama | M10 engel marjı, M13 ret gerekçesi, M22 süre aşımı | Ham adayı, düzeltilmiş yolu ve uygulanan kaynağı sırayla incele |
| Örtülü yaya görünmezken şerit boş kabul ediliyor | Görünürlük maskesi ve UNKNOWN | Görünen alan oranını tek değişken olarak düşür |
| Seçim iyi, araç takibi kötü | Zaman hizası, doygunluk, araç modeli | Aynı kabul edilmiş yolu bağımsız takip et |
| PPO ödülü iyi, araç duruyor | İlerleme ve müdahale maliyeti | Mesafe, süre ve müdahaleyi birlikte çiz |
| Kuyruk maliyeti oynak | Az bölüm, tek rotanın baskınlığı | Rota kümeleriyle yeniden örnekle |
| Dil ablasyonu etkisiz | Semantik kapı, A’nın kendi gerekçesi | Sabit adaylarda yalnız M06 çıkışını değiştir |
| Kompakt model çok başarılı | Komşu kare ve etiket sızıntısı | Kayıt kökenine göre yeniden böl |

## Sonuç tabloları

| ID | İçerik | Asgari rapor alanı |
|---|---|---|
| T01 | Modeller | Sürüm, eğitim kaynağı, etkin girdiler, dondurulan katman |
| T02 | Yöntem sınıfları | Algı, plan, kontrol ve erişim izinleri |
| T03 | NAVSIM v1.1 | PDMS, örnek sayısı, fark ve aralık |
| T04 | NAVSIM v2.1.2 | EPDMS ve resmî ölçüm bileşenleri |
| T05 | KITScenes | Doğal ufuk, ADE/FDE, kapsama |
| T06 | CARLA | Başarı, ilerleme, ihlal, çökme |
| T07 | Semantik ve seçim | F1, ECE, oracle farkı, değişen seçim |
| T08 | Risk | Ortalama, CVaR, α, kuyruk sayısı ve ilerleme |
| T09 | XAI | Etkisiz kontrol, politika etkisi ve komut etkisi |
| T10 | NMPC | RMSE, jerk, minimum açıklık, çözüm durumu |
| T11 | Hesap maliyeti | Uçtan uca gecikme, yaş, toplam hesap ve düşen istek |
| T12 | VLM karşılaştırması | Etkin görünüm, hassasiyet, doğruluk ve maliyet |
| T13 | Temsil ve veri döngüsü | Aynı bütçede çeşitlilik ve aktarım |
| T14 | İnsan değerlendirmesi | Anlama, yanıt süresi, uygun güven ve belirsizlik |

## Teknik inceleme akışı

1. Önce geçit görüntüsünü gösterin. Hangi alanın gözlendiğini ve aracın hangi anda hangi bilgiye eriştiğini işaretleyin.
2. Aynı sahnedeki altı adayı ve geçerlilik maskesini gösterin. En iyi olası aday ile seçileni ayırın. M13 veya M22 sonucu değiştirdiyse nedenini izden okuyun.
3. Aynı girişte tek bir iddiayı kaldırın. Seçim olasılığı, yol ve komut üzerindeki etkileri ayrı ayrı gösterin. İlgisiz bir iddiayla kontrolü tekrarlayın.
4. Bir başarıyı ve bir hatayı aynı ölçütle yorumlayın. Risk iyileştiyse ilerlemenin bedelini de kontrol edin. İşe yaramayan bir değişikliği neden geri aldığınızı açıklayın.
5. Her şeklin yanına veri kaynağını, senaryo filtresini, birimi, örnek sayısını, belirsizliği ve çalıştırma komutunu ekleyin. T01–T18 dizininde ölçülmeyen alanları gerekçesiyle işaretleyin.
6. Hazır deponun sürümünü ve onu açıklayan makaleyi ayrı kaydedin. Sizin yazdığınız dosyaları ve değiştirdiğiniz işlevleri gösterin. İkinci bir uygulayıcının temiz bir dizinde aynı şekli üretmesini sağlayın.

## E18 · Mimari karşılaştırma akışı

| ID | Çıktı | Kabul kaydı |
| --- | --- | --- |
| T15 | G31–G34 | Sistem skorları, protokol ve kontrolcü |
| T16 | G35–G39 | Mesafe, konfor ve olay sayıları |
| T17 | G40–G42 | Gecikme, sınır ve yeni haritalar |
| T18 | G43–G45 | Hata, karar izi ve senaryo paydaları |


Her protokol ve yöntem için ayrı satır aç. Sayıları, etki büyüklüğünü ve belirsizliği bildir. Atlas yalnızca sentetik örnekler içerir.

| ID | Çıktı | Kabul kaydı |
| --- | --- | --- |
| T15 | G31–G34 | Sistem skorları, protokol ve kontrolcü |
| T16 | G35–G39 | Mesafe, konfor ve olay sayıları |
| T17 | G40–G42 | Gecikme, sınır ve yeni haritalar |
| T18 | G43–G45 | Hata, karar izi ve senaryo paydaları |

G33 ve G45 • Aynı eşlenmiş olayları kullan. τDRIVE başarısından AW başarısını yüzde puan olarak çıkar. Gerçekleşmeyen tetikleri bildir. Boş hücrede tahmin verme.

G35–G42 • Toplam çarpışmayı 100 ile çarpıp toplam kilometreye böl. Sıfır mesafeyi tanımsız bırak. Jerk hesabında ardışık geçerli zamanları kullan. Başka bir nokta, bir ölçüyü iyileştirip diğerini kötüleştirmiyorsa incelenen nokta Pareto sınırının dışında kalır.

G43–G44 • Her başarısızlığa tek ana neden ata. İz bulunabilirliği, kanıt bağlantısı ve karar tekrarını ayrı denetle. İnsan kavrayışını G28’de tut.

Eşlenmiş rota kümelerini 2.000 kez geri koymalı örnekle. Her ölçüyü yeniden hesapla ve %2,5 ile %97,5 yüzdeliklerini ver. Başarısız koşuları koru. Küçük örneklerde ham çiftleri de göster.


[E18 • G31–G45](06_Deneyler.md)
