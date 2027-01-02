# Ön kayıt: hazır modelle ana sürüşler

**Durum: kilitli.** 2 Ocak 2027, ilk ana sürüşten önce. Bu dosyanın ilk sürümünün commit zamanı kilit zamanıdır. Sonradan gereken her değişiklik alta tarihle eklenir, üstteki metin değişmez.

## Sürücü

Yayımlanmış SimLingo modeli (Renz ve ark., CVPR 2025, Apache-2.0) ve yazarların kendi sürüş kodu. Ağırlığı biz eğitmedik. Girdi: ön kamera, GNSS, pusula, hız ve seyrek hedef. Lidar ve harita yok. Simülatör modeli bekler, yani gecikme ölçülmez.

Bizim eklediklerimiz bütün kollarda aynıdır:

- Sürüş 4 m/s'ye itilerek başlar, önünde kırmızı ya da sarı ışık varsa itilmez. Duran model kendi sıfır hızına bakıp durmayı sürdürüyor.
- 20 adımdan uzun duran araç, model 2,5 saniyede en az 6 m ilerlemeyi planlıyorsa yazarların itmesiyle kalkar. Sınır pilot kayıtlarından seçildi: kırmızıda en uzun plan 5,0 m, boş yolda en kısa plan 7,4 m.
- Model cümlesini her beşinci adımda yeniler, planını her adımda.
- Ek ağırlıklar (LoRA) ana ağırlığa katıldı. Beş karede iki ayarla on denemenin hepsinde cümle aynı kaldı, plan en çok 0,5 m oynadı.

## Kollar

| Ad | Hedef | Açıklama cümlesi | Görüntü |
|---|---|---|---|
| N0 | Sayı (iki hedef noktası) | Yazmaz | 256 parça |
| N1 | Sayı | Yazar, sonra sürer | 256 parça |
| K0 | Söz ("go right … in 58 meter") | Yazmaz | 256 parça |
| K1 | Söz | Yazar, sonra sürer | 256 parça |
| P0 | Sayı | Yazmaz | 2 × 2 ortalama, 64 farklı parça |

## Sorular ve birincil ölçüler

| Soru | Karşılaştırma | Birincil ölçü | Rota | Sınama |
|---|---|---|---|---|
| Ö1 · Dil | N1 − N0 | Başarı oranı | 30 | Kesin McNemar |
| Ö2 · Görsel temsil | P0 − N0 | Rota tamamlama | 30 | Eşli işaret çevirme |
| Ö3 · Öğrenme | Kendi sürüşlerinden önce ayrıca kilitlenir | | | |

p değerleri Holm ile üç soru üzerinden düzeltilir. Her fark için 10.000 çekimli %95 bootstrap aralığı verilir. K0 − N0, K1 − K0 ve iki etkenin etkileşimi ikincildir. Tek tohum (307) sürülür. Bütün yönler iki taraflı sınanır, olumsuz sonuç da aynı yerde verilir.

Ö1'de yön bilgisi iki kolda da sayısaldır. Fark yalnız modelin yazdığı cümledir.

## Puan

Başarı: yolun tamamı, temas yok, kırmızı geçiş yok, yolun %1'inden azı ters yönde ya da yol dışında. Aynı yöndeki yan şerit ihlal sayılmaz. CARLA'nın açık sıralaması da böyle sayar. Sözlü hedef şeridi söylemediği için katı ölçü K kollarına haksızlık olurdu. Kendi şeridinden 1,75 m'den fazla ayrılmayı ihlal sayan eski katı ölçü bütün kollar için yan yana verilir.

Sürüş puanı = tamamlanan yol (%) × ceza. Yaya 0,50, araç 0,60, sabit cisim 0,65, kırmızı 0,70, ayrıca 1 − (ters yön + yol dışı) payı. Bu yerel bir puandır.

Sürüş varışla, temasla, süre sonuyla, boş yolda 15 saniye durmayla ya da rotayı kaybetmeyle biter. Simülatör arızası bir kez yinelenir, arızalı kayıt saklanır.

İkincil ölçüler: hız, hedef hızı aşma payı, konfor (jerk, ivme), cümlenin doğruluğu (kırmızı ışık ve öndeki araç hakkında söylediği, hakem kaydına göre).

## Kullanılan pilotlar

