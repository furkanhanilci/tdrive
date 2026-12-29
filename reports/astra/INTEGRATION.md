# Canlı tek karar denetimi

Her deneyde altı RGB kamera ve radar açık. Town04 rota 107'de otomatik vitesle aynı 42,53 km/sa test koşuluna gelindi. 162 karelik açık çevrim hazırlığı ve bir adet karar müdahalesi vardır. Bu ölçüm tam rota ve sürekli sürüş sınavına girmez.

| Deney | Kaynak → gözlem | Komut | Sonuç |
|---|---|---|---|
| [1](live1.log) | 4516 | ilk iletim | Geri okuma doğrulanamadı. İstemci de hata çıkışında abort verdi. |
| [2](live2/intervention.json) | 4695 → 4696 | gaz 0,69 | Okunan 0,55 önceki değerde kaldı. İstemci kapanışı düzeltildi. Kontrol başlangıcından gönderime 338,93 ms. |
| [3](live3/intervention.json) | 5083 → 5084 | gaz 0,47816507 | Gönderilen gaz ve direksiyon bir sonraki karede eşleşti. Kontrol başlangıcından gönderime 9,115 ms. Soğuk deney toplamı 40,519 s. |
| [4](live4/intervention.json) | 5262 → 5263 | gaz 0,47816507 | Gönderilen gaz ve direksiyon bir sonraki karede eşleşti. Kontrol başlangıcından gönderime 7,599 ms. Soğuk deney toplamı 40,583 s. |

Ölçülen ivme 4,439 m/s² ile üst sınırın dışında. M11 her iki son tekrarda 18 aday arasından geometri ailesinin 4 numaralı yolunu seçti. M12 düzeltmesi reddedildi. Aynı ham aday kontrol edildi. M11 dışında başka sıralama yapılmadı. Deney 3'te istek −4,184 m/s², geçiş referansı +3,5 m/s². Gerçekleşen hız bir sonraki karede hâlâ arttı. Yavaşlama takibi veya seçimin isabeti kanıtlanmadı. Üç üretici aynı havuza girdi fakat bu iki tekrarda Flow ve DiT'nin kazananı değiştirdiği gösterilmedi. BRK acil talebi yoktu.

[Karar 3 GPU](live3/gpu.csv) · [Karar 4 GPU](live4/gpu.csv) · [Karar 3 modüller](live3/timing.csv) · [Karar 4 modüller](live4/timing.csv) · [54 yerel test](tests_v6.log) · [351 eski test](regression_host.log)

Sürelerde karar öncesi GPU işçilerinin başlatılıp aynı girdiyi birçok defa çalıştırması ve sonlandırılması ayrıca toplam duvar saatine dahildir. Simülasyon zamanı ilerlemediğinden yaş sıfır kare. Bu bir P0 deneyi. Karar başına birleştirilmiş gerçek zamanlı sistem, P3 veya hızlı hattın P95 geçişi değil. Birim testindeki kilit çakışması [kaydedildi](tests_v2.log) ve sahte süreç denetimi kendi geçici dizinine alındı.

## Modül durumu

| Bileşen | Ölçülen ilişki | Eksik olan |
|---|---|---|
| M07 ve M08 | Aynı karede 6+6 sonlu aday, 6 ilave geometrik yol | Kapalı çevrim üstünlük ve ablatif katkı |
| M03 ve M05 | Tek InternVL ve dört sensör anından beş ufuk. Geometri fren hipotezlerinin ikisini etkileyen risk sinyali | Doğruluk, olasılık kalibrasyonu ve hiyerarşik politika. Öğrenilmiş risk yönlendirmesi yok |
| M11 ve M12 | Gerçek CPU FP32 GRU CVaR-PPO ve sekiz bileşenli artık, aynı ham adayın yeniden kontrolü | Yeni havuzda öğrenilmiş eylem doğruluğu, pozitif katkı |
| RT-DETR, Radar ve MOT | Tek ön kameradaki güncel ilişkilendirmeler M05'e ve aday özelliklerine giriyor | Seyrek örnekler arasında kimlik devamlılığı, çevresel MOT |
| DINO, SAM 2, metrik derinlik, çevre BEV | [joint3](joint3/vision.log) altı kamerada gerçek kutular ve 4.239 dolu hücre. 85 hücrede örtüşme. 1.715 maskeli hücre. Radar alt kümesinde MAE 5,30 → 3,07 m | İz kimliği ve aday riskine aktarım yok. SSDLite bu testte yalnızca yük ölçümünde. M11 üzerindeki etkileri kanıtlanmadı. |
| M26 ve üst RL | Bu deneyde çalışmadı | Adaya koşullu donuk dünya modeli, M24 ve M35 entegrasyonu |
| Kontrol ve Guardian | Derlenmiş yanal model, geçiş denetimi, temel yol ve fizik vetosu, M22/M15 tek komut ve geri okuma | Tam M14-B/C ve M13, kırmızı ışık, kesintisiz geri besleme, dış yazıma dayanıklılık ve tüm modüllerin yetki deneyi |

Tüm gövdenin canlı sürümü olarak kullanılmamalı. [Önceki kesit ve fren ölçümleri](README.md) · [Çalıştırma](../../ASTRA_RUNBOOK.md)
