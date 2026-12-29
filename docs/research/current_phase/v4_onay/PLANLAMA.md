# V4 planlama kararı · M11 neyi, nasıl ve ne zaman seçecek?

[Genel mimari](README.md) · [39 işlev](ENVANTER.md) · [53 performans maddesi](KORUMA.md) · [Ölçüm](PROTOKOL.md)

## Önce hükümleri ayıralım

Hedef sürüş yolu, M11'in seçtiği, M12'nin sınırlar içinde düzelttiği ve M13'ün doğruladığı tam zamanlı yörüngedir. M11'e girmeden tek bir rota ve hız belirleyip yalnız benzer ivmeler arasından seçim yaptırmak kabul edilmez. M11'in bir dizin döndürmesi de tek başına yeterli değildir. Uygulanan önek seçili adayla karşılaştırılacak. Normal sürüşte M11'i atlayan veya seçimi başka bir maliyetle değiştiren komut sayısı sıfır olmalıdır.

### Yerel bulgu 1 · Üretici çeşitliliği

[50 NAVSIM geliştirme kaydını](../../../../../tdrive/outputs/v2/nav.csv) tekrar topladım. Her kayıt üç tohumun ortalamasıdır. Tek kaydı üç bağımsız deney gibi saymadım. [Aday kaybı tablosu](aday_kaybi.csv) ilk aşama sonuçlarını içerir.

| Kayıtlar | Flow en iyi | DDIM5 en iyi | Birleşik havuz en iyi | GTRS seçimi | GTRS ile tavan farkı |
|---|---:|---:|---:|---:|---:|
| v1.1 tümü, 50 |90,48|75,71|94,29|79,48|14,81|
| v2.1.2 hareketli, 32 |93,11|87,58|94,49|93,57|0,92|
| v2.1.2 durgun, 18 |96,44|61,00|98,31|59,13|39,17|

İlk üç sütunda değerlendirme etiketleri kullanılıyor. Bu sütunlar yalnız aday potansiyelini ölçer. v1.1'de Flow'a difüzyon eklenince teorik tavan 3,81 puan yükseliyor. Durgun v2 örneklerinde iyi bir aday bulunmasına rağmen GTRS'nin seçtiği aday ortalama 39,17 puan geride. Hareketli ve durgun farkı sonradan incelenmiş. Hızı eşikleyerek GTRS'yi açıp kapama gerekçesi olamaz. Bu kıyasta M11 ve üçüncü geometri ailesi çalışmıyor. Rakamlar CARLA sonuçları değildir.

