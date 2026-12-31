# Karşılaştırma sürüşlerini kapsamı koruyarak hızlandırma

[Ölçüm planı](../../docs/KARSILASTIRMA_METRIKLERI.md) süre optimizasyonundan önce gelir. Bir öneri zorunlu bir ölçümün paydasını, ufkunu veya kanıt türünü değiştiriyorsa aynı sonuç olarak sunulamaz. Kısaltılmış koşu tam rotanın yerini alamaz.

31 Aralık 2026 · Plan ve arşiv analizi · **NO-GO** · Hiçbir kampanya başlatılmadı.

**Proje için zaman kısıtı yok.** Öncelik B seçkisindeki aynı 42 senaryonun 11 kolda, aynı fizik adımı, sensörler, olaylar ve önceden belirlenmiş sürelerle tamamlanmasıdır. Eğitim, devreye alma ve ön güvenlik doğrulaması ayrı işlerdir. 6–8 saat bir mühendislik hedefidir. Bu süre dolunca rotayı bitirme, zor örnekleri çıkarma veya kol sayısını düşürme.

## 1. Hesabın denetlenebilir dayanağı

[Plan](../../v2_6h_core_ids.json) yalnız tasarımdır. [Yürütücü](../../scripts/run_antigravity.py) 35–59'da A/B için altı saatlik bir uygunluk hesabı ve ayrıca 100 adımlık kısa koşu sınırı var. Bu yerel uygunluk hesabındaki NO_GO proje için süre sınırı koymaz. 42 tam rotayı koşabilecek yürütücü henüz doğrulanmadı. Planın adındaki 6h bir başarı kaydı sayılmaz.

| Çalışma | Sürüş | Simülasyon saati | Sıcak duvar saati, RTF 0,534 |
|---|---:|---:|---:|
| B · yalnız tam V4 | 42 | 3,1767 | 5,949 |
| B · V4 ve iki referans | 126 | 9,5300 | 17,846 |
| B · V4 ve sekiz ablasyon | 378 | 28,5900 | 53,539 |
| B · tüm kollar | 462 | 34,9433 | 65,437 |
| A · tüm kollar | 924 | 62,2508 | 116,575 |

Satırlar alternatif hesaplar, toplanmaz. B'de 10 küçük, 10 orta, 10 büyük ve 12 maraton tarifi var. Kol başına 228.720 adım × 0,05 s = 11.436 s. Tamamı 2.515.920 adım. 34,9 ve 65,4 birer yuvarlama. Hesapta yuvarlamayı en sonda yap. 0,534 boş sahnede 100 adımlık tek sıcak ölçümden geliyor. Her kolun aynı hızda, bütün adım bütçesini tükettiği varsayılıyor. Gerçek toplam süre, her rota ve kolda simülasyon saniyesinin kendi sıcak RTF'sine bölünmesiyle bulunan sürelerin, hazırlık, yeniden yükleme, kuyruk boşaltma, kapanış ve tekrar süreleriyle toplamıdır. Eşzamanlı işler için ayrıca ilk başlatmadan son kapanışa geçen süreyi raporla. RTF'lerin aritmetik ortalamasını kullanma.

| Varsayımsal etkin RTF | 0,534 | 0,65 | 0,75 | 1,00 | 1,25 | 1,50 | 2,00 |
|---|---:|---:|---:|---:|---:|---:|---:|
| B · aynı 462 sürüş, saat | 65,44 | 53,76 | 46,59 | 34,94 | 27,95 | 23,30 | 17,47 |

8 saat için etkin RTF ≥4,368 ve 6 saat için ≥5,824 gerekir. Mevcut tahmine göre 8,18× ve 10,91× toplam verim artışı demektir. İki referans sonsuz hızlı olsa dahi diğer dokuz kol aynı kalsa 53,54 saat kalır. Yalnız işçi başlatma maliyetini ortadan kaldırmak, başlangıcı zaten dışlayan 65,44 saati düşürmez. Yeni ölçüm olmadan tasarruf taahhüdü yok.

