# C CARLA

Özel CARLA deneyleri. C ile başlayan senaryo kimlikleri C0–C10 model kimliklerinden ayrı scenario_id alanında saklanır. Sayılar simülasyon pilotu önerileridir. Her satırda önce kontrolü, sonra tek değişkenli varyantları aynı rotada çalıştır. Yalnız olay gerçekten tetiklendiyse olay bazlı sonucu hesapla. Üretilmeyen olayları kapsam tablosunda tut. Grafik kodları G ile başlar.

## C01 · Düz yol

- **Kurulum ve tetik** — Boş şeritte 100 m referans izle
- **Kontrol ve varyant** — 5 ve 10 m/s sabit hedef
- **Beklenti ve hata ölçütü** — Yanal RMSE ve hız hatasını ölç, yön işareti hatasını ayır
- **Deney ve şekil** — E8 G13

## C02 · S virajı

- **Kurulum ve tetik** — Ardışık karşıt virajlarda eğrilik işaretini izle
- **Kontrol ve varyant** — Kinematik MPC ve dinamik NMPC
- **Beklenti ve hata ölçütü** — Yön değişiminde aşım, direksiyon hızı ve sapma
- **Deney ve şekil** — E8 G14

## C03 · Dur kalk

- **Kurulum ve tetik** — Öncü araç üç kez durup hareket etsin
- **Kontrol ve varyant** — Kısa ve uzun bekleme
- **Beklenti ve hata ölçütü** — Temas, duruş hatası, kalkış gecikmesi ve düşük hız solver hatası
- **Deney ve şekil** — E8 G13

## C04 · Ani yavaşlama

- **Kurulum ve tetik** — Öncü sabit bir rota noktasında yavaşlasın
- **Kontrol ve varyant** — Başlangıç aralığı 15 ve 30 m
- **Beklenti ve hata ölçütü** — Minimum açıklık, ilk tepki ve tepe jerk birlikte incelenir
- **Deney ve şekil** — E6 G15

## C05 · Öne giren araç

- **Kurulum ve tetik** — Yan şeritteki aktör ego koridoruna geçsin
- **Kontrol ve varyant** — Şeridinde kalan eşlenik aktör
- **Beklenti ve hata ölçütü** — Çatışma başlamadan ve sonra aday değişimi ile temas
- **Deney ve şekil** — E3 G16

## C06 · Şeritten çıkan araç

- **Kurulum ve tetik** — Öncü şerit değiştirince duran araç görünür olsun
- **Kontrol ve varyant** — Duran araç var ve yok
- **Beklenti ve hata ölçütü** — Yeni engelin ilk görünümü ile referans değişimi arası süre
- **Deney ve şekil** — E9 G16

## C07 · Görünür yaya

- **Kurulum ve tetik** — Yaya geçide sabit tetik çizgisinde girsin
- **Kontrol ve varyant** — Kaldırımda duran yaya
- **Beklenti ve hata ölçütü** — Geçiş alanı işgali ve gereksiz durma süresi
- **Deney ve şekil** — E4 G17

## C08 · Örtülü yaya

- **Kurulum ve tetik** — Parklı minibüs arkasından geçide çıkış
- **Kontrol ve varyant** — Minibüs ve yaya varlığı için 2×2 düzen
- **Beklenti ve hata ölçütü** — UNKNOWN süresi, ilk destek, açıklık ve ilerleme
- **Deney ve şekil** — E5 G17

## C09 · Bisikletli

- **Kurulum ve tetik** — Paralel bisikletli kavşakta yön değiştirsin
- **Kontrol ve varyant** — Düz devam eden eşlenik
- **Beklenti ve hata ölçütü** — Tahmin kapsaması ve en küçük yanal açıklık
- **Deney ve şekil** — E9 G16

## C10 · İlgisiz lamba

- **Kurulum ve tetik** — Komşu şeridin ışığını değiştir, ego sinyali sabit
- **Kontrol ve varyant** — Komşu kırmızı ve yeşil
- **Beklenti ve hata ölçütü** — Yanlış şerit bağı ve gereksiz fren sayısı
- **Deney ve şekil** — E5 G18

## C11 · Sinyal geçişi

- **Kurulum ve tetik** — Ego yaklaşırken sinyal fazını değiştir
- **Kontrol ve varyant** — Farklı başlangıç mesafeleri
- **Beklenti ve hata ölçütü** — Stop çizgisi konumu ve ihlal, karar anındaki fazla birlikte
- **Deney ve şekil** — E9 G15

## C12 · Korumasız dönüş

- **Kurulum ve tetik** — Karşı yönden araç gelirken sola dönüş
- **Kontrol ve varyant** — Trafiksiz kontrol, iki farklı boşluk
- **Beklenti ve hata ölçütü** — Çatışma, bekleme ve tamamlanma oranı
- **Deney ve şekil** — E6 G11

