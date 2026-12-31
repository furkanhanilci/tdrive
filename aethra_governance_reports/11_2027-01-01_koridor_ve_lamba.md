# 11 · Koridor hatası, şerit katmanı denemeleri ve hayalet lamba

1 Ocak 2027 · Sürüş kodu commit `e3a743a` · **NO-GO sürüyor.**

## Özet

| İş | Sonuç |
|---|---|
| Koridorun 33 m sonrası düz sayılması | Düzeltildi. Yalıtılmış ölçümde kazanç var, **canlı kazanç gösterilemedi** |
| M11 yanına şerit katmanı, E5 ve E6 | İkisi de kaldı, eklenmedi |
| Boş yolda 50 km/s'de acil fren | Nedeni bulundu: yanlış sarı ışık. **Açık** (D-033) |
| Kırmızı ışık algısı | **Zayıf** (D-034) |
| Kalkışta yan dönüp kalma | Bir sürüşte görüldü. **Açık** (D-035) |

## 1 · Koridor

**Neden:** Kamera koridoru 33 m'de bitiyor. `np.interp` sonrasında yanal değeri sabit tutuyordu, yani viraj düz yola dönüyordu. Hızlı planlar bu bölgeye giriyor.

**Düzeltme** (`64d7480`, `src/mapfree.py`): Koridor son eğimiyle 80 m'ye uzatılıyor. İlk 36 nokta bit düzeyinde aynı. Bu nedenle M13'ün ilk dört noktadaki 1 m sınırı bu bölgede değişmedi.

| Şerit dışı oranı | Önce | Sonra |
|---|---|---|
| Hızlanan Geo, Town15 virajı | %47,2 | %29,6 |
| Hızlanan Geo, Town12 virajı | %31,3 | %17,9 |
| Donmuş M11 seçimi, Town15 virajı | %27,2 | %24,8 |
| Donmuş M11 seçimi, Town12 virajı | %19,0 | %17,6 |
| Hızlanan Geo, Town15 düz yolu | %2,9 | %4,3 |

## 2 · Şerit katmanı

Kullanılmamış işaretli viraj yolu Town15'te kalmadı, Town12'de bir tane var. Bu yüzden Town12 yolları ve eğitim oturumları üzerinde iç içe, yola göre ayrılmış çapraz doğrulama kullanıldı. Ölçütler sonuçtan önce yazıldı. Yeni etiket hızlanmayı ödüllendirmez, gereksiz yavaşlamayı cezalandırır.

| Deneme, 638 Town12 viraj örneği | Şerit dışı seçim | 4 s ilerleme | Karar |
|---|---|---|---|
| E5, eski koridor | %19,0 → %15,5 | −%1,1 | Kaldı |
| E6, düzeltilmiş koridor | %17,6 → %11,9 | −%0,6 | Kaldı: azalma %32, eşik %33,3 |

E6'da yol bazlı %95 aralık −8,6 ile −3,0 puan. Karıştırılmış kontrolde hiçbir ayar seçilemedi. Eşik sonradan değiştirilmedi. Yöntem aynı yollarda E1–E4 ile şekillendiği için bu bağımsız bir kanıt değildir. M26, BEV, GRU geçmişi ve M13 yeniden seçimi deneyde yok.

## 3 · Canlı sürüş

Aynı tarif, 600'er adım. Temas hiçbirinde yok.

| Sürüm | Sürüş | Ortalama hız, km/s | Şerit nedenli duruş | Acil frenli sürüş |
|---|---|---|---|---|
| Koridor düzeltmesinden önce | 5 | 14,6 · 11,9 · 22,3 · 7,3 · 18,4 | 3 · 5 · 3 · 3 · 3 | 0 |
| `64d7480` | 4 | 7,3 · 12,1 · 11,8 · 20,4 | 2 · 1 · 0 · 4 | 2 |
| `e3a743a` | 4 | 13,7 · 1,1 · 13,5 · 19,1 | 2 · 13 · 0 · 4 | 2 |

Hız artmadı. Acil fren yalnız düzeltmeden sonraki sürüşlerde görüldü. Kilit hatası daha eski, ama koridor değişikliğinin araca bu fırsatı daha sık vermediği kanıtlanmadı. Hızlı döngü P95 14,2–16,3 ms. Gerçek zaman oranı 0,493–0,522; bir sürüş 0,50 hedefinin altında.

## 4 · Hayalet lamba

**Olay:** Araç 48–50 km/s'de boş yolda 0,95 frenle durdu. Haritaya göre 190 m içinde kavşak, 150 m içinde lamba yok (harita yalnız hakem olarak kullanıldı).

**Neden:** Uzak yamaçtaki sarı ot şeridi 2–5 kare sarı ışık sanıldı. `LampTracker` bu mesafeyi yeni kanıt aramadan sıfıra kadar geriye sayıyor ve bırakmıyor.

**İlk onarım yetmedi:** Lamba araması ölçülmüş 33 m'lik koridora geri alındı (`e3a743a`). Gerçek kırmızıyı görme oranı uzatmayla %44,6'dan %42,1'e indiği için bu değişiklik doğru, ama olay iki sürüşte yinelendi.

**Denenen ve eklenmeyen yollar:** Town03, 04, 05 ve 10HD'de 96 lamba yaklaşması kaydedildi. Eğitimde kullanılmadı.

| Yol | Kazanç | Bedel |
|---|---|---|
| Kasa koyuluğu | Yok, dağılımlar örtüşüyor | — |
| Hareket tutarlılığı | Hayalet duruşlu sürüş 4 → 1 (13 sürüş) | Çizgide tutulan gerçek kırmızı 42 → 40 (48) |
| Autoware sınıflandırıcısıyla sarı onayı | Canlı karelerde yanlış sarı 62 → 0 | En az 15 m kala kilitlenen gerçek sarı 21 → 16 (24), kırmızı 41 → 40 (48). Çıkarım başına 12,7 ms |

Gerçek lambayı kaybettiren bir yol eklenmedi.

## 5 · Kırmızı ışık algısı

48 kırmızı yaklaşmanın 6'sında lamba hiç kilitlenmedi. Durma çizgisinde kilitli 42 yaklaşmanın yalnız 17'sinde mesafe tahmini 3 m içindeydi, çoğunda durma noktası çizginin ötesinde. Neden, renk eşiği ve sabit 4,9 m yükseklik ile 24 m karşı taraf varsayımı. Bu hâliyle kırmızı ışık ölçütleri mimariyi değil bu algılayıcıyı ölçer.

Ölçüm 1 m aralıklı, gündüz, trafiksiz ve kinematik araçladır.

## Testler ve kanıt

186 güncel, 351 eski ve benchmark araçlarının testleri geçti. `/media/otonom/DATADRIVE1/taudrive_archive/20270101_d`, 2.573 dosya, `SHA256SUMS` özeti `bc622cadf46576ce…`. Lamba kayıtları `/media/otonom/DATADRIVE1/taudrive_datasets/lamba` (9,1 GB).

## Kırmızı çizgiler

Kural tabanlı seçim eklenmedi, modül kapatılmadı, eşik gevşetilmedi. Sürüşte harita ve lamba arayüzü kullanılmıyor. Manifest ve saklı haritalar kullanılmadı.

## Sıradaki iş

1. Lamba algısını öğrenilmiş bir algılayıcıyla değiştirmek (D-033, D-034). Mesafe, kamera hareketinden ölçülmeli.
2. Kalkışta yan dönme (D-035).
3. M06'yı karara bağlamak (D-031), ardından şerit katmanını tam karar zincirinde sınamak.
