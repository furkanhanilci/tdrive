# 14 · Qwen-Drive algı başlığı: kuş bakışı harita

1 Ocak 2027 · Yalnız ölçüm, sürüş kodu değişmedi · **NO-GO sürüyor.**

## Özet

Flow'un kullandığı Qwen-Drive modelinin, projede hiç kullanılmayan bir algı başlığı var (`perception/`, 0,5 GB, Apache-2.0). Altı kameradan yol, şerit çizgisi, yol kenarı, yaya geçidi ve kaldırım haritası çıkarıyor. HD harita kullanmaz. CARLA'da eğitim olmadan çalıştı. Bugünkü bedeli sürüşe bağlamak için çok yüksek.

## Yöntem

- **Uyarlama:** Makinede `nvcc` olmadığı için iki özel çekirdek özel bir kopyada saf PyTorch ile yazıldı. Satıcı dosyaları değişmedi.
- **Doğrulama:** Modelin kendi 6 etiketli karesinde örtüşme (IoU): yol 0,92, şerit çizgisi 0,78, yol kenarı 0,73, yaya geçidi 0,85, kaldırım 0,85.
- **CARLA:** Town03, 04, 05 ve 10HD'de 48 kırmızı yaklaşma, dört mesafe, altı kamera, 192 kare. CARLA'nın yaya geçidi ve durma noktası yalnız hakemdir.

## Sonuç

| Durma noktasına kalan | Hakemde geçit olan | Bulunan | Geçit yeri hatası P10 / ortanca / P90 | Hakemde olmayan geçit |
|---|---|---|---|---|
| 20 m | 18 | 7 | 1,2 / 2,0 / 5,2 m | 0 |
| 14 m | 35 | 28 | 0,3 / 2,5 / 4,1 m | 2 |
| 8 m | 36 | 34 | −0,5 / 1,8 / 3,6 m | 1 |

| Şerit çizgisi, düz yaklaşma | İki kenar görülen | Şerit merkezi hatası ortanca / P90 |
|---|---|---|
| 5 m | 113 / 192 | 0,11 / 0,48 m |
| 10 m | 79 / 144 | 0,08 / 0,57 m |
| 20 m | 25 / 48 | 0,11 / 0,38 m |

- **Durma noktası:** Geçit, CARLA'nın durma noktasının 8–10 m ilerisinde görülüyor. 8 m'de 36 karenin 31'i ortancanın 3 m içinde. SAM 3 aynı işte 48 yaklaşmanın 16–18'inde geçit veya çizgi buldu, bu başlık 14 m'de 32, 8 m'de 36.
- **Menzil:** Harita aracın yaklaşık 28 m önünde bitiyor. 50 km/s'den duruş daha erken başlamalı. Bu çıktı tek başına yetmez, lamba algısıyla birlikte kullanılmalı.
- **Şerit:** Yalnız düz yaklaşmalarda ölçüldü. Viraj için sonuç yok.

## Bedel

Kare başına yaklaşık 1,6 s. Tek başına ayrılan tepe 15,3 GiB, rezerve 19,5 GiB; bunun yaklaşık 8,5 GiB'i Flow ile paylaşılabilecek VLM ağırlığıdır. GPU 0 sürüşte zaten 17,2 GiB kullanıyor. Paylaşım ve bellek azaltma ölçülmeden iki kartın sınırına çok yaklaşılır, gerçek zaman oranı da düşer. Çıktı yazılım yoluna duyarlı: gereksiz kelime tahmini atlandığında harita piksellerinin %99,6–99,7'si aynı kaldı.

## Sınırlar

Eğitim dağılımı nuScenes ve nuPlan'dır. Kameralarımızın yeri ve çözünürlüğü farklıdır. Gündüz, trafiksiz, kinematik araç. Eğitim yapılmadı. Manifest ve saklı haritalar kullanılmadı.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_g`, `SHA256SUMS` özeti `e65cf1553ca215f4…`. Kareler `/media/otonom/DATADRIVE1/taudrive_datasets/lamba6`.

## Sıradaki iş

1. Virajlarda şerit çizgisini, bugünkü kamera koridoruyla aynı sahnelerde karşılaştırmak (D-028).
2. VLM ağırlığını Flow ile paylaşarak süreyi ve tepe belleği düşürmek, eşzamanlı ölçmek.
3. İkisi de olumluysa bağlama kararını kullanıcıyla konuşmak.
