# G Grafikler

T kodları 07_Karar_Analizi.md tablolarına gider. Bunlar şekil tarifleridir. Her sonuçta n, sürüm ve belirsizlik ver.

## G01 · Karar mimarisi

- **Tür ve X** — Akış, gözlemden komuta
- **Y veya renk** — Üç dal
- **Karşılaştırma** — M06 ve M10 birleşimi
- **Yer** — Yöntem T02

## G02 · Kapsam

- **Tür ve X** — Çubuk, split
- **Y veya renk** — Kayıt sayısı
- **Karşılaştırma** — Geçerli, eksik ve başarısız
- **Yer** — Veri T01

## G03 · NAVSIM v1.1

- **Tür ve X** — Nokta, yöntem
- **Y veya renk** — PDMS
- **Karşılaştırma** — N0–N8 aynı split
- **Yer** — Ana T03

## G04 · NAVSIM v2.1.2

- **Tür ve X** — Isı haritası, alt skor
- **Y veya renk** — Yöntem ve skor
- **Karşılaştırma** — EPDMS ve bileşenler
- **Yer** — Ana T04

## G05 · Ufuk hatası

- **Tür ve X** — Çizgi, 1–4 s
- **Y veya renk** — ADE ve FDE m
- **Karşılaştırma** — A, B, seçilen ve oracle
- **Yer** — Ek T05

## G06 · Durma yanlılığı

- **Tür ve X** — Nokta, ilk hız m/s
- **Y veya renk** — İlerleme m
- **Karşılaştırma** — Duran ve kalkan ego
- **Yer** — Ek T03

## G07 · Üretici katkısı

- **Tür ve X** — Çizgi, K=2/6/12
- **Y veya renk** — Oracle ve seçim farkı
- **Karşılaştırma** — A, B, karışık, eşit hesap ayrı
- **Yer** — Ana T07

## G08 · Çeşitlilik

- **Tür ve X** — Dağılım, yol uzaklığı m
- **Y veya renk** — Benzersiz aday sayısı
- **Karşılaştırma** — Tekrar eşiğini belirt
- **Yer** — Ek T07

## G09 · Kalibrasyon

- **Tür ve X** — Eğri, güven
- **Y veya renk** — Gerçekleşen oran
- **Karşılaştırma** — Köşegen ve kalibrasyon öncesi sonrası
- **Yer** — Ana T07

## G10 · Öğrenme

- **Tür ve X** — Çizgi, çevre adımı
- **Y veya renk** — Ödül ve maliyet
- **Karşılaştırma** — Seed bantları ve ham eğri
- **Yer** — Ek T08

## G11 · Kapalı çevrim

- **Tür ve X** — Nokta, yöntem
- **Y veya renk** — Başarı % ve Driving Score
- **Karşılaştırma** — C3–C8 ayrı paneller
- **Yer** — Ana T06

## G12 · Risk dengesi

- **Tür ve X** — Saçılım, tamamlama %
- **Y veya renk** — CVaR maliyet
- **Karşılaştırma** — PPO, Lagrange, CVaR
- **Yer** — Ana T08

## G13 · Takip

- **Tür ve X** — Zaman s
- **Y veya renk** — Hız m/s, hata m
- **Karşılaştırma** — Hedef ve gözlem
- **Yer** — Ek T10

## G14 · Dinamik kontrol

- **Tür ve X** — Yay uzunluğu m
- **Y veya renk** — Yanal hata m, direksiyon rad
- **Karşılaştırma** — MPC ve NMPC
- **Yer** — Ana T10

## G15 · Fren olayı

- **Tür ve X** — Olaya göre zaman s
- **Y veya renk** — İvme m/s², jerk m/s³, açıklık m
- **Karşılaştırma** — Algı ve müdahale anlarını işaretle
- **Yer** — Ana T10

## G16 · Aday yollar

- **Tür ve X** — BEV, x m
- **Y veya renk** — y m
- **Karşılaştırma** — Eşit ölçek, altı aday ve kabul edilen
- **Yer** — Ana T07

## G17 · Örtülü yaya

- **Tür ve X** — Kamera ve BEV, dört an
- **Y veya renk** — Görüş ve iddia
- **Karşılaştırma** — Önce, görünüm, seçim ve sonrası
- **Yer** — Ana T09

## G18 · Kanıt

- **Tür ve X** — Matris, tahmin
- **Y veya renk** — Referans sınıf
- **Karşılaştırma** — Beş durum, ham n ve satır %
- **Yer** — Ek T07

## G19 · Düzeltme

- **Tür ve X** — Eşli nokta, tür
- **Y veya renk** — Açıklık m, müdahale %
- **Karşılaştırma** — Ham, hız, yanal, ortak
- **Yer** — Ek T10

## G20 · Bilgi yaşı

- **Tür ve X** — Çizgi, yaş ms
- **Y veya renk** — Geçerli aday %
- **Karşılaştırma** — M23 açık ve kapalı
- **Yer** — Ek T11

## G21 · Dayanıklılık

- **Tür ve X** — Isı haritası, bozulma
- **Y veya renk** — Yöntem ve skor farkı
- **Karşılaştırma** — Temiz referans, OOD ayrı
- **Yer** — Ana T06

## G22 · Yetki

- **Tür ve X** — Basamak, gecikme ms
- **Y veya renk** — Geç kabul sayısı
- **Karşılaştırma** — Yanlış nesil ve alternatif
- **Yer** — Ek T11

## G23 · Profiller

- **Tür ve X** — Saçılım, p95 ms
- **Y veya renk** — Risk
- **Karşılaştırma** — P0–P3, çağrı sayısı
- **Yer** — Ana T11

