# Tez planı

1 Ocak 2027 · Dal `V4_aethra`

Tez, [önerisindeki](12_tez_onerisi_uyumu.md) üç soruyu yanıtlar: dilin katkısı, görsel temsilin etkisi, veri çeşitliliğinin etkisi. Bunlara iki karşılaştırma sorusu ekler:

1. **Sistem düzeyi:** Tam sistem, kural tabanlı sürücülere göre nerede daha iyi, nerede daha kötü?
2. **Modül düzeyi:** Seçtiğimiz her modül, muadillerine göre ne kazandırıyor ve neye mal oluyor?

Amaç literatürde kabul görecek, tekrarlanabilir bir karşılaştırma. Sistemin bütün eksiklerini kapatmak tezden sonraya kalır.

| Adım | Belge | Çıktı | Durum |
|---|---|---|---|
| 0 | [Bugünkü seviye](00_mevcut_durum.md) | Neyin çalıştığı, neyin eksik olduğu | Yazıldı |
| 1 | [Son düzeltmeler ve dondurma](01_son_duzeltmeler_ve_dondurma.md) | Etiketli, değişmeyen sürüş sürümü | Tamam, etiket `tez-surus-v1` |
| 2 | [Koşturucu ve hakem](02_kosturucu_ve_hakem.md) | Trafikli tam rotayı koşup puanlayan araç | Başlamadı |
| 3 | [Pilot ve ön kayıt](03_pilot_ve_on_kayit.md) | Sabitlenmiş ölçütler ve hipotezler | Başlamadı |
| 4 | [Ana karşılaştırma](04_ana_karsilastirma.md) | Tam sistem ile iki kural tabanlı kol | Başlamadı |
| 5 | [Ablasyon](05_ablasyon.md) | Sekiz modül çıkarma deneyi | Başlamadı |
| 6 | [Modül muadilleri](06_modul_muadilleri.md) | Modül karşılaştırma tabloları | **Sıradaki iş:** ortak sahne kaydı |
| 7 | [Tez yazımı](07_tez_yazimi.md) | Bölümler, tablolar, şekiller | Başlamadı |
| 6b | [Tez önerisinden gelen deneyler](12_tez_onerisi_uyumu.md) | Dil, temsil, veri, gerekçe, talimat ve bozulma sonuçları | Başlamadı |
| 8 | [Tezden sonraya kalanlar](08_tezden_sonra.md) | Sınırlılık listesi | Yazıldı |

**Karşılaştırmanın ayrıntıları**

| Belge | Yanıtladığı soru |
|---|---|
| [9 · Sorular ve hipotezler](09_sorular_ve_hipotezler.md) | Hangi sorulara yanıt arıyoruz, kimi kiminle kıyaslıyoruz, ne bekliyoruz? |
| [6 · Modül muadilleri](06_modul_muadilleri.md) | Her modülün rakipleri hangileri? |
| [10 · Ölçütler](10_olcutler.md) | Hangi ölçütle, hangi istatistikle? |
| [11 · Testler ve senaryolar](11_testler_ve_senaryolar.md) | Ne tür testler, hangi olaylar, kaç sürüş? |
| [12 · Tez önerisiyle uyum](12_tez_onerisi_uyumu.md) | Öneride söz verilen her madde planın neresinde? |
| [13 · Süre optimizasyonu](13_sure_optimizasyonu.md) | Neyi canlı, neyi çevrimdışı ölçüyoruz, ne kadar sürer? |
| [14 · Muadillerle karşılaştırma](14_muadil_karsilastirma.md) | Yayımlanmış sistemlere göre neredeyiz? |

Adım 1–4 sırayla yapılır. Adım 6, adım 2 ile aynı anda hazırlanabilir, ama ölçümler canlı sürüşle aynı anda koşulmaz.

## Değişmeyen kurallar

- Yolu yalnız M11 seçer, araca yalnız M15 yazar. Yedek sürücü, modül çıkarma ve sessiz ikame yok.
- Sürücü HD harita, trafik ışığı arayüzü veya LiDAR görmez. Hakem ayrıdır.
- `scenarios_manifest.json` değişmez. 1.920 senaryo ve saklı haritalar eğitimde, ayarda ve seçimde kullanılmaz.
- Ölçütler ana koşudan önce sabitlenir. Başarısız koşular silinmez, kaybettiğimiz senaryolar da raporlanır.

## Karar geçmişi

| Karar | Kaynak |
|---|---|
| Uç durumları bırakıp karşılaştırmalara geçmek | Kullanıcı, 1 Ocak 2027 |
| Ortalama hız hedefi yaklaşık 30 km/h (önceki hedef 35–40) | Kullanıcı, 1 Ocak 2027 |
| Viraj hızı ancak kök nedense düşürülür. Ölçüm kök neden olmadığını gösterdi, kök nedene odaklanılır | Kullanıcı, 1 Ocak 2027 |
| Risksiz yerde hız tavanını 60–70 km/h yapmak | Kullanıcı, 1 Ocak 2027 |
| MRC dururken kameranın ölçtüğü şeridi izleyebilir | Kullanıcı, 1 Ocak 2027 |
| Tez önerisindeki eksik maddeler plana eklenir, plan daralmaz | Kullanıcı, 1 Ocak 2027 |
| Modüller ayrı ve çevrimdışı ölçülür, kapalı çevrim yalnız sistem iddiası için kullanılır | Kullanıcı, 1 Ocak 2027 |
| Ablasyonun ve modül muadillerinin kesin kapsamı | Pilottan sonra birlikte |
