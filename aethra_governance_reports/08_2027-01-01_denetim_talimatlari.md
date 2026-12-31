# 08 · Denetim talimatlarına yanıt

1 Ocak 2027 · Sürüş kodu commit `0cd1801` · **NO-GO sürüyor.**

## Özet

| Madde | Durum |
|---|---|
| B-06 kazanç doğrulaması | Düzeltildi, hata enjeksiyonuyla sınandı. Canlı kapı sınaması bekliyor |
| B-07 yalıtılmış deney | Haklı. Rapor 07'ye sınır olarak yazıldı. Tam zincir deneyi yapılmadı |
| B-08 oturum sızıntısı | Doğrulandı. Yeni eğitim betiği oturuma göre ayırıyor |
| B-09 seçim ölçütleri | Açık, kaynak taraması yapılmadı |
| B-10 sarsıntı | Sayılar doğrulandı, iki ayrı neden bulundu. Düzeltme yok |
| B-11 plan yaşı | Viraj hatası üçe ayrıldı. Gecikme duyarlılık eğrisi yok |
| Gemma 4 E4B | Deney havuzuna geri alındı, henüz ölçülmedi |
| README ve klasör adı | Yenilendi |

## B-06 · Kazanç doğrulaması

**Neden:** Kazançlar sekiz sorguda doğrulanmasa bile simülasyon ilerliyordu.

**Düzeltme** (`scripts/m15_bridge.py`): Doğrulama gelmezse veya olağan komutun 50 ms'lik süresi dolarsa kare ilerlemez ve hata yükselir. Aynı karede yalnız BRK geçebilir. Yürütücü ardından aracı 0,95 frenle durdurur. BRK kazançlara bağlı değildir, bu denetimle engellenmez.

| Enjekte edilen hata | Önce | Sonra |
|---|---|---|
| Kazanç hiç değişmiyor | Araç yanlış kazançla ilerliyor | Kare durur, BRK aynı karede 0,95 |
| Sorgu hata veriyor | Kare duruyordu | Aynı, sınandı |
| Sorgu 60 ms sürüyor | Süresi dolmuş komut uygulanıyor | Kare durur, BRK aynı karede 0,95 |

Hiç dönmeyen bir sorgu kapsam dışıdır; onu CARLA istemcisinin kendi zaman aşımı keser. Arşivdeki 5.700 canlı adımda en uzun hızlı hat 23,6 ms, 50 ms'yi aşan yok. Bu yüzden olağan sürüşte yeni duruş beklenmez. Testler: 181 güncel test geçti.

## B-08 · Oturum sızıntısı

Rapor 07'deki 28 eğitim günlüğü 24 oturumdan geliyor. Çapraz doğrulamada **dört oturum iki farklı kata düştü.** Son 7 doğrulama günlüğü ayrı oturumlardan, eğitimle ortak oturum yok. Yani son tablo sızıntısız, adım sayısı seçimi ve çapraz kayıp ise iyimser olabilir. Yeni betik NAVSIM'i oturuma, CARLA'yı yola göre ayırıyor ve kesişim bulursa duruyor.

## B-10 · Sarsıntı

p1–p4 kayıtlarından yeniden hesaplandı, vites değişimi ±3 kare hariç:

| Koşu | Ham tepe | Süzülmüş tepe | Hareketli ham P95 | Tepenin yeri |
|---|---|---|---|---|
| p1 | 32,1 | 19,4 | 9,0 | MRC girişi, 11,9 m/s |
| p2 | 52,7 | 36,7 | 8,8 | MRC girişi, 6,8 m/s |
| p3 | 32,2 | 24,0 | 12,5 | MRC girişi, 13,7 m/s |
| p4 | 164,6 | 38,2 | 7,0 | Duruş anı, 0,02 m/s, Ackermann |

Birim m/s³. Süzgeç Savitzky–Golay, 5 örnek, derece 2.

- **MRC girişi:** Gaz 0,45–0,60'tan tek karede kesiliyor, fren ise adım başına 0,1 artıyor. Fren rampası var, gaz rampası yok.
- **Duruş anı:** Araç 0,40 m/s'den tek karede duruyor. Bilinen PhysX teker kilitlenmesi (D-021).
- **Duruş yolu:** Önceki MRC onarımı yolu 0,43–0,60 m uzatmıştı. MRC girişini yumuşatmak da uzatır. Bu yüzden ölçülmeden değiştirilmedi. BRK'ye dokunulmadı.

Vites kareleri dahil edilince tepeler 183–273 oluyor. Bunlar gizlenmiyor, ayrı tutuluyor.

## B-11 · Viraj hatası kimden geliyor?

Şerit koridoru nedeniyle durulan 13 plan, yalnız hakem olarak kullanılan haritayla çevrimdışı incelendi. Ölçüt: planın kullanıldığı zaman aralığında gerçek şeritten 1 m sapma.

| Neden | Plan |
|---|---|
| Havuzda iyi bir Flow veya DiT adayı vardı, M11 seçmedi | 7 |
| Flow ve DiT'in hiçbiri iyi değildi, yalnız Geo iyiydi | 3 |
| Plan hakeme göre şeritteydi, kamera koridoru farklı okudu | 3 |

Sapan 10 planın **onu da ilk 2 saniyede şeritteydi.** Yani plan ne kadar geç kullanılırsa hata o kadar görünür oluyor. Bu, gecikmenin payını gösterir ama tek başına neden olduğunu kanıtlamaz.

Sınırlar: tek senaryo, 13 plan. "İyi aday" yalnız şerit konumuna bakar; o adayın M13'ten geçeceği gösterilmedi. Kayıtlar M11 eğitiminde veya aday seçiminde kullanılmadı.

## VLM havuzu

E4B'nin elenmesi Flow ile aynı karta sığmamasına dayanıyordu. Bu, tek başına yapılacak bir ölçüm için neden değil. Havuz: InternVL 2B, Qwen3-VL 2B ve 4B, Gemma 4 E2B ve E4B, en sonda Cosmos-Reason2-2B. Sürüşte yine tek VLM kalır.

## CARLA eğitim verisi

Kullanıcı, M11 yanındaki küçük katman için Town12 (eğitim) ve Town15 (doğrulama) verisini 1 Ocak'ta yeniden onayladı. Manifest ve saklı haritalar kapalı kalıyor. Sonuç ayrı raporda verilecek.

## Kilitli metin

DURUM, Denetim ve AETHRA belgelerindeki ortak kilitli karar bloğu hâlâ "tek geliştirme dalı `main`" diyor. Blok özetle kilitli olduğu için değiştirilmedi. Etkin dal `V4_aethra`.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_a`, `SHA256SUMS` özeti `f8e0eb88531f1b43…`. Ham sürüşler `20261231_c` arşivinde.

## Sıradaki iş

1. M11 eğitimini önceden yazılmış beş ölçütle değerlendirmek.
2. B-06 için canlı kapı sınaması.
3. B-09 kaynak taraması ve gecikme duyarlılık eğrisi.
4. MRC gaz kesme rampasını duruş yoluyla birlikte tezgâhta ölçmek.
