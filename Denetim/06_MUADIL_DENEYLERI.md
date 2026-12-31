# 06 | Bağımsız deney dallarını okuma ve adil kıyas

**Yalnız B bölümünde aç.** [Başlangıç](README.md). Aşağıdaki dallar çalışma ağacını değiştirmeden `git show` ile incelenir. Yeni karşılaştırma başlatma. Koşu durumu ve performans beyanları arşivden alınmıştır. Bir ağırlığın mevcut olması yüklenip kullanıldığını göstermez. Ham dosyaya erişemediğinde yalnız özet düzeyinde doğrula.

### Ayrı dallarda muadil denetimi · kısa doğrulama

Ana sürüş kodu değişmedi. Deneyler aynı `4857ebcb13bf14e59f996682c9a11b759c5a10a6` kökünden ayrıldı. Üçer seçenekli dört CM grubu eski W, D ve S planını tamamlar. S2 ile CM-08 aynı adaydır. W2 ve W3 için izinli oturumlara ve 16 bileşenli artığa uyumlu hazır ağırlık bulunamadı. Yeni eğitim yasak olduğundan bu iki kol **koşulamadı**. Başka veriyle eğitilmiş bir ormanı bunların yerine koyma.

18 ayrı dalda yalnız entegrasyon dumanı alındı. Dalları otomatik birleştirme, yeni kampanya, eğitim veya oylama başlatma. Ana 11 kolun sonuçlarına deney kollarını katma. NO-GO ve yedi açık madde korunur. Her satırın `CM.md` dosyasıyla `reports/astra/cm_<son ek>.json` kaydı ilgili daldadır. Örnek olarak CM-05 için `git show exp/cm-05:reports/astra/cm_05.json` kullan. Kimliğin tamamı ve dosya özeti devir kaydındadır. Satırlardaki test sayıları ortak regresyonları tekrar içerir, toplanmaz.

