# τDRIVE V2
Hiyerarşik karar verme ve ayrıştırılmış araç kontrolü
CARLA ve NAVSIM için sistem tasarımı, uygulama sırası ve doğrulama planı
27 Aralık 2026 • Tasarım sürümü 2.0 • Simülasyon araştırması

## 01 · Tasarım kararı
V2’de davranış seçimi, zamanlı yörünge ve fiziksel komut üç ayrı karar olarak izlenir. Üçü de aynı sahneye, aynı araç modeline ve aynı karar anına bağlanır.

### Neyi değiştireceğiz?
V1.1’de M14, bir referans dizisini izlemek üzere direksiyon hızını ve boyuna jerki birlikte hesaplıyor. V2’de M14-A direksiyonu, M14-B boyuna hareketi optimize edecek. M14-C iki çözümün aynı araçta, aynı anda uygulanabilirliğini sınayacak. M22 son yetkiyi verecek. Komutu CARLA’ya yalnız M15 yazacak.

Bir kavşakta yol verme kararını M24 koruyacak. M11 izin verilen manevralar içindeki zamanlı yörüngeleri değerlendirecek. M27 durma çizgisine kadar ulaşılabilecek hız profilini çıkaracak. İki kontrolcü aynı onaylı yol üzerinde çalışacak. Böylece araç ilerlemediğinde bekleme kararını, aday yokluğunu, fiziksel reddi ve pedalın tepki vermemesini ayrı ayrı inceleyebileceğiz.

### Hangi parçalar korunuyor?
Qwen-Drive, ReCogDrive, mevcut semantik başlıklar, risk duyarlı seçim, fiziksel doğrulama ve açıklanabilir karar kayıtları korunuyor. Yeni uzmanlar önce mevcut seçimi etkilemeden puan üretecek. V1.1 birleşik NMPC, aynı koşullarda ölçülebilen kontrol kolu olarak saklanacak.

### Bu sürümün kapsamı
Mevcut çalışma ortamı korunacak. Yeni bir runtime’a geçiş ve sıfırdan model eğitimi kapsam dışında. İlk sürümde ağırlıklar sabit. Fiziksel parametre ölçümü, profil taraması, çıkarım ayarı ve hazır model adaptörleri kapsamda. Uyumlu ağırlığı bulunmayan yeni öğrenilmiş roller için önce kurallı karşılık ve deney tanımlanıyor. Gelecekteki ince ayar ayrı bir karar gerektirir.

> Bu belge hedef mimariyi tarif eder. V1.1 için son sürüm kararı REJECT olarak kalır. V2 henüz uygulanmadı veya ölçülmedi. Buradaki kabul ölçütleri CARLA araştırma protokolüne aittir.

## 02 · V1.1’den çıkarılan tasarım gerekçeleri
12 kısa geliştirme bölümünde, dört deney kolu ve üç tohum üzerinden 2.400 kontrol karesi kaydedildi. Her bölüm 10 saniyeydi. Aynı rotadaki ardışık kareler bağımsız deneyler gibi yorumlanmamalı.

| M14 kararı | Kare | Pay | V2’de incelenecek nokta |
|---|---:|---:|---|
| Geçerli aday | 1.769 | %73,71 | M22 ana komutu 1.768 kez seçti |
| Başlangıç ihlali | 418 | %17,42 | Ölçüm, sınır ve toparlanma |
| Geçersiz aday | 137 | %5,71 | Çözücü ile dış denetim uyumu |
| Çözüm başarısızlığı | 73 | %3,04 | Sayısal durum ve model |
| Süre aşımı | 3 | %0,13 | Karar son tarihi ve ölçüm |

### Neden ilk iş araç tanılama?
418 başlangıç reddinin 330’unda ölçülen boyuna ivme 3,5 m/s²’yi aşıyor. Mevcut sunucuda başlangıç ivmesinin üst kırpma sınırı 4,0 iken kontrol sınırı 3,5. Yanal hız sıfıra sabitleniyor. Bu koşullarda çözücü çağrılmadan önce ret oluşabiliyor. Ham durum, dönüştürülmüş durum ve reddi doğuran tüm kısıtlar ayrı tutulmalı.

### Neden hız profili ve komut devri?
Hedef hız 2.400 karenin tümünde 8,5 m/s. Ana ve alternatif komut kaynakları arasında geçiş görüldüğünde yüksek jerk oranı %37,5, kaynak sabitken %11,0. Bu ilişki tek başına neden göstermiyor. Aynı olayın hem komut değişimine hem ani frene yol açması mümkün. Eşli tekrar deneyinde hız planını ve kaynak geçişini ayrı değişkenler yapacağız.

### Neden yalnızca çözücü ayarı yeterli görünmüyor?
C19 düşük tutunma testinde 53 yapılandırmanın 43’ü 8/45, yedisi 7/45, üçü 6/45 kabul verdi. Hiçbiri 8/45’i geçmedi. Önce giriş durumunun, hız referansının ve lastik modelinin fiziksel tutarlılığı ölçülecek. C19 laboratuvar testiyle CARLA kare sayıları ayrı raporlanacak.

## 03 · Uçtan uca karar akışı
Her çevrim başında tek bir gözlem anı seçilir. Sonuçları farklı zamanlarda gelen uzmanların çıktıları, bu ana göre kullanılabilirlik denetiminden geçer. Bir komutun hangi gözlemden türediği sonradan yeniden kurulabilir.

~~~
M00 veri kökeni → M01 zaman ve koordinat
  ├─ M02 algı → M23 aktör tahminleri ───────────┐
  ├─ M03 Qwen → M04 yapılandırılmış iddialar ───┼→ M06 kanıt
  └─ M05 kısa ve uzun ufuklar ──────────────────┘       ↓
                                         M24 davranış + M34 toparlanma
M07 Flow ─────┐                                        ↓
M08 Diffusion ┴→ M09 havuz → M25/M13 ön kontrol → M10 puanlar
                                                       ↓
                       M27 hız ← M12 düzeltme ← M11 seçim
                          ↓
                   M13 zamanlı tam onay
                          ↓
             M14-A yanal ↔ M14-C ↔ M14-B boyuna
                          ↓
            M15 komut dönüşümü → M22 yetki → M15 tek yazım
                          ↓
             Ölçülen hareket → sonraki çevrim
~~~

### Paralel çalışan işler
M07 ve M08, kendi destekledikleri görüntü ve rota girdileriyle aday üretir. M24 kararı hazır bir modelin giriş şemasında yoksa davranış, adaylar üretildikten sonra sınıflandırma ve izin maskesiyle uygulanır. Ağın görmediği bir koşulun üretimi yönettiği iddia edilmez.

### Ortak hizmetler
M16 zaman ve kaynak kullanımını, M17 karar kayıtlarını yönetir. M18 müdahale deneylerini, M19 ölçümü, M20 karşılaştırma ajanlarını, M21 hata örneklerini taşır. M26 ve M30 gelecek tahminini, M31 görünürlüğü, M32–M33 güven ölçümünü genişletir. M28–M29 araç ve aktüatör bilgilerini sağlar. M35–M38 uzman, stres, arama ve regresyon işlerini yürütür.

> M24–M38 işlevleri izlemek için kullanılan numaralardır. Hepsini ayrı süreç olarak başlatma zorunluluğu yoktur. M15’in ilk adımı yalnızca aday komutu hesaplar. Fiziksel yazma yetkiden sonra gerçekleşir.

## 04 · Ortak veri ve zaman sözleşmesi
M00–M01 verinin koordinat sistemini, kaynağını ve geçerlilik süresini kesinleştirir. Bir görüntünün alınma anı, modelin cevap verdiği an ve kararın uygulandığı an farklı alanlarda tutulur.

| Kayıt | Taşıdığı asgari bilgi |
|---|---|
| Gözlem | Oturum, sahne, kare, kamera, kalibrasyon sürümü, yakalama zamanı, izinli alanlar |
| Sahne | Ego pozu, referans noktası, gövde hızları, dönüşüm yönü, saat alanı ve nesil |
| Kanıt | Aktör kimliği, kaynak, gözlem anı, tahmin zamanları, belirsizlik ve geçerlilik |
| Aday | Üretici, ağırlık özeti, tohum, örnek zamanları, x, y, yön açısı ve kaynak kimliği |
| Kabul | Aday kimliği, zamanlı dizinin özeti, kullanılan kanıt, fizik profili ve son geçerlilik |
| Komut | Kabul kimliği, iki çözümün kimlikleri, profil, pedal dönüşümü, yetki ve uygulama zamanı |

### Koordinat dönüşümleri
Planlama için tek yön ve tek referans noktası seçilir. Örneğin referans arka aks ise ağırlık merkezi kullanan modelin ofseti, araç açısıyla birlikte dönüştürülür. Gövde ekseninde ileri ve sol pozitif kabul edilir. CARLA’dan gelen eksenler adaptörde sınanır. Açı farkı atan2(sin Δψ, cos Δψ) ile sarılır. Direksiyonda fiziksel radyan ile normalize edilmiş komut ayrı alanlarda tutulur.

M13’ün yerel koordinata taşıdığı yolu M14 yeniden dönüştüremez. Doğru, keskin viraj, ±π geçişi, duruş ve sabit dönüş testlerinde dünya → ego → dünya dönüşünün sayısal hatası kaydedilir. Yolun yalnızca geometrik olarak çakışması yeterli olmaz. Her örneğin zamanı ve yönü de kontrol edilir.

