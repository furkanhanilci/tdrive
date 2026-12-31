# V4-Astra | Bağımsız ön denetim

**31 Aralık 2026 · Güncel talimat.** Zaman kısıtı yok. Nominal seyir hedefi 50 km/sa. Kilitli 40 ve 50 km/sa tariflerini değiştirme. 65,44 saat ilerideki karşılaştırma sürüşlerine ait tahmindir. Tek dal `main`. Kör incelemede geçmiş bulguları açmadan [03 · kurallar](03_KIRMIZI_CIZGILER_VE_KAPILAR.md) belgesini esas al.

Bu paketi AETHRA başlamadan önce başka bir terminalde tek bir incelemeci kullanır. Amaç, sürüş kararının nereden geldiğini ve raporlanan her ölçümün hangi kanıta dayandığını bağımsız olarak sınamaktır. Paketin okunması hiçbir iş başlatmaz. Otomatik koşucu, oy sistemi veya başka bir brifing bağımlılığı yoktur.

**Başka terminaldeki incelemeciye verilecek tek satır**

> `/home/otonom/Desktop/FH/Academic/Thesis/Astra-Runner/Denetim/README.md` dosyasını oku. Önce A bölümünde 12 rolü ve 68 düğümü kaynaktan incele ve bulgularını kilitle. Sonra B bölümünde geçmiş kayıtları ve muadilleri ayrı ayrı doğrula. Kodu değiştirme, sürüş, eğitim, kampanya ya da AETHRA başlatma. Kanıtlarını yalnız yeni yerel rapor dizinine yaz ve sonuç yolunu bildir.

## Yetki ve dizin

- Geliştirme ağacı `/home/otonom/Desktop/FH/Academic/Thesis/Astra-Runner/`. [GitHub deposu](https://github.com/furkanhanilci/tdrive) · [geliştirme dalı](https://github.com/furkanhanilci/tdrive/tree/main) · [rehberin esas aldığı kaynak kesiti](https://github.com/furkanhanilci/tdrive/tree/7894a5acef28e51cab8d6bce623a0997c5994a03).
- `.local/runtime/` çalışma ortamını ve ağırlıkları içerir. Kod incelemesini `Astra-Runner/` içinde yap.
- Yazma alanın yalnız `Denetim/raporlar/<UTC>_<kısa_SHA>_<benzersiz_ek>/`. Raporlar Git dışında tutulur. Başka raporları, tez kopyasını veya ajan dosyalarını değiştirme. Kod, model, yapılandırma, test veya etiket değiştirme. Dal değiştirme, birleştirme ve uzak depoya yazma.
- Yetkili işlemler kaynak okuma, hash kontrolü, mevcut kayıtların yerel analizi ve etkisi önceden incelenmiş hedefli CPU birim testleridir. Ağdan indirme, model yükleme, GPU tahsisi, simülatör, toplu test, eğitim ve süreç sonlandırma bu görevde kapalıdır. Erişim yoksa hangi iddianın sınanamadığını yaz.
- Tek incelemeci dört bağımsız oy üretemez. Sonuç bir ön denetim görüşüdür. Hazırlık etiketi basma.

## İzlenecek sıra

| Sıra | Belge | Çıktı |
|---|---|---|
| A1 | [Dizinler, bağlantılar ve terminal hazırlığı](01_DIZINLER_VE_KAYNAKLAR.md) | Depo kimliği, başlangıç durumu ve yeni rapor alanı |
| A2 | [Kapsam ve kırmızı çizgiler](03_KIRMIZI_CIZGILER_VE_KAPILAR.md) | Testten önce sabitlenen kabul koşulları |
| A3 | [Altı katman ve 68 düğüm](02_MIMARI_VE_ENVANTER.md) | Kaynaktan doğrulanan üretici, tüketici ve veri sözleşmesi |
| A4 | [12 rolün saha yönergesi](04_DENETIM_ROLLERI.md) | Her rol için kanıt, karşı örnek, eksik ölçüm ve öncelik |
| A5 | [Rapor ve kayıt şablonu](07_RAPOR_SABLONU.md) | `01_bagimsiz.md` ve kapsam CSV’lerinin SHA-256 kaydı |
| B1 | [Önceki ölçümler ve yedi açık](05_ARSIV_VE_YEDI_ACIK.md) | Yeniden hesaplanan iddialar ve çelişkiler |
| B2 | [Deney dalları ve eşli karşılaştırmalar](06_MUADIL_DENEYLERI.md) | Her aday için kaynak, deney düzeyi, ölçüm sınırı ve eksikler |
| B3 | [Rapor ve kayıt şablonu](07_RAPOR_SABLONU.md) | `02_karsilastirma.md`, `SONUC.md` ve R1–R7 gerekçeleri |

**A bölümünün sınırı.** Rol tanımlarını ve kabul şartlarını bilerek çalış. Önce kaynak, çağrı zinciri, test kodu ve yapılandırmadan kendi hipotezlerini çıkar. B1 ve B2'yi, geçmiş sonuç raporlarını, devir özetini, diğer terminallerin raporlarını, commit açıklamalarını ve ajan klasörlerini açma. Tüm depoda sınırsız arama yapma. Tarihsel rapor açan bir testi B'ye ertele. Kaynakta eski bulguya rastlarsan maruziyeti kaydet. Tam körlük iddia etme.

**B bölümünün sınırı.** İlk kaydı dondurunca ham ölçüm ve arşivle karşılaştır. İlk rapora geri dönüp düzeltme yapma. Çelişen bulguları ikinci rapora ekle. Diğer ajanların özel raporlarını bu aşamada da açma. Önceki başarının tekrarlandığını yalnız mevcut kayıtla ileri sürme.

Her düğüm ve her rol için bir satır gerekir. Kaynakta tanımlı olma, çalıştırılmış olma, karar değiştirme ve kapalı çevrimde yarar sağlama ayrı değerlendirilir. Sonuçta kritik engeller, yeni bulgular, yedi sorunun durumu, muadil kapsamı, kapı gerekçeleri ve sonraki en küçük doğrulama adımı yer alır.
