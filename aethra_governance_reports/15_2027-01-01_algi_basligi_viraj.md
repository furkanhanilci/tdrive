# 15 · Algı başlığı virajda: bugünkü koridoru geçemedi

1 Ocak 2027 · Yalnız ölçüm, sürüş kodu değişmedi · **NO-GO sürüyor.**

## Özet

Rapor 14'teki algı başlığının viraj sorununa (D-028) yarayabileceğini düşünmüştüm. Aynı karelerde ölçünce bu doğrulanmadı. Bugünkü kamera koridoru ortancada daha doğru. Başlık yalnız büyük okuma hatalarını azaltıyor. Viraj için bağlanması önerilmiyor.

## Yöntem

- Town12'nin kayıtlı karelerinden rastgele 110 viraj ve 40 düz sahne. CARLA şerit merkezi yalnız hakem.
- Bugünkü koridor üretim koduyla, dört ardışık kare ve seyrek hedefle okundu.
- Başlığın haritasında iki yandaki en yakın çizgi veya yol kenarı izlendi. Hedef bilgisi verilmedi, tek kare kullanıldı.

## Sonuç

| Viraj, 110 sahne | 10 m | 20 m | 28 m |
|---|---|---|---|
| Bugün, ortanca hata | 0,04 m | 0,07 m | 0,20 m |
| Başlık, ortanca hata | 0,25 m | 0,29 m | 0,36 m |
| Bugün, 1 m'den büyük hata payı | %2 | %7 | %15 |
| Başlık, 1 m'den büyük hata payı | %0 | %0 | %5 |

- 20 m'de 12 sahne 0,3 m'den fazla iyileşti, 31 sahne kötüleşti. Ortalama hata 0,24 m'ye karşı 0,31 m; farkın %95 aralığı (60 yol kümesi) sıfırı içeriyor: −0,18 ile +0,05 m.
- 15 derece ve üstü 14 virajda 20 m'deki büyük hata payı %14'ten %0'a indi, ama 28 m'de %21'den %36'ya çıktı. Sayı küçük.
- Düz yolda başlık daha kötü: 20 m ortanca 0,34 m, bugün 0,05 m.
- **D-028 için anlamı:** Bu karelerde koridor çoğunlukla doğru okunuyor. Şeritten çıkışın asıl kaynağını koridor okumasında değil, seçilen planlarda aramak gerekiyor.

## Sınırlar

Kayıtlarda yalnız üç kamera var. Lamba karelerinde üç ve altı kamera çıktıları piksellerin %70'inde, aracın önünde %82'sinde aynıydı; altı kamerayla sonuç daha iyi olabilir. Yol kenarı şerit sınırının dışında kaldığı için basit izleme yöntemi yana kayma ekliyor olabilir. Kareler eğitim için onaylanan geliştirme verisidir, bağımsız sınama değildir. Araç kinematikti, trafik yoktu.

## Ortam: canlı sürüş şu an yapılamıyor

1 Ocak 06:31'de otomatik güncelleme NVIDIA dosyalarını 580.196.11 yaptı, çekirdekte 580.196.07 yüklü kaldı. CARLA açılmıyor, `nvidia-smi` çalışmıyor. CUDA hesabı iki kartta sınandı, doğru. Yeniden başlatma gerekiyor. O zamana kadar hız, RTF, bellek ve kapanış ölçümü alınamaz.

Paylaşımlı VLM ile eşzamanlı bellek ve süre ölçümü bu yüzden **yapılmadı**. Üç kamerayla tek başına süre 0,95 s, altı kamerayla 1,6 s.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_h`, `SHA256SUMS` özeti `598ccb4d5765904c…`.

## Sıradaki iş

1. D-028 ve D-035'te, kaydedilmiş duruşlarda aday planlar, seçim ve veto zincirini incelemek. CARLA gerektirmez.
2. Yeniden başlatmadan sonra kapı koşusu ve kırmızı ışıkta canlı duruş.
3. Algı başlığını yalnız yaya geçidi için, D-034 kapsamında aday tutmak.
