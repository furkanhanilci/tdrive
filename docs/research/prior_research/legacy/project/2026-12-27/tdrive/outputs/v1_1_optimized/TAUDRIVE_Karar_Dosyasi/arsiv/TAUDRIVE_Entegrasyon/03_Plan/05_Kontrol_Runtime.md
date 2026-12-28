# Dinamik NMPC, çalışma profilleri ve doğrulama

Bu plan CARLA benzetimi içindir. Araç üzerinde uygulanabilirlik veya güvenlik sertifikasyonu sonucu içermez.

## 1. Model kurma sırası

1. CARLA araç blueprint kimliğini, fizik ayarlarını, kütle ve dingil özelliklerini sürümle. Referans noktasını ağırlık merkezi veya arka aks olarak açıkça tanımla. M09 ve M14 arasında gereken ofseti gövde yönünde uygula.
2. Durum vektörü `[X,Y,ψ,vx,vy,r,δ,a]`, giriş `[δ_dot,j]` olarak tanımlanır. Konum metre, hız m/s, ivme m/s², açılar radyan, yaw rate rad/s ve jerk m/s³ birimindedir.
3. Başlangıç varsayımı olarak boylamsal ivmeyi gövde doğrultusundaki net kuvvet/kütle biçiminde tanımla. Aşağıdaki doğrusal lastik yaklaştırmasını düşük kayma pilotunda değerlendir. CARLA ölçümünden alınan hız türevi ile gövde ivmesini aynı kabul etme.

```text
X_dot = vx cosψ − vy sinψ          Y_dot = vx sinψ + vy cosψ
ψ_dot = r                           vx_dot = a + r vy
αf = δ − atan2(vy + lf r, vx)      αr = −atan2(vy − lr r, vx)
Fyf = Cf αf                         Fyr = Cr αr
vy_dot = (Fyf cosδ + Fyr)/m − r vx
r_dot  = (lf Fyf cosδ − lr Fyr)/Iz
δ_dot  = u0                         a_dot = u1
```

Cf ve Cr başlangıçta aks başına katsayılardır. Yüksek kayma ve düşük hız geçerliliği ayrıca sınanır. Durmaya yakın bölgede kinematik tek iz modeliyle yumuşak geçiş önerilir. Geçişte durum, türev ve maliyet sıçramasını ölç. Bu ilk model geri sürüş için doğrulanmış sayılmaz.

4. Direksiyon step ve sinüs, düz hızlanma, yavaşlama ve sabit yarıçaplı viraj kayıtları oluştur. Parametre tanılama ile doğrulama kayıtlarını ayır. Yanal hız ve yaw rate hatası sistematikse önce eksen, zaman ve referans noktası farklarını denetle.
5. CasADi ile dinamik modeli kur. acados OCP için durum, giriş, parametre, başlangıç eşitliği ve referans dizisini ayarla. Yanal ve boylamsal hatayı yolun teğet-normal çerçevesine taşı. Açı farkını atan2(sin Δψ, cos Δψ) ile sar.
6. Aşama maliyetine takip hatası, giriş, giriş değişimi ve belgelenmiş gevşeme cezalarını ekle. Terminal ağırlığını ayrı tanımla. Bir önceki giriş karar değişkenine bağlıysa artırılmış hesap veya aşamalar arası eşdeğer parametrizasyon kullan. Sekiz fiziksel durum ile sayısal yardımcı değişkenleri ayır.
7. Direksiyon, direksiyon hızı, ivme, jerk, yol sınırı ve aktör açıklığı için sert veya yumuşak kısıt kararlarını yapılandırmaya yaz. Sayısal sınırları araç modelinden ve önceden ayrılan pilot veriden belirle. Gevşeme varsa aktif kısıtı ve azami değeri sakla.
8. Önce klasik referansta soğuk başlangıçla çöz. Ardından önceki çözümü kaydır, başlangıç durumunu yeni ölçüme sabitle. Ufuk, ağ, SQP/RTI ve sıcak başlangıç etkilerini birer değişkenle ölç. Dört saniyelik aday ufku çözücü ufkunun zorunlu süresi değildir.

