# 9 · Sorular, karşılaştırmalar ve hipotezler

Bu belge planın özetidir: **hangi soru, kiminle kıyas, hangi testte, hangi ölçütle.** Ölçütlerin tanımı [10](10_olcutler.md), testlerin ayrıntısı [11](11_testler_ve_senaryolar.md), modül adayları [6](06_modul_muadilleri.md) numaralı belgede.

Durum: **Taslak.** Eşikler ve hipotezler [pilottan](03_pilot_ve_on_kayit.md) sonra, ana koşudan önce sabitlenir.

## Tez önerisinin soruları

| No | Soru | Karşılaştırma | Test | Birincil ölçüt |
|---|---|---|---|---|
| Ö1 | Görüntü ve dil birlikte, yalnız görüntüden daha güvenli ve başarılı mı? | `full` – `no_language`, ayrıca `no_text`, `no_m03` | 30 rota | Başarı oranı |
| Ö2 | Görsel temsil seçimi sürüşü nasıl etkiliyor? | `pixel_only` – `structured_only` – `full` | 30 rota | Rota tamamlama |
| Ö3 | Çeşitli veri ve yinelemeli toplama, tek geçişli öğrenmeden daha kararlı mı? | Dört eğitim kolu | 10 rota × 3 tohum | Sürüş skoru |

Hipotezleri, sınırları ve ek testler (gerekçe, talimat, bozulma): [12](12_tez_onerisi_uyumu.md).

## A · Sistem düzeyi

| No | Soru | Karşılaştırma | Test | Birincil ölçüt |
|---|---|---|---|---|
| S1 | Tam sistem rotayı kural tabanlı sürücülerden daha iyi tamamlıyor mu? | `full` – `rb1`, `full` – `rb2` | Ana küme, 30 rota | Sürüş skoru |
| S2 | Daha güvenli mi? | Aynı | Ana küme | Çarpışma/km |
| S3 | Harita yokken veya yanlışken avantaj sağlıyor mu? | `full` – `rb1` güncel harita – `rb1` eksik harita | Odak kümesi, yol grubu | Sürüş skoru |
| S4 | Arıza, kuyruk, yol çalışması ve ambulansta daha doğru davranıyor mu? | `full` – `rb1` – `rb2` | Odak kümesi, anlam grubu | Olay başarı oranı |
| S5 | Örtülen veya kısa süre kaybolan yol kullanıcılarını daha iyi yönetiyor mu? | Aynı | Odak kümesi, örtülme grubu | Olay başarı oranı |
| S6 | Sensör donması, geç veya bozuk veri karşısında güvenli kalıyor mu? | Aynı | Odak kümesi, hata grubu | Olay başarı oranı |
| S7 | Bu kazancın bedeli ne? | Aynı | Bütün canlı koşular | Ortalama hız, gecikme P95, RTF, tepe GPU belleği |

Birincil sorular Ö1, Ö2, Ö3 ve S1'dir. Holm düzeltmesi bu dört sorunun birincil karşılaştırmalarına birlikte uygulanır. S2–S7 ikincildir.

## B · Mimari düzeyi

| No | Soru | Karşılaştırma | Test | Birincil ölçüt |
|---|---|---|---|---|
| M1 | Her modül sürüşe katkı veriyor mu? | `full` – sekiz [ablasyon kolu](05_ablasyon.md) | Kayıt tekrarı, sonra canlı rota | Sürüş skoru farkı |
| M2 | Üç yol üreticisi birlikte tek üreticiden daha iyi mi? | Flow, DiT, Geo, üç ikili, üçlü | Kayıtlı sahneler | Seçilen yolun ADE'si |
| M3 | Seçici, havuzdaki iyi yolu buluyor mu? | M11 – basit seçim kuralları – en iyi aday | Kayıtlı sahneler | Seçim kaybı |
| M4 | Plan geciktikçe sürüş ne kadar bozuluyor? | Ek gecikme 0 / 0,25 / 0,5 / 1,0 s | 10 küçük rota, canlı | Sürüş skoru eğimi |