Kararlar Town15 (12 pilot sürüşü) ve hiçbir sınav listesinde olmayan üç Town05 rotasıyla verildi. Sessiz pilot: 11/12 varış, 0 temas, ortalama 26 km/h. Yan şerit ölçüsü bu pilot görüldükten sonra, ana sürüşlerden önce değiştirildi. Eski pilot ölçütündeki "geçerli plan payı" eski sistemin iç denetimine aittir, bu modelde karşılığı yoktur.

## Bilinen sınırlar

- Yazarların yayımladığı eğitim rota dosyalarında Town12 13.645, Town13 9.433, Town01–05 ve Town10HD toplam 1.845 kez geçer. Town06 ve Town07 hiç geçmez. Bu yüzden Town06'daki dokuz ana rota "görülmemiş harita" alt kümesidir ve ayrıca raporlanır (ikincil, betimleyici). Öbür 21 rotada harita modele yabancı değildir.
- Dil eğitimi görmüş bir modelin susturulması, dilsiz eğitilmiş model demek değildir.
- P0 eğitilmeden sınanır. Sonuç, temsilin eğitilmiş hâli hakkında bir şey söylemez.
- Ambulans, geç niyet, gecikmiş işçi ve yarım yazma olayları sahnelenmez, rotaları olaysız sürülür.

---

## Ek 1 (2 Ocak 2027, ana sürüşlerden ve aşağıdaki sınav sürüşlerinden önce)

**Koşturma.** Dört simülatör yan yana çalışır, her birinin kendi trafik yöneticisi vardır. Simülatör modeli beklediği için yük sonucu etkilemez, yalnız süreyi etkiler.

### Ö3 · Öğrenme stratejisi

| Kol | Eğitim verisi |
|---|---|
| T1 | 20 öğretmen sürüşü, tek geçiş |
| T2 | T1 + her grubun yarısı bozulmuş kopya (kamera 2–5° döndürülür, hedef ve etiket birlikte döner) |
| T3 | 8 öğretmen sürüşü + modelin kendi sürdüğü 3 × 4 sürüş (DAgger), öğretmen aynı anları etiketler |
| T4 | T3 + T2'deki bozulmuş kopyalar |

- Her kol yayımlanmış ağırlıktan başlar, 600 adım ve 8'lik grup görür. T3 ve T4'te 240 + 3 × 120 adım. Sonraki turlarda grubun yarısı en yeni sürüşlerden gelir.
- Öğrenen kısım: dil katmanının ek ağırlıkları (LoRA) ve sürüş başlıkları. Görüntü kısmı donuktur. Hata ölçüsü ve öğrenme hızı (3e-5) yazarlarınkidir. Adım sayısı için arama yapılmaz.
- Öğretmen simülatörün gerçek durumunu okur, yalnız eğitimde kullanılır. Eğitim sürüşleri Town12'dedir, sınav rotalarıyla ortak değildir.
- Sınav: 10 küçük rota, tohumlar 307, 431, 719. Önce rota içinde tohum ortalaması alınır.
- **Birincil:** T4 − T1, sürüş puanı, eşli işaret çevirme. Üç sorunun Holm düzeltmesine bu p değeri girer.
- İkincil: T2 − T1, T3 − T1, etkileşim ve her kolun eğitilmemiş modelden (N0, aynı 10 rota) farkı.
- Sınır: 20 sürüş, modelin ilk eğitimine göre çok küçüktür. Ek eğitim sürüşü kötüleştirirse bu da sonuçtur.

### Cümle deneyi (ikincil, açıklanabilirlik)

Soru: Modelin yazdığı cümle sürüşünü gerçekten yönlendiriyor mu, yoksa yalnız süs mü?

| Kol | Cümle |
|---|---|
| W0 | Yok |
| W1 | Kendi cümlesi |
| W2 | Aynı adımda başka bir rotada kurduğu cümle |
| W3 | Her zaman "kırmızı ışık yüzünden dur" |

12 dil rotası, sayısal hedef, tek tohum. Ana karşılaştırma W2 − W1 sürüş puanıdır, W3 − W1'de ortalama hıza da bakılır. Beklenti: cümle yönlendiriciyse W2 puanı ve W3 hızı düşer. Beş karelik çevrimdışı denemede değiştirilen cümle planı değiştirmişti, bu beklenti oradan gelir.

### Dayanıklılık (ikincil, betimleyici)

