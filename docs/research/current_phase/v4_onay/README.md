# τDRIVE V4-Astra · Mimari onay dosyası

29 Aralık 2026 · Yalnız CARLA 0.9.15 simülasyonu · Uygulama öncesi tasarım

**Güncel onay paketi** · [13 sayfalık şema ve atlas](V4-Astra.pdf) · [Etkileşimli modül bağlantıları](atlas.html) · [Ayrıntılı mimari sözleşme](SOZLESME.md) · [68 işlev ve sınır](baglantilar.csv) · [36 pilotun ham iz sayımı](pilot_izleri.csv) · [Bağlantı denetimleri](DOGRULAMA.md)

**Karar önerim, olağan sürüşte hangi yörüngenin izleneceğine M11 CVaR-PPO'nun karar vermesi.** Flow, difüzyon ve geometri ayrı aday üretir. Üst davranış politikası manevra niyetini önerir. Geometrik üretici bir aday kaynağıdır. Taktik QP, seçilen adayın fiziksel uygunluğunu sınar. QP'ye, VLM'ye veya güvenlik denetçisine normal sürüş için bağımsız rota seçme yetkisi verilmez.

[Planlama, M11 testleri ve 6 kamera](PLANLAMA.md) · [53 koruma maddesi](KORUMA.md) · [39 işlev ve ek bileşenler](ENVANTER.md) · [Deney protokolü ve kapılar](PROTOKOL.md) · [Önceki sekiz araştırma alanı](../01_decisions.md) · [Pilotlar](pilotlar.csv) · [Fiziksel jerk](jerk.csv) · [Model zamanları](model_sureleri.csv) · [Dosya özetleri](dayanak.csv)

## 1. Neden planlama zincirini düzeltmek gerekiyor?

Üç farklı kanıt türü var. Entegrasyon belgeleri hedefi, kaynak kodu olası yürütme yollarını, koşu kayıtları belirli bir profilin ne yaptığını gösterir. Şu ayrımlar V4 kararını değiştiriyor.

1. [V1 M07](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/M07.md) Qwen-Drive, [M08](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/M08.md) ReCogDrive, [M09](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/M09.md) ortak havuz, [M11](../../../../../TAUDRIVE_Entegrasyon/04_Moduller/M11.md) bellekli risk-duyarlı seçim olarak yazılmış. V1.1 arşivindeki [CARLA sunucusunun](../../../../../tdrive/backups/v1_1_audited_snapshot/workers/taudrive_carla_server.py) 104–176. satırlarında iki farklı planlayıcı etiketi altında geometrik açılım var. Dışarıdan gerçek yörünge alma yolu da var. Bütün C8 koşularında üç gerçek üreticinin birlikte çalıştığını doğrulayamadım. V4'te geometriye kendi kaynak kimliği veriyorum.
2. [urban_v2/policy.py](../../../../../urban_v2/policy.py) 120–145. satırlarda M11 bir temel ivmeden türetilen değerleri ve dört yüzdelik öncülü değerlendiriyor. Seçilen değer temel ivmeyle yarı yarıya karıştırılıyor. Bu, uzamsal ve zamansal alternatiflerin seçilebileceği alanı daraltıyor. [Eski sonuçlar](../../../../../urban_v2/SONUCLAR.md) varsayılan ve deney profillerinin farklı olduğunu da gösteriyor.
3. [Son pilot](../../../../src/drive_service.py) gerçek DiT çalıştırıyor. [Havuz](../../../../src/planner.py) sekiz pozlu yörüngeyi bir ivme ve yanal sapmaya indiriyor. [Karar kodu](../../../../src/decision.py) önce taktik hedefi kuruyor, sonra elle yazılmış maliyeti ve sınırları uyguluyor. Bu seçici eğitilmiş M11 değil. Modelin üretmiş olması bütün yörüngenin aracı yönettiğini kanıtlamıyor.

