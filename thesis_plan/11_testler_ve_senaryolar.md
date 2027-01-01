# 11 · Test türleri ve senaryolar

> **Güncel koşu sayıları [13 · Süre optimizasyonu](13_sure_optimizasyonu.md) belgesindedir.** 11.2 ve 11.5 ilk tasarımı anlatır.

## 11.1 Beş test türü

| Tür | Ne yapılır? | Neyi kanıtlar? | Neyi kanıtlamaz? |
|---|---|---|---|
| T1 · Kayıtlı sahne | Aynı girdiler her modüle verilir, çıktı hakem etiketiyle kıyaslanır | Modül doğruluğu, süre, bellek | Sürüş başarısı |
| T2 · Karar tekrarı | Kayıtlı karede bir modül çıkarılır veya değiştirilir | Seçim ve komut değişiyor mu? | Değişimin iyi olduğu |
| T3 · Denetim tezgâhı | Araç belirli bir yolu her denetleyiciyle izler | İzleme hatası ve konfor | Algı ve planlama |
| T4 · Canlı tam rota | Trafik ve olaylarla baştan sona sürüş | Sistem başarısı | Gerçek yol güvenliği |
| T5 · Gecikme testi | Aynı rota, planlara ek gecikme | Gecikmenin bedeli | Başka bir modelin doğruluğu |

T1 ve T2 ucuzdur, önce yapılır. Sürüş iddiası yalnız T4 ve T5'ten kurulur.

## 11.2 Ana kümede neler var?

42 rota, 94,9 km, 186 olay durağı. Bir durakta birden çok olay olabilir.

| Sık olay | Olay sayısı |
|---|---|
| Öndeki araç durup kalkıyor | 32 |
| Kuyruk | 28 |
| Öne kırma | 27 |
| Araç takibi | 26 |
| Viraj | 26 |
| Açık yol | 15 |

Diğer 25 olay türü birer veya ikişer kez geçiyor: yol çalışması, arızalı araç, ambulans, düşen yük, uzak yaya, bisikletli, dar geçiş, katılma, açılan kapı, parlayan ışık, geç gelen veri ve benzerleri. Bunlar için ana kümeden tek tek üstünlük iddiası kurulamaz, yalnız sonuç listelenir.

Ön kayıtlı olay kırılımı yalnız tablodaki altı sık tür için yapılır. Aynı rotadaki olaylar birbirinden bağımsız sayılmaz.

## 11.3 Odak kümesi

42 rotanın dışından 24 küçük ve orta rota. Dört grup, grup başına 6 rota:

| Grup | Paketler | Örnek olaylar | Başarılı davranış | Soru |
|---|---|---|---|---|
| Yol | 3 `routing` + 3 `planning` | Park edeni geçme, erken çıkış, çok şeritli dönüş, dar geçiş, katılma | Doğru şeritte, temassız geçiş | S3 |
| Anlam | 6 `cognition` | Arızalı araç, yol çalışması, ambulans, kuyruk | Park edeni geçme, kuyrukta bekleme, yol verme | S4 |
| Örtülme | 3 `memory` + 3 `surround` | Otobüs arkası, kimlik karışması, kör noktadan yaklaşma, çapraz geçiş | Erken yavaşlama, temassız geçiş | S5 |
| Hata | 3 `freshness` + 3 `recovery` | Geç veri, yinelenen paket, yarım yazım, kamera donması | Eski veriyi reddetme, denetimli duruş, güvenli devam | S6 |

Seçim kuralı: paket içinde sabit tohum 307 ile çekilir, sonuçlar görülmez ve çekim listesi koşudan önce depoya yazılır. Grup başına 6 rota azdır. Bu yüzden gruplar yön gösterir, kesin üstünlük iddiası dört grubun toplamından kurulur.

## 11.4 Kural tabanlı kollar

| | Tam sistem | RB-1 | RB-2 |
|---|---|---|---|
| Yol bilgisi | Kamera + seyrek yön | **HD harita** | Kamera + seyrek yön |
| Yol seçimi | Üç üretici, 18 aday, M11 | Harita şeridi | Kamera şeridi |
| Hız | M11 planı + MPC | Kurallar + PID | Kurallar + QP |
| Yanal | Örneklemeli denetim | Pure Pursuit türü | Tam sistemle aynı |
| Trafik ışığı, engel | Ortak algı | Ortak algı | Ortak algı |
| Araç sınırı, acil fren, süre | Aynı | Aynı | Aynı |
| VLM, bellek, dünya modeli | Var | Yok | Yok |

RB-1 haritayı bildiği için **ayrıcalıklıdır** ve tablolarda böyle etiketlenir. Bugünkü kodda RB-1 henüz harita kullanmıyor, [adım 2](02_kosturucu_ve_hakem.md)'de eklenecek.

Eksik harita koşulu: olayın geçtiği yol bölümü RB-1'in haritasından çıkarılır. RB-1 o bölümde RB-2 gibi kamera şeridini kullanır. Böylece yapay olarak çaresiz bırakılmaz.

## 11.5 Koşu sayıları

| Koşu | Hesap | Sürüş |
|---|---|---|
| Pilot | 6 rota × 3 kol | 18 |
| Ana küme | 42 × 3 | 126 |
| Oynama ölçümü | 10 küçük rota × 3 kol × 2 ek tekrar | 60 |
| Odak kümesi | 24 × 3 | 72 |
| RB-1 eksik harita | Yol grubundaki 6 rota | 6 |
| Gecikme | 10 küçük rota × 3 ek gecikme | 30 |
| **Ara toplam** | | **312** |
| Tez önerisi deneyleri | [Dağılımı](12_tez_onerisi_uyumu.md#1210-ek-iş-yükü) | 378 |
| **Ablasyon hariç toplam** | | **690** |
| Ablasyon | [Kapsamı birlikte seçilecek](05_ablasyon.md) | 168 veya 336 |

Gecikmesiz koşul ana kümeden alınır.

## 11.6 Her koşuda saklananlar

Commit, ayar özeti, rota, tohum, kol, her adımın komutu ve araç durumu, plan kaynağı ve yaşı, hakem kaydı, olay başına sonuç, video, GPU belleği ve bitiş nedeni. Bütün puanlar bu ham kayıttan yeniden hesaplanabilir.

## 11.7 Geçersiz sayılma koşulları

- Olay hiç tetiklenmedi: geçersiz uyaran.
- Kaydedici, disk veya simülatör çöktü: altyapı hatası. Aynı ayarla yinelenir, ilk kayıt silinmez.
- Sürücü durdu, takıldı, plan üretemedi veya süreyi aştı: **geçerli ve başarısız.**
