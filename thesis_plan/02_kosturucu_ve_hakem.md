# 2 · Koşturucu ve hakem

**Amaç:** Bir senaryo tarifini alıp trafikle birlikte baştan sona koşan, puanlayan ve kaydeden tek araç.

## Yapılacaklar

1. **Tam rota:** 42 rotanın toplamı kol başına 94,9 km ve 3,18 simülasyon saati. En uzunları 10 dakikayı aşıyor. Bellek artışı ve kapanış izlenir.
2. **Aktörler ve olaylar:** Öndeki araç, kesme, kuyruk, yaya, bisiklet, yol çalışması ve sensör hataları manifestteki tarife göre kurulur. Olay tetiklenmezse koşu "geçersiz uyaran" olarak işaretlenir, silinmez.
3. **Kollar:** `full`, `rb1`, `rb2` ve sekiz ablasyon aynı koşturucudan çalışır. Algı hattı, araç arayüzü, sınırlar ve süre aynıdır.
4. **Hakem:** Harita ve gerçek aktör konumlarını yalnız hakem görür.
5. **Devam edebilme:** Kesilen koşu baştan başlar. Tamamlanan koşu, kod ve ayar özeti aynıysa yeniden koşulmaz.

## Hakemin ürettiği ölçüler

| Grup | Ölçüler |
|---|---|
| Ana sonuç | Rota tamamlama, ihlal çarpanı, sürüş skoru, başarı oranı |
| Güvenlik | Araç, yaya ve sabit cisim çarpışması (olay/km), kırmızı ihlali, şerit dışı süre, en düşük TTC |
| İlerleme | Ortalama ve hareketli ortalama hız, gereksiz duruş süresi, takılma |
| Konfor | Boyuna ve yanal ivme, jerk |
| Sistem | Gecikme P50/P95/P99, RTF, tepe GPU belleği, MRC ve BRK sayısı |

Tanımlar ve ihlal katsayıları: [Ölçütler](10_olcutler.md). Sürüş skoru, [CARLA Leaderboard 2.0](https://leaderboard.carla.org/evaluation_v2_0/) mantığıyla rota başına tamamlama × ihlal çarpanıdır. Bizim rotalarımız ve olaylarımız farklı olduğu için sonuç resmî sıralamayla doğrudan kıyaslanmaz.

Kırmızı ışık iki biçimde verilir: boyalı çizgiye göre ve CARLA'nın kavşak sınırına göre. Sistem ikinci ölçüte göre ihlalli çıkabilir. İkisi de tabloda yer alır.

## Kural tabanlı kollar

| Kol | Bugün kodda | Yapılacak |
|---|---|---|
| RB-1 | Kamera koridoru üzerinde PID | Harita destekli ayrıcalıklı referans olarak ayrılacak ve açıkça etiketlenecek |
| RB-2 | Kamera koridoru üzerinde geometrik yol ve QP | Kırmızı ışık ve engel girdisinin tam sistemle aynı olduğu denetlenecek |

Rakiplerin zayıf bırakılması sonucu değersizleştirir. MRC ve şerit takibi gibi ortak altyapı düzeltmeleri RB kollarına da verilir.

## Bitti sayılması için

- Her olay türünde en az bir olumlu ve bir olumsuz kontrol, hakemden doğru sonuç alır.
- Üç kol aynı kısa rotayı baştan sona koşar.
- Aynı ham kayıttan puanlar ikinci kez hesaplanınca aynı çıkar.
