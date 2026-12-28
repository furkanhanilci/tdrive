# τDRIVE · Birleşik denetim ve mimari karar dosyası

**Önerim, ilk geliştirme turunda mevcut uzmanların ağırlıklarını sabit tutmak, canlı kontrol bağlantılarını doğrulamak ve araç modelini gerçek komut yanıtına göre kalibre etmek.** Veri toplama aynı anda başlamalı. Eğitim süresi, yörünge üretimi ve modüllerin görevleri ardından kontrollü deneylerle seçilmeli.

**Sürüm kararı** · Önceki REJECT korunuyor. Bu klasör yeni bir değerlendirme ve deney tasarımıdır. Yeni model eğitimi, canlı koşu, üretim değişikliği ve kilitli final yapılmadı. Sayılar mevcut geliştirme kayıtlarından türetildi veya tarihsel olarak etiketlendi.

## İlk toplantıda verilecek dört karar

|Karar|En güçlü dayanak|Başlangıç eylemi|
|---|---|---|
|Önce otomobilin komuta tepkisini ölç.|418 başlangıç reddinin 330'unda boyuna ivme aynı karede +3,5 m/s² üzerindeydi. 53 C19 ayarının hiçbiri 8/45 kabulü aşmadı.|Gövde hızı, direksiyon, pedal, gerçekleşen ivme ve gecikmeyi ölç. M13 onayını M14 girişine kadar izle.|
|Veriyi olay ve oturum çeşitliliğiyle büyüt.|Beş eğitim klibi dört oturum ve iki araçtan geliyor. Durgun doğrulama tek klip.|Yeni dur-kalk çiftleri, örtülme, farklı araç ve düşük tutunma koşulları. Eski testler kilitli.|
|Eğitim süresini kayıtla gerekçelendir.|M05'in 15 seçimi de ilk altı epoch içinde. Beş yöntemde de 4 s hedefini 0 s başlığı daha yüksek makro F1 ile tahmin etti. RL geçişi artırınca kuyruk her koşulda iyileşmedi.|Eşit adım deneyi, zaman negatif kontrolleri, eyleme tepki veren RL ortamı.|
|Her modül için farklı görevleri ölç.|Canlı üreticiler, semantik iddialar ve seçilmiş yol aktarımı ile özgün tasarım arasında fark var.|M03 niyet danışmanı, M05 erken uyarı, M06 algı yenileme, M10 sıralayıcı, M11 davranış tercihi, M12 zaman düzeltmesi, M13 çift denetim adayları.|

## Okuma sırası

1. [Üç modelin görüşleri ve açık vetolar](01_Denetim_uzlasisi.md)
2. [Veri büyütme ve eğitim süresi](02_Veriler_ve_egitim.md)
3. [Araç modeli, komut geçişleri ve yeni sayımlar](03_Arac_ve_kontrol.md)
4. [M00–M23 için 24 görev kartı](04_Modul_kartlari.md)
5. [Beş mimari seçenek ve hazır yöntemler](05_Mimari_secimler.md)
6. [12 eylem, dokuz etkileşim deneyi ve terfi kuralları](06_Eylem_plani.md)
7. [Özgün raporlar ve kaynak dizini](07_Kaynaklar.md)

[24 modülün karar tablosu](bulgular/modul_kararlari.csv) · [332 Neon ve Carbon hükmü](bulgular/neon_carbon.csv) · [Astra'nın 24 kartı](bulgular/astra.csv) · [Yeni hesapları üreten betik](analiz.py)

## Sonucu değiştirecek kanıt

İyi aday havuzda yoksa üreticileri değiştir. İyi aday eleniyorsa M13 ön denetimini incele. Doğru aday seçilemiyorsa M10/M11 görevlerini ayır. Seçilen yol değişiyorsa bağlantıyı düzelt. Onaylı yol izlenemiyorsa araç ve kontrol modelini iyileştir. Taze sonuç yetişmiyorsa görev dağıtımını ve hesap süresini düzelt. Bu ayrım, aynı hatayı altı farklı modülü yeniden eğiterek çözmeye çalışmayı önler.