| Kod | Yerel klasör ve GitHub dalı | Sabit kanıt ve yöntem | Deney | Kanıt sınırı | Test |
|---|---|---|---|---|---:|
| CM-01 | `CM-01/` · [exp/cm-01](https://github.com/furkanhanilci/tdrive/tree/exp/cm-01) | [JSON · a76dba3cb4a1](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/reports/astra/cm_01.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/CM.md) | Ortalama | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/a76dba3cb4a108425f2c90e4b95c0935032430a0/tests/test_cm.py) |
| CM-02 | `CM-02/` · [exp/cm-02](https://github.com/furkanhanilci/tdrive/tree/exp/cm-02) | [JSON · c18d74d51324](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/reports/astra/cm_02.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/CM.md) | Maksimum | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/c18d74d513243b1881aaa9488e56f0aee21d7392/tests/test_cm.py) |
| CM-03 | `CM-03/` · [exp/cm-03](https://github.com/furkanhanilci/tdrive/tree/exp/cm-03) | [JSON · 11c1a5c1f584](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/reports/astra/cm_03.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/CM.md) | Ortalama + σ | 3307 · komut eşit | [119](https://github.com/furkanhanilci/tdrive/blob/11c1a5c1f584c6a71138c41c1a788e388904e44c/tests/test_cm.py) |
| CM-04 | `CM-04/` · [exp/cm-04](https://github.com/furkanhanilci/tdrive/tree/exp/cm-04) | [JSON · e58e927f3fb3](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/reports/astra/cm_04.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/CM.md) | Flow | 18 yol, izdüşümlü 60/60 · P95 14.79 ms · sıcak 0.547 · tepe 12.12 km/sa | [119](https://github.com/furkanhanilci/tdrive/blob/e58e927f3fb314961b9a4004676ed6942dae4ece/tests/test_cm.py) |
| CM-05 | `CM-05/` · [exp/cm-05](https://github.com/furkanhanilci/tdrive/tree/exp/cm-05) | [JSON · 64f8d97ce812](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/reports/astra/cm_05.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/CM.md) | DiT | 18 yol, izdüşümlü 60/60 · P95 15.37 ms · sıcak 0.524 · tepe 10.39 km/sa · ham 0/60 | [119](https://github.com/furkanhanilci/tdrive/blob/64f8d97ce812068d06353f17522d4352bbb16457/tests/test_cm.py) |
| CM-06 | `CM-06/` · [exp/cm-06](https://github.com/furkanhanilci/tdrive/tree/exp/cm-06) | [JSON · 5447f2514fed](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/reports/astra/cm_06.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/CM.md) | Frenet beşinci derece | 18 yol, izdüşümlü 60/60 · P95 16.41 ms · sıcak 0.519 · tepe 16.64 km/sa | [119](https://github.com/furkanhanilci/tdrive/blob/5447f2514feddf05f818e0c5c52755c6c4d28a94/tests/test_cm.py) |
| CM-07 | `CM-07/` · [exp/cm-07](https://github.com/furkanhanilci/tdrive/tree/exp/cm-07) | [JSON · bd1b8438deb5](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/reports/astra/cm_07.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/CM.md) | 3B semantik | 3 görüntü · kart 0 tepe 8292.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/bd1b8438deb52e44cdd859dfde7143d016dcf47d/tests/test_cm.py) |
| CM-08 | `CM-08/` · [exp/cm-08](https://github.com/furkanhanilci/tdrive/tree/exp/cm-08) | [JSON · 9b775ffe3594](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/reports/astra/cm_08.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/CM.md) | 2,2B semantik · S2 | 3 görüntü · kart 0 tepe 5646.50 MiB | [119](https://github.com/furkanhanilci/tdrive/blob/9b775ffe35940f88308f410f6acbddea76af15b4/tests/test_cm.py) |
| CM-09 | `CM-09/` · [exp/cm-09](https://github.com/furkanhanilci/tdrive/tree/exp/cm-09) | [JSON · 7305a85c9dcd](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/reports/astra/cm_09.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/CM.md) | Kural etiketi | 3307 · olasılık yok | [118](https://github.com/furkanhanilci/tdrive/blob/7305a85c9dcdf5087a4092d1d321bede923145a1/tests/test_cm.py) |
| CM-10 | `CM-10/` · [exp/cm-10](https://github.com/furkanhanilci/tdrive/tree/exp/cm-10) | [JSON · dfaaf4e3e80c](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/reports/astra/cm_10.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/CM.md) | Ön bakış | Tezgâh 100/100 · RMS 0.0665 m | [118](https://github.com/furkanhanilci/tdrive/blob/dfaaf4e3e80c08bbf028f43f4e9c1ecf65d7c67d/tests/test_cm.py) |
| CM-11 | `CM-11/` · [exp/cm-11](https://github.com/furkanhanilci/tdrive/tree/exp/cm-11) | [JSON · 8ff23f1b67aa](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/reports/astra/cm_11.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/CM.md) | Ön aks takibi | Tezgâh 100/100 · RMS 0.0412 m | [118](https://github.com/furkanhanilci/tdrive/blob/8ff23f1b67aa1dc9eb743f3a2ecc2eefb215556f/tests/test_cm.py) |
| CM-12 | `CM-12/` · [exp/cm-12](https://github.com/furkanhanilci/tdrive/tree/exp/cm-12) | [JSON · e98efa943a94](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/reports/astra/cm_12.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/CM.md) | LQR | Tezgâh 100/100 · RMS 0.0239 m | [118](https://github.com/furkanhanilci/tdrive/blob/e98efa943a94cdb105c2d31dbb4a56a4f77ab29a/tests/test_cm.py) |
| W1 | `CM-W1/` · [exp/cm-w1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-w1) | [JSON · 8bb369b5cebb](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/reports/astra/cm_w1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/CM.md) | Ters mesafe | 3307 · komut eşit | [118](https://github.com/furkanhanilci/tdrive/blob/8bb369b5cebbae808dccc88f61661775d4e03d46/tests/test_cm.py) |
| D1 | `CM-D1/` · [exp/cm-d1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d1) | [JSON · baf4923f81c8](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/reports/astra/cm_d1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/CM.md) | Algı 1 | 3 görüntü · kart 0 tepe 1088.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/baf4923f81c8f53c1513466f967ee176011aca85/tests/test_cm.py) |
| D2 | `CM-D2/` · [exp/cm-d2](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d2) | [JSON · 51b878f49d45](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/reports/astra/cm_d2.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/CM.md) | Algı 2 | 3 görüntü · kart 0 tepe 1052.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/51b878f49d4551c50d8269fb5072d6f8391dd444/tests/test_cm.py) |
| D3 | `CM-D3/` · [exp/cm-d3](https://github.com/furkanhanilci/tdrive/tree/exp/cm-d3) | [JSON · eaad96780324](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/reports/astra/cm_d3.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/CM.md) | Algı 3 | 3 görüntü · kart 0 tepe 1252.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/eaad96780324cfefe153c0d6e1670a73d3768a99/tests/test_cm.py) |
| S1 | `CM-S1/` · [exp/cm-s1](https://github.com/furkanhanilci/tdrive/tree/exp/cm-s1) | [JSON · dfc3682ccf60](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/reports/astra/cm_s1.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/CM.md) | 2B semantik | 3 görüntü · kart 0 tepe 5186.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/dfc3682ccf60c7a16a162e1922b4768f92e7ce08/tests/test_cm.py) |
| S3 | `CM-S3/` · [exp/cm-s3](https://github.com/furkanhanilci/tdrive/tree/exp/cm-s3) | [JSON · 927bf89ce477](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/reports/astra/cm_s3.json) · [CM.md](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/CM.md) | E2B semantik | 3 görüntü · kart 0 tepe 11508.50 MiB | [118](https://github.com/furkanhanilci/tdrive/blob/927bf89ce477d89ec9b775c3566aa8c6763632cf/tests/test_cm.py) |

#### Ne ölçüldü ve nerede durulmalı?

- **CM-01–03 · R-03, R-06, R-10.** Her aktör ve aday için 32 komşunun her birinde sekiz zamanda örtüşme oranı alınır. Ortalama, maksimum ve μ + σ (β=1, nüfus sapması) ile en kötü %10 ortalamasını aynı örneklerde hesapla. 3 tam ve dördüncüden 0,2 örnek gerekir. Aktörler arası en yüksek maliyet kullanılır. Özellik 2 için ortak 1,5 ölçeği var. M26 veto maskesi değişmez. Özgün seçiciyi ayrı tut. Bu deney aynı öğrenilmiş politikaya farklı çıkarım girdisi verir, eğitim hedefini sınamaz. Üç aktörlü durağan kayıtta 18 yolun maliyeti eşitti. Yapay kesişmede en büyük mutlak skor farkları sırasıyla 0,089844 / 0,046875 / 0,040055. Aynı minimumu paylaşan yolların sırası karar üstünlüğü sayılmaz.
- **CM-04–06 · R-05, R-06, R-07, R-08.** Tek kaynak ve aynı seçiciyle M26, BEV, M11, artık, veto ve M15 zincirini kontrol et. 6 adaylık doğal sayı ve 18 adaylık eşit sayı ayrı tablolardır. Ham CM-05 başlangıcında altı yolun tümü geri adım attı. En kötü boyuna adım −1,183 m. Ret kaydı korunur. `CM_PROJECT=1` ileri artımların negatif olmamasını en küçük karelerle sağlar, duruşta yanal konumu korur ve yönü tekrar hesaplar. Kendi başına bir müdahaledir. Üç dalın 18 aday deneyinde açık tutuldu. 60 adımda en büyük yol noktası kayması Flow için 0,053 m, DiT için 1,171 m, polinom için 0,00014 m oldu. Sonuncuda duruşta üç sıfır hızlı çözüm çakıştığından 18 yuvanın ilk üç anahtar karede 16, son karede 18 farklı yolu vardı. Aynı bütçe aynı çeşitlilik anlamına gelmez. Ham DiT başarısı diye yazma. 12 karelik denemeler tamamen durgundu. 60 karede yalnız hareket başlangıcı gözlendi. Sabit kesitteki tepe hızı, dinamik güvenliği ve 250–300 adım seyir hedefini kanıtlamaz. Tamamlanma dosyasındaki NO_GO soğuk süre hesabını da koru. Ortak yükleyicideki sözcük ayrıştırma ve video/görüntü sınıf uyarılarını incele.
- **CM-07–09 · R-02, R-04, R-05, R-08.** 3307, 3194 ve 3889 görüntülerinde CM-07, CM-08, S1 ve S3 altı alan üretti. CM-08 için tek örneğin yassı veya parçalı görsel token sayısı birebir eşlenir. S3 doğrudan dikkat yoluyla çalıştı. 3307 üzerinde aynı örtü ve beş ufuk ile M06 tabanı CONFLICT/1,000, CM-07 VERIFIED/0,228, diğer üçü CONFLICT/1,000. Yanlış güven azalması ihtimalini bağımsız incele. CM-09 yalnız 3307 için hizalı iz, radar ve ön kamera kullandı. Bu farklı girdili deterministik referans ana hatta bağlanamaz, ondan M06 olasılığı türetilmez. İlk alan seçim süresini ilk token süresi gibi sunma. M08 gövde değişimi yapılmadı.
- **CM-10–12 · R-07, R-09, R-11.** Yanal denetim yuvası M14 düzeyindedir. M15 tek yazıcıdır. Aynı sinüs izi, 40 km/sa hedef, aynı boyuna denetim ve Ackermann geri okumasıyla her kolda 100 komut izlendi. Referans RMS 0,0716 m. İlk CM-12 koşusunda çözücü içe aktarımı yetki süresini tüketti. Hazır sinyalinden önceye alındı ve dört koşu tekrarlandı. Süre sınırı uzatılmadı. Algı ve dinamik fren bu tezgâhta sınanmaz.
- **W1, D1–D3, S1–S3 · R-01–06 ve R-11.** W1'de durağan örnekte risk farkı sıfır. D kollarında üç aynı görüntü için özgün piksel koordinatlarındaki kutular saklandı. D3 yalnız dört sabit normalizasyon eğitim sayacını dışarıda bıraktı. Bunlar bağımsız etiket veya gerçek güzergâh başarısı sağlamaz. D ve S için tepe bellek kart genelindeki örneklenmiş değerdir. Ayrılmış ve kullanılan tensörler dal kaydında ayrıca yer alır.

## Deney sözleşmelerinin inceleme ölçütleri

Bu bölümde tanımlanan dönüşüm ve deneyleri yalnız kaynak ve geçmiş kayıt üzerinden değerlendir. Yeni bir görüntü işleme, ajan, eğitim veya sürüş işi başlatma. 18 dal, çalıştırılamayan iki aday ve CM-08'in ikinci etiketi olan S2 için toplam 21 kayıt vardır. S2'yi bağımsız tekrar sayma.

```bash
"$PY" - <<'PY'
import csv
from pathlib import Path
path=Path("reports/pre_antigravity/checks/branch_map.csv")
with path.open(encoding="utf-8-sig",newline="") as f:
    reader=csv.reader(f)
    header=next(reader)
    rows=list(reader)
print(len(rows),len(header))
assert len(rows)==61 and all(len(r)==len(header) for r in rows)
PY
```

#### W · M26 → M11 karar etkisi · R-03, R-05, R-06, R-10

`scripts/world_memory.py::examples` her örnekte [x,y,vx,vy,kırılgan aktör bayrağı,ego hızı,ego x₂,ego y₂] ile sekiz yarım saniyelik (Δx,Δy) artık üretir. Eksenler ileri ve sağ, konum metre, hız m/s. `src/future_world.py::Response` ölçekli sekiz boyutlu sorgu için eşit ağırlıklı 32 yakın iz kullanır. W1 aynı 32 komşuya ters mesafe ağırlığı verir. Tam eşleşme varsa yalnız eşleşen örnekler eşit pay alır. W2 rastgele bölünmeli ağaç ve W3 yeniden örneklemeli orman aynı hedef için eğitilmiş kontrol noktası gerektirir. Bu ikisi için hazır varlık bulunmadı. Eski eğitim betiğini çalıştırma, kazancı 0,5 değerinde koru.

**İki ayrı sınav.** Kayıtlı ego hareketi ile koşullu tahmin sınavında birincil ölçüt aktör başına sekiz zamanın ortalama konum hatası (ADE, düşük iyi). Son konum hatası, p95 hata ve aktör sınıfı eşlik eder. Kayıttaki gerçekleşmiş ego konumu yalnız bu çevrimdışı tanımın parçasıdır. Karar tekrarında gelecek gerçek ego pozu yasak. Her adayın kendi dördüncü noktası kullanılır. Eşlenmiş 6 Flow + 6 DiT + 6 Geo yolu, aynı izler ve sabit GRU başlangıcı gerekir. Bu kayıtlar yoksa karar etkisi ölçülemedi yaz. Seçilmemiş karşı-olgusal yolda gerçek çarpışma olmuş gibi etiket üretme.

`src/future_world.py::validate_response` sözleşmesi sonlu [18,8] risk ve [0,1] aralığıdır. `src/astra_policy.py::select` içinde ilk dört ufuk özellik 2'yi değiştirir, sekiz ufuktan herhangi biri ≥0,5 ise aday maskelenir. Aile ve yerel aday kimliğini koruyarak özellik değişimini, veto sayısını, M11 ilk/son seçimini ve uygulanabilir olduğunda |Δu| değerini ayrı ölç. BEV desteğini ve aday sırasını sabitle. Tek ailede yığılmayı kaynak kotasıyla giderme. Aktörsüz tümü sıfır risk kareleri ayrı negatif kontroldür.

#### D · Ana 2B algılayıcı · R-01, R-02, R-09

`scripts/astra_bench.py` içindeki ana tespit çağrısının ilgili deney dalında nasıl değiştiğini izle. Ön BGRA görüntüyü bir kez RGB'ye çevir. Her adayın kendi görüntü işleyicisini ve son işlemcisini kullan. `[x1,y1,x2,y2,sınıf,skor]` kutularını 384×216 düzlemine geri taşı. Kişi, bisiklet, otomobil, motosiklet, otobüs, kamyon kimliklerini sırasıyla 1,2,3,4,6,8 olarak **etiket adından** eşle. `src/evidence.py` içindeki yardımcı tespit, ilk altı maske ve 2,5 ölçekleme değişmez. Kare önbelleğini her kol için ayır. Aksi halde önceki koldan gelen kutular yeni sonuç gibi okunabilir.

Ana tespitte birincil ölçüt sabit 0,30 skor eşiğinde ve IoU ≥0,50 ile birebir eşleştirilmiş yaya ve bisikletli geri çağırma oranıdır. Yanlış pozitif/kare, sınıf başına kesinlik, kısmi örtülme, küçük nesne ve yardımcı birleşim sonrası farkı ayrıca göster. Gerçek 2B etiket ve görünürlük bilgisi yoksa puan üretme. Aynı görüntüler üzerinde birbirinin tahminini gerçek etiket olarak kullanma.

#### S · M03 → M06 · R-04, R-05, R-08

`scripts/astra_intern.py` ortak gövdeden M03 için ön görüntüyü, M08 için üç görüntünün bağlamını çıkarır. S1–S3 yalnız kaydedilmiş ön görüntüde, seri ve ayrı süreçlerde karşılaştırılır. Yerel mesaj biçimi ve görüntü işleyici modele özgüdür. Semantik soru, seçenekler ve üretim kuralı sabittir. `src/intent_json.py` sırasıyla `event, lead, pedestrian, signal, intent, risk` alanlarını denetler. Her adayda seçeneklerin ilk token çakışmasını kontrol et. Çakışmada tüm seçenek dizisini puanlayan eşdeğer yöntem bütün kollara uygulanmadan olasılık kıyası yapma.

Birincil ölçüt olay sınıflarının makro F1 değeridir. Altı alanın tam doğruluğunu, geçersiz JSON oranını, tehlikede yanlış açık/düşük risk oranını, TTFT ve tam yanıtı yan yana yaz. Hatalı yanıtlar paydada kalır. M06 için yalnız geçerli altı olay olasılığı ve aynı M05, örtü ve iz girdileri varsa çatışma değişimini ölç. Metinden sahte dağılım üretme. Özgün M08 bağlamını taklit etme, ikinci VLM yükleme. M03'e ait birincilik kapalı çevrim üstünlüğü değildir.

#### Kör katalog ve ölçüm sınırı

| Kod | Kaynak | Katalog revizyonu | İki bayt/parametre (MiB) | Deney sorusu |
|---|---|---|---:|---|
| D1 | [2407.17140](https://arxiv.org/abs/2407.17140) | `5650961749fa93567c0d46fc7f43ea4f9e914107` | 38.55 | 18 katmanlı v2 omurga. Mevcut sınıf ve kutu arayüzüne en yakın aday. |
| D2 | [2410.13842](https://arxiv.org/abs/2410.13842) | `f79e65b5fbb33ceb9d3ebba042955d7410c608f8` | 19.74 | Küçük COCO sürümü. İnce kutu sınırları ile işlem maliyetini karşılaştır. |
| D3 | [2005.12872](https://arxiv.org/abs/2005.12872) | `1d5f47bd3bdd2c4bbfa585418ffe6da5028b4c0b` | 79.40 | 50 katmanlı klasik kodlayıcı. Daha büyük gövdenin küçük nesneye katkısını ölç. |
| S1 | [2511.21631](https://arxiv.org/abs/2511.21631) | `89644892e4d85e24eaac8bacfd4f463576704203` | 4057.95 | 2B talimat sürümü. Örtülme ve park ile kuyruk ayrımı için ilk aday. |
| S2 | [2504.05299](https://arxiv.org/abs/2504.05299) | `be92141c8d0ceb98596a923c308ac2bbb4a7c466` | 4285.40 | 2,2B talimat sürümü. Tek ön karede doğruluk ve TTFT dengesini ölç. |
| S3 | [2607.02770](https://arxiv.org/abs/2607.02770) | `4adf15748de9e1a0097b6274cee9c15836c41c37` | 9771.69 | E2B talimat sürümü. Etkin parametre sayısıyla bellek hesabı yapma. Gömme tabloları dahil. |

Tablodaki iki baytlık hesap yalnız parametre muhasebesidir. Ölçülen bellek değerleri yukarıda ve ilgili deney dalının JSON kaydında bulunur. Her denemede tek model yüklüydü. Ayrı denemelerde ölçülen tepeleri eşzamanlı yük kanıtı sayma.

#### İkinci aşamaya geçiş önerisi

Önce çevrimdışı kıyas tamamlanır. Başarı ölçütünde tabanı geçen, güvenlik karşı ölçütlerini kötüleştirmeyen ve aynı oturum çıkarıldığında kazancı tek bir günlüğe bağlı kalmayan adaylardan her başlıkta en fazla biri kısa A/B sürüş önerisine alınır. Aday yoksa ilgili başlıkta taban korunur. M03 için M08 görsel bağlamı tek gövdeden aynı sözleşmeyle üretilemiyorsa sonuç semantik düzeyde kalır. Köprü eğitimini bu plana ekleme.

Olası A/B doğrulaması ayrı bir yürütme kararı gerektirir. İzinli geliştirme sahnesinde yalnız o bileşen değişir. Aynı başlangıç, seyrek navigasyon, aktör zamanlaması, araç ve acil fren kullanılır. M26 için gerçek kesişen aktör, tespit için örtüden çıkan yaya, M03 için aynı geometride park ile trafik kuyruğu ayrımı seçilir. Kısa duman koşusu sadece bağlantı ve kaynak maliyetini gösterir. Tezde üstünlük veya R1–R7 kapanışı sağlamaz.

## Bağımsız muadil denetimi · CM-01–12, W, D ve S

Dal ve iş istasyonu klasörünü yukarıdaki deney tablosundan eşleştir. `$TROOT/CM-05/` içindeki `reports/astra/cm_05.json` kaydının `artifacts` alanı örneğin `$CM/single-05/` altındaki ham reddi ve `$CM/moving-05/` altındaki izdüşümlü denemeyi ayrı tutar. Tablodaki JSON bağlantısı kanıtın kaydedildiği commit’i gösterir. Koşu kodunu doğrularken varsa `runs[].key.commit` kullan. Çalıştırma kimliği yoksa dalın son commit’ini koşu kimliği gibi sunma.


**Yeni görev sınırı.** Deney tabloları aynı başlangıçtan çıkan bağımsız sürümleri gösterir. Başlık başına yeni sonuçları kendi raporunda ‘aynı girdi’, ‘kontrol tezgâhı’ veya ‘kapalı kısa kesit’ olarak etiketle. İlgili rol için dosya ve komut çıktısı olmadan geçti işareti koyma. Kör aşamada başka elemanın rapor ve commit açıklamalarını açma. Aşağıdaki komutlar yalnız kaynak ve ölçüm verisi okur. İnceleme sırasında dal değiştirme.

```bash
git merge-base 4857ebc exp/cm-05
git diff --name-only 4857ebc exp/cm-05 -- src scripts tests
git show exp/cm-05:reports/astra/cm_05.json
git show exp/cm-07:scripts/cm_ground.py
git show exp/cm-12:scripts/cm_fixture.py
```

1. R-12 her dalın tam kimliğini devir kaydıyla, `git show <dal>:<dosya> | sha256sum` özetini beklenen değerle karşılaştırır. Dondurulmuş kök ve manifest korunmalı. `artifacts` anahtarlarını çalışma ağacı dışındaki `Astra-Results/cm-4857ebc/` altında yeniden özetle. Erişilemeyen veriyi eksik işaretle. Geçmişte eksik çalışma ağacı dosyaları testleri düşürdü. Tam içerikle son testi ve dosya bütünlüğünü doğrula.
2. R-03 ve R-06, `scripts/cm_risk.py`, `scripts/policy_replay.py` ile `src/astra_policy.py` üzerinde aile/indeks permütasyonunu takip eder. `scripts/cm_weight.py` için eşleşme sayısı sıfır ve birden çok tam eşleşme durumlarını ayır. Sabit M26 veto maskesi, GRU başlangıcı, aktörler, hız ve yol hash değerlerini karşılaştır. Sentetik puan farklılığını gerçek müdahale diye yazma.
3. R-05, R-07 ve R-10, `src/cm_layout.py`, `src/cm_projection.py`, `scripts/continuous_policy.py`, `scripts/run_antigravity.py` ile CM-06 içindeki `src/cm_frenet.py` yollarını inceler. Ham yolları, ilk iki nokta arasındaki işareti, tekil yol sayısını, konum değişimi tepesini, M11 kaynağını ve sıralı M15 onayını takip et. Projeksiyonun yolu ne kadar değiştirdiğini ve dur-kalkta aile kimliğini kontrol et. Ham ret gizlenirse P0.
4. R-01, R-02 ve R-09, `scripts/cm_detect.py` içinde kanal sırası, BF16 parametreler, kutu ekseni, eşik ve eğitim sayaçlarını kontrol eder. R-04 ve R-08, `scripts/cm_semantic.py`, `scripts/cm_monitor.py`, `scripts/cm_ground.py` içinde görsel token sayısı, gerçek seçenek olasılığı, sahne özeti ve nesil kimliğiyle M06'ya kadar iz sürer. CM-09 için yalnız ilk dosya geçerli. Kimlik karışması, ikinci aktif ağır model veya sahte olasılık P0.
5. R-07 ve R-11, `scripts/cm_lateral.py` ve `scripts/cm_fixture.py` üzerinde ortak referansla aracın durumunu, kontrol başlangıç zamanını, takip hatası birimini, yazıcı sırasını ve geri okumayı eşleştirir. Kasıtlı farklı hız veya farklı VCU P0. Yalnız tezgâh verisinden toplam sürüş kazancı çıkarılması P1.

6. R-11 aynı ortak kare ve bağımsız etiket olmadan sıralama yapmaz. R-12 eğitim, kampanya, gizli ikinci model ve otomatik terfi bulunmadığını kontrol eder. Eski 61 satırlık arşiv ve toplam 11 ana kol ayrı tutulur.

**Gelecekteki etiketli kıyas.** Geliştirme günlüklerinden en fazla 7 × 12 ortak ön kare üzerinde, eşli kimlik ve içerik denetiminden sonra değerlendirme yapılabilir. Doğrulama örneklerini ayar için kullanma. Her yanlış, eksik veya ayrıştırılamayan çıktı paydada kalır. Oturum seviyesinde eşlenmiş farkları ve belirsizliği yaz. Yeni eğitim, günlük değişimi veya tüm kampanyayı başlatma yetkisi verilmedi.

Raporu `$O/B/02_karsilastirma.md` içinde aşağıdaki alanlarla tut. Ölçüm yapılmadıysa gözlem yerine `PLANLANDI` veya `KOŞULAMADI` ve gerekçe yaz.

| Modül / kod | Revizyon ve veri özeti | Oturum / örnek / eksik | Ana metrik, taban, Δ, aralık | Güvenlik karşı ölçütü | Sıcak P95 / soğuk yük | Tepe / kalıntı MiB | Kayıt ve karar |
|---|---|---|---|---|---|---|---|
| CM, W, D veya S | … | … | … | … | … | … | … |