## 2. M13–M15 yetki sırası

| Durum | Beklenen davranış | Doğrulama |
|---|---|---|
| Düzeltme geçerli | M13 kabul kaydı açar | parent_id seçilen adaya gider |
| Düzeltme sınırı aşıyor | Özgün yolu tekrar değerlendir | İlk ihlal ve konumu görünür |
| Havuz boş | Ayrı alternatifin geçerliliğini değerlendir | Boş kümeden argmax yok |
| Çözüm başarılı ama geç | M22 reddeder | Eski nesil yeni çevrime geçmez |
| Geçerli alternatif var | M22 tek kaynak seçer | M15 bir kez yazar |
| Geçerli kaynak yok | Yetkisiz çevrimi kaydet ve simülasyon hata prosedürünü uygula | Sessiz komut tekrarını raporla |

Bir komutun son kullanma süresi planın son noktasıyla aynı olmak zorunda değildir. Sonraki komut için güncel nesil, geçerlilik ve çevrim koşulları yeniden hesaplanır.

## 3. Saatler ve profiller

- **P0** Simülasyon bekleyebilir. İki üretici ve kaynak modelle kalite referansı kur. Gerçek geçen süreyi yine kaydet.
- **P1** Kaynak model ve iki üretici farklı hızlarda yanıtlar. Karar anında yalnız hazır ve geçerli paketleri kullan.
- **P2** Aynı düzen içinde M05, kaynak modelin görevini üstlenir. Kompakt modelin ihtiyaç duyduğu algı gecikmesini dahil et.
- **P3** Koşullu çağrı kuralını girişler ve eşiklerle kilitle. Hangi üreticinin kaç çevrim atlandığını ve kalan desteği göster.

M16 için kuyruk süresi = başlama − kuyruğa giriş, işlem = bitiş − başlama, tüketim beklemesi = kullanım − bitiş. Ölçüm yaşı aynı saat alanında kullanım − yakalamadır. Simülasyon ve monoton duvar saatlerini birbirinden çıkarmak geçersizdir. Senkron CARLA’da durdurulan simülasyon süresini P1–P3 için açık bir gecikme modeliyle temsil et.

Başlangıç taraması algıda 2,5/5/10 Hz, her üreticide 1/2/5 Hz, semantikte 0,5/1/2 Hz ve kontrol ile kanıt taşımasında 20 Hz. Semantik ve aday yaşında 0,5 s, kalan destekte 2 s ilk pilot değerleridir. Bunlar başarılı performans veya güvenli alt sınır iddiası taşımaz.

## 4. Hata enjeksiyonu

Aynı olay listesinde 0, 10, 30, 60 ve 100 ms gecikmeyi ayrı uygula. M16 için 200 ve 500 ms ek stres koşulu oluştur. Eski nesil, tekrarlanan cevap, süreç durması, NaN, tahmin ufku bitişi ve yanlış yetki kimliğini tek tek ekle. Ölçümler p50/p95/p99, bitiş süresi ihlali, yanlış kabul, alternatif kullanımı, takip RMSE ve tamamlanma oranıdır. Yazıcı başına her çevrimde en fazla bir geçerli yazma bulunması birim testi koşuludur.

## E18 · Mimari karşılaştırma akışı

Zaman damgalı pozları kontrol öncesinde al. Güncel ego çerçevesine dönüştür, eksik desteği maskele ve M13 ile denetle. M14 ayarlarını, M22 süre sınırını ve M15 komut dönüşümünü sabitle. Doğrudan komut üretenleri A’da tut. G34’te uyarlamaları açıkça belirt.

[E18 • G31–G45](06_Deneyler.md)
