# Uygulama sırası ve geçiş koşulları

İlk test edilecek varsayım, aynı sahnenin iki üreticiden fiziksel zamanda karşılaştırılabilir yollar alabilmesidir. İlk tam prototipte öğrenilmiş seçim yerine açık bir maliyet kullanılır. Böylece gözlem, aday ve kontrol kaynaklı hatalar ayrılabilir. G kodları özgün şartnamedeki geçiş noktalarıdır.

## Faz 0 · Protokolü dondur

1. Birincil kıyasları E2, E3, E5, E6, E8, E10 ve E18 altında önceden işaretle. Diğer deneyleri aynı kapsam içinde açıklayıcı kıyaslar olarak kaydet. Bu öncelik bir raporlama önerisidir.
2. Sistem hedeflerini ölçülebilir karşılıklara bağla. Örneğin iki üreticinin tamamlayıcılığını sabit K altında en iyi adayla, seçicinin katkısını aynı havuzdaki seçilen adayla ölç.
3. Eğitim, kalibrasyon, doğrulama ve nihai test gruplarını harita, rota ve kayıt kökeniyle ayır. Öğrenme işine test metrik önbelleği verme.
4. Başarısız koşu tanımını, risk maliyeti birimlerini, birincil ölçüleri ve kabul toleranslarının pilotta nasıl belirleneceğini yaz. Ayarlama bittikten sonra yapılandırmayı özetle ve kilitle.

## Faz 1 · G0 kaynak kabulü

1. [Katalog](02_Kaynaklar.md) üzerinden önce iki NAVSIM sürümünü, CARLA 0.9.15 ve Bench2Drive 0.0.4 hattını farklı dizinlere al. Resmî okuyucu ve temel ajanla örnek skor üret.
2. Qwen-Drive ve ReCogDrive için birer doğal örnek çalıştır. Görüntü geçmişi, ego alanları, rota, checkpoint, örnekleyici ve çıktı zamanlarını sakla.
3. UniAD-Tiny ile kendi ajanını çalıştır. AutoE2E temel modelinde hangi başlıkların etkin olduğunu kaydet. NMPC örneğini ve küçük PPO kaybını bağımsız doğrula.
4. Modellerin beklediği girdileri aynı tabloya yaz. Ortak rig ile tüketilen kameraları ayır. Eksik çıktı için adaptör, ek eğitim veya desteklenmeyen deney kararı ver.

**Geçiş kanıtı** Her aktif bileşende örnek girdi, gerçek komut, ortam özeti, ağırlık kimliği, çıktı ve durum kodu bulunur. Bir depoyu indirmek bu kontrolü tamamlamaz.

## Faz 2–4 · G1 ve G1.5 ortak akış

1. M00, M01 ve M17’yi bir kayıt örneği üzerinde kur. Gelecek sızıntısı testi ile geçerli zaman maskesini doğrula.
2. M07 ve M08 için K=1 eşdeğerliğini, sonra tekrarlanabilir çoklu örneklemeyi sınayarak M09’a bağla. Düz yol ve viraj örneklerinde eksen dönüşümü yap.
3. M02 çıktısını değişiklik öncesi ve sonrası karşılaştır. M23 ile yaş ve destek maskesi ekle. Gecikmeyi bilerek artır.
4. A, B, algı ve semantik hizmetini aynı gözlemde birlikte çalıştır. Ayrı ve eşzamanlı süreleri, beklemeyi, düşen cevapları ve bellek kullanımını kaydet. M16 ve M22’nin ilk sürümünü bu aşamada hazırla.
5. Başarısız örnekleri ayrı dosyala. Aynı sahne için hem ilk yerel sonuç hem uyarlanmış çıktı saklanana kadar doğruluk farkını doğrudan model başarısına bağlama.

## Faz 5 · G2 kontrol referansı

