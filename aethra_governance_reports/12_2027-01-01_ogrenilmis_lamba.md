# 12 · RT-DETR lamba çıktısının bağlanması

1 Ocak 2027 · Sürüş kodu commit `5bfad05` · **NO-GO sürüyor.**

## Özet

RT-DETR her ana karede çalışıyordu, ama kod "traffic light" sınıfını atıyordu. Bu çıktı artık ana karara ve 50 ms'lik takipçiye ulaşıyor. Yeni model eklenmedi. Lamba daha sık yakalanıyor, **durma yeri tahmini ise kötüleşti**.

## Değişiklik

- `scripts/astra_bench.py`: Tam kare ve ortadan 2 kat yakın görünüm, aynı BF16 ağırlık. Ölçülen süre iki görünüm için 30–32 ms (GPU).
- `src/heads.py`: Kutunun içindeki renk ve kendi şeridine yakınlık okunur. RT-DETR hiç lamba görmüyorsa yalnız renkten gelen leke yeni duruş başlatamaz. Kutunun kaybolması tutulan bir kırmızıyı **bırakmaz**.
- `scripts/continuous_policy.py`, `async_pipeline.py`, `trajectory_tracker.py`: Gözlem plan paketiyle taşınır, her ana kare bir kez kullanılır, aradaki yol düşülür.

## Gerçek kodla 96 lamba yaklaşması

Town03, 04, 05, 10HD. RT-DETR kutuları önceden hesaplandı ve bir ana kare gecikmeyle verildi.

| | Ana kare aralığı | Eski | Yeni |
|---|---|---|---|
| Kırmızı, en az 15 m kala kilit (48) | 4 m | 41 | **42** |
| Kırmızı, en az 15 m kala kilit (48) | 12 m | 39 | **41** |
| Sarı, en az 15 m kala kilit (24) | 4 m | 19 | **22** |
| Sarı, en az 15 m kala kilit (24) | 12 m | 15 | **19** |
| Yeşilde, en az 15 m kala gereksiz kilit (24) | 4 m / 12 m | 7 / 7 | 8 / 6 |
| Kırmızıda çizgide mesafe hatası ≤3 m (48) | 4 m | 16 | **6 (kötüleşti)** |
| Kırmızıda çizgide mesafe hatası ≤3 m (48) | 12 m | 14 | 11 (kötüleşti) |

Eskinin en az 15 m kala yakaladığı hiçbir kırmızı kaybolmadı. Mesafe hatası, durma çizgisini lambadan sabit 24 m önde sayan eski varsayımdan geliyor. Lamba daha yakında olan kavşaklarda araç çizgiyi geçip durur. Algılama ayarları bu haritalarda seçildi, ayrı bir doğrulama kümesi yoktur.

## Canlı

| Sürüş | Ortalama / tepe km/s | Şerit nedenli duruş | Acil fren | P95 ms | Gerçek zaman oranı |
|---|---|---|---|---|---|
| Kapı, 100 adım | 3,5 / 8,1 | 0 | 0 | 16,5 | 0,498 |
| t1 | 10,9 / 34,8 | 5 | 0 | 16,4 | 0,509 |
| t2 | 5,6 / 31,0 | 7 | 0 | 16,3 | 0,513 |
| t3 | 20,1 / 50,0 | 3 | 0 | 16,2 | 0,496 |
| t4 | 12,6 / 49,9 | 3 | 0 | 16,3 | 0,495 |

Temas yok. 145 ana karenin 144'ünde lamba görülmedi, birinde yalnız zayıf bir kutu vardı. Hayalet duruş görülmedi, ama olay önceki 8 sürüşün 4'ünde çıkmıştı ve bu kez o mesafeyi rahat geçen tek sürüş t3. Canlı kanıt zayıf, asıl dayanak kayıt ve testlerdir. Gerçek kırmızıda canlı duruş denenmedi. Üç koşuda gerçek zaman oranı 0,50 hedefinin biraz altında (taban 0,25). Ortalama hız düşük, en büyük duruş nedeni hâlâ şerit koridoru (D-028).

## Elenenler

- Autoware lamba sınıflandırıcısı: yakın yeşil lambaların yaklaşık üçte birine kırmızı dedi.
- "Üç ana karede kutu yoksa bırak" kuralı: düşük hızda gerçek lamba düşürdü.
- SAM 2 metinle nesne arayamaz. SAM 3 için erişim istendi, onay bekleniyor. Gelirse yalnız bu kayıtlarda ölçülecek; eklenmesi ayrıca konuşulacak.

## Testler ve kanıt

197 güncel, 351 eski ve benchmark araçlarının testleri geçti. `/media/otonom/DATADRIVE1/taudrive_archive/20270101_e`, 1319 dosya, `SHA256SUMS` özeti `55291e2eabe9bf49…`.

## Sıradaki iş

1. Durma çizgisini lambadan sabit uzaklıkla değil kameradan ölçmek (D-034), ardından gerçek kırmızıda canlı duruş.
2. Kalkışta ve virajda şerit koridoru duruşları (D-028, D-035).
3. M06'nın karara bağlanması (D-031).