### Tazelik ve geçerlilik
Ölçüm yaşı, aynı saat alanındaki kullanım zamanı eksi yakalama zamanıdır. Kuyruk, işlem, bekleme ve komut iletim süreleri ayrı raporlanır. Gelecekte yakalanmış görünen kare, eski nesil, tekrarlanan cevap veya tükenmiş tahmin ufku kullanılamaz. Yeniden örnekleme gözlemin yaşını sıfırlamaz.

## 05 · Algı, semantik ve kanıt doğrulama
M02–M06’nın ortak görevi karar için hangi bilginin desteklendiğini göstermektir. Bir modelin akıcı gerekçe üretmesi gözlenen nesneye ilişkin bağımsız bir doğrulama sağlamaz.

### M02 ve M23 • fiziksel kanıt
M02 nesne, trafik ışığı ve görünür alan bilgilerini taşır. Işık sınıflandırıcısı ile Zoo bileşenleri kendi kamera düzenlerinde test edilir. Altı görüş isteyen bir ajanın eksik görüşleri aynı görüntüyle doldurulmaz. M23, farklı anlarda görülen aktörleri kimlik ve hareket bilgisiyle karar anına taşır. Tahmin yaşı arttıkça açıklık kontrolünde kullanılan belirsizlik de izlenir.

### M03 ve M04 • Qwen-Drive danışmanı
Doğrudan plan ve gerekçeli yanıt aynı sahnede ayrı deneylerdir. M04 ham yanıtı ve ayrıştırma durumunu korur. İddiada aktör, ilişki, zaman ufku, manevra, öncelik, tehlike ve kanıt bağlantısı bulunur. Sabit yeşil ışık veya açık yol varsayımları kaldırılır. Doğrudan planlama kipi gerekçe vermediyse ilgili alan bilinmiyor kalır.

### M05 • zamansal erken uyarı
Mevcut başlıklar sabit tutulur. Önceki beş yöntemde 0 saniye başlığının 4 saniye hedefinde gerçek 4 saniye başlığını geçmesi önemli bir uyarıdır. Durağan sahneler ve gerçekten değişen olaylar ayrılır. Doğru ufuk, karıştırılmış ufuk, şimdiki durum ve sabit tahmin kıyaslanır. Yanlış alarm, kaçırılan olay ve olaydan ne kadar önce uyarı verildiği ölçülür.

### M06 • uyuşmazlığı yönetmek
Kırmızı ışık algısı ile “geçilebilir” iddiası çatışırsa uyuşmazlık kayda girer. Eksik görüntü olumlu destek sayılmaz. Yeniden algılama istenir. Histerezis, tek bir gürültülü kare yüzünden sürekli durum değişimini azaltır. Yeni bir tehlike bu bekleme mantığını kesebilir. M02 ve M05 ortak özellik kullanıyorsa kanıt bağımlılığı işaretlenir.

> İlk kabul deneyi kırmızı, boş algı, kayıp kamera ve eski kareyi içerir. Her olayda hangi iddianın desteklendiği, reddedildiği veya UNKNOWN kaldığı açıkça gösterilir.

## 06 · Hierarchical RL • kararların ayrılması
Hiyerarşinin amacı farklı sürelerde geçerli olan kararları ayırmaktır. Bir araca yol verme kararı birkaç saniye sürebilir. Bu sırada takip edilecek noktalar ve direksiyon komutu her çevrim değişebilir.

| Düzey | Karar ve sorumluluk | Çıkışın sınırı |
|---|---|---|
| Üst • M24 | Takip, yol ver, dur, gözle, kontrollü ilerle veya yeniden planla | İzin verilen davranışlar ve sonlandırma koşulu |
| Orta • M10–M12 | Geçerli havuzdan aday seç, sınırlı düzeltme öner | Aday kimliği ve denetlenebilir değişiklik |
| Alt • M27 ve M14 | Hız, takip ve konfor profiline göre hareketi hesapla | Zamanlı referans ve komut önerisi |
| Bağımsız • M13 ve M22 | Fiziksel uygunluk, kanıt tazeliği ve komut yetkisi | Kabul, doğrulanmış alternatif veya ret |

### İlk çalışan sürümde hangi karar öğrenilmiş olacak?
Üst katmanda kurallı durum makinesi, orta katmanda mevcut uyumlu CVaR-PPO ve GRU seçicisi, altta önceden belirlenmiş maliyet profilleri kullanılır. Böylece hiyerarşik karar vermenin etkisi yeni ağırlıklar olmadan ölçülür. Sonuç raporunda bu sürüm “kurallı üst politika ve öğrenilmiş aday seçimi” olarak adlandırılmalı. Tam öğrenilmiş çok düzeyli HRL iddiası için ayrı politika kanıtı gerekir.

### Bir davranış ne kadar süre geçerli?
Her davranış için giriş koşulu, sürdürme koşulu, normal çıkış, azami beklemede yapılacak değerlendirme ve acil kesme tanımlanır. Örneğin YIELD, çatışma bölgesindeki aktörün geçiş hakkı sürdükçe korunur. Süre dolunca M24 yeniden değerlendirme ister. Hareket izni yeni kanıta bağlıdır. Kritik bir tehlike, üst katmanın sıradaki planlı güncellemesini beklemez.

### Zaman ölçekleri
Başlangıç deneyi davranış değerlendirmesinde 2–5 Hz, yörünge yenilemede 10 Hz ve kontrol ile yetkide 20 Hz hedefler. Bunlar önerilen çağrı hızlarıdır. Aynı adayı 10 Hz’de yeniden değerlendirmek 10 yeni model cevabı anlamına gelmez. CARLA’nın fizik adımı ve gerçek komut sayısı ayrıca ölçülür.

## 07 · M11’in rolü ve dört alternatif deney
Mevcut seçicinin eylemi bir aday kimliğidir. Adayın havuzdaki sırası değişse bile karar kaydı özgün üreticiye geri bağlanmalıdır. GRU durumunun hangi geçmişten geldiği tutulur. Oturum değişiminde bellek sıfırlanır.

### Mevcut politika nasıl korunur?
Yerel referans seçici ilerleme, rota sapması, açıklık, belirsizlik, yanal ivme, eğrilik, jerk ve takip özelliklerini kullanıyor. Yüklenen ağırlığın beklediği özellik sırası, boyut, normalizasyon ve maske ayrı doğrulanır. GTRS başlıkları kendiliğinden yeni girişler olarak eklenemez. Önce ayrı bir sıralayıcı olarak çalışır. Uyumlu bağlantı bulunamazsa M11 ve GTRS yan yana puanlanır.

| Kol | Ağırlıklar değişmeden yapılacak deney | Ölçülecek zarar |
|---|---|---|
| C1 • Davranış | Aynı izinli adaylarla iki veya üç tercih profilini ayrı oynat | Gereksiz duruş ve erken kalkış |
| C2 • NMPC | Sabit katalog üyelerini ayrı koş, sonra kurallı geçişi sınayıp karşılaştır | Ani komut, sık profil değişimi, süre aşımı |
| C3 • Örnek bütçesi | Toplam hesap sabitken iki üretici arasındaki kotayı tazelik ve kapsamayla değiştir | Bir üreticinin dışlanması, aday yaşlanması |
| C4 • Eleştirmen | Mevcut değer çıktısının kapsamını doğrula, gerçekleşen maliyetle karşılaştır | Çifte risk cezası ve yanlı değer |

### Risk duyarlılığı neyi değiştirecek?
Ortalama ilerleme ile maliyet dağılımının kötü ucunu birlikte raporlarız. CVaR90 için aynı tanımlı maliyet dağılımının en kötü %10’luk bölümüne bakılır. Kısa kayıtlar için örnek sayısı ve belirsizlik gösterilir. Geçmiş ve yeni maliyet ölçekleri karıştırılmaz. Fiziksel ihlal kabul edilebilir bir puan takası olarak kullanılamaz.

> C1–C4 aynı anda M11’e yüklenmeyecek. Önce sabit profil, sonra kurallı seçim, ancak uyumlu politika varsa öğrenilmiş seçim karşılaştırılacak. Aday indeksini doğrudan bir kontrol ağırlığına çevirmeyeceğiz.

## 08 · Davranış, görünürlük ve donma
M24 davranış planı, M31 görüş değerlendirmesi ve M34 toparlanma yöneticisi birlikte çalışır. Durmak bazen doğru karardır. Donma ölçümü yalnız ilerlemenin izinli ve fiziksel olarak mümkün olduğu sürelerde anlamlıdır.

| Durum | Aracın yapacağı iş | Çıkış için gerekli kanıt |
|---|---|---|
| CRUISE / FOLLOW | Rota veya öndeki aktörü izle | Yaklaşan çatışma, engel veya duruş |
| APPROACH | Duruş noktasını ve görüş mesafesini belirle | Geçiş izni veya yol verme gereği |
| YIELD / HOLD | Önceliği koru, gerekirse duruşu tut | Güncel ışık ve çatışma bölgesi bilgisi |
| OBSERVE | Görüşü ve gizli aktör olasılığını yeniden değerlendir | Doğrulanmış hareket koridoru |
| CREEP | İzinli kısa mesafe içinde görüş kazan | Yeni görüş, sınır sonu veya tehlike |
| RELEASE | Kalkışı izleyerek normal takibe dön | Beklenen hareket ve geçerli plan |
| BLOCKED / REPLAN | Engel ile plan eksikliğini ayır | Yeni, geçerli ve erişilebilir plan |