1. C3 klasik rota üreticisiyle önce açık bir referans takip et. M13, M14, M22 ve M15’i sırayla bağla. Müdahaleyi ve yazma onayını M17’ye aktar.
2. Düşük hız, viraj, duruş ve geç çözüm vakalarında kısıtları denetle. Sonra C4 yalnız A, C5 yalnız B ve C6 iki üreticiyle aynı kontrolcüyü çalıştır.
3. M10 maliyetini sabit tut. C6’yı daha sonra C8 ile karşılaştırmak üzere sakla. Çıktı olarak aday kimliğinden uygulanan komuta kadar kesintisiz iz iste.

## Faz 6–7 · G3 semantik ve denetimli öğrenme

1. M03–M04 etiketlerini yalnız train sahnelerinde üret. Çelişki ve görünmezlik vakalarını elle örnekle. M05 kompakt model hedefleri için yanlış ve eksik etiketlere maske ekle.
2. M06 durum tablosunu sentetik vakalarda doğrula. Kalibrasyon kümesinde güven dönüşümü öğren. Ayrı doğrulama bölümünde eşik seç.
3. M11 için sıralama etiketlerini izinli eğitim puanlarından türet. Aynı aday önbelleğinde sezgisel, denetimli ve bandit kıyaslarını yap.
4. Kompakt modelin ve kaynak modelin doğruluğunu, gecikmesini ve değişen aday seçimlerini aynı örneklerde karşılaştır.

## Faz 8 · G4a–G4d politika öğrenmesi

- **G4a** Denetimli başlangıçla kısa bir simülasyon turu yap. Kayıtla canlı gözlem arasında farkları bul.
- **G4b** M11 ve M12’yi birlikte örnekle. Değişmemiş politika oranı, GRU sıfırlama ve müdahale kayıtlarını doğrula. Önce ortalama ödül deneyini tamamla.
- **G4c** Tam bölümler üzerinde kuyruk maliyeti, eşik ve çarpan güncellemesini dene. Kuyruk örnek sayısı yetersizse belirsizliği kaydet ve daha fazla bağımsız bölüm topla.
- **G4d** Kilitli model ve sabit rota listesiyle birden fazla eğitim seed’i üzerinden kıyasla. Öğrenmenin negatif sonucunu da raporla.

## Faz 9–10 · G5 ve G6 doğrulama

1. P0’dan P3’e geçerken yalnız ilgili çalışma profilini değiştir. M18 negatif kontrolünü ve çevresel müdahaleyi ayır.
2. [Deney tablosu](06_Deneyler.md) ile her çalışmanın değişen ve sabit faktörlerini denetle. Eksik varlık veya izin nedeniyle yapılamayan aktarımı sonuç olarak işaretleme.
3. Her tabloyu ham kayıttan yeniden üret. Aynı seed ve rotadaki eşleri koru. Eksik koşuları ve çökmeleri paydalarıyla yayımla.

## Faz 11 · G7 yeniden üretim ve teknik inceleme

1. Yeni bir çıktı dizini açın. Kaynak, model, veri ve ortam kimliğini kayıttan geri yükleyin.
2. Bir sahneyi kayıtlı komutla yeniden çalıştırın. Aday kimliği ve komut yetkisini karşılaştırın. Olasılıksal farklar için önceden tanımlı toleransı kullanın.
3. Bir tabloyu ve grafiği ham kayıttan yeniden üretin. Özetlerden birini elle hesaplayın.
4. [İnceleme akışını](07_Karar_Analizi.md) izleyin. Çalışmayan ve denenmeyen koşulları belirtin.

## E18 · Mimari karşılaştırma akışı

RQ10 • Sensör erişimi ve takip kontrolü eşlendiğinde hangi farklar korunuyor? Pilot öncesinde on sistemi kaydet. G11, C3–C8 kıyasını korur. G29, τDRIVE içindeki bileşenlerin katkısını ayırır.

[E18 • G31–G45](06_Deneyler.md)