## 2. Gerçek kayıtta zaman nereye gidiyor?

[Ölçümler ve girdi özeti](review_0d854fd.json) · [Hesap kodu](../../scripts/review_evidence.py). Kaynak sürüş 82d54c4, kod inceleme kesiti 0d854fd. İlk soğuk başlangıcı ve sonraki zaman damgası bulunmayan son adımı ayırınca 98 bitişik aralık kalır. Her aralık bir tick başlangıcından sonraki tick başlangıcına kadar ölçüldü. Sonraki kaydın girdi karesi öncekinin next_frame değeri ile eşleştirildi.

| Ayrık süre | Ortalama ms | P95 ms | Toplam payı |
|---|---:|---:|---:|
| Tick başlangıcından hızlı hat başlangıcına | 1,33 | 1,73 | %1,43 |
| Hızlı hat başlangıcından apply_ts'ye | 11,08 | 14,59 | %11,87 |
| Dünya adımı ve geri okuma sonuna | 2,80 | 3,48 | %3,00 |
| tick_end → sonraki capture_ns, sensör bekleme ve kopyalar | 69,39 | 103,51 | %74,35 |
| Sonraki capture_ns → wall_ns, sağlık ve gözlem tamamlama | 7,17 | 10,92 | %7,68 |
| Arşiv gönderimi ve geçici dizin temizliği | 0,92 | 1,50 | %0,99 |
| Diğer kayıt ve döngü maliyetleri | 0,64 | 0,44 | %0,68 |
| Toplam | 93,33 | 130,86 | %100 |

P95'ler toplanmaz. 100 karenin hızlı hat P95'i 14,645 ms. Buradaki 14,59 farklı örneklem. Ağır modeller arka planda çalışırken geçen süre yukarıdaki aralıklarla örtüşür. Bu tablo GPU çekirdek profili veya sensör başına maliyet vermez. [Gözlem](../../scripts/continuous_smoke.py) satır 65–85'te capture_ns, rig.read **bittikten sonra** alınıyor. [Sensörler](../../scripts/sensors.py) satır 8–32 altı RGB, radar ve hakeme ait ek örnek segmentasyonu için sekiz sırayı bekliyor. Yedinci görüntü sürüş girdisi değil. Zamanın tamamını hakeme, GPU'ya veya kameraya yüklemek için kanıt yok.

**Duyarlılık hesabı.** Yalnız sensör okuma aralığının kısaldığı ve geri kalan her şeyin sabit kaldığı iyimser modelde aşağıdaki sonuçlar çıkar. Bu kez taban 98 aralığın ortalamasıdır. Bu yüzden ilk satır 100 adımın 0,534 tahmininden biraz farklıdır.

| Sensör aralığındaki azalma | ms/adım | Etkin RTF | 462 sürüş için saat | 24 adımda plan teslimine kalan yaklaşık duvar süresi |
|---|---:|---:|---:|---:|
| %0 | 93,33 | 0,536 | 65,23 | 2,240 s |
| %10 | 86,39 | 0,579 | 60,38 | 2,073 s |
| %25 | 75,99 | 0,658 | 53,10 | 1,824 s |
| %50 | 58,64 | 0,853 | 40,98 | 1,407 s |
| %100, salt matematik sınırı | 23,94 | 2,088 | 16,73 | 0,575 s |

Hesapta yeni adım süresi 93,33368 − 69,38924 × azalma oranıdır. Son sütun ortalama aralığın 24 katıdır. Gerçek karar için hareketli 24 adım toplamları ve teslim anları gerekir. Bunlar ölçüm değildir. Üstelik teslimin 24 simülasyon adımı sınırı var. RTF 0,75'te 24 adım yalnız 1,60 duvar saniyesi, 1,00'da 1,20 saniyedir. Kayıtlı sıcak planlar yaklaşık 1,97–2,07 saniyede geldi. Planlayıcıyı hızlandırmadan yalnız dünyayı hızlandırmak reddi artırabilir.