### Kavşakta görüş kapalıysa
Autoware kavşak ve kör nokta mantığından duruş çizgisi, çatışma bölgesi ve görünürlük hesabını alırız. Harita topolojisi ile gerçek kamera görüşü ayrı girdilerdir. Park etmiş araç arkasında görünmeyen alan boş kabul edilemez. CREEP için geçiş kuralının izin verdiği ve gerektiğinde içinde durulabilen sınırlı koridor aranır. Kırmızı kilidi, yaya önceliği veya kanıt kaybı bu kararı keser.

### Donmanın kök nedenini ayırmak
HOLD sürüyorsa M06 kanıtları ve M24 çıkış koşulları incelenir. RELEASE verilmiş ancak M13 yol bulamamışsa adaylar ve rota kontrol edilir. M22 yetki vermiş ve araç hareket etmemişse M15 kalibrasyonu ile aktüatör cevabı karşılaştırılır. SENSOR_DEGRADED, RECOVERY ve EMERGENCY olaylarının başlangıç ve bitişleri ayrı kaydedilir.


## 09 · Flow ve Diffusion aday havuzu
M07 ve M08’in başarısını toplam yörünge sayısı üzerinden okumak yanıltıcı olabilir. Önceki Flow ölçümlerinden birinde adaylar arası ortalama ayrım 0,0529 metre ve ortalama davranış sayısı birdi. Aynı manevranın altı yakın örneğini üretmek, yol verme seçeneği eksikliğini gidermez.

### Önce gerçek üreticiyi doğrulamak
M07’de Qwen-Drive planlama uzmanının, M08’de ReCogDrive VLM ve difüzyon planlayıcısının ağırlık ve görüntü özetleri aday kaydına yazılır. Özgün ön kamera okuyucusu ile yerel üç görüş adaptörü ayrı karşılaştırılır. Aynı tohumla görüntü ve rota girdilerini tek tek değiştirip ara özellikleri izleriz. Rota şablonları ve modelden gelen noktalar ayrı ailelerdir.

### M09 adayları nasıl birleştirir?
Her yol özgün örnekleriyle saklanır. Puanlama için ortak karar anına ve koordinat sistemine taşınmış kopya hazırlanır. Açı süreksizlikleri giderilir, desteklenen zaman aralığı işaretlenir. Yakın geometriler zaman profili de karşılaştırılarak kümelenir. Aynı çizgi üzerinde erken duruş ile geç duruş farklı adaylar olabilir. Kaynak kimliği ve maske, sıralama değişse bile korunur.

| Üretim deneyi | Sabit tutulan | Beklenen bilgi |
|---|---|---|
| Flow hedef çeşitliliği | Görüntü ve örnek sayısı | Yeni yasal ve izlenebilir manevra var mı? |
| ReCogDrive / DiffusionDrive | Aynı sahne ve süre bütçesi | Hangi zor sahneyi ikinci uzman kurtarıyor? |
| DDIM 2–5 ve uyumlu DPM-Solver | Aynı giriş, başlangıç gürültüsü ve değerlendirme | Hız kazancı aday tavanını düşürüyor mu? |
| Kota ve K taraması | Toplam süre veya toplam aday sayısı | Her ek örneğin marjinal katkısı ne? |

### Davranış kapsamı
Şerit takibi, hızlanma, konforlu fren, aralık koruma, yol verme, kontrollü ilerleme, yasal kaçınma ve duruş kapsaması izlenir. Destek varsa risk ve sürülebilir alan güdümü ayrı denenir. Önceki DDIM 5→2 denemesinde başlık 171’den 70 ms’ye inerken v2 aday tavanı 78,83’ten 75,00’a düştü. Bu nedenle süre ve kalite birlikte raporlanır.

## 10 · Fiziksel ön eleme ve GTRS sıralaması
M25, M13’ün ucuz ön kontrol işlevini temsil eder. Eksik zaman dizisi, geçersiz koordinat veya kesin yol dışı gibi açık hataları işaretler. Hız yeniden planlanınca düzelebilecek bir adayın erken elenmesi ilerleme kaybına yol açabilir.

### GTRS-Aug adaptörü
M09’dan alınan kopya 4 saniye boyunca 0,1 saniyelik aralıklarla x, y ve yön açısı biçimine getirilir. Beklenen dizi B × K × 40 × 3’tür. İlk örneğin zamanı, yön ekseni, açı sarması ve duruşta yön korunumu özgün okuyucuyla kıyaslanır. Sekiz noktayı kırk noktaya genişletmek ek gözlem sağlamaz.

Önce tam kamera okuyucusu çalıştırılır. Yerel üç görüşün eşdeğerliği giriş tensörü ve aday sırası üzerinden gösterilmeden ortak sonuç verilmez. Sözlük ve harici adaylar aynı geçişte işlenirse yalnız harici K satırının ilk aşama başlıkları alınır. Sözlükteki bir yörünge veya sonradan değiştirilmiş bir yol M13 onay zincirine gizlice giremez.

### M10 kararını hangi sinyaller açıklar?
İlerleme, çarpışmaya kalan süre, sürülebilir alan, şerit, trafik ışığı, konfor, kontrol uygulanabilirliği, belirsizlik ve toparlanma maliyeti ayrı tutulur. GTRS puanı doğrudan iki saniyelik temas olasılığı olarak yorumlanmaz. Teste ait gelecek PDM etiketleri çıkarım sırasında okunamaz.

| Dört geliştirme klibi | N8 | Çiftli seçici | Havuzun en iyisi |
|---|---:|---:|---:|
| NAVSIM v1 | 90,35 | 90,87 | 91,73 |
| NAVSIM v2 ilk aşama | 94,08 | 94,13 | 94,17 |

### Üreticiye mi seçiciye mi yatırım yapılacak?
Her sahnede en iyi geçerli aday ile seçilen arasındaki puan farkı hesaplanır. İyi aday hiç oluşmuyorsa M07–M09, iyi aday erken eleniyorsa M25, havuzda kalıp seçilmiyorsa M10–M11 incelenir. Dört klipteki küçük v2 farkı bütün NAVSIM’e genellenemez. N1, N5, N8, çiftli seçici ve GTRS aynı havuzda, durgun ve hareketli dilimlerde ayrı raporlanır.

## 11 · Gelecek tahmini, risk ve dünya modeli
M23’teki basit hareket tahmini her yeni uzman için ortak karşılaştırmadır. Önce gerçek hatanın yanlış hareket tahmininden mi, görünmeyen bölgeden mi, aday eksikliğinden mi geldiğini belirleriz.

### M26 • WoTE
WoTE ilk aşamada kendi 256 prototipi üzerinde çalışır. τDRIVE adaylarıyla en yakın prototip arasında konum, yön ve zaman farkı ölçülür. Yakın bir örnek bulunamıyorsa o prototipin puanı adaya aktarılmaz. Kendi aday ailesinde başarılı olan bir modeli harici K=12 sıralayıcısı olarak kullanabilmek için ayrıca uyumluluk deneyi gerekir.

### M30 • FIERY ve çoklu gelecekler
FIERY’nin gelecekte dolu olabilecek alanları belirten çıktısı, aktör kimliği taşıyan M23 izleriyle karşılaştırılır. Sensör yerleşimi ve görüntü geometrisi doğrulanır. Bir aracın bulunabileceği alan ile bizim frenimize nasıl tepki vereceği farklı sorulardır. Ego eylemine koşullu tahmin ancak modeli farklı ego eylemleriyle çalıştırıp tutarlı karşılık alabildiğimizde raporlanır.

### M31–M33 • belirsizliğin karara taşınması
Görüş engeli, veri dağılımı dışına çıkma ve tahmin uyuşmazlığı ayrı nedenler olarak kayda geçer. Dağılım dışı uyarı yeniden inceleme tetikleyebilir. Komutun fiziksel yetkisini M22 belirler. Semantik doğruluk ile fiziksel temas riski için ayrı hedefler, ayrı güvenilirlik eğrileri ve uygun durumda Brier skoru kullanılır.

| Hata örneği | Karşılaştırma | Başarı göstergesi |
|---|---|---|
| Öndeki araç ani duruyor | Sabit hız / çoklu hareket | Kaçırılan tehlike ve gereksiz fren |
| Örtülü yaya | Görüş maskesi açık / kapalı | Yanlış açık koridor ve bekleme süresi |
| Kamera bozuluyor | M33 açık / kapalı | Yakalanan bozulma, yanlış alarm ve yaş |
| Yeni ego manevrası | Aynı sahnede alternatif plan | Tahmin kapsaması ve tutarlılık |

> İki saniyelik gelecek gözlemi eksik kalan örnek sansürlü tutulur. Kayıt bitiminden sonra temas olmadığı varsayılmaz. Gölge uzman ancak bağımsız sahnelerde katkı ve süre bütçesi birlikte doğrulanınca karar zincirine alınır.

## 12 · M12, M27 ve tam M13 onayı
M12 seçilmiş adayın izin verilen düzeltmesini üretir. M27 bütün referans boyunca hızın nasıl değişeceğini planlar. M14-B ise gerçekleşen araç durumuna göre bu planın kısa vadeli takibini çözer. Bu üç adımın aynı frenleme isteğini tekrar tekrar uygulamaması gerekir.

### M12 • düzeltme sınırı
Özgün adayı ve değiştirilen örnekleri birbirine bağlarız. İlk deneyde yanal düzeltme kapalıyken sınırlı hız ve zaman düzenlemesi ölçülür. İkinci deneyde yanal düzeltmenin etkisi izole edilir. Sınır aşılırsa özgün aday tekrar değerlendirilir. Düzeltmenin kabul edilmemesi özgün yola otomatik onay vermez.

