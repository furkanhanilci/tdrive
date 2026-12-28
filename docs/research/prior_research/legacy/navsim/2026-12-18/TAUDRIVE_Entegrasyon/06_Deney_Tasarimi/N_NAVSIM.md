# N NAVSIM

NAVSIM kayıtlarından seçilecek analitik alt kümeler. Bunlar resmî split adları değildir. Mevcut veri alanlarını kontrol et. Bulunmayan etiket için bağımsız anotasyon yap veya desteklenmiyor kaydı aç. Seçim bilgisi çevrim içi modele geçmez. Aynı sahne birden çok etikete sahip olabilir.

## N01 · Düz seyir

- **Seçim kuralı** — Dört saniyede mutlak net yön değişimi 5° altında, ara sapma küçük
- **Eşleştirme ve kontrol** — Başlangıç hızı katmanları
- **İnceleme** — Sabit hız ve ego MLP avantajı
- **Deney ve şekil** — E1 G03

## N02 · Viraj

- **Seçim kuralı** — Net yön değişimi 30° üstü
- **Eşleştirme ve kontrol** — Sol ve sağ ayrı, aynı hız aralığı
- **İnceleme** — Başlık ve uç nokta hatası
- **Deney ve şekil** — E2 G05

## N03 · Durmuş ego

- **Seçim kuralı** — Başlangıç hızı 0,5 m/s altında
- **Eşleştirme ve kontrol** — Hareket başlayan ve durmaya devam eden
- **İnceleme** — Sabit kalma yanlılığı ve ilerleme
- **Deney ve şekil** — E3 G06

## N04 · Yavaşlama

- **Seçim kuralı** — İlk ve son hız farkı en az 3 m/s azalış
- **Eşleştirme ve kontrol** — Aynı ilk hızda sabit seyir
- **İnceleme** — Hız profili ve seçim farkı
- **Deney ve şekil** — E2 G05

## N05 · Şerit değişimi

- **Seçim kuralı** — Aynı yöndeki komşu şerit kimliğine kalıcı geçiş
- **Eşleştirme ve kontrol** — Kavşak geçişini dışla
- **İnceleme** — Çeşitlilik ve oracle farkı
- **Deney ve şekil** — E2 G07

## N06 · Kavşak

- **Seçim kuralı** — Rota kavşak poligonuna giriyor
- **Eşleştirme ve kontrol** — Düz, sağ ve sol geçiş
- **İnceleme** — Yol alanı uyumu ve seçim
- **Deney ve şekil** — E3 G04

## N07 · Yaya etkileşimi

- **Seçim kuralı** — Yaya izi ego koridoruyla aynı zaman aralığında kesişiyor
- **Eşleştirme ve kontrol** — Yalnız uzamsal kesişim kontrolü
- **İnceleme** — Gelecek iddia doğruluğu ve kaçırma
- **Deney ve şekil** — E5 G18

## N08 · Örtülme

- **Seçim kuralı** — Kör bölge sınırındaki aktörü iki değerlendirici etiketlesin
- **Eşleştirme ve kontrol** — Görünür yakın aktörle eşleştir
- **İnceleme** — UNKNOWN ve destek güveni
- **Deney ve şekil** — E5 G09

## N09 · Yoğun trafik

- **Seçim kuralı** — 30 m yakınındaki aktör sayısı train üst çeyreğinde
- **Eşleştirme ve kontrol** — Alt çeyrek ve benzer yol tipi
- **İnceleme** — Seçim maliyeti ve kapsama
- **Deney ve şekil** — E3 G08

## N10 · Trafik lambası

- **Seçim kuralı** — İlgili stop çizgisi ve fazı doğrulanabilen kayıt
- **Eşleştirme ve kontrol** — Komşu ışıkları ayrı etiketle
- **İnceleme** — İddia çelişkisi ve yanlış destek
- **Deney ve şekil** — E5 G18

## N11 · Üretici ayrışması

- **Seçim kuralı** — A ve B en iyi eğitim ölçütü farkı pilot eşiğini geçiyor
- **Eşleştirme ve kontrol** — Yalnız tanı alt kümesi, ana tablo tüm kayıtlar
- **İnceleme** — Kaçırılan iyi adayın kaynağı
- **Deney ve şekil** — E2 G07

## N12 · Aday tekrarı

- **Seçim kuralı** — İkili ortalama yol uzaklığı pilot eşiğinin altında
- **Eşleştirme ve kontrol** — Aynı K ile farklı seed
- **İnceleme** — Benzersiz aday sayısı ve doygunluk
- **Deney ve şekil** — E2 G08

## N13 · Semantik çelişki

- **Seçim kuralı** — Aynı havuzda bir iddianın yönünü ters çevir
- **Eşleştirme ve kontrol** — İlgisiz iddia değişimi
- **İnceleme** — Seçim dağılımı etkisi
- **Deney ve şekil** — E10 G25

## N14 · Zaman bozulması

- **Seçim kuralı** — Giriş geçmişinin son karesini geri çek
- **Eşleştirme ve kontrol** — Tam geçmiş ve maske açık
- **İnceleme** — Tazelik, kayıp dal ve skor değişimi
- **Deney ve şekil** — E16 G20

## N15 · Eksik destek

- **Seçim kuralı** — Eksik geçmişi veya yetersiz gelecek etiketi olanları say
- **Eşleştirme ve kontrol** — Tam kayıtlarla kapsam karşılaştırması
- **İnceleme** — Ufuk bazında geçerli payda
- **Deney ve şekil** — E1 G02

## N16 · Alan aktarımı

- **Seçim kuralı** — Sürümde mevcutsa görülmemiş log bölgesi seç
- **Eşleştirme ve kontrol** — Aynı hız ve manevra dağılımı
- **İnceleme** — Kayıt içi performans farkı
- **Deney ve şekil** — E9 G21