Town04, rota 107, tohum 307, hedef 50 km/sa, örtülü yaya, trial2 kaydında 387 kare var. 39 DiT çağrısının 36'sında havuza en az bir aday girdi. Filtre sonrası toplam 210 öneri kaldı. Etiketler 315 nominal, 59 kontingensi, 4 DiT ve 9 güvenlik. [Aynı durumdan tekrar](../../../../reports/ablations/trial_same.csv) DiT çıkarılınca 4, epistemik denetim çıkarılınca 15, VLM çıkarılınca 2 komut değişti. Bunlar müdahale sayısıdır. Aynı koşuldaki benzersiz temas kareleri klasik 14, çekirdek 13, pilot tam 0. V1.1 kopyası 175 komutun ardından kabul edilmiş referans üretemedi. Bu tek sahne üzerinden genel üstünlük veya M11 başarısı ilan edilemez.

## 2. V4 karar akışı

[Beş akış şeması](sema.pdf) ve [sekiz katmanlı bağlantı atlası](atlas.pdf) birlikte okunur. Atlas her doğrudan girdi ve alıcıyı listeler. Aşağıdaki özet, karar yetkisini ve ana geri bildirimleri gösterir.

```text
6 RGB + radar + ego + seyrek yön → M00 sağlık → M01 kalibrasyon → M23 zaman telafisi
 M16 saat, nesil ve IPC             │                              │
                 M02 RT-DETR + üç ölçek SSDLite + açık sözlük       │
                  ├─ SAM 2 → maskeler     └─ Depth V2 + radar ←────┘
                  └─ MOT + vision_fix → Mask-ID → çift kamera + çevresel BEV
                                      ├─ M31 görünürlük → M30 aktör gelecekleri
                                      ├─ yol, şerit, kavşak → ışık ve çizgi
                                      └─ ortak sahne → M05 beş ufuk
 M03 asenkron VLM → M04 iddialar ────┴─ M32 kalibrasyon → M33 OOD → Guardian
                   M06 çapraz doğrulama ← sahne, izler, M31, M32, M33
                          ↓
 M34 toparlanma → M24 üst RL → M35 uzman yönlendirme ve güven
                  ┌───────┴─────────────┬────────────────┐
              M07 Flow              M08 DiT          Geometri
                  └───────────── M09 iki dal ─────────────┘
                                M25 geçerlilik ← M29
                  ┌────────────────┴────────────────┐
           M26 aday koşullu dünya ← M30           GTRS
                  └────────────→ M10 ←──────────────┘
                 M06, M24, M35 → M11 CVaR-PPO ← ret ve son uygulama
                                 M12 artık → M27 zamanlama
                     M29 → M13 QP ve fizik zarfı → ret halinde M11
                     M14-A yanal + M14-B boyuna → M14-C ortak zarf
                     M28 ters pedal → M13 son doğrulama
                                      ↓
 Bağımsız fren ─────────────→ Yönlendirici → M22 → M15 → CARLA ego
 M15 alındısı + M23 ölçümü → M29 tanılama → M25, M27, M13, M14

 M17 tüm karar izi → M18 tekrar ve XAI → M19 puanlar ← yalıtılmış hakem
 M36 senaryolar → M20 dört kol → M19 → M37 Pareto → M38 regresyon
 M17 + M18 → M21 damıtma → M37 ve M38     •     Sürüşe hakem kanalı yok
```

M23, M16 ve kalibrasyon tüm algı akışlarına uygulanır. M02’ye bağlı alt işlevler birbirinden bağımsız olarak ölçülür. M26 önce sahne geçmişini kodlar, ardından M25’ten geçen her adayı ayrı değerlendirir. Adı geçen işlevlerin tümü V4 kapsamındadır. Geçmişteki gerçekleşme durumu [kanıt bölümünde](SOZLESME.md) ayrılmıştır.

## 3. MAP_FREE algı ve dünya modeli

**Sınır.** Sürüş sürecinde CARLA dünya nesnesi bulunmaz. Kamera, radar, ego ölçümleri ve seyrek komutlar bir izinli alan şemasından geçer. Mevcut 35 m asgari nokta aralığı, tek başına sızıntısızlık kanıtı sunmaz. Rota eğrisi, şerit kimliği, ışık durumu, aktör kimliği ve hakem maskeleri bu kanalın dışında kalır. Sensör sayısı korunur. Fiziksel LiDAR ve önceden haritalanmış nokta bulutu kullanılmaz.