### M27 • yol boyunca hız planı
CommonRoad Velocity Planner’ın doğrusal programlama yaklaşımı ilk adaydır. Autoware Velocity Smoother karşılaştırma sağlar. Yol yay uzunluğu s ile örneklenir. Yol limiti, davranış, eğrilik, görüş, öndeki araç ve duruş için ayrı hız tavanları üretilir. Her noktada en düşük tavanın kaynağı saklanır.

~~~
v_eğri(s) = √[ a_y,bütçe(s) / max(|κ(s)|, ε) ]
v_tavan(s) = min(v_yol, v_davranış, v_eğri, v_görüş, v_takip, v_duruş)
v_sonraki² ≤ v_şimdi² + 2 a_izin Δs
v_şimdi²   ≤ v_sonraki² + 2 b_izin Δs
~~~

Burada κ eğrilik, ε sayısal koruma, b_izin izinli yavaşlama büyüklüğüdür. İleri geçiş erişilebilir hızlanmayı, geri geçiş yaklaşan duruş veya viraj için gereken yavaşlamayı sınırlar. Ardından zamanlı profil, jerk ve başlangıç ivmesi birlikte değerlendirilir. Varsayılan çözücü gevşetmeleri dış fizik sınırlarını geçersiz kılamaz.

### M13 • ikinci kontrol niçin gerekli?
Aynı çizgiyi bir saniye geç izleyen araç, daha önce önünden geçtiği yayayla aynı anda kesişim noktasına gelebilir. M13 yeni zamanlarla süpürülmüş araç alanını, şerit ve yol sınırını, aktör açıklığını ve duruş olanağını yeniden hesaplar. CommonRoad Drivability Checker ikinci çevrimdışı görüş sağlar. M14 yalnız onaylanan örneklerin aynı zamanlı önekini tüketir.

## 13 · M29 ve M28 • aracı ölçerek başlamak
V2’nin kontrol karşılaştırmaları aynı temel araç tanımını paylaşmalıdır. Her CARLA blueprint’i, fizik yapılandırması, lastik ayarı, yol koşulu ve fizik adımı ayrı kimlikle kaydedilir. Başka bir araçta doğrulanmış parametreler doğrudan bizim araca atanmaz.

| Deney | Tahmin edilen özellik | Doğrulama |
|---|---|---|
| Gaz ve fren basamakları | Ölü bölge, kazanç, doyma ve gecikme | Ayrı hız diliminde ivme hatası |
| Direksiyon basamakları | Oran, zaman sabiti ve hız sınırı | Ölçülen açı ve yaw cevabı |
| Sinüzoidal direksiyon | Faz gecikmesi, genlik ve model hatası | Farklı frekans ve hız |
| Sabit yarıçaplı dönüş | Yanal kuvvet ve kayma davranışı | Yanal hız ve ivme |
| Serbest yavaşlama | Hıza bağlı direnç | Başka başlangıç hızı |
| Düşük tutunma, virajda fren | Birleşik kuvvet sınırı | Duruş, sapma ve tepe ivme |

### Ölçüm birimleri ve durum kestirimi
Dünya hız vektörü ölçüm anındaki araç açısıyla gövdeye çevrilir. Yanal hızın işareti, yaw hızı ve direksiyon yönü aynı manevrada sınanır. Gövde hızının türevi ile ivmeölçerin gövde bileşeni dönüş sırasında farklı olabilir. Kullanılan tanım hem dinamik modelde hem kayıtta belirtilir. Ham ölçüm korunur. Fiziksel sınırı aşan başlangıç için görünür bir hata kodu üretilir.

### Model ailesini seçmek
Kütle, aks uzaklığı ve elde edilebilen fizik parametreleri CARLA’dan okunur. Atalet ve lastik rijitliği gibi belirsiz değerler için farklı manevralar gerekir. Doğrusal lastik, Fiala ve Pacejka aynı 0,1 / 0,5 / 1 saniyelik öngörü görevlerinde karşılaştırılır. Daha karmaşık model ancak ayrılmış kayıtta hata azalıyor ve hesap bütçesi korunuyorsa seçilir.

### Kalibrasyon ve doğrulama ayrımı
Parametre çıkarılan sürüş ile kalite ölçülen sürüş farklı tutulur. Yük, hız ve tutunma değiştiğinde belirsizlik aralığı raporlanır. Desteklenmeyen bir hız veya pedal aralığında sessiz ekstrapolasyon yapılmaz. Geri sürüş ayrı doğrulama gerektirir.

## 14 · M14-A • TUM yaklaşımıyla yanal NMPC
TUM-CONTROL birleşik yanal ve boyuna hareket için tasarlanmıştır. V2’de model, optimizasyon altyapısı ve ağırlık seçme yaklaşımını alacağız. Yalnız yanal harekete özgü problem tanımını τDRIVE için oluşturacağız.

### Durum, giriş ve dış parametre
~~~
x_A = [e_y, e_ψ, v_y, r, δ]       u_A = dδ/dt
p_A = [v_x(t), a_x(t), κ(t), μ, araç parametreleri, yol sınırları]
~~~

e_y yol normalindeki hata, e_ψ araç ile yol yönü farkı, v_y yanal hız, r yaw hızı, δ fiziksel ön teker açısıdır. M14-B’den gelen hız ve ivme dizileri zaman damgalı parametrelerdir. Hız sıfıra yaklaşırken kinematik tek iz modeline sürekli geçiş sınanır. Referansın farklı dalları arasında ani sıçramayı önlemek için yol üzerindeki ilerleme de takip edilir.

### Dinamik çekirdek
~~~
α_f = δ − atan2(v_y + l_f r, v_x)
α_r =   − atan2(v_y − l_r r, v_x)
m (dv_y/dt + r v_x) ≈ F_yf cosδ + F_yr
I_z dr/dt ≈ l_f F_yf cosδ − l_r F_yr
~~~

Bu ifadeler ileri hareketteki başlangıç modelidir. Boyuna kuvvet ve lastik doygunluğunun etkisi birleşik denetimde ayrıca sınanır. Düşük hız geçişi için örnek V1.1 aralığı 1–3 m/s’dir. Bu değerler ölçümle kontrol edilecek. Direksiyon gecikmesi belirginse komut açısı ile gerçekleşen açıyı ayıran bir aktüatör durumu eklenir.

### Amaç ve kısıtlar
Aşama maliyeti yanal hata, yön hatası, referans yaw hızından sapma, direksiyon hızı ve kontrol değişimini içerir. Terminal terim ufuk sonundaki hatayı sınırlar. Direksiyon açısı ve hızı, yol koridoru ve izinli yanal ivme optimizasyon probleminde görünür olmalıdır. Yalnız izinli konfor veya takip hedeflerine gevşeme verilir. Her gevşeme neden ve büyüklüğüyle kaydedilir.

> Karşılaştırma sırası sabit ağırlıklı yanal NMPC, araçla kalibre edilen model, katalog geçişi ve son olarak belirsizlik duyarlı varyanttır. Her basamakta aynı referans ve önceki komut kullanılır.

## 15 · Uyarlamalı kontrol ve çözücü tasarımı
TUM’un ağırlık seçimi yaklaşımında çevrimiçi karar, önceden değerlendirilen parametre kümeleri arasından yapılır. Bu düzen M11’in gelecekteki profil seçimi için anlamlı bir deney alanı sağlar.

| Profil | Öncelik | İzlenecek yan etki |
|---|---|---|
| Olağan takip | Yumuşak direksiyon ve az hata | Viraj girişinde gecikme |
| Viraj | Yanal ve yön hatasının erken azaltılması | Direksiyon salınımı |
| Hassas duruş | Düşük hızda yön korunumu | Sıfıra yakın açı sıçraması |
| Düşük tutunma | Daha muhafazakâr referans ve belirsizlik payı | Gereksiz ilerleme kaybı |

### Katalog nasıl çıkarılacak?
Geliştirme rotalarında sınır ihlali olan yapılandırmalar önce elenir. Optuna veya çok amaçlı Bayesçi arama ile kalanlarda takip hatası, jerk, hesap süresi ve ilerleme değerlendirilir. Bir ölçüyü iyileştirmek için diğerinden ödün vermek gereken çözümler Pareto kümesi oluşturur. Küçük bir temsilci küme önceden derlenir. Canlı adımda derleme yapılmaz.

### acados ve CasADi
Önce mevcut 10 × 100 ms ağ referans alınır. Ayrı bir deneyde ilk saniye 50 ms, sonraki iki saniye 100–200 ms adımlarla denenir. Onaylı yolun kalan geçerli süresi ufuktan kısaysa sentetik uzatma yapılmaz. Çözücü ve doğrulayıcı aynı zaman ağını okuyabilmelidir.

Önceki çözüm, geçen gerçek süreye göre kaydırılır. 50 ms sonra 100 ms’lik bütün aşamayı atlamak zaman hatası doğurabilir. Primal ve dual başlangıçlar yalnız aynı model, aktif profil ve uyumlu boyutlarda taşınır. Soğuk başlangıç, SQP-RTI, tam SQP, HPIPM, Hessian düzenleme, CONVEXIFY, Levenberg–Marquardt ve maliyet ölçekleri ayrı ölçülür.

### Robust ve stochastic seçenekler
Önce belirsizlik aralığı ölçülür. Ardından nominal ve stochastic NMPC karşılaştırılır. R²NMPC’nin elipsoidal belirsizlik yaklaşımı ayrı araştırma koludur. TUM depo açıklamasında bu uygulama henüz hazır olarak listelenmediğinden teslim edilmiş bileşen sayılmaz. Düşük tutunmada C19, normal yolda C01 ve sıfır hızda C03 birlikte izlenir.