## C · Modül muadilleri

| No | Soru | Bizdeki | Muadiller | Birincil ölçüt |
|---|---|---|---|---|
| C1 | Hangi VLM sahneyi en doğru yorumluyor? | InternVL tabanlı 2B | Qwen3-VL 2B/4B, Qwen2.5-VL 3B, SmolVLM2 2,2B, Gemma 4 E2B/E4B, Cosmos-Reason2 2B, kural tabanlı etiketleyici | Makro F1 |
| C2 | Hangi algılayıcı yayayı ve bisikletliyi en az kaçırıyor? | RT-DETR + SSDLite | RT-DETRv2-R18, D-FINE, DETR-R50 | Geri çağırma |
| C3 | Hangi risk hesabı gerçek geleceğe en yakın? | 32 komşu, en kötü %10 | Ortalama, en yüksek, ortalama + sapma, ters mesafe ağırlığı | Brier puanı |
| C4 | Hangi yanal denetleyici yolu en iyi izliyor? | Örneklemeli denetim | Pure Pursuit, Stanley, LQR | Yanal hata RMS |
| C5 | Hangi boyuna denetleyici daha yumuşak ve güvenli duruyor? | MPC | PID | Durma konumu hatası, jerk |

## Hipotezler

Sonuçları görmeden yazılan beklentiler. Yanlış çıkanlar da tezde yer alır.

Önerinin H1–H3 hipotezleri [12](12_tez_onerisi_uyumu.md) numaralı belgede. Karışmaması için aşağıdakiler K ile numaralanır.

| No | Beklenti | Yanlışlanma koşulu |
|---|---|---|
| K1 | `full`, `rb2`'den yüksek sürüş skoru alır | Eşli farkın %95 güven aralığı sıfırı içerir veya altında kalır |
| K2 | `full` ile güncel haritalı `rb1` arasındaki fark küçüktür, `rb1` önde olabilir | `full` açık farkla önde veya geride çıkar |
| K3 | Harita eksikken `rb1`'in kaybı `full`'dan büyüktür | `rb1`'in kaybı `full`'unkinden büyük çıkmaz |
| K4 | `full` açık yolda ve kalkışta kural tabanlı kollardan yavaştır | Hız farkı görülmez |
| K5 | `no_m03` ve `no_m06` sürüşü çok az değiştirir, çünkü bugünkü bağlantı zayıf (D-031) | Skorda belirgin değişim olur |
| K6 | Üçlü havuzun en iyi adayı tek üreticiden iyidir, ama seçici bu kazancın bir kısmını kaybeder | Seçim kaybı sıfıra yakın çıkar |
| K7 | Ek gecikme arttıkça sürüş skoru düşer | Eğim sıfırdan ayırt edilemez |
| K8 | Daha büyük VLM daha doğrudur, ama canlı hatta sığmaz veya daha geç yanıt verir | Küçük model aynı doğrulukta çıkar |
| K9 | LQR yanal hatada bizim denetleyiciden iyidir | Bağımsız yollarda fark kaybolur |

K9 aleyhimize bir beklentidir: 100 adımlık eski tezgâhta üç muadil de bizden düşük hata verdi ([6.6](06_modul_muadilleri.md#66-yanal-ve-boyuna-denetim)).

## Bir iddia ne zaman kurulur?

| Sonuç | Tezde yazılacak ifade |
|---|---|
| Güven aralığı sıfırı dışlıyor, Holm düzeltmesi geçiyor | "Daha iyi" veya "daha kötü" |
| Güven aralığı sıfırı içeriyor | "Fark gösterilemedi" |
| Olay sayısı 10'un altında | Yalnız sayı ve örnek verilir, üstünlük yazılmaz |
| Skor arttı, çarpışma/km de arttı | "Daha iyi" yazılmaz, iki sonuç birlikte verilir |
| Kayıt veya etiket eksik | "Kanıt eksik" |