**İz ve maske.** RT-DETR nesne önerisi üretir. SSDLite'ın ölçekli kırpma yolu özellikle küçük ve uzak nesneler için tamamlayıcı öneri sağlar. [SAM 2](https://github.com/facebookresearch/sam2) nesnenin piksel desteğini çıkarır. MOT kimliği anahtar, maske bu kimliğe bağlı zamana duyarlı kanıttır. Kamera geçişinde yalnız maske benzerliğiyle kimlik taşınmaz. Zaman, izdüşüm, radar hızı, sınıf ve şekil tutarlılığı birlikte sınanır. Kısmi örtüşmede iki ayrı nesneyi yanlışlıkla tek nesneye birleştirme hatası da ölçülür. Kararsızlık çift yaya/araç izi oluşturmadan kaydedilir.

**Metrik çevre.** [Depth Anything V2](https://github.com/DepthAnything/Depth-Anything-V2) metrik tahmini, maskeye düşen uyumlu radar kümeleriyle bölgesel olarak sınanır. Farklı nesnelere tek ölçek çarpanı uygulanmaz. Örtüşen iki kameranın özellikleri kendi iç ve dış kalibrasyonlarıyla ortak ego koordinatına taşınır. Gerçek stereo için rektifikasyon, baz uzunluğu ve geçerli paralaks ayrıca sınanır. Aynı aracın iki görünüşü iki bağımsız oy değildir. BEV hücresi yükseklik, doluluk olasılığı, gözlem yaşı, iz ve görünürlük desteği taşır. Görülmeyen hücreleri boş saymak yasaktır. Dönüşlerde yan ve arka kameralar komşu şerit, yaklaşan araç ve kör nokta güvenliğine girer. Yalnız sensörün akış vermesi katkı sayılmaz.

**Yol ve ışık.** IPM ve zamansal şerit izi korunur. Yol maskesi için [TwinLiteNet+](https://github.com/chequanghuy/TwinLiteNetPlus) ve [YOLOPv2](https://github.com/CAIC-AD/YOLOPv2) sıfır eğitimle karşılaştırılır. Kavşakta çizginin kaybı halinde son doğrulanmış yerel koridor, görüntüde sürülebilir yüzey, seyrek navigasyon ve üretici uzlaşması kullanılır. Yüksek çözünürlüklü ışık bölgesi, gövde, renk, zamansal iz, şerit bağlantısı ve duruş çizgisi ayrı tahminlerdir. [ATLAS](https://arxiv.org/abs/2504.19722) bu ayrım için dayanak. Tek kavşağa özel sabit direk–çizgi uzaklığı V4'ün metrik ölçümü olamaz. Çizginin geçildiğini ve ışığın gerçek durumunu bağımsız hakem puanlar.

**Dünya modeli.** M23 sabit hıza dayalı temel kestirimi sağlar. M30 gözlenen aktörlerin farklı geleceklerini ve görünmeyen alandan çıkış ihtimalini taşır. M26 her aday için gelecekteki doluluğu ve etkileşimi sınar. [WoTE](https://arxiv.org/abs/2504.01941) ve [GTRS](https://github.com/NVlabs/GTRS) farklı işlevler görür. GTRS harici adaylar için ek puan üretebilir. Bir model yalnız kendi prototiplerini değerlendiriyorsa harici adaya puan taşımak için konum, zaman ve yön uyumu gerekir. Aynı sahnede ego hareketi değiştirilince farklı tepki üretemeyen modelin çıktısı “eyleme koşullu dünya modeli” olarak sunulmaz.

## 4. Semantik bağlam ve hiyerarşik RL

M03 için mevcut InternVL/ReCogDrive, Qwen ve [Gemma 4 E2B-IT ile E4B-IT](https://ai.google.dev/gemma/docs/core/model_card_4) aynı görüntü ve olaylarda sınanacak. Ayrı işçi kullanılacak. Bu dosya için Gemma çalıştırılmadı. Karar ölçütleri yanlış güvenli tahmini, belirsiz örneklerde kapsama, niyetin ilk doğru tespit anı, şerit–ışık eşleştirme, Brier ve gecikme. VLM'nin “açık” iddiası gözlenmeyen alanı temizlemeyecek. İki farklı soru sorulan aynı modelin cevapları bağımsız uzman olarak sayılmayacak.

M24 davranış düzeyinde takip, yol verme, gözlem, kontrollü ilerleme, güvenli geçiş ve yeniden katılım seçeneklerini üretir. Her seçeneğin başlama, sürdürme ve bitiş koşulu vardır. Üst politika bir manevraya öncelik verebilir. Güvenlik gerekçesi olmadan diğer iki üreticinin bütün adaylarını kapatamaz. M34, beklemenin nedenini yeniden değerlendirir. Süre dolması doğrudan hareket izni oluşturmaz. [Hybrid Options](https://arxiv.org/abs/2510.24674) yaklaşımı için yerel aktarım ve açık politika karşılaştırması gereklidir.

M11 alt düzeyde seçenekle uyumlu zamanlı adayları seçer. [Mevcut politikanın](../../../../../tdrive/src/taudrive/policy/ppo_cvar.py) varsayılan sözleşmesi aday başına 10, iddia başına 6, kontrol geri bildirimi için 2 özellik, 64 gizli birim ve 8 artık bileşenidir. Hazır ağırlıkta bu şema gerçek yükleme sırasında kontrol edilir. Mevcut [NAVSIM deneyi](../../../../../tdrive/experiments/e6_real_navsim_cvar_ppo.py) altı profilli vekil maliyetleri kullanmış. Yeni havuz daha büyük ve farklı dağılımdadır. Hız veya kaynak kimliğini yanlış özelliğe yerleştirmek, şekil aynı kalsa bile geçersizdir.

Önce ağırlıklar dondurulup özellik eşliği, aday sırası, kaynak sırası, maskeleme ve GRU sıfırlama sınanır. Vektörlerin anlamı değişiyorsa kayıtlı havuz ve öğretmenle yalnız uyarlayıcı veya karar başlığı için sınırlı damıtma denenir. Sıfırdan eğitim yapılmaz. Öğrenilmiş M24 ağırlığı ve doğrulanmış seçenek politikası olmadan hiyerarşik RL tamamlanmış sayılmaz. Eğitimdeki CVaR kısıtı ile çıkarımda örnek maliyetlerin en büyük değerini almak farklı işlemlerdir. [CVaR kısıtlı politika öğrenimi](https://arxiv.org/abs/2206.04436) uyarınca kuyruk maliyeti, güven düzeyi ve Lagrange katsayısı ayrı raporlanır. M06 belirsizliği M10 özelliklerine ve kalibre edilmiş risk bütçesine girer. M11 sonrasında elle puan ekleyerek kazananı değiştirme yolu kapalıdır.

## 5. Üç paralel üretici ve adayın yaşamı

| Üretici | Doğal çıktı | V4'te yetki sınırı |
|---|---|---|
| [Qwen-Drive Flow](https://github.com/QwenLM/Qwen-Drive-1.0/blob/main/docs/model.md) | Ego çerçevesinde 5 saniye, 50 poz. Yerel arşivde 4 saniyelik sekiz nokta saklanmış | Canlı doğal örnekler saklanır. Geometrik profil Flow etiketi alamaz |
| [ReCogDrive](https://github.com/xiaomi-research/recogdrive) | Çalışan yerel başlıkta örnek başına 8 poz, 4 saniye | Tam konum ve yön dizisi, ilk ivme ve yanal ofsete indirgenmeden M09'a geçer |
| Geometrik paralel üretici | Haritasız koridor boyunca eğrilik ve hız yönünden farklı uygulanabilir seçenekler | M11'in seçebileceği gerçek adaylar. Varsayılan sürücüye geçiş veya gizli skor üstünlüğü yok |

M09 ortak 4 saniye ve 100 ms örnek aralığında 40 gelecek pozunu kullanır. Kaynak zamanları, ters dönüşüm ve interpolasyon hatası kaydedilir. Ufku kısa kalan adaya sahte sıfır hız veya tekrarlanan son poz eklenmez. Kaynak, model sürümü, üretim kimliği, ham zamanlar ve geçerlilik maskesi saklanır. Aynı yörüngenin çok sayıda kopyası aday sayısı lehine oy çoğaltamaz. Tekilleştirilen adayların kaynakları saklanır.

Kontingensi bir dördüncü gizli sürücü oluşturmaz. Seçilebilir her uygun adayın bilgi gelene kadar ortak kalan bir öneki, yol açılırsa devamı ve tehlike ortaya çıkarsa frenlenebilir devamı bulunur. [CoPlanner](https://arxiv.org/abs/2509.17080) bu araştırmanın dayanaklarından. İki dalda ortak önekin poz, hız ve ivme eşliği ile gecikme sonrası duruş mesafesi denetlenir. Minibüsün arkasından yaya çıkma olasılığını sıfıra indiren VLM yanıtı bu testi geçemez.

**VLM gecikirse** M05, M02, M23 ve son geçerli kanıtlarla M11 çalışır. M03'ün süresi dolduysa girdi açıkça eksik ve belirsiz işaretlenir. M07 ve M08 ayrı üretim işlerine sahiptir. VLM yanıtının gecikmesi bunları iptal edemez.

**Bir üretici gecikirse** yalnız geçerliliği devam eden, yeni ego pozuna taşınmış, kalan ufku yeterli ve yeniden doğrulanmış yörünge tüketilebilir. Ham yörünge yeniden üretilmiş gibi damgalanamaz. Bir kaynak kaybı kısmi çalışma olarak görünür. Yeni seçimin tek dayanağı geometri kalmışsa bu durum tam profil için yetki arızasıdır. Önceden M11'in seçtiği geçerli önek halen güvenliyse kendi süresi içinde izlenir. Yenisi gelmezse M13'ün doğruladığı minimum risk duruşu uygulanır. Olay başarısız olarak kaydolur. Geçersiz planla ilerleme yapılmaz. Bu kural, yapay hız tavanına veya bekleme eşiğine dönüştürülemez.

**M11 reddedilirse** yasal adaylar arasında M11'in seçtiği ham ve düzeltilmiş referans denetlenir. Yalnız düzeltme reddedildiyse özgün referans tekrar kontrol edilir. Asıl aday fiziksel olarak geçersizse maske güncellenir, GRU durumu aynı kare için iki kez ilerletilmeden M11 tekrar seçim yapar. Süre kalmadığında güvenlik duruşu uygulanır. M11 erişilemezken kural tabanlı normal sürüş yasaktır. Gerçek acil durumda bu yeniden seçim beklenmez.

## 6. Deterministik Guardian ve kontrol

1. **Dış zarf.** M25 açık hataları eler. M13'te taktik QP seçilmiş adayın konum, hız, ivme ve jerk referansına en yakın fiziksel çözümü arar. Manevra sınıfı, koridor, duruş çizgisi ve dal kimliği değişemez. Sınırlı düzeltme mesafesi ve zamanlama farkı raporlanır. Sınırı aşan çözüm yeni aday olarak M11'e geri gider.
2. **Gerçek fizik.** Ölçülen başlangıç ivmesini değiştirmeden ihlal büyüklüğü açıkça yazılır. Başlangıç için zorunlu sapma ile konfor hedefleri ayrıdır. Gelecekteki çarpışma, şerit ve fizik kısıtlarına gevşeklik eklenmez. QP sonrasında doğrusal olmayan ileri simülasyon uygulanır. [Güvenlik filtresi çalışması](https://arxiv.org/abs/2505.02395) ilke için dayanak sağlar. Algı hataları varken mutlak güvenlik garantisi çıkarılamaz.
3. **M14-A ve B.** TUM esinli yanal takipte hız, yanal hız, yaw oranı ve direksiyon dinamiği kullanılır. Boyuna MPC seçilmiş hız dizisi, takip mesafesi, duruş ve jerk hedefini izler. M14-C toplam tutunma ve ayak izi testini iki komut birlikteyken tekrar yapar. Gerekli yeniden çözüm aynı referansa bağlıdır.
4. **M28 ve M29.** [Kalibrasyon](../../../../../tdrive/outputs/v2/calibration.json) 1.696 kg kütle ve teker merkezlerinden 2,86047 m aks aralığı veriyor. Hedef stok MKZ 2020. Deneyde sabit üçüncü oran kullanılması stok vites geçişi sorununu çözmüş sayılmaz. Normal komut tek işaretli, ileri besleme ve anti-windup PI destekli. Vites değişiminde integral birikimi durur. 2–4 m/s frende ve 6 m/s gazda yeni oran ve eğim ölçümü gerekir. Acil fren bütün konfor şekillendirmesini aynı çevrimde atlar. Frenin bırakılması ayrıca kontrol edilir.
5. **Komut yetkisi.** Bağımsız fren kanalı normal karar veya GPU beklemeden yüksek öncelikli talep üretir. Yönlendirici normal komutu ve freni birleştirir, eşzamanlı gazı engeller. M22 imzalanacak komutu, referans kimliğini, çevrimi ve geçerlilik süresini bağlar. M15 yalnız bir kez teslim alır ve ego kontrolünü tek fiziksel süreç üzerinden uygular. Ayrı kontrol istemcisi, VLM, RL, GPU işçisi, QP veya hakem ego üzerinde ikinci yazma yetkisi alamaz. Yalnız Python nesnesindeki sayaç dış yazım izolasyonu için yeterli değildir. CARLA bağlantı yetkisi süreç ve ağ düzeyinde ayrılacak. NPC uyaranı ayrı rollü ve ego hedefini reddeden bir geçitten geçer.
6. **Denetim.** Denenen, reddedilen, uygulanan ve sensörle doğrulanan komutlar dört ayrı kayıttır. İkinci yazma denemeleri testte kasıtlı üretilir. Yetkisiz uygulanmış yazım, tekrarlanan token, uygulanmış bayat komut ve eşzamanlı gaz-fren hedefi ayrı ayrı sıfırdır. Birincil dışı her komut gerekçesiyle gösterilir.

## 7. Örnek karar

Park etmiş minibüs görüşü kestiğinde M02 ve M31, görünmeyen hacmi ve sınıra uzaklığı verir. M03 kuyruk veya park hipotezini ve M05 kısa vadeli tehlike olasılığını üretir. “Yol açık” ile görünmeyen alan çelişiyorsa M06 bunu çelişki olarak taşır. M24 kontrollü gözlem ile olası geçişi önerir. Flow, DiT ve geometri görüş sınırını farklı hız ve konumlarla ele alan adaylar sunar. M26 olası çıkışları simüle eder. M11, erken frenlenebilirliği koruyan zamanlı geçişi seçebilir. M13 doğrular. Yaya çıkarsa yavaş semantik sonucu beklemeden fren talebi öncelik alır. Kuyruk hareket ederse yeniden hızlanma kararı taze iz ve yeni M11 seçimiyle verilir. Sabit 12,4 m kilidi, kör bekleme ve istemci vites yaması yoktur.

## 8. Onay kapsamı

V4-Astra, önceki v3.0-thesis-final hedefinin yerini alacak **çalışma dalı adı**. V1.1 ve urban_v2 özgün konumlarında korunur. Ara dönüm noktalarının koşulları aynen kalır. Bileşen etkisiz çıkarsa sürüm durur, kök neden giderilir ve eşli sınav tekrarlanır. Kullanıcı kararı olmadan mevcut bir modül çıkarılmaz. Araştırma amaçlı kapatma kolları çalışma profilinden fiziksel olarak ayrılır. Henüz bir V4 dalı, sürüm etiketi, dondurma veya yayın oluşturulmadı.