## 16 · M14-B • jerk kontrollü boyuna MPC
Boyuna kontrol, M27’nin verdiği hız tavanı içinde kalırken öndeki araca, duruş çizgisine ve ölçülen ivmeye göre kısa vadeli hareketi günceller. openpilot’tan alınacak çekirdek, acados içinde boyuna konum, hız ve ivmeyi jerk girdisiyle öngören yapıdır. Kentsel trafik kuralları ve τDRIVE yetki sözleşmesi yerel uyarlamadır.

### Ayrık zamanlı çekirdek
Bir adım boyunca jerk sabit kabul edilirse, adım süresi h için düz yol üzerindeki başlangıç modeli aşağıdaki kapalı biçimi verir.

~~~
a[k+1] = a[k] + h j[k]
v[k+1] = v[k] + h a[k] + (h²/2) j[k]
s[k+1] = s[k] + h v[k] + (h²/2) a[k] + (h³/6) j[k]
~~~

Burada s referans boyunca ilerleme, v ilerleme hızı ve j ivmenin zamana göre değişimidir. Yüksek yanal hata veya keskin virajda gövde hızı ile yol üzerindeki ilerleme hızı farklılaşabilir. M14-C bu farkı ortak tahminde denetler. Ölçülen gaz ve fren gecikmesi önemliyse gecikmiş giriş kuyruğu veya ek aktüatör durumu kullanılır.

### Maliyet fonksiyonu
Hız referansından sapma, istenen takip aralığındaki hata, ivme, jerk ve önceki çözümle süreklilik ayrı terimlerdir. Duruş yaklaşırken durma çizgisinin aşılmaması ve terminal hız önem kazanır. Uzakta hızlı ilerleme ödülü, yakın bir çatışma noktasında zorunlu duruşu geçersiz kılamaz. Hız, ivme, jerk ve fiziksel fren kapasitesi sınırları her aşamada kontrol edilir.

### Uygulanabilir takip
M23’ten aynı koridordaki olası liderler ve zamanlı konum aralıkları alınır. Yol ayrımlarında salt Öklid yakınlığı ile lider seçilmez. Duran engel, hareketli lider, yol kesen aktör ve kırmızı ışık için ayrı kısıt nedenleri kaydedilir. Lider kimliği değiştiğinde aralık ve ivme sürekliliği incelenir.

> Çözücünün jerk girdisini sınırlamak gerçek aracın jerkini tek başına sınırlamaz. M15 dönüşümü, gecikme, komut devri ve CARLA’nın gerçekleşen ivmesi ayrı ölçülür.

## 17 · Takip mesafesi, duruş ve yeniden kalkış
Takip politikasında istenen aralık ile fiziksel olarak gerekli durma payı ayrı hesaplanır. Birincisi sürüş davranışını belirler. İkincisi fiziksel denetimin girdisidir.

### Takip ve frenleme
Tercih edilen aralık için başlangıç modeli d_tercih = d₀ + T v’dir. Burada d₀ durgun tampon mesafesi, T zaman aralığıdır. Kontrolcü önceki komut gecikmesini, öndeki aracın olası frenini, virajdaki azalan boyuna kapasiteyi ve görüş mesafesini de hesaba katar. TTC yalnız kapanma hızı pozitifken anlamlıdır. Duran iki araçta TTC tek başına yeterli karar vermez.

Örneğin öndeki araç şerit değiştirip durmuş bir aracı görünür kılarsa M23 yeni lideri ve belirsizliğini taşır. M27 erişilebilir hız tavanını yeniden çıkarır. M14-B yeni boyuna çözümü hesaplar. Uygulanabilir bir olağan plan bulunmadığında durum M22’ye gecikmeden bildirilir.

### Autoware’den alınan düşük hız mantığı
| Kip | Amaç | Çıkış denetimi |
|---|---|---|
| DRIVE | Hız planı ve takip aralığını izle | Duruş hedefi veya yeni engel |
| STOPPING | Fren gecikmesini ve son yaklaşmayı yönet | Hız ve duruş konumu birlikte uygun |
| STOPPED | Eğimde geri kaymayı ve sürüklenmeyi izle | M24 hareket izni ve geçerli koridor |
| STARTING | Pedal ölü bölgesinden kontrollü çık | Hareket ölçüldü veya tepki hatası oluştu |
| EMERGENCY | Bağımsız acil durum yoluna geçiş | Yetki katmanının yeniden değerlendirmesi |

### İki durum makinesi neden var?
M24’te HOLD, trafik koşullarına bağlı bir davranış kararıdır. Boyuna denetimde STOPPED ise aracın fiziksel durumunu anlatır. Araç durmuş olabilir, ancak kalkışa izin verilmemiş olabilir. Tersine M24 geçiş izni vermişken fren hâlâ çözülmemiş olabilir. Bu iki olay ayrı kaydedilince freezing’in planlama mı, kumanda mı kaynaklı olduğu anlaşılır.

Duruş çizgisine kalan mesafe, aşım, kalkış gecikmesi, gaz-fren geçiş sayısı ve geri kayma birlikte ölçülür. Duruşta biriken integral terimi için doyum önleme ve kip geçişinde durum eşleme uygulanır.

## 18 · M14-C • iki çözümün ortak denetimi
Kontrol problemlerini ayırmak lastik kuvvetlerini birbirinden bağımsız yapmaz. Yanal ve boyuna planlar aynı anda aynı araçta uygulanabilir olmalıdır. M14-C bu ilişkiyi ortak bir öngörü ve açık bir ret yolu ile yönetir.

### Bir çevrimde önerilen çözüm sırası
1. M13 kabul özetini, araç durumunu, profil kimliğini ve son tarihi sabitle. Önceki çevrimin uygulanmış komutunu oku.
2. M27 hız profili veya aynı referansa ait kaydırılmış geçerli hız tahmini ile M14-A’yı başlat. Yanal ivme ve direksiyon izi üret.
3. Yanal talep ve tutunma sınırından kalan boyuna kapasiteyi M14-B’ye ilet. Yeni hız, ivme ve ilerleme dizisini çöz.
4. Direksiyon ve boyuna diziyi ortak araç modeliyle tekrar yürüt. Yeni hızla oluşan yön, zaman, yanal ivme, aktör açıklığı ve duruş mesafesini denetle.
5. Uyuşmazlık varsa ve yeterli süre kalmışsa tek bir ek çözüm turunu dene. Bu önerilen başlangıç sınırı deneyle doğrulanacak. Onaylı yol veya zamanlama değişirse tam M13 yeniden çalışır.
6. Ortak denetim başarısızsa iki yarım komutu birleştirme. Gerekçeyi ve kalan süreyi M22’ye ilet. Yalnız güncel, bağımsız doğrulanmış alternatif değerlendirilebilir.

### İlk fiziksel yaklaşım
~~~
ρ[k] = (a_x[k] / A_x[k])² + (a_y[k] / A_y[k])²
Ortak ön koşul     ρ[k] ≤ 1       her tahmin adımında
~~~

A_x ve A_y pozitif, o adıma ait ölçülmüş kapasite büyüklükleridir. Gaz ve fren için farklı sınırlar gerekebilir. Sıfır, bilinmeyen veya geçersiz kapasite hesap hatası olarak ele alınır. Basitleştirilmiş elips, aks yükü ve yüksek kayma etkilerini tam temsil etmez. Ayrı araç deneylerinde doğrulanır.

### Örnek yorum
Yanal talep kendi kapasitesinin %80’ine çıkarsa bu yaklaşık model boyuna kapasitenin en çok %60’ını bırakır. M14-B önceki fren planını hâlâ izleyemiyorsa yapılacak ilk inceleme, viraja giriş hızının daha erken azaltılıp azaltılamayacağıdır. Komutu son anda kırpmak zamanlı koridoru geçersiz kılabilir.

## 19 · M15 ve M22 • komuttan gerçekleşen harekete
M14’ün önerdiği fiziksel komut ile CARLA’nın aldığı gaz, fren ve direksiyon değerleri arasında ölçülebilir bir dönüşüm gerekir. Yetki, son dönüştürülmüş komutla ilişkilendirilir.

### M15-A • direksiyon
Direksiyon hızı kontrol aralığı boyunca uygulanarak hedef fiziksel açı elde edilir. Araç başına direksiyon oranı, açı sınırı, hız bağımlılığı ve gecikme ile normalize edilmiş komut hesaplanır. Başlangıç durumunda gönderilmiş son istek yerine mümkün olduğunda gerçekleşen direksiyon ölçümü kullanılır.

### M15-B • gaz ve fren
Apollo’nun kalibrasyon tablosu yaklaşımı ve Autoware’in pedal haritalama araçları örnek alınır. Hız ve istenen ivme üzerinden tek bir pedal isteği hesaplanır. Eğim, direnç, ölü bölge ve gecikme telafisinin hangi katmanda yapıldığı kayıtlıdır. Çifte telafiye izin verilmez. İvme izleme hatası için küçük geri besleme düzeltmesi ayrı deneydir.

Mevcut %55 NMPC ve %45 hız geri beslemesi ile 0,22 gaz ofseti referans koşusunda korunur. Önce tablo değişir, ardından karışımın kaldırılması ayrı sınanır. MPC, PID ve harita aynı pedala bağımsız komut vermez. PID bazı deneylerde tam boyuna kontrolcü, bazı deneylerde sınırlı takip düzeltmesidir. Bu roller ayrı kimlik taşır.

