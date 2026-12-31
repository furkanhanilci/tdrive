# 05 · Plan yaşı ve ivme girdisi

31 Aralık 2026 · Commit `3f03ed8`, `6ea4589`, `039b965` · **NO-GO sürüyor.**

## Özet

Plan yaşı kısaldı ve sınırla arasında pay oluştu. Flow'a eğitimde görmediği ivme sıçramalarının girdiği bulundu ve düzeltildi. **Ortalama hız kanıtlanmış biçimde artmadı.** Sıcak RTF geriledi.

## 1 · Plan yaşı

İz hazırlığı yalnız yakalanmış kareleri okuyor, ama aynı karenin DINO, SAM ve derinlik işini bekliyordu. Artık onlarla paralel çalışıyor. Sonucu hiç okunmayan iki ön işleme de kaldırıldı. Model, ağırlık ve hassasiyet değişmedi.

| Ölçüm | Önce | Sonra |
|---|---|---|
| Algı, CARLA görüntüsü, tek başına | 1.462 ms | 1.038 ms |
| Algı, gerçek trafik görüntüsü, tek başına | 1.600 ms | 1.220 ms |
| Teslim yaşı, ortanca / en çok | 22 / 24 adım (`600g`) | 17 / 18 adım (`600h`, `600i`) |
| Kullanılan plan yaşı P95 | 2.150 ms | 1.650 ms |

**Eşitlik:** 54 karede kutu, maske, iz, M05, BEV ve M26 çıktıları eski kodla bit düzeyinde aynı. Trafik kareleri eğitim günlüklerinden alındı ve son karelerde 95 iz içeriyor. Kabul sınırı 24 adımda bırakıldı. Son yedi uzun sürüşte plan düşmedi. Yeni darboğaz Flow: 1,60 s.

## 2 · İvme girdisi

206 canlı planda Flow'un hız planındaki değişimin **%80'ini son ham ivme örneği** açıklıyor, aracın hızı ise %1'ini. DiT'te hız tek başına %27, ivmeyle birlikte %83. Örnek: 0,8 m/s'de, 11,4 m/s² anlık ivmeyle Flow 4 s için 77 m istedi.

| İvme büyüklüğü (m/s²) | Ortanca | P95 | En çok |
|---|---|---|---|
| NAVSIM eğitim günlükleri (22.845 kare) | 0,15 | 1,19 | 2,83 |
| CARLA ham ölçümü | 0,92 | 4,19 | 12,3 |

Eğitim ivmesi, yarım saniyelik hız değişimiyle 0,19 m/s² içinde örtüşüyor. Flow, DiT ve M05 artık bu tanımı alıyor. Denetleyiciler ve QP ham ölçümü kullanmayı sürdürüyor.

Yalnız ivmenin değiştirildiği çevrimdışı sınamada (89 kare) imkânsız plan 3'ten 0'a, ardışık plan farkı 9,6'dan 7,6 m'ye indi. Yan kameralar arşivde olmadığından bu sınamada düz gri verildi.

## 3 · Kazanç doğrulaması

D-023 beklenenden sık çıktı: altı sürüşün dördünde fren bırakma kazancı bir adım geç göründü. Uç nokta artık kazancı `tick` öncesinde doğruluyor. Canlı tezgâhta 900 adımın 7'sinde ikinci sorgu gerekti, geç kalan 0.

## Canlı sürüşler · 600 adım

| Koşu | Plan yaşı onarımı | İvme onarımı | Ort. / tepe km/sa | MRC | Sıcak RTF | Temas |
|---|---|---|---|---|---|---|
| 600h | var | yok | 12,8 / 49,3 | 49 | 0,518 | 0 |
| 600i | var | yok | 4,6 / 23,7 | 31 | 0,519 | 0 |
| n1 | var | var | 13,5 / 52,1 | 34 | 0,516 | 0 |
| n2 | var | var | 8,8 / 39,3 | 10 | 0,500 | 0 |
| n3 | var | var | 7,1 / 32,7 | 67 | 0,504 | 0 |
| n4 | var | var | 10,2 / 43,5 | 95 | **0,494** | 0 |
| n5 | var | var | 15,4 / 52,0 | 46 | 0,510 | 0 |

Aynı senaryoda koşular arası fark büyük (7–15 km/sa). İvme onarımıyla ortalama 11,0, daha eski beş sürüşte (c–g) 11,2 km/sa. Bu veriyle hız artışı iddia edilemez. Sürüşlerde Flow planı imkânsız değer üretmedi, önceki ikisinde 3 kez üretmişti. Hızlı P95 15,4–16,3 ms, BRK 0.

## Açık kalanlar

- **Sıcak RTF 0,50 sınırında.** Önce 0,54–0,56 idi. `n4` 0,494 ve son 100 adımlık kapı 0,499 ile hedefin altında kaldı. Olası neden, daha sık plan üretiminin GPU yükü. Doğrulanmadı.
- **n1 ve n5 tepe hızı 52 km/sa.** 50 hedefinin üstünde. D-016 onarımından sonra düz yol tezgâhında 50,2 idi. İncelenecek.
- **Hız hâlâ dalgalanıyor.** Güçlü aday: plan yakalama anına göre yazılıyor, teslimde araç başka bir konum ve hızda. Takipçi farkı kapatmak için hızlanıp frenliyor, yeni ivme de bir sonraki planı etkiliyor. Henüz ölçülmedi.

## Kararlar

Cosmos-Reason2-2B karşılaştırmaya eklenecek, sıralamada en sona bırakıldı. Kullanıcının Hugging Face hesabı ve lisans onayı o aşamada gerekecek.

## Kanıt

Testler: 175 güncel, 13 benchmark, 351 eski test geçti. Ham kayıtlar `/media/otonom/DATADRIVE1/taudrive_archive/20261231_b` altında, 2.369 dosya, `SHA256SUMS` özeti `2bc5bc085755aed4…`.