| Koşul | Kol | Rota | Karşılaştırma |
|---|---|---|---|
| Gece, kısa far açık | N0, N1 | 10 küçük | Aynı kolun ana sürüşü |
| Hareket bulanıklığı, yatay 21 piksel | N0, N1 | 10 küçük | Aynı kolun ana sürüşü |
| Komut 0,25, 0,5 ve 1 saniye geç | N0 | 10 küçük | N0 |
| Aynı anlamda başka söz | K0 | 12 dil rotası | Aynı rotalarda olağan söz |
| Sağ ile sol ters söylenmiş | K0 | 12 dil rotası | Aynı rotalarda olağan söz |

Başka sözler yazarların LMDrive kalıplarından gelir, model bunları eğitimde görmüş olabilir. Her rota ve komut için bir kalıp seçilir, sürüş boyunca değişmez. Ters komutta düşük puan istenen sonuçtur: araç söze uyuyor demektir.

### Kural tabanlı karşılaştırma (ikincil, betimleyici)

RB-2, haritasız kural sistemi, 30 ana rota. Her adımda karar verir ve simülatör onu bekler, SimLingo ile aynı koşul. Çalışma ortamı kartlarda başka iş kabul etmediği için öbür sürüşlerden sonra tek başına koşar. Önce sınav listesinde olmayan üç Town05 rotasında teknik deneme yapılır. Karşılaştırma N0 − RB, sürüş puanı. RB-2 altı kamera, radar ve hız görür, SimLingo tek kamera. İki sistemin algısı farklıdır, fark yalnız planlamaya bağlanmaz.

### Cümle doğruluğunun ölçüsü (ikincil, ana sürüşlerden önce)

Pilot cümleleriyle denenen ilk ölçü yanlıştı: "sağ öndeki araç" iddiasını da yalnız aracın kendi şeridinde arıyordu. Yeni kural: "öndeki" araç 60 m içinde ve 3,5 m yana kadar, "sağ / sol öndeki" araç 60 m içinde ve söylenen yanda aranır. İki oran ayrı verilir. Haritaya gömülü park hâlindeki araçlar kayıtta yoktur, bu yüzden oranlar alt sınırdır. Aynı cümle art arda sürerse bir kez sayılır.

---

## Ek 2 (2 Ocak 2027, 02.20) · Süre ve duruş sınırı değişti

**Ne oldu.** Kuyruk başladıktan sonra, kollar karşılaştırılmadan önce durduruldu. O ana kadar yalnız `risk-small-24` rotası sürülmüştü: N1 süre sonuyla bitti, N0 simülatör çökmesiyle yarım kaldı, K0 yarıda kesildi. Bu kayıtlar `ana_ilk` klasöründe durur ve analize girmez, rota bütün kollarda baştan sürülür.

**Neden.** Rotaların listedeki süresi kırmızı ışık için pay bırakmıyor. Işık beklemesi dâhil ortalama 18–35 km/h istiyor. Teknik denemede sınav dışı bir rotada (`perception-small-08`) ışık neredeyse 19 saniyelik sürenin tamamında kırmızıydı, araç doğru biçimde bekledi ve %0 aldı. Ayrıca 15 saniyelik duruş kuralı, yazarların 40 saniyede devreye giren kalkış düzenine fırsat vermiyordu.

**Yeni kural, bütün kollarda ve RB'de aynı.** Sürüş süresi listedekinin iki katı artı 90 saniyedir. Boş yolda duruş sınırı 15 yerine 60 saniyedir. Birincil ölçüler bu kuralla hesaplanır.

**Eski kural atılmadı.** Her sürüş listedeki süreye ve 15 saniyelik duruşa göre de puanlanır, iki sonuç yan yana verilir. Yeni sınır daha gevşektir, bu yüzden sayılar başka çalışmaların süre sınırlarıyla doğrudan karşılaştırılamaz.

**Puan hesabında düzeltme (ilk 15 ana sürüşten sonra).** Hesap, aracın itilerek kalktığı ilk birkaç metreyi yola katmıyordu, bu yüzden hedefe varan sürüşler bile %100 olamıyordu. Artık yol rotanın başından ölçülür. Düzeltme bütün kollarda aynıdır, sürüşler değişmedi.

**Şerit ölçüsünde düzeltme (10 kısa rotadan sonra).** `planning-small-27` haritanın "banket" dediği bir şeritte başlıyor. Rotanın tam üstünde giden araç ilk metrelerde yol dışı sayılıyordu. Rota çizgisine 1,75 m'den yakın banket artık rotadan sayılır. Kaldırım, boşluk ve ters yön kuralları değişmedi.