### M22 • son yetki
M22 nesil, zaman, kabul kimliği, komut özeti, kanıt ve fiziksel sınırları kontrol eder. M15 yetki verilen değerleri değiştirmeden bir kez gönderir. Gönderimden önce son tarih tekrar denetlenir. Komutun uygulanma dönüşü de kaydedilir. Yetki anının zamanında olması uygulamanın da zamanında tamamlandığını garanti etmez.

| Durum | Beklenen kayıt |
|---|---|
| Ana komut kabul | İki çözüm → ortak kontrol → yetki → tek yazım |
| Ana komut ret | Neden, doğrulanmış alternatifin kimliği ve sonucu |
| Geçerli alternatif yok | Bağımsız ret/acil durum olayı, olağan kabulden ayrı sayaç |
| Eski nesil veya ikinci yazım | Engellenen girişim ve ilgili çevrim |

> Ruckig veya benzeri geçiş yumuşatma yalnız olağan devirlerde değerlendirilir. Acil fren bu işlemi beklemez. Yetkiden sonra yapılan bir değişiklik yeni bir komut sayılır.

## 20 · Uçtan uca örnek • görüşü kapalı virajlı kavşak
Bu örnek tasarımın nasıl işleyeceğini anlatır. Ölçülmüş bir V2 sürüşü değildir. Araç, önünde yavaşlayan bir otomobil ve sağında görüşü kapatan bir araç bulunan kavşağa yaklaşıyor.

### 1 • İlk yaklaşma
M01 eşzamanlı görüntü ve ego durumunu üretir. M02 ön aracı ve duruş çizgisini algılar. M31 park etmiş aracın arkasını görünmeyen bölge olarak işaretler. Qwen’in önceki “yol açık” yanıtının yaşı sınırı aşmıştır. M06 bu yanıtı destek olarak kullanmaz. M24 APPROACH durumuna geçer.

### 2 • Havuz ve seçim
Flow’dan takip ve yavaşlama, Diffusion’dan farklı bir duruş noktası içeren adaylar geldiğini varsayalım. M25 kesin şerit ihlali içeren bir yolu eler. M10 kalan adayların ilerleme, takip ve açıklık özelliklerini hazırlar. Gölgedeki GTRS farklı bir yol seçse bile yetkili M11 seçimi ayrıca kaydedilir. M12 küçük bir zaman düzeltmesi önerir.

### 3 • Viraja giriş ve duruş
M27 eğrilik, öndeki aracın frenlemesi ve görünür mesafeye göre yavaşlamayı başlatır. M13 yeni zamanlı yolun çatışma bölgesine girmeden durabildiğini kontrol eder. M14-A virajdaki yanal talebi hesaplar. M14-B kalan kapasitede fren profilini çözer. M14-C birleşik durumda fren mesafesini ve koridoru doğrular. Son pedal isteği M22’den geçerek M15’e döner.

### 4 • Bekleme ve yeniden hareket
Öndeki araç ilerlese bile görüş hâlâ kapalıysa yalnızca liderin gitmesi kalkış izni oluşturmaz. M24 OBSERVE durumundadır. Geçiş izinli ve duruş koridoru doğrulanmışsa kısa CREEP düşünülebilir. Bir yaya görünürse hareket izni derhal yeniden değerlendirilir. Geçiş uygun hale geldiğinde STARTING pedal tepkisini, M34 ise ilerlemenin gerçekten başladığını izler.

### 5 • Aynı olaydan ne öğreneceğiz?
M18 tek bir girdiyi değiştirerek tekrar oynatır. Örneğin eski Qwen cevabını tamamen kaldırdığında seçim aynı kalmalı. Görüş maskesini değiştirdiğinde davranışın nerede değiştiği belirlenir. Yetki engellenmişse açıklamada hangi denetimin müdahale ettiği yer alır. Her sonuç, girdisi ve son komutuyla birlikte saklanır.

## 21 · M16 • mevcut ortamda zaman ve kaynak bütçesi
Runtime taşınmadan yapılacak işler, işin ne zaman başlatıldığı, ne kadar sürdüğü ve hangi sonucun tüketildiği üzerinedir. 20 Hz kontrol çevrimi 50 ms’dir. Projenin canlı P95 hedefi 25 ms, gerçek P3 hedefi 50 ms’dir. Bunlar farklı ölçüm kapsamlarıyla raporlanır.

| Profil | Deney koşulu | Raporlanacak ayrım |
|---|---|---|
| P0 | Simülasyon model sonucunu bekleyebilir | Kalite tavanı ve gerçek geçen süre |
| P1 | Üreticiler farklı anlarda cevap verir | Taze katılım, kalan ufuk ve kuyruk |
| P2 | M05 kompakt semantik rolünü üstlenir | Algı dahil süre ve semantik kayıp |
| P3 | Olayla tetiklenen uzmanlar | Gerçek GPU çağrısı, atlanan işler ve açlık |

### Ağır modelin kontrol döngüsüyle ilişkisi
Altı adaylı Qwen geliştirme ölçümünde ortalama süre 2,345 saniyeydi. Bu yaklaşık 47 kontrol çevrimidir. Aynı isteği arka planda yürütmek yanıtın yaşını küçültmez. 0,5 saniyelik yaş bütçesini aşan yanıt danışmanlık kaydında kalır. İki üretici gerçekten taze çıktı vermeden tam canlı çift üretici iddiası kurulamaz.

### Taşıma gerektirmeyen iyileştirmeler
M10 ve M13 geometri işlemleri toplu NumPy hesaplarıyla karşılaştırılır. Rota segmentleri için alt sınır elemesi, çarpışma ön kontrolü ve önceden hesaplanmış sabitler denenir. Tüm hızlandırmalarda sınırdaki örnekler için sayısal eşitlik, ret gerekçesi ve seçili aday kontrol edilir. Önceki rota hızlandırması süreyi düşürürken ilerleme ve jerk sonuçları kötüleşmişti.

M17 sınırlı bellek tamponu ve parçalı disk yazımı kullanabilir. Tampon dolduğunda kaybolan kayıtlar görünür sayılır. Yeniden üretim için kritik karar izi eksikse koşu eksik işaretlenir. Çalışma süresine göre RAM eğimi, kuyruk uzunluğu, CPU/GPU kullanımı, P50, P95, P99 ve en kötü bilgi yaşı raporlanır.

> Gecikme testleri 0, 10, 30, 60, 100 ms ile başlar. Zamanlayıcı için 200 ve 500 ms stres eklenir. Eski nesil, tekrarlı çıktı, kesilen işçi, NaN ve bitmiş ufuk ayrı hata türleridir.


## 22 · Karar izleri, uzmanlar ve regresyon
M17 her kararın gözlemden yazıma kadar ebeveyn ilişkilerini tutar. M18 bu iz üzerinde tek değişkenli müdahaleler yapar. M19 performans ile belirsizliği raporlar. M20 ve M21 hangi bağımsız örneğin hangi sorunu tekrar üretebildiğini saklar.

### M17 ve M18 • açıklamanın doğruluğu
M11 aday indeksini değiştirdiğimizde ilk farklılaşan noktayı ararız. M12 iki adayı aynı yola düzelttiyse sonuç burada açıklanır. M13 yeni yolu elediyse ret nedeni görünür. M14 aynı komutu bulduysa bunun hareket ufkundaki benzerlikten gelip gelmediği kontrol edilir. Bir kayıt zincirinin eksiksiz olması, onaylanan geometrinin aynen kullanıldığını tek başına kanıtlamaz.

İlgisiz metin alanı, gerçek manevra tercihi, yanlış ufuk, profil kimliği ve tehlikeli müdahale ayrı kontrollerdir. Açıklanabilirlik örneklerini 30’dan 150’ye genişletme hedefinde aynı olayın tekrarı yeni sahne sayılmaz. Her açıklamanın hangi kanıta dayandığı ve müdahalenin son komuta kadar ulaşıp ulaşmadığı belirtilir.

### M20 ve M35 • uzman karşılaştırması
CaRL, Think2Drive yeniden uygulaması ve TransFuser++ aynı simülasyon başlangıcında farklı eylem örnekleri sağlayabilir. AutoE2E, SimLingo, UniAD ve Bench2DriveZoo ajanları kamera ve veri koşulları uyduğunda karşılaştırılır. Ayrıcalıklı harita veya gerçek aktör durumu kullanan uzmanlar ayrı tabloda tutulur. Hazır uzmanlar M11’in aday uzayında çalışmıyorsa doğrudan yer değişimi yapılmaz. Damıtma bu sürümde başlatılmaz.

### M21, M36 ve M38 • hata arşivi
| İlk ayrışma | İncelenecek bileşen |
|---|---|
| Doğru davranış havuzda yok | M07, M08 ve M09 |
| İyi aday kayboldu veya seçilmedi | M25 ve M10–M11 |
| Onaylanan yol değişti | M12, M27 ve M13→M14 |
| Komut üretilemedi veya izlenemedi | M14, M15, M28 ve M29 |
| Bilgi geç veya çelişkili | M02–M06, M16 ve M23 |

Bench2Drive-Robust ile kamera bozulması ve gecikme eşli sınanır. AlpaSim ayrı uyumluluk koludur. CARLA ile tek puanda birleştirilmez. C13 temas kaydında aktör kimliği, tür, darbe ve olay karesi aranır.

## 23 · Alternatif kontrolcülerin karşılaştırılması
Yeni katmanın yararını ölçmek için önce aynı girişleri bütün kontrolcülere taşıyan bir arayüz kurulur. Her kol ölçülen durum, zamanlı yol, aktör kanıtı, önceki uygulanan komut, fizik sınırları ve son tarih alır. Ortak çıktı zamanlı komut, öngörülen durumlar, durum kodu ve süre kaydıdır.

