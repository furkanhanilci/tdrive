# Sonuçlar: hazır modelle sürüşler

Ölçüler ve sorular `ON_KAYIT.md` içinde, sürüşlerden önce kilitlendi. Bu dosyayı `ready_report.py` üretir, elle değiştirilmez.

## 1. Ana sürüşler

| Kol | Sürüş | Sürüş puanı | Başarı | Rota tamamlama | Temas | Kırmızı geçiş | Ort. hız | Eski süre kuralıyla puan |
|---|---|---|---|---|---|---|---|---|
| N0 · Sayı, sessiz | 30 | 51,7 | %23 | %67 | 11 | 12 | 21,8 km/h | 37,1 |
| N1 · Sayı, açıklamalı | 30 | 54,5 | %23 | %75 | 13 | 15 | 24,4 km/h | 41,9 |
| K0 · Söz, sessiz | 30 | 51,6 | %27 | %65 | 9 | 10 | 22,3 km/h | 38,9 |
| K1 · Söz, açıklamalı | 30 | 47,9 | %23 | %62 | 13 | 12 | 24,6 km/h | 39,6 |
| P0 · Özet görüntü | 30 | 47,5 | %23 | %65 | 16 | 14 | 26,0 km/h | 38,7 |

![Puanlar](sekil_puan.png)

![Sürüşler nasıl bitti](sekil_bitis.png)

### Birincil sorular

Q1: açıklama cümlesi, başarı (N1 − N0). Q2: özet görüntü, rota tamamlama (P0 − N0). Q3: DAgger + bozulmuş örnek, sürüş puanı (T4 − T1).

| Karşılaştırma | n | Fark | %95 aralık | p | Holm p | Karar |
|---|---|---|---|---|---|---|
| Q1 | 30 | +0,0 puan | [-10,0; +10,0] | 1,000 | 1,00 | fark gösterilemedi |
| Q2 | 30 | -1,9 puan | [-12,0; +8,3] | 0,724 | 1,00 | fark gösterilemedi |

### İkincil karşılaştırmalar, sürüş puanı (düzeltmesiz p)

| Karşılaştırma | n | Fark | %95 aralık | p |
|---|---|---|---|---|
| N1-N0 | 30 | +2,8 puan | [-5,0; +10,9] | 0,512 |
| K0-N0 | 30 | -0,1 puan | [-10,4; +10,2] | 0,978 |
| K1-K0 | 30 | -3,7 puan | [-12,4; +4,0] | 0,414 |
| P0-N0 | 30 | -4,2 puan | [-13,3; +4,8] | 0,383 |

![Farklar](sekil_fark.png)

## 2. Cümlelerin doğruluğu

| Kol | Işık kırmızıyken kırmızıyı söyledi | "Önde araç" doğru | "Yanda / çaprazda araç" doğru (alt sınır) |
|---|---|---|---|
| K1 · Söz, açıklamalı | %71 (1319) | %60 (704) | %15 (757) |
| N1 · Sayı, açıklamalı | %72 (1017) | %73 (835) | %20 (865) |
| W1 · Kendi cümlesi | %50 (103) | %42 (33) | %26 (91) |

Parantez içi: cümle sayısı. Art arda yinelenen aynı cümle bir kez sayılır.

## 4. Cümle sürüşü yönlendiriyor mu?

| Kol | Sürüş | Sürüş puanı | Başarı | Rota tamamlama | Temas | Kırmızı geçiş | Ort. hız | Eski süre kuralıyla puan |
|---|---|---|---|---|---|---|---|---|
| W0 · Cümle yok | 5 | 93,6 | %60 | %100 | 0 | 0 | 19,1 km/h | 81,3 |
| W1 · Kendi cümlesi | 12 | 94,9 | %67 | %100 | 0 | 1 | 20,0 km/h | 87,3 |

## 7. Modelin eğitimde görmediği harita (betimleyici)

| Kol | Town06: n | Puan | Öbür haritalar: n | Puan |
|---|---|---|---|---|
| K0 · Söz, sessiz | 8 | 66,6 | 22 | 46,1 |
| K1 · Söz, açıklamalı | 8 | 55,4 | 22 | 45,2 |
| N0 · Sayı, sessiz | 8 | 48,7 | 22 | 52,8 |
| N1 · Sayı, açıklamalı | 8 | 56,5 | 22 | 53,7 |
| P0 · Özet görüntü | 8 | 45,7 | 22 | 48,1 |

İki grubun rotaları farklıdır, fark haritaya tek başına bağlanamaz.

## 8. Hız ve konfor (betimleyici)

| Kol | Hedef hızın üstünde geçen süre | İvme, %95 | Jerk, %95 |
|---|---|---|---|
| N0 · Sayı, sessiz | %10 | 7,4 m/s² | 31,7 m/s³ |
| N1 · Sayı, açıklamalı | %11 | 8,0 m/s² | 36,0 m/s³ |
| K0 · Söz, sessiz | %11 | 7,6 m/s² | 32,6 m/s³ |
| K1 · Söz, açıklamalı | %10 | 8,0 m/s² | 35,7 m/s³ |
| P0 · Özet görüntü | %16 | 8,0 m/s² | 31,8 m/s³ |

Modele hedef hız söylenmez.

## 9. Keşif: sebepsiz duruş (ön kayıtta yok)

En uzun duruş: kırmızı ya da sarı ışık yok, 15 m içinde önde kimse yok. 30 ortak rota. Ölçü sonuçlar görüldükten sonra seçildi, kanıt değil ipucudur.

| Kol | Ortalama en uzun duruş | 30 saniyeyi aşan sürüş |
|---|---|---|
| N0 · Sayı, sessiz | 13,6 s | 8 |
| N1 · Sayı, açıklamalı | 6,7 s | 3 |
| K0 · Söz, sessiz | 13,8 s | 9 |
| K1 · Söz, açıklamalı | 7,4 s | 3 |
| P0 · Özet görüntü | 7,9 s | 3 |

| Fark | n | Saniye | %95 aralık | p (düzeltmesiz) |
|---|---|---|---|---|
| N1-N0 | 30 | -6,9 s | [-12,2; -2,0] | 0,019 |
| K1-K0 | 30 | -6,4 s | [-10,9; -2,3] | 0,014 |