Aynı anda bir sorgu hatası da giderildi: simülatörün haritası kavşak içinde, şerit merkezine 0,8 m uzaktaki noktaya bile "yol yok" diyebiliyor. Bir sürüş şeridinin yarı genişliği içindeki araç artık o şeritte sayılır. Hata, katı ölçüde başarılı sürüşlerin açık ölçüde başarısız görünmesinden anlaşıldı.

---

## Ek 3 (2 Ocak 2027, ilk Bench2Drive sürüşünden önce) · Muadillerle karşılaştırma

**Neden.** 30 ana rota bize aittir, başka sistemlerin sonucu o rotalarda yoktur. Bench2Drive alanın ortak sınavıdır: 220 kısa rota, 44 olay türü, yazarların puanlayıcısı ve puanı. Burada sayılar yayımlanmış sistemlerle yan yana konabilir.

**Kollar.** N1 ve N0, ana sürüşlerdeki ayarlarla. Cümle her beşinci adımda yenilenir, yazarların özgün kodu her adımda yazar. 4 m/s ile başlatma ve ek kalkış kuralı burada yoktur. Yazarların 2 saniyelik başlangıç beklemesi ve kendi kalkış düzeni aynen kalır. Kural tabanlı RB-2 bu puanlayıcıya bağlı değildir, koşmaz.

**Ölçü.** Sürüş puanı ve başarı oranı, puanlayıcının kendi tanımıyla. İkincil ve betimleyicidir, üç ana sorunun Holm düzeltmesine girmez.

**Karşılaştırmalar.**

1. N1 ve N0, aynı 220 rotada eşli.
2. UniAD-Base, UniAD-Tiny ve VAD: yazarlarının yayımladığı rota rota sonuçlarla eşli fark. Yalnız iki tarafta da bulunan rotalar. Bu sistemleri biz koşturmadık.
3. TransFuser++, ORION, DriveAdapter, TCP ve özgün SimLingo: makalelerindeki ortalamalar tabloda verilir, sınama yapılmaz.

**Sıra ve durma.** Rotalar sabit karışık sırada (tohum 307) koşar, her rota iki kolda art arda sürülür. Zaman yetmezse ilk n rota raporlanır ve n yazılır. Simülatör ya da sürücü çökmesi bir kez yinelenir.

**Sınırlar.** Rotaların çoğu Town12 ve Town13'tedir (151 / 220), model bu haritalarda eğitildi. Yani bu sınav "bilinmeyen yol" ölçmez. Muadillerin sonuçları kendi makinelerinde alınmıştır. Town12'de eğitilen T1–T4 kolları burada sınanmaz. Puanlayıcının, çökmede aynı karttaki bütün simülatörleri kapatan satırı çıkarıldı, puana etkisi yoktur.

---

## Ek 4 (2 Ocak 2027, ana 150 sürüşten sonra, ilk Bench2Drive sürüşünden önce) · Doğrulama hipotezi

**Nereden geldi.** Ana sürüşlerde başarı ve puan farkı çıkmadı. Sonuçlar görüldükten sonra seçilen bir ölçüde, cümle yazan kollar sebepsiz yere daha az durdu, ortalama hızları daha yüksekti. Çarpışma sayıları da daha yüksekti, ama o fark anlamlı değildi. Bu bir keşiftir. Bağımsız rotalarda sınanması gerekir.

**Hipotez.** Açıklama cümlesi yazmak ortalama başarıyı değil, başarısızlığın türünü değiştirir.

**Ölçüler, Bench2Drive, N1 − N0, rota başına evet ya da hayır.**

1. *Takılma:* rota bitmedi ve hiçbir temas yok. Beklenen yön: N1'de daha az.
2. *Temas:* araç, yaya ya da sabit cisme en az bir temas. Beklenen yön: N1'de daha çok.

İki taraflı kesin McNemar, Holm iki ölçü üzerinden. İki kolun da sürdüğü rotalar alınır. Bu sınama üç ana sorunun yerine geçmez, ayrı raporlanır.

**Sayım düzeltmesi.** Yukarıda "Town06'daki dokuz ana rota" yazıyor. Doğru sayı sekizdir. Rota listesi değişmedi, metindeki sayım yanlıştı.