| Kol | Düzen | Yanıtladığı soru |
|---|---|---|
| K0 | Tarihsel birleşik NMPC | Eski performans yeniden üretilebiliyor mu? |
| K1 | Kalibre edilmiş birleşik NMPC | Sadece araç ve aktüatör eşlemesi ne kazandırıyor? |
| K2 | LTV-MPC + Autoware tarzı PID | Daha küçük yanal problem yeterli mi? |
| K3 | nuPlan LQR + aynı boyuna referans | Karmaşık yanal modelin marjinal katkısı ne? |
| K4 | Yanal NMPC + aynı PID | Dinamik yanal kontrol ayrıştırmayı iyileştiriyor mu? |
| K5 | Yanal NMPC + jerk MPC + M14-C | Boyuna MPC takip ve konforu değiştiriyor mu? |
| K6 | K5 + profil kataloğu | Ağırlık değişiminin değeri ve geçiş maliyeti ne? |
| K7 | K5 + belirsizlik modeli | C19 ve model sapmasına dayanıklılık değişiyor mu? |

### İkinci sıra araştırma kolları
MPPI-Generic ile örnekleme tabanlı kontrol, mevcut GPU kaynakları izin verdiğinde gölge deneyidir. MPCC ilerleme ve geometriyi birlikte seçebildiği için değiştirdiği referansı tam M13’e geri göndermelidir. Pure Pursuit + PID, IDM takip modeli ve Apollo kademeli PID basit karşılaştırmalardır. Stochastic veya robust boyuna MPC için önce lider ve aktüatör belirsizliği ölçülür.

### Sonuç nasıl okunacak?
K4 ile K5 aynı yanal kontrolcü ve pedal haritasıyla karşılaştırılır. K1 ve K5 aynı kalibrasyon, hız planı ve fizik değerlendirmesini paylaşır. İlk deney kayıtlı sabit girdilerle karar farkını, ikincisi kapalı çevrimde gelecekteki durumların nasıl değiştiğini gösterir. K5 başarısız olursa ayrıştırılmış katman varsayılan yapılmaz. Bu kodlar V2 deney kimlikleridir.

## 24 · Uygulama dalgaları ve geri dönüş
Her dalga bir öncekinin ölçülebilir çıktısını kullanır. Değişiklikler yapılandırmadan ayrı açılıp kapanır. Eski kontrol yoluna dönüş yalnız yeni ve geçerli bir karar çevriminde, aynı yetki kurallarıyla yapılır.

| Dalga | Teslim edilecek iş | Geçiş için incelenecek kanıt |
|---|---|---|
| 0 • Referans | K0, giriş kimlikleri, tam karar izi | Aynı girdide aynı karar, gerçek ve sentetik aday ayrımı |
| 1 • Fizik | M29 ölçümleri, M28 ve M15 tabloları | Ayrı rotada tahmin hatası, duruş ve tepki |
| 2 • Hız | M27, M12 sınırı ve tam M13 | Koridor, zaman eşitliği, fren olanağı |
| 3 • Kontrol | K1–K5 ve ortak denetim | İz hatası, süre, ret ve yanlış yetki |
| 4 • Davranış | M24, M31, M34 ve C1–C2 | Donma, hatalı kalkış ve geçiş jerkleri |
| 5 • Adaylar | M07–M10, M25 ve GTRS | Geçerli tavan, seçici farkı, uzman katkısı |
| 6 • Gelecek | M23, M26, M30, M32–M33 | Hangi sahnelerde basit tahmin geçildi? |
| 7 • Ölçek | C3–C4, M16–M21, M35–M38 | Gerçek P3, stres, iz bütünlüğü ve regresyon |

### İlk karar verdiren deney
CARLA’da mevcut ve ölçülmüş pedal haritası, mevcut ve M27 hız profili ile çaprazlanır. Dört koşul aynı araç, dünya kurulumu, rota ve 42/43/44 tohumlarıyla başlar. Birlikte etkinin her metrikteki değeri y11 − y10 − y01 + y00 olarak hesaplanır. Ardından sonuç başka rota ve araç koşullarında sınanır.

### Diğer eşli deneyler
Ölçülen durum × pedal tablosu, hız planı × olağan komut devri, M02 × M06 histerezisi, M25 × M10, Flow hedefleri × Diffusion uzmanı, C1 × M12 zaman düzeltmesi, M05 × M16 tetikleme ve M23 × M13 süpürülmüş alan kontrolü ayrı çalıştırılır. Yeni yetki hatası, doğrulanmamış yol veya geciken acil müdahale görüldüğünde ilgili kol durdurulur.

## 25 · Ölçüm ve sürüm kabulü
V2’nin kabulü ortalama bir puana bağlanmaz. Önce komut yetkisi ve fiziksel uygunluk, sonra süre ve görev tamamlama, ardından konfor ve kaynak maliyeti incelenir. Aşağıdaki sayılar önceki proje hedefleridir.

| Ölçüt | Son geliştirme bulgusu | Proje hedefi |
|---|---|---|
| Canlı çevrim P95 | En hızlı kol 35,077 ms | ≤25 ms |
| Gerçek P3 | Tam ölçüm eksik | ≤50 ms |
| Bilgi yaşı | Qwen altı aday ort. 2,345 s | ≤0,5 s |
| Yanal ivme tepe | Tüm kısa koşularda 7,349 m/s² | ≤4 m/s² |
| Boyuna jerk P95 | W0 birleşik 94,076 m/s³ | ≤50 m/s³ |
| Yetki, yol ve iz | Doğrudan kolda dört şerit ihlali, yol kanıtı açık | Sıfır yetki ve iz hatası |
| CARLA ilerleme | 12 kısa bölümde tam bitiş yok | Tam rota protokolünde RC ≥%85 hedefi |

### Ölçüm tanımları
Ham boyuna jerk, ardışık geçerli ivme ölçümlerinin farkının gerçek zaman farkına bölünmesidir. İlk kare tanımsızdır. Her bölümün P95’i ve birleşik mutlak jerk P95 ayrı verilir. Yanal tepe, tüm geçerli karelerdeki mutlak maksimumdur. Düşük jerk uğruna acil tepkiyi geciktiren bir kol kabul edilmez.

RC rota tamamlama oranı, DS sürüş puanıdır. İhlaller, duruş mesafesi, yanal takip RMSE’si, yön hatası, hız hatası, kalkış gecikmesi, M22 alternatif oranı ve kilometre başına olay raporlanır. 0,553 km’de sıfır temas gözlemi üstünlük kanıtı oluşturmaz.

### İstatistik ve veri ayrımı
Tohumlar sahne içinde gruplanır. Eşli farklar ve güven aralıkları bağımsız sahne veya oturum düzeyinde hesaplanır. Çoklu karşılaştırmada Holm düzeltmesi uygulanır. Dört klipte v1 seçici farkı +0,521 puan ve %95 aralığı [−1,286, +2,944] idi. NAVSIM v2 ilk aşama tam iki aşamalı EPDMS ile ayrılır. Durgun tek klip üzerinden karar verilmez. Kilitli 12 log geliştirme ve ayar sırasında açılmaz.

## 26 · Kod bağlantıları ve ilk doğrulama testleri
Aşağıdaki dosyalar V1.1’deki bağlantı noktalarıdır. Yeni bileşenler mevcut kodun içine eklenmiş gibi değerlendirilmemelidir. Yollar tdrive dizinine göredir.

| Mevcut dosya | V2’de yapılacak iş |
|---|---|
| workers/taudrive_carla_server.py | Şablonları ayır, gerçek durum ve onaylı yol aktarımını doğrula |
| src/taudrive/contracts/ | Zaman, çerçeve, köken, kabul ve çözüm kimlikleri |
| src/taudrive/policy/selector.py | Özellik sırası, izin maskesi, GRU ve aday kimliği testleri |
| src/taudrive/policy/residual.py | Sınırlı düzeltme ve özgün yola dönüş |
| src/taudrive/control/supervisor.py | Ön eleme, zamanlı tam kontrol ve ret gerekçesi |
| src/taudrive/control/nmpc.py | K0/K1 referansı, ortak durum ve bağımsız fizik kontrolü |
| workers/solver.py | Ayrı acados problemleri ve önceden derlenmiş profiller |
| src/taudrive/runtime/guardian.py | Birleşik sonuç, nesil, yetki ve son tarih |
| src/taudrive/vehicle/writer.py | Kalibre edilmiş dönüşüm, tek yazım ve gerçekleşen ölçüm |

### Uygulamaya girişte çalıştırılacak kontroller
1. Aynı yola ikinci kez ego dönüşümü uygulandığında test başarısız olmalı. Aynı geometri farklı zamanlarla verildiğinde eski kabul kimliği reddedilmeli.
2. Tüm adaylar maskelendiğinde M11 indeks üretememeli. Aynı aday havuzu yeniden sıralandığında kimlik eşlemesi korunmalı.
3. M14-A geçerli, M14-B geç veya geçersiz olduğunda ana komut yetkilendirilmemeli. İki ayrı geçerli çözüm birlikte sınırı aşıyorsa M14-C birleşimi reddetmeli.
4. Gerçek hızın sıfıra yaklaşması, gazdan frene geçiş, eğimli duruş, ani lider değişimi ve tutunma düşüşü için kapalı çevrim regresyonu kurulmalı.
5. Yazım sonrası geri besleme aynı nesle bağlanmalı. Eski yetki, tekrar yazım ve son anda değiştirilmiş pedal isteği engellenmeli.

