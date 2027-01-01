# 6 · Modül muadilleri

**Soru:** Seçtiğimiz modül, aynı işi yapan alternatiflerine göre doğruluk, süre ve bellekte nerede?

Muadiller sürüş hattına takılmaz. Aynı kayıtlarda, yalıtılmış olarak ölçülür. Ana mimari değişmez. Ölçütlerin tanımı: [10](10_olcutler.md#105-modül-ölçütleri).

## 6.0 Ortak kurallar

- Her aday aynı sahneleri, aynı çözünürlükteki girdiyi ve aynı etiketi görür.
- Modeller BF16 veya FP16 çalışır, kuantizasyon yoktur. Hazır ağırlık kullanılır, hiçbirine ek eğitim verilmez.
- Süre aynı kartta, tek başına, 20 ısınma çağrısından sonra ölçülür.
- Sahneler 1.920 senaryonun ve saklı haritaların dışından, Town03/04/05/10HD'den gelir. Aynı yol ve oturumdan gelen kareler tek grup sayılır.
- Etiketi CARLA hakemi üretir. Bir modelin çıktısı başka modele etiket olmaz.
- Sonuç, sürüşteki modülü değiştirmek için kullanılmaz. Muadil daha iyi çıkarsa tezde yazılır.

## 6.1 VLM (M03)

| Aday | Neden? | Eski ön ölçüm: kart tepesi, yanıt süresi |
|---|---|---|
| **InternVL tabanlı 2B** | Bugünkü modül | Yeniden ölçülecek |
| Qwen3-VL 2B | Aynı boyutta güncel rakip | 5.187 MiB, yaklaşık 1,2 s |
| Qwen3-VL 4B | Boyut etkisi | Yok |
| Qwen2.5-VL 3B | Yaygın kullanılan referans | 8.293 MiB, yaklaşık 1,3 s |
| SmolVLM2 2,2B | Hafif model | 5.647 MiB, yaklaşık 1,0 s |
| Gemma 4 E2B | Farklı aile | 11.509 MiB, yaklaşık 2,1 s |
| Gemma 4 E4B | Doğruluk tavanı, yalnız çevrimdışı | Yok |
| Cosmos-Reason2 2B | Fiziksel muhakeme, en son | Yok |
| Kural tabanlı etiketleyici | VLM gerçekten gerekli mi? | GPU kullanmaz |

Ön ölçümler yalnız 3 görüntüyle alındı. Süre için yön verir, doğruluk için kanıt değildir. Kural tabanlı etiketleyici radar ve takip verisini de görür. Bu fark tabloda belirtilir.

**Görev:** Her model aynı görüntü için altı alanı doldurur: olay, öndeki aracın durumu, yaya durumu, ışık, niyet ve risk.

**Alt sorular**

1. Park etmiş araç ile kuyrukta bekleyen aracı ayırabiliyor mu?
2. Tehlike varken "yol açık" diyor mu?
3. Yağmur, parlama ve alacakaranlıkta ne kadar bozuluyor?
4. Doğruluk artışı ek süre ve belleğe değiyor mu?

**Örneklem:** Önce 100 sahnelik pilot, hedef 600 sahne. Niyet ve alışılmadık engel etiketleri elle doğrulanır. 50 sahnelik bir kategoride güven aralığı yaklaşık ±14 puandır, bu yüzden üstünlük iddiası toplam sonuç üzerinden kurulur.

## 6.2 Nesne algısı

| Aday | Neden? | Eski ön ölçüm: süre |
|---|---|---|
| **RT-DETR + SSDLite** | Bugünkü modül | Yeniden ölçülecek |
| Yalnız RT-DETR | İkinci algılayıcı ne katıyor? | Yok |
| RT-DETRv2-R18 | Aynı ailenin yeni ve küçük sürümü | 33–35 ms |
| D-FINE, küçük sürüm | Daha ince kutu sınırı | 43–46 ms |
| DETR-R50 | Klasik referans | 56–58 ms |

**Kırılım:** 0–20, 20–35 ve 35–60 m; yaya, bisikletli, araç; gündüz, yağmur, parlama, alacakaranlık; örtülme oranı.

**Alt soru:** Algı farkı kaç metre erken görmeye karşılık geliyor?

## 6.3 Yol üreticileri (M07, M08, Geo)

Yedi kombinasyon: Flow, DiT, Geo, Flow+DiT, Flow+Geo, DiT+Geo, üçü birlikte. İki ayrı tablo verilir:

1. **Doğal havuz:** Her üretici kendi 6 adayını verir, toplam 6, 12 veya 18.
2. **Eşit bütçe:** Her kombinasyon toplam 6 aday verir. Böylece üçlü havuz yalnız sayıca üstün olduğu için kazanmaz.

Kırılım: düz yol, viraj, kavşak, durma, takip. Viraj ayrıca önemlidir, çünkü canlı denemede Flow adayları virajı az döndü ve elendi.

## 6.4 Seçici (M11)

| Aday | Ne gösterir? |
|---|---|
| **M11 (GRU + CVaR-PPO)** | Bugünkü modül |
| Flow'un ilk geçerli adayı | RL seçici olmasaydı? |
| Rastgele geçerli aday | Alt sınır |
| Şerit ortasına en yakın aday | Basit tek kural |
| En çok ilerleyen geçerli aday | Basit tek kural |
| Gerçek geleceği bilen seçim | Üst sınır, sürüşte mümkün değil |

Basit kurallar yalnız kayıt üzerinde referanstır, sürüş hattına girmez.

## 6.5 Dünya modeli ve risk (M26)

| Aday | 32 benzer geçmiş örnekten risk nasıl çıkar? |
|---|---|
| **En kötü %10'un ortalaması** | Bugünkü yöntem |
| CM-01 | Hepsinin ortalaması |
| CM-02 | En yüksek değer |
| CM-03 | Ortalama + standart sapma |
| W1 | Benzerliğe göre ağırlık |
| Sabit hız | Modelsiz fizik referansı |

Eski ölçümde tek sahne denendi ve bütün yöntemler aynı komutu verdi. Yeni test, hareketli aktör bulunan sahnelerle yapılır.

**Alt soru:** Risk yöntemi değişince M11'in seçimi sahnelerin yüzde kaçında değişiyor?

## 6.6 Yanal ve boyuna denetim

Eski tezgâh: 100 adım, sinüs yolu, 40 km/h.

| Yanal aday | Yanal hata RMS | Süre P95 |
|---|---|---|
| **Örneklemeli denetim (bizdeki)** | 0,072 m | 3,9 ms |
| CM-10 Pure Pursuit | 0,066 m | 2,5 ms |
| CM-11 Stanley | 0,041 m | 3,6 ms |
| CM-12 LQR | **0,024 m** | 3,2 ms |

Bu tek yolda üç muadil de bizden iyi izledi. Sonuç gizlenmez, daha geniş testte sınanır:

- **Yollar:** düz, 80 m ve 40 m yarıçaplı viraj, S viraj, şerit değiştirme, durma.
- **Hızlar:** 20, 40, 50 ve 60 km/h. Yanal ivme sınırını aşan hız–viraj çiftleri koşulmaz.
- **Bozulma:** temiz yol, 1 s eski yol, 0,2 m ölçüm gürültüsü.

**Alt soru:** Bizim denetleyicinin araç sınırlarına uyması, eski ve gürültülü yolda avantaja dönüşüyor mu?

Boyuna tarafta MPC ile PID üç işte kıyaslanır: 50 km/h'ye çıkış, duran aracın arkasında durma, dur-kalk takip.

## 6.7 Gecikme duyarlılığı

Planlar bugün 0,8–1,6 s yaşında kullanılıyor. 10 küçük rotada planlara 0,25, 0,5 ve 1,0 s eklenir. Eski planı reddetme sınırları değişmez, bu yüzden uzun gecikmede daha çok duruş beklenir.

**Çıktı:** Gecikme–skor eğrisi. 6.1'deki yavaş ama doğru bir VLM'in veya büyük bir planlayıcının sürüşe olası bedelini gösterir.

## 6.8 Kapsam dışı

| Modül | Neden? |
|---|---|
| SAM 2, Depth Anything V2, Grounding DINO | Muadil ölçümü için ayrı maske ve derinlik etiketi gerekir. Zaman kalırsa |
| M13 güvenlik denetimi, M15 tek yazıcı | Güvenlik bileşeni. Kapatılmaz, yalnız hatalı girdiyle sınanır |
| M29, M32, M33, M34, GTRS, M37 | Canlı hatta bağlı değil |
| W2, W3 | Kurallara uygun hazır ağırlık bulunamadı |

## 6.9 Eski 18 sonuç

[`reports/comparisons`](../reports/comparisons/README.md) altındaki kayıtlar eski sürümden ve çoğu tek sahne veya üç görüntüyle alındı. Tezde sonuç değil, **ön deneme** sayılır. Yukarıdaki sayılar bu kayıtlardandır. Tezdeki tablolar yeni ölçümle doldurulur.

## 6.10 Öncelik sırası

| Sıra | İş | Gerekçe |
|---|---|---|
| 1 | Yol üreticileri ve seçici | Mimarinin ana iddiası |
| 2 | VLM'ler | Tezin VLM sorusu |
| 3 | Gecikme duyarlılığı | İki hızlı mimarinin gerekçesi |
| 4 | Yanal ve boyuna denetim | Ucuz, aleyhimize ön sonuç var |
| 5 | Nesne algısı | Ucuz, etiket hazır olunca |
| 6 | Dünya riski | Aktörlü sahne gerektirir |

Her karşılaştırma üç şey üretir: ham sonuç dosyası, tezdeki tablo ve doğruluk–süre–bellek grafiği.