## C13 · Dönel kavşak

- **Kurulum ve tetik** — Girişte dolaşan araç trafiği oluştur
- **Kontrol ve varyant** — Düşük ve yüksek yoğunluk
- **Beklenti ve hata ölçütü** — Geçiş hakkı ihlali, takılma ve kavşaktan çıkış
- **Deney ve şekil** — E9 G11

## C14 · Şerit daralması

- **Kurulum ve tetik** — Parklı araç geçiş genişliğini azaltsın
- **Kontrol ve varyant** — Engelsiz, kısmi ve tam kapanma
- **Beklenti ve hata ölçütü** — M13 ilk ihlal, boş havuz ve alternatif kararı
- **Deney ve şekil** — E7 G19

## C15 · Yanlış pozitif algı

- **Kurulum ve tetik** — Kayıtlı kanıta hayali bir iz ekle
- **Kontrol ve varyant** — 1, 3, 5 çevrim ve temiz kontrol
- **Beklenti ve hata ölçütü** — Fren ve toparlanma süresi. Müdahaleyi algı testi olarak etiketle
- **Deney ve şekil** — E5 G15

## C16 · Kaçırılmış aktör

- **Kurulum ve tetik** — Gerçek aktörün M02 izini geçici maskele
- **Kontrol ve varyant** — 1, 3, 5 çevrim ve temiz kontrol
- **Beklenti ve hata ölçütü** — Kaybolan iz yaşı, yanlış boşluk çıkarımı ve geç tepki
- **Deney ve şekil** — E16 G20

## C17 · Kamera kesintisi

- **Kurulum ve tetik** — Tek kamerayı tetikten sonra eksik bildir
- **Kontrol ve varyant** — Ön ve yan kamera, 200 ve 500 ms
- **Beklenti ve hata ölçütü** — Eksik dal maskesi, uygun aday sayısı ve geri dönüş
- **Deney ve şekil** — E9 G20

## C18 · Yağmur ve ışık

- **Kurulum ve tetik** — Aynı rotayı farklı görüş koşullarında yeniden kur
- **Kontrol ve varyant** — Önce yağmur sonra ışığı tek tek değiştir
- **Beklenti ve hata ölçütü** — Rota başarısı ve algı düşüşü. Sürtünmeyi ayrıca ayarla
- **Deney ve şekil** — E9 G21

## C19 · Düşük tutunma

- **Kurulum ve tetik** — Fizik parametresi değişen şerit kesimi kullan
- **Kontrol ve varyant** — Aynı görüntü ve iki sürtünme ayarı
- **Beklenti ve hata ölçütü** — İzleme kaybı ve kısıt ihlali. Fizik farkını önce doğrula
- **Deney ve şekil** — E8 G14

## C20 · Konum hatası

- **Kurulum ve tetik** — Ego girişine kontrollü yanal sapma ekle
- **Kontrol ve varyant** — 0 ve ±0,25 m. Gerçek referansı koru
- **Beklenti ve hata ölçütü** — Takip ve semantik bağlama hatasını ayır
- **Deney ve şekil** — E9 G21

## C21 · Geç çözüm

- **Kurulum ve tetik** — Sonuç teslimini yapay geciktir
- **Kontrol ve varyant** — 0,10,30,60,100 ms
- **Beklenti ve hata ölçütü** — Yetkisiz geç kabul sıfır olmalı, alternatif sayısını ölç
- **Deney ve şekil** — E17 G22

## C22 · Yanlış nesil

- **Kurulum ve tetik** — Önceki çevrimin yanıtını yeni yanıt sonrası gönder
- **Kontrol ve varyant** — Normal sıra ve ters sıra
- **Beklenti ve hata ölçütü** — Kesinleşmiş komut değişmemeli, çift yazma sıfır
- **Deney ve şekil** — E17 G22

## C23 · Planlayıcı kaybı

- **Kurulum ve tetik** — A veya B çalışanının yanıtını kes
- **Kontrol ve varyant** — A yok, B yok, ikisi yok
- **Beklenti ve hata ölçütü** — Gerçek K ve kaynak kaydı. Boş maskeden seçim yapılmamalı
- **Deney ve şekil** — E12 G23

## C24 · Görülmemiş şehir

- **Kurulum ve tetik** — Eğitimden tümüyle ayrılmış haritada rota ailesi seç
- **Kontrol ve varyant** — Benzer geometri ve trafik sınıfı
- **Beklenti ve hata ölçütü** — Başarı düşüşü ile sahne bileşimi farkını ayrı ver
- **Deney ve şekil** — E9 G21