> Her dalganın çıktısı yapılandırma, kaynak ve ağırlık özeti, ham kayıt, karşılaştırma tablosu, başarısız örnekler ve geri dönüş kararıyla birlikte saklanır.

## 27 · Öneri dizini • Karar, algı ve tahmin
Yerel, mevcut kod ve kayıtları gösterir. Hazır, uyarlanabilecek dış kodu, Donuk ise sabit ağırlıkla denenebilecek uzmanı belirtir. Tasarım, yerel geliştirme gerektirir. Son sütun bölüm numaralarını verir.

| No | Öneri veya kaynak | Bölüm |
|---|---|---|
| 01 | Üst katman, M24 | 6, 8 |
| 02 | Orta katman, M10–M12 | 6, 7 |
| 03 | Alt katman, M14 | 14, 15 |
| 04 | C1 davranış tercihi | 7, 8 |
| 05 | C2 NMPC ayarı | 7, 15 |
| 06 | C3 aday bütçesi | 7, 21 |
| 07 | C4 yardımcı eleştirmen | 7, 22 |
| 08 | Yerel · M00–01, resmî okuyucular | 4 |
| 09 | Yerel · M02, ışık sınıflandırıcı ve Bench2DriveZoo | 5 |
| 10 | Yerel · Qwen-Drive M03 | 5 |
| 11 | Yerel · AutoE2E taksonomisi M04 | 5 |
| 12 | Yerel · M05 | 5 |
| 13 | Yerel · M06 | 5, 8 |
| 14 | Yerel · M23 | 5, 11 |
| 15 | Donuk · WoTE M26 | 11 |
| 16 | Donuk · FIERY M30 | 11 |
| 17 | Tasarım · M26/30 | 11 |
| 18 | Hazır · M32–33, scikit-learn ve PyTorch-OOD | 11 |

## 28 · Öneri dizini • Planlama, yetki ve araç
Yerel, mevcut kod ve kayıtları gösterir. Hazır, uyarlanabilecek dış kodu, Donuk ise sabit ağırlıkla denenebilecek uzmanı belirtir. Tasarım, yerel geliştirme gerektirir. Son sütun bölüm numaralarını verir.

| No | Öneri veya kaynak | Bölüm |
|---|---|---|
| 19 | Yerel · M07 Qwen Flow | 9 |
| 20 | Yerel · M08 ReCogDrive | 9 |
| 21 | Tasarım · davranış çeşitliliği | 9 |
| 22 | Yerel · M09 | 9 |
| 23 | Donuk · DiffusionDrive | 9 |
| 24 | Yerel · örnekleyici | 9 |
| 25 | Yerel · M10 | 10 |
| 26 | Donuk · NVIDIA GTRS-Aug M10 | 10 |
| 27 | Yerel · M12 | 12 |
| 28 | Hazır · Autoware M24/31 | 8 |
| 29 | Tasarım · M34 | 8, 17 |
| 30 | Yerel · M13/M22 | 8, 17 |
| 31 | Hazır · CommonRoad Drivability Checker M25 | 12 |
| 32 | Tasarım · iki aşamalı M13 | 10, 12 |
| 33 | Yerel · M13→14→22→15 | 18, 19 |
| 34 | Yerel · M14 durum kestirimi | 13 |
| 35 | Tasarım · M29 sistem tanılama | 13 |
| 36 | Tasarım · lastik modeli | 13, 14 |

## 29 · Öneri dizini • Kontrol, ölçüm ve deney
Yerel, mevcut kod ve kayıtları gösterir. Hazır, uyarlanabilecek dış kodu, Donuk ise sabit ağırlıkla denenebilecek uzmanı belirtir. Tasarım, yerel geliştirme gerektirir. Son sütun bölüm numaralarını verir.

| No | Öneri veya kaynak | Bölüm |
|---|---|---|
| 37 | Hazır · Autoware Accel Brake Map Calibrator ve Raw Vehicle Cmd Converter M28 | 13, 19 |
| 38 | Yerel · M15 geri besleme | 19 |
| 39 | Hazır · CommonRoad Velocity Planner M27 | 12 |
| 40 | Hazır · Autoware Velocity Smoother ve Ruckig | 12, 19 |
| 41 | Yerel · acados/CasADi | 15 |
| 42 | Yerel · NMPC ayarları | 15 |
| 43 | Tasarım · tahmin ufku | 15 |
| 44 | Tasarım · toparlanma | 8, 18 |
| 45 | Yerel · M16 | 21 |
| 46 | Yerel · M10/M13/M17 | 21 |
| 47 | Yerel · M17/M18 | 22 |
| 48 | Donuk · CaRL ve Think2Drive, TransFuser++ M20/M35 | 22 |
| 49 | Yerel · M20 | 22 |
| 50 | Tasarım · M21/M36 | 22 |
| 51 | Hazır · Bench2Drive-Robust, AlpaSim M36/38 | 22 |
| 52 | Hazır · Optuna M37 | 15, 24 |
| 53 | Yerel · M19 | 25 |

## 30 · Kaynaklar ve doğrulama sınırları
Bu tasarım 27 Aralık’taki V2 görüşmeleri, yerel kayıtlar ve önceki kaynak taramasına dayanır. Bağlantılar yöntem ve kod kökenini gösterir. Yeni bir sürüm veya ağırlık edinilmeden önce sürüm kimliği, lisans, kamera koşulları ve görev uyumu kontrol edilir.

### Yerel belgeler
- [53 maddelik performans envanteri](TAUDRIVE_performans_envanteri.md) ve [ilk kontrol planı](TAUDRIVE_Entegrasyon/03_Plan/05_Kontrol_Runtime.md)
- [V1.1 deney raporu](tdrive/audit_reports/astra_optimization_execution_report.md), [sürüm kararı](tdrive/audit_reports/astra_post_opt_verdict.md) ve [hazır bileşen araştırması](tdrive/audit_reports/astra_frozen_integration_research.md)
- [M00–M38 bağlantı matrisi](tdrive/outputs/v1_1_optimized/reuse/integration_matrix.csv) ve [modül kartları](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/04_Modul_kartlari.md)
- [Kısa CARLA koşuları](tdrive/outputs/v1_1_optimized/tables/live.csv), [çözücü taraması](tdrive/outputs/v1_1_optimized/tables/solver.csv) ve [geliştirme analizleri](tdrive/outputs/v1_1_optimized/TAUDRIVE_Karar_Dosyasi/analiz.py)

### Kontrol ve hız planlama
- [TUM-CONTROL](https://github.com/TUM-AVS/TUM-CONTROL), [ağırlık seçimi çalışması](https://arxiv.org/abs/2402.02624), [R²NMPC](https://arxiv.org/abs/2311.06420) ve [acados](https://docs.acados.org/features/)
- [openpilot boyuna MPC](https://github.com/commaai/openpilot/blob/master/openpilot/selfdrive/controls/lib/longitudinal_mpc_lib/long_mpc.py) ve [düşük hız kontrolü](https://github.com/commaai/openpilot/blob/master/openpilot/selfdrive/controls/lib/longcontrol.py)
- [Autoware Universe](https://github.com/autowarefoundation/autoware_universe), [Autoware Core](https://github.com/autowarefoundation/autoware_core) ve [Apollo kontrol kılavuzu](https://github.com/ApolloAuto/apollo/blob/master/docs/10_Control/how_to_tune_control_parameters.md)
- [CommonRoad hız planlama](https://github.com/CommonRoad/commonroad-velocity-planner), [fizik kontrolü](https://github.com/CommonRoad/commonroad-drivability-checker) ve [Ruckig](https://github.com/pantor/ruckig)
- [nuPlan LQR](https://github.com/motional/nuplan-devkit/blob/master/nuplan/planning/simulation/controller/tracker/lqr.py), [MPPI-Generic](https://github.com/ACDSLab/MPPI-Generic) ve [ETH MPCC](https://github.com/alexliniger/MPCC)

### Planlama, uzmanlar ve değerlendirme
- [Qwen-Drive](https://github.com/QwenLM/Qwen-Drive-1.0), [ReCogDrive](https://github.com/xiaomi-research/recogdrive), [AutoE2E](https://huggingface.co/AutowareFoundation/auto_e2e) ve [DiffusionDrive](https://github.com/hustvl/DiffusionDrive)
- [GTRS-Aug puanlama kodu](https://github.com/NVlabs/GTRS/blob/92a740def80610e4096962d25cc837b21e72ef78/navsim/agents/gtrs_aug/hydra_model.py#L263-L308), [WoTE](https://github.com/liyingyanUCAS/WoTE), [FIERY](https://github.com/wayveai/fiery) ve [PyTorch-OOD](https://github.com/kkirchheim/pytorch-ood)
- [CaRL ve Think2Drive](https://github.com/autonomousvision/CaRL), [CARLA Garage](https://github.com/autonomousvision/carla_garage) ve [Bench2DriveZoo](https://github.com/Thinklab-SJTU/Bench2DriveZoo)
- [NAVSIM](https://github.com/autonomousvision/navsim), [Bench2Drive-Robust](https://github.com/Thinklab-SJTU/Bench2Drive-Robust), [AlpaSim](https://github.com/NVlabs/alpasim) ve [Optuna](https://github.com/optuna/optuna)

> Yerel bağlantılar tez klasörünün dizin yapısını kullanır. Taşınabilir PDF’de kaynak adları korunur. Yerel dosyalara erişmek için Markdown veya HTML sürümünü proje klasöründen açın.
