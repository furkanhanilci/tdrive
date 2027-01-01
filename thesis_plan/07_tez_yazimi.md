# 7 · Tez yazımı

## Bölümler

| Bölüm | İçerik | Kaynağı |
|---|---|---|
| 1 Giriş | Sorun, iki araştırma sorusu, katkılar | [Plan](README.md) |
| 2 İlgili çalışmalar | Kural tabanlı, uçtan uca ve VLM destekli sürüş, kapalı çevrim ölçümler | Mevcut kaynakça, yeniden doğrulanacak |
| 3 Sistem | Modül akışı, iki hızlı yapı, yetki zinciri, güvenlik | Kod ve mimari belgeler |
| 4 Yöntem | Senaryolar, kollar, hakem, istatistik | Adım 2 ve 3 |
| 5 Sistem sonuçları | Ana küme, odak kümesi, başarısızlıklar | Adım 4 |
| 6 Öneri soruları | Dil, temsil, veri çeşitliliği, talimat, bozulma, gerekçe | [Belge 12](12_tez_onerisi_uyumu.md) |
| 7 Modül sonuçları | Ablasyon, muadiller, gecikme | Adım 5 ve 6 |
| 8 Tartışma | Nerede kazandık, nerede kaybettik, neden | Adım 4–6, belge 12 |
| 9 Sınırlılıklar ve gelecek | Açık maddeler | [Adım 8](08_tezden_sonra.md) |

Bölüm 2, 3 ve 4 sonuçları beklemeden yazılabilir.

## Katkı cümleleri

Yalnız kanıtla desteklenenler kalır:

1. Ağır öğrenilmiş modelleri, 50 ms'lik bir takipçi ve tek yazıcıyla birleştiren haritasız bir sürüş mimarisi.
2. Kural tabanlı ve öğrenilmiş bileşenleri aynı rotalarda ve aynı araç sınırlarında karşılaştıran ölçüm düzeni.
3. Plan gecikmesinin kapalı çevrim sürüşe etkisinin ölçümü.

## Kurallar

- Her sayı commit, rota, tohum ve ham kayıtla eşleşir.
- Her ana fark güven aralığıyla verilir.
- Örneklem sayısı ve geçersiz koşular tabloda görünür.
- Simülasyon sonucu gerçek yol güvenliği kanıtı olarak sunulmaz.

## Gerekli şekiller

Mimari şeması, zaman çizelgesi, örnek rota görüntüleri, kol başına skor dağılımı, olay türüne göre başarı, gecikme–skor eğrisi, doğruluk–süre–bellek grafiği ve başarısızlık kareleri.
