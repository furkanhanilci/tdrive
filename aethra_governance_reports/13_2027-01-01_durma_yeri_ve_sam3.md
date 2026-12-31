# 13 · Kırmızıda durma yeri, Grounding DINO ve SAM 3

1 Ocak 2027 · Yalnız ölçüm, sürüş kodu değişmedi (`5bfad05`) · **NO-GO sürüyor.**

## Özet

- Kod, durma çizgisini lambadan sabit 24 m önde sayıyor. Ölçülen uzaklık 11–64 m, ortanca 38 m. Hiçbir sabit yeterli değil.
- Grounding DINO durma yerini güvenilir bulmuyor.
- SAM 3 lambada RT-DETR'den üstün değil. Yaya geçidi veya durma çizgisi olan kavşaklarda tutarlı, ama bunlar kavşakların yaklaşık üçte biri.
- Sisteme bir şey eklenmedi.

## Lamba ile durma noktası arası

63 kırmızı veya sarı yaklaşma. Lamba uzaklığı 4,9 m yükseklik varsayımıyla hesaplandı, bu yüzden değerler o varsayımın hatasını da içerir. Referans, CARLA'nın durma noktasıdır ve yalnız hakem olarak kullanıldı.

| Sabit | Noktayı >1 m geçen | >5 m erken duran | 3 m içinde |
|---|---|---|---|
| 24 m (şimdiki) | 56 | 4 | 6 |
| 36 m | 37 | 12 | 22 |
| 40 m | 20 | 21 | 23 |

## Grounding DINO

Yüklü ağırlık, "durma çizgisi" ve "yaya geçidi" istemi, tam kare. 12 m'de 48 karenin 38'inde kutu verdi, 10'u 3 m içindeydi. 26 m'de hiçbiri değildi. **Elendi.**

## SAM 3

`facebook/sam3`, sürüm `3c879f39`, ağırlık SHA-256 `6d06f0a5f84e4350…`, BF16. Kavram eşiği 0,3–0,5.

| Kalan mesafe | Lamba, SAM 3 | Lamba, RT-DETR | Geçit veya çizgi bulunan | Ortanca hata | Ortancanın 3 m çevresinde |
|---|---|---|---|---|---|
| 12 m | %98 | %100 | 16 / 48 | +7,1 m | 13 |
| 18 m | %96 | %94 | 18 / 48 | +7,2 m | 11 |
| 26 m | %90 | %90 | 16 / 48 | +6,1 m | 11 |
| 40 m | %81 | %75 | — | — | — |
| 60 m (28 kare) | %32 | %61 | — | — | — |

- **Hata neden artı:** CARLA'nın durma noktası boyalı geçidin birkaç metre önünde. Hata dağılımı dar olduğu için geçidin kendisi doğru ölçülüyor olabilir. Bu ayrıca sınanmadı.
- **Boş yol:** 55 karede yanlış lamba yok, 4 karede yanlış durma çizgisi var.
- **Geçit olmayan kavşaklar:** "Şerit çizgisi" sonu çok dağınık. "Kavşak" maskesi hep resmin altına kadar indiği için mesafe bilgisi taşımıyor; tutarlı görünen sayısı kullanılmadı.
- **Bedel:** Görüntü başına 150 ms ve kavram başına 41–120 ms. Ayrılan tepe bellek 2,1–2,2 GiB, rezerve tepe 3,4 GiB'ye kadar.

**Öneri:** SAM 3 şimdilik eklenmesin. Lambada kazancı yok, durma yerinde ise tek başına yetmiyor.

## Sınırlar

Gündüz, trafiksiz, kinematik araç, 48 kırmızı yaklaşma, düz zemin varsayımı. Kareler Town03, 04, 05 ve 10HD'den. Eğitim yapılmadı. Manifest ve saklı haritalar kullanılmadı.

## Kanıt

`/media/otonom/DATADRIVE1/taudrive_archive/20270101_f`, 15 dosya, `SHA256SUMS` özeti `f91cd4dc3d4073db…`.

## Sıradaki iş

1. Aynı karelerde Qwen ve InternVL'e kavşak girişinin yerini sordurmak.
2. Çözüm çıkarsa gerçek kırmızıda canlı duruş (D-034).
3. Kalkış ve viraj duruşları (D-028, D-035).
