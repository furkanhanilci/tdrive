# 20 · Şeride dönüş istisnası ve canlı kırmızı ışık ihlali

1 Ocak 2027 · Sürüş kodu `c8056d5` · **NO-GO sürüyor.**

## Özet

- **Araç kırmızıda geçti.** 1 numaralı kavşakta durma noktasını 22,2 km/h ile aştı, 17–20 m ileride durdu. Nedeni bulundu; düzeltme Rapor 21’de (D-034).
- Kullanıcının onayladığı şeride dönüş istisnası eklendi (D-039). Kayıtlı karelerde çalışıyor, **canlıda ana karelerin hiçbirinde devreye girmedi**. Canlı faydası kanıtlanmadı.

## İstisna

1 m sınırı aynen duruyor. Araç zaten 1 m veya daha dışarıdaysa ve hızı en çok 10 km/h ise, her noktada kaymayı koruyan veya azaltan, 4 s içinde sınırın içine dönen ve içeride kalan plan kabul edilir. Yolu M11 seçer, M13'ün diğer denetimleri sürer, elle yazılmış dönüş yolu yoktur. Aynı ortak tanım (`src/mapfree.py`, `admissible`) ana kararda ve 50 ms'lik izleyicide kullanılır. Araç sınırın içindeyken karar eskisiyle aynıdır (2.000 rastgele plan).

Kayıtlı kareler: Rapor 19'daki 0 numaralı takılmada adaysız kare 10'dan 0'a indi. Yeni kabul edilen 33 adayın 23'ü DiT, 10'u Geo. 2 numaralı virajda fayda yok. Uzun sürüşlerde değişiklik yok.

## Canlı, aynı set

| | Önce (`58780c4`) | Sonra (`c8056d5`) |
|---|---|---|
| Uzun sürüş ortalaması, dört koşu km/h | 13,9 / 13,7 / 22,5 / 20,0 | 10,3 / 21,3 / 23,3 / 19,6 |
| Koridor duruşu, toplam | 12 | 16 |
| MRC adımı, toplam | 229 | 299 |
| Sıcak RTF | 0,501–0,514 | 0,490–0,505 |
| Kavşak 0 / 1 / 2 MRC adımı (kırmızı + yeşil) | 257 / 138 / 515 | 107 / 156 / 763 |

İstisna bu sürüşlerin ana karelerinde devreye girmediği için farklar ona bağlanamaz. Uzun sürüşlerde MRC arttı, nedeni ayrılmadı. Temas 0. Acil fren yalnız kırmızıda geçen sürüşte, 12 adım.

## Kırmızıda geçiş

Lamba ilk adımdan kırmızı tanındı. Kod durma çizgisini lambadan sabit 24 m önde sayıyor. Durma noktasına 4,6 m kala lamba 50,3 m uzakta ölçüldü, yani hedef yaklaşık 20 m ileri kondu. Önceki sürüşlerde araç bu noktaya gelmeden koridor nedeniyle durduğu için ihlal görünmemişti.

**Ek ölçüm:** CARLA'nın durma noktası boyalı çizginin ortanca 7,4 m önündedir. Bu kavşakta çizgi, ön tampondan ölçülünce noktanın 11,6–12,2 m ilerisinde (Rapor 21). Yani araç boyalı çizgiyi de 7–8 m geçti. Rapor 12 ve 13'teki hatalar durma noktasına göredir, boyalı çizgiye göre okunmalıdır.

## Kamera ile durma çizgisi (yalnız ölçüm)

Yeni model olmadan, ön kamerada koridor üzerindeki enine boya arandı. 48 kırmızı yaklaşma (Town03, 04, 05, 10HD), dört ayrı karede aynı yerde görülürse onay. Beş ayar denendi, en az yanlış veren: 35 / 48 onay, çizgiye ortanca 14,4 m kala, 2'si yakındaki okumadan 1,5 m'den fazla farklı. Kalan 13 yaklaşmada çizgi bulunamadı. Ayar bu kayıtlarda seçildi, ayrı doğrulama yoktur.

## Testler ve kanıt

`tests/test_corridor_return.py` önce başarısız görüldü. 255 güncel, 13 karşılaştırma aracı, 351 eski test geçti. Kanıt: `/media/otonom/DATADRIVE1/taudrive_archive/20270101_m`.

## Kırmızı çizgiler

Kapı istisnası kullanıcı onaylıdır. Modül, ağırlık, seçim kuralı ve 1 m sınırı değişmedi. Eğitim yapılmadı.

## Sıradaki iş

1. Kamera çizgisini kırmızı duruşuna bağlamak (D-034): Rapor 21.
2. Keskin virajda koridorun görüş penceresinden çıkması (D-037): Rapor 21.