## 3. Önce 462 sürüşü koruyan deneyler

Sıra, beklenen kazanç ve eşdeğerlik riskiyle belirlendi. Aşağıdakiler uygulama önerisidir. Literatürde mekanizmanın gösterilmesi V4'te eşdeğerlik veya belirli bir kazanç kanıtlamaz.

| Öncelik ve müdahale | Bu depodaki uygulama ve sınama | Kazancın sınırı ve ret koşulu |
|---|---|---|
| 1 · Sensör kritik yolunu ölç | Her callback için frame, ilk varış, sıra çıkışı ve kopya bitişini aynı monoton saatle tut. Sekiz akışın en son varışı ve kopya maliyetini ayrı ölç. Önceden ayrılmış tampon ve değişmez kare sahipliği dene. | Sırayla beklenen kuyruk süreleri sensör bazında gerçek gecikme değildir. Eksik, tekrar, yanlış nesil veya sessiz kare atlaması ret. |
| 2 · Hakem ve sürüş verisini yalıt | Hakem akışını bağımsız tüket, kare anahtarıyla kayıpsız birleştir. Sınırlandırılmış kuyrukta taşma denemeyi geçersiz kılar. Aynı piksel, çarpışma, olay ve skor kaydı zorunlu. | Kamerayı kapatma. [CARLA render seçenekleri](https://carla.readthedocs.io/en/0.9.15/adv_rendering_options/) uyarınca no-rendering boş sensör üretir. scripts/world zaten off-screen ve Epic. |
| 3 · Yavaş üreticileri beraber hızlandır | [İşçi](../../scripts/continuous_worker.py) içindeki stream beklemeleri, CPU dönüşleri, sabit şekilli ön işleme ve Flow, takip, dünya modeli bağımlılıklarını [zaman çizelgesinde](https://docs.pytorch.org/tutorials/recipes/recipes/profiler_recipe.html) ayır. Sabit boyutta [CUDA Graphs](https://pytorch.org/blog/accelerating-pytorch-with-cuda-graphs/) ve [sabitlenmiş çift tampon](https://docs.pytorch.org/tutorials/intermediate/pinmem_nonblock.html) kıyasla. | Dinamik token kesme, eski tamponu erken kullanma ve CPU'da hazır olmayan veriyi okuma yasak. M03 ve üretici yaşı, seçim, veto, M15 ve STALE_DROP birlikte doğrulanır. |
| 4 · Kurulum maliyetini azalt | Aynı kol ve haritada değişmez ağırlıkları sıcak tut. Her tekrar için dünyayı senkron ayarla ve yeniden yükle, trafik tohumunu geri kur. GRU, takip, aktör, tampon, hakem ve rastgelelik durumunu sıfırla. Spawn işlemlerini toplulaştır. Kol değişiminde eski işçiyi kapat. | [CARLA deterministik tekrar koşulları](https://carla.readthedocs.io/en/0.9.15/adv_synchrony_timestep/) korunur. Sıcak ve soğuk başlangıç farkı ile rota sırası etkisini dengeli A/B ve B/A ile ölç. |
| 5 · Çakışmayan işi örtüştür | Kontrolün dışında CPU'da özetleme, sıkıştırma ve istatistik yap. Sensör ve kanıt aynı kare kimliğini korusun. [Asenkron arşiv](../../scripts/async_pipeline.py) zaten var. Gerekirse [CARLA çoklu GPU](https://carla.readthedocs.io/en/0.9.15/adv_multigpu/) ile aynı dünyanın render dağıtımını ayrı dene. | Arşiv gönderimi görünen sürenin yaklaşık %1'i. Yalnız onu optimize etmek yeterli olamaz. İki GPU iki bağımsız tam yığın kapasitesi göstermez. İkinci VLM yok. Kuyruk boşaltma ve tüm NVML süreçleri bütçeye dahil. |
| 6 · Güvenli yeniden başlama | Tamamlanan koşuyu yalnız kod, ağırlık, ayar, fizik, senaryo, seed, kol ve çıktı özetleri eşleşirse yeniden kullan. Eksik koşuyu ayrı kimlikle baştan çalıştır. | Mevcut complete.json kontrolü ara adım geri yükleme kanıtı sağlamaz. Kaybolan olay, çift sayım veya bekleme nedeniyle erken bitiş ret. |

**Önemli ayrım.** Asenkron sürücüde işlem hızındaki değişiklik hangi planın hangi karede kullanılacağını değiştirebilir. Aynı girdide üretici çıktısı, işçi teslim karesi, istek, gerçek pedal ve olaylar karşılaştırılır. Ayrışma olursa yeni profil ayrı raporlanır. Değişen araç pozunda tam V4'ün gelecek görüntüsünü başka kola besleme. Görüntü tekrarını yalnız açık çevrim bileşen sınaması olarak say.

### Önceden kaydedilecek kısa A/B protokolü

1. Güvenlik açıkları kapandıktan sonra izinli geliştirme verisinde eşlenik profil oluştur. Aynı sensör, çözünürlük, harita, trafik, 50 ms adımı, model özeti, tek VLM ve fizik ayarları korunur. Her karşılaştırmada tek değişiklik yap. Dört ölçeği ve sıcak/soğuk ayrımını kaydet. Test havuzundan ayar çıkarma.
2. Her rota ve kol için hazırlık, başlangıç, sıcak sürüş, kapanış, yeniden deneme ve GPU bekleme sürelerini ayrı çıkar. Ölçüm yükünü profilsiz kontrolle karşılaştır. Pilot süresini ölçek ve kol başına hesapla. Dayanıklılık verisi yoksa maraton bütçesini belirsiz işaretle.
3. Aynı örneklerde sensör teslimi, Sistem-1 ve Sistem-2 yaşları, STALE_DROP paydası, geçerli plan sayısı, M11 seçim dağılımı, M15 reddi ve görev ölçümlerini raporla. Ortalama adım hızlandı diye süresi geçmiş planı kabul etme. Depo durumunda teslim ve güvenli duruş birlikte onarılmadan hızlandırma kararı verilemez.
4. Kayıp kamera, ikame sürücü, acil frende gecikme, yeni fizik ihlali, OOM, P95 >25 ms, kart başına +64 MiB üstü kalıntı veya saklı veri kullanımı varsa profili bırak. Değişen seçim ya da kapanış davranışını salt hız iyileştirmesi diye yazma.

## 4. İstatistiksel verim, aynı sürüş sayısıyla

- [Ortak rastgele sayılar](https://business.columbia.edu/faculty/research/some-guidelines-and-guarantees-common-random-numbers) ile rota, hava, aktör, sensör ve olay akışlarını ayrı tohumla, kol çağrı sırası karıştırmasın. Aynı dış uyaran altında her sürücü kendi kararını versin. Eşli fark varyansı iki varyans toplamından kovaryansın iki katının çıkarılmasıdır. Pozitif kovaryans kazandırır. CRN tek başına süreyi azaltmaz.
- 42 rotayı yalnız bu sabit kümenin sonucu olarak raporla. Dört ölçeği, iki harita grubunu ve paylaşılan yolları ayrı göster. Bütün 42 sonuç gözlendiğinde bu kümenin ortalaması için vekil gerekmez. [Mevcut kodda](../../scripts/eval_stats.py) tüm π=1 iken düzeltilmiş değer ham ortalamaya eşittir. 42 sabit kimliğin dışındaki 1.878 tarifin olasılığı kendiliğinden pozitif olmaz.
- [Sözde simülasyon](https://arxiv.org/abs/2506.04218) yalnız ucuz vekil adayıdır. Çarpışma, kırmızı, ilerleme, hareketli konfor ve beklemeyi ayrı doğrula. [Duruş yanlılığı](https://arxiv.org/abs/2610.21741) nedeniyle konforu ilerlemeden koparma. Kapalı döngü güvenliği için vekil başarıyı gerçek geçiş sayma.

## 5. Ancak önceden ayrı tasarım kararı verilirse

Örnek azaltımı varsayılan plana dahil değildir. Önce 8–12 bağımsız ve izinli geliştirme rotasında kol bazında sıcak/soğuk RTF, sahne başına süre, vekil ile gerçek eşli farkın korelasyonu ve belirsizliği ölçülsün. Bu küçük pilot yeterli istatistiksel güç kanıtı değildir. Kilitli test ve saklı haritalardan eşik, vekil veya model seçilmez.

- [PPI++](https://arxiv.org/abs/2311.01453) ve [aktif istatistiksel çıkarım](https://arxiv.org/abs/2403.03208) gerekçesiyle yalnız tasarımı değişen ikincil sorularda, maliyeti yüksek gerçek etiketleri ucuz vekil ve gözlenmiş artıklarla birleştirmek mümkündür. Hedef evren, pozitif dahil edilme olasılıkları ve katsayı önceden tanımlanır. Her kol ve tabakada gerçek kapalı doğrulama kalır. Yalnız yüksek sinyalli örnekleri seçerek evren başarısı iddia edilemez.
- Sabit β ile sonlu evren ortalaması için katkı βx + I(y−βx)/π. x tüm rotalarda eşli vekil, y gerçek fark, I seçim göstergesidir. π gerçek tasarım olasılığıysa beklenen katkı y olur. Kayıp sürüş başarısızlık olarak ayrıca izlenir. Oran tahmini Hájek ve otomatik ayarlanmış katsayıya koşulsuz sonlu örnek yansızlığı atfetme. Mevcut araç sabit β, HT, Hájek, ağırlık etkin örneklem büyüklüğü ve harita içinde kesit yeniden örneklemesi yapar. Otomatik PPI++ ayarı, örnekleyici veya grup sıralı sınama sağlamaz.
- [Grup sıralı sınırlarla](https://doi.org/10.1093/biomet/70.3.659) yalnız ön-kayıtlı bilgi zamanlarında ikincil hipotezi durdurmak düşünülebilir. Çoklu karşılaştırma ve paylaşılan V4 kontrolü hesaba katılır. Her ara bakışta sıradan %95 aralıkla karar verme. Durma sonrası tahmini düzeltmeden tam 42 sonucu gibi sunma. Güvenlik ve nadir risk kollarını erken başarılı ilan etme. 42 gözlemde en kötü %10 yalnız yaklaşık dört gözlemdir.
- 60–90 saniyelik pencereler hata bulmaya yarar. Maratonu veya tam rotayı temsil etmez. Ayrı maliyet ve sonuç tablosu gerekir. 6–8 saat tutmazsa gerçek süreyi bildir.

## Yeniden hesaplama

Depo kökünde yalnız tasarım hesabı için aşağıdaki komut kayıt veya simülatör açmaz.

```bash
python3 - <<'PY'
import json
with open('v2_6h_core_ids.json') as f:
    plan = json.load(f)
for key, ids in plan['subsets'].items():
    steps = sum(plan['steps'][i] for i in ids)
    hours = steps * 0.05 * len(plan['arms']) / 3600
    print(key, len(ids), steps, hours, hours / 0.534)
PY
```

Yerel arşiv varsa `source scripts/env` sonrası `CUDA_VISIBLE_DEVICES='' "$PY" scripts/review_evidence.py` zaman ayrımını, planı ve kontrollü CPU sınamalarını birlikte hesaplar. Simülasyon başlatmaz ve M15'e yazmaz.