**Sonuç.** [GTRS](https://arxiv.org/abs/2506.06664) skorları bağlama göre güvenilirlik ve eksik gözlem işaretiyle birlikte M10'a girecek. Öğretmenin hangi adayları değerlendiremeyeceği kaydedilecek. Özellikle ilk kalkış, kuyruk, yeşile dönüş ve park ayrımında skorlayıcının hataları ayrıca sınanacak. [Örnek çeşitliliği çalışması](https://arxiv.org/abs/2609.01799) doğrultusunda yalnız iyi örnekler arasındaki farkı değil, az farkla güvensiz alternatifleri ayırt etmeyi de test edeceğiz.

### Yerel bulgu 2 · Gerçek ağırlığın aday sayısı

[M11 sözleşme testi](m11_sozlesme.csv) CPU'da arşivdeki best_state_dict ile yapıldı. Yükleme strict=True. PyTorch tohumu 307, 6/12/18 aday, her biri için 128 rastgele giriş, aday başına 10 değer, iki adet 6 bileşenli iddia, 2 geri bildirim. Geçerlilik maskesinde ilk aday açık, kalanlar rastgele. Aynı girdiler bir kez karıştırıldı. Ayrıca maskesi boş ve tüm aday özellikleri aynı iki kontrol yapıldı. Bütün girişler yapaydır.

* 384/384 seçim izinli maskeden geldi. Dizi karıştırılınca özgün kimliğe geri dönüş 384/384 aynıydı. Boş maskede 384/384 seçim -1 oldu. Bu çıktı kesinlikle Python'da son adayın dizini olarak kullanılamaz.
* Tam özdeş özelliklerde 384/384 ilk indeks seçildi. Bu, deterministik argmax eşitlik davranışı. Kaynak ailelerini sabit sırayla dizmek sistematik tercihe dönüşebilir. Aynı zamanlı ve uzamsal yolu üreten adaylar kaynak kümesi korunarak tekilleştirilir. Farklı yollar aynı özelliklere düşerse bu bir temsil hatası olarak kaydedilir. Tam eşitlikte geçerli adaylar kaynak adını kullanmayan, kayıtlı ve tekrarlanabilir içerik sırasına girer. Bu sıralama öğrenilmiş skorları geçersiz kılamaz.
* Test edilen politika değişken K kabul ediyor. GTRS, dünya modeli veya yeni semantik özelliklerini eski 10 sütunun üzerine yazmak anlam uyumunu bozar. Eski özellik sözleşmesi sabit tutulur. Yeni girdiler için mevcut gövde korunarak ayrı koşullandırma başlığı ve açık ağırlık sürümü denenir. Sıfırdan eğitim yok. Uyum ve fişten çekme katkısı gösterilmeden yeni başlık tamamlandı sayılmaz.

## Bir karar çevrimi

1. M16 kaynak anını sabitler. M05/M06 güncel kanıtı ve varsa geçerli M03 bağlamını birleştirir. M24 manevra dağılımı verir. Hiyerarşik politika için üst seçenek olasılığı, süre, bitiş ve alt seçim ayrı kaydedilir.
2. Başlangıç deneyinde Flow 6, DiT 6 ve geometri 6 aday için eşit üretim bütçesi denenir. Bu bir hesap hipotezi. Hiçbir ailenin kazanma kotası yok. Üretici etiketi, örnekleme tohumu, girdiler, doğal çıktı ve çalışma süresi birlikte kaydedilir. Gecikme bütçesi gerekçesiyle bir ailenin örnek sayısı sessizce sıfırlanamaz.
3. M09 bütün yolu ortak zamana taşır. Geometri yol izleme, bekleme, yol verme ve güvenle geçme seçeneklerini yalnız araç üstü kanıtla üretir. Durumsal güvenlik dalları adayın kimliğine bağlanır. M25 kesin geçersizleri gerekçeli maskeler. M10 her yolu aynı fizik modeli ve aynı tahminlerle değerlendirir.
4. M11 tek geçerli aday kaldığında bunun zorunlu seçim olduğunu kaydeder. Birden çok aileye ait geçerli aday olduğundaki tercih oranı ayrıca raporlanır. Bir model yalnız tek adaylı havuzda etkili görünüyorsa öğrenilmiş seçim başarısı iddia edilemez.
5. M12, M27 ve QP düzeltmelerinin büyüklüğü ayrı ölçülür. Seçimin davranışını değiştiren bir düzeltme onaylanmaz. Bir aday reddedilirse M11 aynı karar öncesi bellekten kalanları değerlendirir. Gerçekleşen hareket geri beslemesiyle GRU yalnız bir kez ilerler.
6. M14, yönlendirici, M22 ve M15 aynı zincir kimliğini taşır. Komut ile gerçekten izlenen yol arasındaki fark 0,5 / 1 / 2 saniye ufuklarında ve yeniden planlama anlarına kadar raporlanır. Yeni seçim eski planı keserse bu olay ayrı tutulur.

### Sorun nerede doğdu?

Hakem yalnız deney sonrasında aynı puan tanımıyla ham havuzun, M25 sonrası havuzun, seçilen adayın, düzeltilmiş referansın ve uygulanan hareketin puanlarını ayrı çıkarır. Geçersiz adaya hakem yüksek puan vermişse ret nedeni de gösterilir. Farklar üretim, ön eleme, seçim, düzeltme ve izleme kaybını ayırır. Etkileşimde alternatif gelecek gerçekten koşulmadıysa karşı olguya ölçülmüş sonuç denmez. Kaynak başına aday sayısı, benzersiz manevra, geçerli ufuk, tazelik, zorunlu seçim, serbest seçim, uygulanmış süre ve kapalı çevrim katkısı birlikte verilir.

## Altı kameranın planlamadaki karşılığı

[Pilot yerleşimi](../../../../scripts/rig.py) ve [NAVSIM karşılaştırmasını](../../../../../tdrive/scripts/v2/surround.py) ayrı tutuyoruz. 35 m içinde 50 NAVSIM kaydında 2.023 hedef merkezinden üç kamerada 1.009, altı kamerada 1.876 tanesi en az bir görüntüye düşmüş. Bu bir geometrik görüş ölçümü. Hedefin örtüsüz olduğunu veya modelin hedefi tespit ettiğini kanıtlamaz.

| Pilot RGB akışı | Yaw | Planlamada kullanımı | Zorunlu karşı örnek |
|---|---:|---|---|
| Ön | 0° | Şerit, duruş çizgisi, yayalar, ışık, ön araç | Uzak ışık ve minibüs arkası |
| Ön sol | −55° | Sola yaklaşan kesme, kavşak, dönüş çıkışı | Soldan dar giriş |
| Ön sağ | +55° | Sağ örtü, yaya niyeti, komşu araç | Sağdan bisiklet ve yaya |
| Arka | 180° | Arkadan kapanma, geçiş sonrası güvenli dönüş | Arkadan hızla gelen araç |
| Sol arka | −110° | Sol boşluk ve kamera geçişinde kimlik devamı | Kör noktada sollayan araç |
| Sağ arka | +110° | Sağ boşluk ve şeride dönüş | Sağda paralel seyir |

Sensörler sıra numarasına göre bağlanmaz. Pilotun dördüncü kamerası arka, NAVSIM betiğinde dördüncü sol arkadır. Açık kamera kimliği ile iç ve dış kalibrasyon birlikte doğrulanır. Ön üçlü isteyen yerleşik modele eğitiminde görmediği altı görüş zorla verilmez. Altı akışın tamamı M02/M23, BEV, M26 ve M10 üzerinden M11'i etkiler. Örtüşen çiftler metrik füzyonda kullanılır. Dört farklı çevre görünümünü kapatıp yalnız iki kameralı sürüşe geçilmez.

Her akış için renk kanalı ve ayna testi, kare sürekliliği, kalibrasyon ve izdüşüm hatası, komşu kamerada aynı nesnenin iki kez sayılması, maske kimliği kopması ve ilgili kararın değişimi ölçülür. Canlı tam profilde kayıp akış hata kaydıdır. Kamera etkisi yalnız ayrı etiketlenmiş ablasyon deneyinde ölçülür. Arka araç bilgisi ön çarpışma acil frenini iptal edemez.