## G24 · Kuyruk

- **Tür ve X** — Sağkalım, maliyet
- **Y veya renk** — P(C>x)
- **Karşılaştırma** — VaR çizgisi, CVaR ve n
- **Yer** — Ana T08

## G25 · Karşıolgusal etki

- **Tür ve X** — Eşli fark, müdahale
- **Y veya renk** — Seçim olasılığı farkı
- **Karşılaştırma** — Etkisiz ve ilgisiz kontrol
- **Yer** — Ana T09

## G26 · Kaynak model

- **Tür ve X** — Çizgi, 0–4 s
- **Y veya renk** — Makro F1
- **Karşılaştırma** — Kompakt model ve VLM sürümleri
- **Yer** — Ek T12

## G27 · Veri döngüsü

- **Tür ve X** — Çizgi, eğitim örneği
- **Y veya renk** — Yeni rota başarısı
- **Karşılaştırma** — Tek geçiş ve hata toplama
- **Yer** — Ek T13

## G28 · Anlama

- **Tür ve X** — Nokta, açıklama türü
- **Y veya renk** — Doğru anlama %
- **Karşılaştırma** — Katılımcı ve vaka kümeleri
- **Yer** — Ek T14

## G29 · Ablasyon

- **Tür ve X** — Orman, eşli fark
- **Y veya renk** — Kaldırılan bileşen
- **Karşılaştırma** — GRU, attention, M06, M12
- **Yer** — Ana T07

## G30 · Maliyet

- **Tür ve X** — Çubuk, profil
- **Y veya renk** — Süre ms
- **Karşılaştırma** — Kuyruk, işlem ve bekleme
- **Yer** — Ek T11

## G31 · Genel mimari performansı

- **Tür ve X** — Sistem bazlı çubuk
- **Y veya renk** — Sürüş skoru
- **Karşılaştırma** — Doğal sistem, eşlenmiş rota
- **Yer** — Ana T15

## G32 · Modüler, uçtan uca ve hibrit

- **Tür ve X** — Gruplu çubuk
- **Y veya renk** — Skor, tamamlama ve başarı
- **Karşılaştırma** — Autoware Classic, UniAD, τDRIVE
- **Yer** — Ana T15

## G33 · Autoware Classic ve τDRIVE

- **Tür ve X** — Senaryo bazlı fark
- **Y veya renk** — Başarı farkı (yüzde puan)
- **Karşılaştırma** — G45 üzerinden τDRIVE eksi Autoware
- **Yer** — Ana T15

## G34 · Planlayıcı karşılaştırması

- **Tür ve X** — Yöntem bazlı çubuk
- **Y veya renk** — Sürüş skoru
- **Karşılaştırma** — Ortak NMPC ve aynı araç
- **Yer** — Ana T15

## G35 · Çarpışma sıklığı

- **Tür ve X** — Yöntem bazlı çubuk
- **Y veya renk** — 100 km başına olay
- **Karşılaştırma** — Toplam çarpışma ve mesafe
- **Yer** — Ana T16

## G36 · Rota tamamlama

- **Tür ve X** — Yöntem bazlı çubuk
- **Y veya renk** — Ortalama tamamlama (%)
- **Karşılaştırma** — Erken durma ve başarısızlıklar dahil
- **Yer** — Ana T16

## G37 · Sürüş konforu

- **Tür ve X** — Üç panel
- **Y veya renk** — İvme ve jerk RMS
- **Karşılaştırma** — Aynı hız aralıklarında boyuna ve yanal ivme ile jerk
- **Yer** — Ana T16

## G38 · Kritik olaylar

- **Tür ve X** — Gruplu çubuk
- **Y veya renk** — Başarı (%)
- **Karşılaştırma** — Örtülme, önüne geçme, sola dönüş ve acil fren
- **Yer** — Ana T16

## G39 · Çevresel dayanıklılık

- **Tür ve X** — Koşul ısı haritası
- **Y veya renk** — Başarı (%)
- **Karşılaştırma** — Açık hava, yağmur, sis, gece ve sensör kaybı
- **Yer** — Ana T16

## G40 · Hesaplama verimliliği

- **Tür ve X** — Gruplu çubuk
- **Y veya renk** — Gecikme (ms)
- **Karşılaştırma** — Gözlemden komuta p50, p95 ve p99
- **Yer** — Ana T17

## G41 · Güvenlik ve ilerleme sınırı

- **Tür ve X** — Tamamlamaya göre dağılım
- **Y veya renk** — 100 km başına çarpışma
- **Karşılaştırma** — Yüksek tamamlama ve az çarpışma
- **Yer** — Ana T17

## G42 · Yeni haritalara genelleme

- **Tür ve X** — Gruplu çubuk
- **Y veya renk** — Başarı (%)
- **Karşılaştırma** — Aynı trafikte bilinen ve yeni haritalar
- **Yer** — Ana T17

## G43 · Hata türleri

- **Tür ve X** — Yığılmış çubuk
- **Y veya renk** — Başarısız koşulardaki pay (%)
- **Karşılaştırma** — Her başarısız koşuya tek ana neden
- **Yer** — Ana T18

## G44 · Açıklama ve izlenebilirlik

- **Tür ve X** — Gruplu çubuk
- **Y veya renk** — Denetlenen kararlar (%)
- **Karşılaştırma** — Karar izi, kanıt bağı ve tekrar
- **Yer** — Ana T18

## G45 · Senaryo bazında başarı

- **Tür ve X** — Senaryo ve yöntem matrisi
- **Y veya renk** — Başarı (%)
- **Karşılaştırma** — Eşlenmiş olaylar, sayılar ve aralıklar
- **Yer** — Ana T18

