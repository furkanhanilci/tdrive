# 6 · Modül muadilleri

**Soru:** Seçtiğimiz modül, aynı işi yapan alternatiflerine göre doğruluk, süre ve bellekte nerede?

Muadiller sürüş hattına takılmaz. Aynı kayıtlar üzerinde, yalıtılmış olarak ölçülür. Ana mimari değişmez.

## 6.1 Yol üreticileri

Yedi kombinasyon: Flow, DiT, Geo, üç ikili ve üçlü.

- Ölçüler: şeritte kalan aday oranı, minADE ve minFDE, en iyi adayın hatası, M11'in gerçekte seçtiği adayın hatası, çeşitlilik, süre.
- Eşit aday bütçesi ve doğal 6+6+6 havuzu ayrı verilir.

## 6.2 VLM'ler

| Aday | Not |
|---|---|
| Bugünkü InternVL 2B | Referans |
| Qwen3-VL 2B ve 4B | |
| Gemma 4 E2B ve E4B | E2B için eski ölçüm var |
| Cosmos-Reason2 2B | En son |

- Aynı sahneler, aynı soru şeması, BF16, kuantizasyon yok.
- Ölçüler: alan başına makro F1, tehlikede yanlış "yol açık" oranı, bozuk yanıt oranı, ilk sözcük ve tam yanıt süresi, tepe bellek.
- Etiketler CARLA hakeminden gelir. Niyet ve alışılmadık engel elle doğrulanır.
- Önce 100 sahnelik pilot. Hedef 600 sahne. Kategori başına 50 sahnede güven aralığı yaklaşık ±14 puan olduğundan kategori bazında üstünlük iddiası çoğu zaman kurulamaz.

## 6.3 Diğer modüller

| Modül | Karşılaştırma | Ölçü |
|---|---|---|
| Nesne algısı | Bugünkü algı ile CM-D1, D2, D3 | AP, 35 m içinde kaçırılan yaya ve bisikletli |
| Dünya riski | M26 ile CM-01, 02, 03, W1 | Gerçek geleceğe göre hata, seçim değişimi |
| Anlam modülü | CM-07, 08, 09, S1, S3 | Alan doğruluğu, karar etkisi |
| Takip ve kontrol | CM-10 (pure pursuit), 11 (ön aks takibi), 12 (LQR) | Yanal hata, jerk, süre |

## 6.4 Eski 18 sonuç

[`reports/comparisons`](../reports/comparisons/README.md) altındaki sonuçlar eski sürümden. Her biri için üç soru sorulur:

1. Girdiler ve sürüm bugünkü sistemle aynı mı?
2. Karşılaştırma adil mi: aynı örnek sayısı, aynı bütçe?
3. Ham kayıt duruyor mu?

Üçüne de evet denenler tabloya girer. Diğerleri yeniden ölçülür veya tarihsel not olur.

## 6.5 Gecikme duyarlılığı

Planlar 0,8–1,6 s yaşında kullanılıyor. Aynı rotalarda ek gecikmeyle sürüş skorunun nasıl değiştiği ölçülür. Büyük modelleri canlı sürüşe koymanın bedelini gösterdiği için önceliği yüksek.
