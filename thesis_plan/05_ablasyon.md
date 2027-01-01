# 5 · Ablasyon

> **Güncel koşu sayıları [13 · Süre optimizasyonu](13_sure_optimizasyonu.md) belgesindedir.** Önce sekiz kolun karar etkisi kayıttan ölçülür, en çok üçü canlı koşar.

**Soru:** Her modül sürüşe gerçekten katkı veriyor mu?

Modül yalnız deney kolunda etkisizleştirilir. Ana sistem değişmez.

| Kol | Çıkarılan etki | Yanıtladığı soru |
|---|---|---|
| `no_m26` | Dünya modelinin risk tahmini | Geleceği öngörmek çarpışmayı azaltıyor mu? |
| `no_bev` | Kuş bakışı aday desteği | Çevre haritası seçimi değiştiriyor mu? |
| `no_gru` | Zaman belleği | Geçmiş bilgisi dur-kalkta işe yarıyor mu? |
| `no_m24` | Seçenek yöneticisi | Taktik seçenek kararı düzeltiyor mu? |
| `no_m35` | Aile güven ayarı | Üretici ailelerinin dengesi iyileşiyor mu? |
| `no_m24_m35` | İkisi birlikte | Aralarında etkileşim var mı? |
| `no_m03` | VLM'in anlam katkısı | VLM sürüşe ne katıyor? |
| `no_m06` | VLM çıktısının doğrulanması | Doğrulama yanlış iyimserliği önlüyor mu? |

Tez önerisi için dört kol daha eklenir: `no_text`, `no_language`, `pixel_only`, `structured_only`. Tanımları ve süreleri [12](12_tez_onerisi_uyumu.md) numaralı belgede, aşağıdaki sayılara dahil değildir.

## Kapsam seçenekleri

| Seçenek | Sürüş | RTF 0,45 ile süre |
|---|---|---|
| Tam: 42 rota × 8 kol | 336 | yaklaşık 57 saat |
| Orta: 42 rota × 4 kol (`no_m26`, `no_bev`, `no_m03`, `no_m24_m35`) | 168 | yaklaşık 28 saat |

Karar pilot ve kayıt tekrarından sonra birlikte verilir.

## Önce ucuz kontrol

Her kol önce kayıtlı karelerde denenir: modül çıkınca seçim veya istenen hız değişiyor mu? Hiç değişmiyorsa bu da bir bulgudur.

**Beklenen zayıf nokta:** M06 riski bugün yalnız iki Geo adayına ulaşıyor ve 144 planın 1'inde etkileyebildiği aday seçildi. `no_m03` ve `no_m06` farkı çok küçük çıkabilir. Çıkarsa tezde açıkça yazılır.
