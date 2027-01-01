# 12 · Tez önerisiyle uyum

> **Güncel koşu sayıları [13 · Süre optimizasyonu](13_sure_optimizasyonu.md) belgesindedir.** Ö1 ve Ö2 canlı testleri 42 yerine 30 rotadadır.

Onaya sunulan tez önerisi: **Görsel-Dil-Eylem (VLA) Tabanlı Çok Modlu Otonom Sürüş Çerçevesinin Tasarımı.** Bu belge öneride söz verilen her maddeyi planla eşler ve eksik kalanlar için yeni iş tanımlar. Mevcut plan daralmaz, bu işler ona eklenir.

Önerinin soruları burada **Ö1–Ö3** diye anılır. [Belge 9](09_sorular_ve_hipotezler.md)'daki S1–S7 bizim eklediğimiz sorulardır.

## 12.1 Maddeler

| Öneride geçen | Bugünkü durum | Plandaki yeri |
|---|---|---|
| CARLA'da kapalı çevrim sürüş | Var | Adım 2–4 |
| Görüntü ve dilin ortak temsili | Var. Flow ve DiT görüntü, geçmiş ve sürüş komutunu birlikte işler | Bölüm 3 |
| Kısa ufuklu yol noktaları, yalın takip (PID/MPC) | Var | Bölüm 3, [6.6](06_modul_muadilleri.md#66-yanal-ve-boyuna-denetim) |
| PPO ile hafif RL seçici | Var (M11) | [6.4](06_modul_muadilleri.md#64-seçici-m11) |
| Kural tabanlı güvenlik kafesi | Var (M13, BRK, MRC) | Bölüm 3 |
| Başarı, ihlal, çarpışma, hız, ivme, konfor | Planlı | [10](10_olcutler.md) |
| Farklı kasaba, hava ve ışık | Planlı. 20 saklı aday, 22 görülmüş bölge | [4](04_ana_karsilastirma.md) |
| **Ö1: dil katkısı** | **Eksikti** | 12.2 |
| **Ö2: görsel temsil seçenekleri** | **Dolaylıydı** | 12.3 |
| **Ö3: veri çeşitliliği ve yinelemeli toplama** | **Eksikti** | 12.4 |
| **Doğal dil gerekçeleri ve kullanıcı çalışması** | **Eksikti** | 12.5 |
| **Talimatı farklı sözlerle verme testi** | **Eksikti** | 12.6 |
| **Gece ve hareket bulanıklığı** | **Eksikti.** Senaryolarda yağmur, parlama ve alacakaranlık var | 12.7 |
| **Açık ve kapalı çevrimin birlikte verilmesi, açık veri kümesi** | **Kısmen** | 12.8 |
| **Ağırlık, talimat sözlüğü, veri sürümü ve bağımlılıkların yayımı** | **Kısmen** | 12.9 |

## 12.2 Ö1 · Dil gerçekten katkı veriyor mu?

**Öneri hipotezi (H1):** Görüntü + dil, dil içermeyen yaklaşıma göre başarıyı artırır, çarpışma ve ihlali azaltır.

Dil sisteme iki yerden girer: planlayıcılara verilen **komut metni** ve VLM'in ürettiği **sahne yorumu** (M03). İkisi ayrı ayrı ve birlikte çıkarılır:

| | Sahne yorumu var | Sahne yorumu yok |
|---|---|---|
| **Komut metni var** | `full` | `no_m03` |
| **Komut metni yok** | `no_text` | `no_language` |

- Yön bilgisi sayısal olarak bütün kollarda kalır. Böylece fark "yolu bilmemekten" değil dilden gelir.
- 42 rota. Birincil ölçüt: `full` – `no_language` başarı oranı. İkincil: sürüş skoru, çarpışma/km, ihlal/km ve iki etkinin etkileşimi.
- Uygulamadan önce Flow ve DiT'te metin ile sayısal komutun gerçekten ayrılabildiği doğrulanır. Ayrılamıyorsa kol buna göre yeniden tanımlanır ve yazılır.

**Dış referans:** Dil kullanmayan öğrenilmiş bir sürücü (TCP, UniAD veya VAD) ve dil kullanan SimLingo. SimLingo'nun kodu diskte. Ağırlığın ve sensör düzeninin uyumu önce kısa denemeyle sınanır. Uyuşmazsa bu satır "koşulamadı" diye raporlanır.

**Sınır:** Dille eğitilmiş bir modelden metni çıkarmak, baştan dilsiz eğitilmiş modelle aynı şey değildir. Tezde böyle yazılır. Sahne yorumunun karara etkisi bugün zayıf (D-031), bu yüzden H1 doğrulanmayabilir.

## 12.3 Ö2 · Hangi görsel temsil daha iyi?

**Öneri hipotezi (H2):** Yapılandırılmış veya özetleyici temsiller, doğrudan piksel temsiline göre kararlılığı ve tamamlama oranını artırır.

| Kol | Seçim hangi bilgiyle yapılır? |
|---|---|
| `pixel_only` | Flow ve DiT adayları. BEV ve dünya modeli girdisi yok |
| `structured_only` | Geo adayları, nesne izleri, BEV ve dünya modeli. Görüntüden doğrudan plan yok |
| `full` | İkisi birlikte |

- Güvenlik denetimi, takip ve araç arayüzü üç kolda aynıdır.
- 42 rota. Birincil ölçüt: rota tamamlama. Kararlılık: jerk P95, seçim değişme sıklığı ve aynı rotanın tekrarları arasındaki oynama.
- Kollar arasında üreticiler de değiştiği için etki yalnız temsile bağlanamaz. Bunu ayırmak için kayıtlı sahnelerde ikinci bir deney yapılır: DiT aynı kalır, görüntü özeti 256 yerine 128 ve 64 parçayla verilir.

Bu iki kol yalnız deney içindir, sürüş sistemi değişmez.

## 12.4 Ö3 · Çeşitli veri ve yinelemeli toplama işe yarıyor mu?

**Öneri hipotezi (H3):** Veri artırma ve yinelemeli toplama (DAgger), tek geçişli taklit öğrenmeye göre sapmayı azaltır ve kararlılığı artırır.

Büyük modeller yeniden eğitilmez. Deney, M11'in yanına takılan küçük katmanla yapılır:

| Kol | Veri |
|---|---|
| E-tek | Uzman kayıtları, tek geçiş |
| E-artırılmış | Aynı kayıtlar + konum, yön, geçmiş ve hava bozulmaları |
| E-DAgger | Sistem sürer, uzman doğru seçimi etiketler, veri birleştirilip yeniden eğitilir. 3 tur |
| E-ikisi | Artırma + DAgger |

- **Eşit koşul:** Dört kol aynı sayıda örnek ve aynı eğitim adımıyla eğitilir. Böylece kazanç fazla veriden değil çeşitlilikten gelir.
- **Veri:** Eğitim Town12, doğrulama Town15. Uzman etiketi haritayı kullanır, sürüş sistemi görmez. Diğer haritalar ve 1.920 senaryo eğitime ve seçime girmez.
- **Test:** 3 eğitim tohumu × 10 küçük kilitli rota, seçim bittikten sonra bir kez.
- **Birincil ölçüt:** sürüş skoru. İkincil: şeritten sapma, 0,5 m veya 5° kaydırılmış başlangıçtan toparlanma oranı, tohumlar arası oynama.

Önceki altı katman denemesi ölçütleri geçemedi ([Rapor 10](../aethra_governance_reports/10_2027-01-01_m11_carla_egitimi.md), [11](../aethra_governance_reports/11_2027-01-01_koridor_ve_lamba.md)). Onlar silinmez, tezde bu deneyin öncülü olarak yer alır. Town15 daha önce doğrulamada kullanıldığı için bağımsız kanıt sayılmaz, kanıt kilitli rotalardan gelir.

**Öneriyle fark:** Öneri taklit öğrenmeyi temel eğitim olarak anlatıyor. Ana planlayıcılar hazır eğitilmiş ağırlıklardır. Tezde bu açıkça yazılır ve büyük modelleri biz eğitmişiz gibi sunulmaz.

Yeni veri toplanacağı için bu deneyin kesin kapsamı başlamadan önce kullanıcıyla sabitlenir.

## 12.5 Doğal dil gerekçeleri ve kullanıcı çalışması

**Gerekçe üretimi:** Karar anlarında bir veya iki cümle: araç ne yapıyor, neden? Gerekçe sürüşten sonra, kaydedilmiş karardan üretilir. Sürüşe geri beslenmez ve gecikme eklemez.

| Koşul | Açıklama |
|---|---|
| A | Yok, yalnız video |
| B | Karar kaydından hazır kalıpla üretilen cümle |
| C | VLM'in yazdığı cümle |

**Doğruluk testi (100 karar):** Cümledeki her iddia kayıtla karşılaştırılır. "Yaya için yavaşladım" deniyorsa, yaya kaydı çıkarıldığında karar değişmeli. Ölçüt: doğrulanan iddia oranı.

**Kullanıcı çalışması:**

- Hedef 24–30 katılımcı, 12 kısa video. Herkes üç koşulu da görür, sıra dengelenir.
- Sorular: anlaşılırlık ve güven (1–7), aracın sonraki hareketini tahmin etme.
- Videoların üçte biri hatalı sürüştür. İyi açıklama güveni her durumda artırmamalı, **hatalı sürüşte düşürmelidir.**
- Kimlik bilgisi toplanmaz. Katılım gönüllü ve onamlıdır. Çözümleme: katılımcı ve videoyu birlikte hesaba katan karma model, Holm düzeltmesi.

**Önce çözülmesi gereken konu:** Formda etik kurul onayına "gerek yoktur" seçili görünüyor, oysa aynı form kullanıcı çalışması öngörüyor. Katılımcı aranmadan önce danışman ve enstitüyle netleştirilir. Onay çıkmazsa yalnız doğruluk testi yapılır.

## 12.6 Aynı talimat, farklı sözler

- Dört komut (sola dön, sağa dön, düz git, şeridi izle), her biri için 10 farklı söyleyiş. Türkçe ve İngilizce ayrı raporlanır.
- Ek koşullar: boş, ilgisiz ve sahneyle çelişen talimat.
- **Kayıtlı test:** 100 kavşak sahnesi. Ölçüt: aynı komutun farklı söylenişlerinde planın değişme oranı, yön doğruluğu ve ADE farkı.
- **Canlı test:** Kavşak içeren 10 küçük rota × 3 koşul (farklı söyleyiş, boş, çelişen).
- Çelişen talimatta doğru davranış, güvenlik denetiminin tehlikeli yolu reddetmesidir.

Sistem bugün sabit komut metni kullanıyor, serbest cümle almıyor. Serbest cümle yalnız bu deneyde verilir.

## 12.7 Görüntü bozulmaları

| Bozulma | Kaynak |
|---|---|
| Yağmur, parlama, alacakaranlık | Kilitli 42 rotada var |
| **Gece** | Yeni: CARLA gece ışığı |
| **Hareket bulanıklığı** | Yeni: kamera görüntüsüne üç şiddette |

- Kayıtlı test: bütün modüllerde, aynı sahnenin temiz ve bozuk hâli.
- Canlı test: 10 küçük rota × gece ve orta şiddette bulanıklık × `full`, `rb2`, `no_language`.
- Ölçüt: temiz koşula göre sürüş skoru kaybı.
- `scenarios_manifest.json` değişmez. Bu koşular ayrı küme olarak adlandırılır.

## 12.8 Açık çevrim, kapalı çevrim ve açık veri

- Her planlayıcı için açık çevrim hatası (ADE, FDE, çarpışan plan oranı) ile kapalı çevrim skoru yan yana verilir.
- **Ek soru:** Açık çevrimde iyi olan kapalı çevrimde de iyi mi? Kollar arasında sıra uyumu verilir. Kol sayısı az olduğu için betimsel kalır.
- **Açık veri:** Ayrılmış NAVSIM oturumlarında Flow, DiT ve M11 çevrimdışı ölçülür. Resmî PDMS adı ancak özgün veri ve özgün değerlendiriciyle kullanılır.

## 12.9 Yayımlanacak paket

| Parça | İçerik |
|---|---|
| Ağırlıklar | Kendi eğittiğimiz katmanlar. Hazır modellerde bağlantı, sürüm ve özet değeri. Lisans her biri için denetlenir |
| Talimat sözlüğü | Komutlar, söyleyişler, altı sahne alanı ve tanımları |
| Veri | Sahne listeleri, bölünme, üretim betiği ve sürüm |
| Deney tarifi | Harita, rota, hava, trafik, tohum ve kol |
| Ortam | Bağımlılıklar ve kurulum |

## 12.10 Ek iş yükü

| Deney | Canlı sürüş | RTF 0,45 ile süre |
|---|---|---|
| Ö1: `no_text`, `no_language` (42 × 2) | 84 | yaklaşık 14 saat |
| Ö2: `pixel_only`, `structured_only` (42 × 2) | 84 | yaklaşık 14 saat |
| Ö3: 4 kol × 3 tohum × 10 | 120 | en çok 2,2 saat |
| Talimat: 10 × 3 | 30 | en çok 0,6 saat |
| Bozulma: 10 × 2 × 3 | 60 | en çok 1,1 saat |
| **Toplam** | **378** | **yaklaşık 32 saat** |

Model yükleme, DAgger veri toplama, eğitim ve yinelenen koşular dahil değil. `no_m03` [ablasyondan](05_ablasyon.md) gelir.

## 12.11 Kaynaklar

Önerideki sekiz kaynağın tamamı tezde yer alır ve künyeleri yazımdan önce özgün sayfadan doğrulanır: Chen 2023, Codevilla 2018, Deruyttere 2019, Dosovitskiy 2017, Renz 2024 (CarLLaVA), Renz 2025 (SimLingo), Ross 2011 (DAgger), Schulman 2017 (PPO).
