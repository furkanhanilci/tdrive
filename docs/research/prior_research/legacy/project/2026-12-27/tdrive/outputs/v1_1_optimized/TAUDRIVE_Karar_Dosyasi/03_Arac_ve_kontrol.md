# 03 · Araç modelini nereden iyileştirmeli?

İlk aday M14'ün kullandığı başlangıç durumu ve M15'e giden komut dönüşümü. Ardından araç parametreleri ve hız planı gelir. Doyumlu lastik modeli yeniden denenebilir. Bunu gerekçelendiren veri, tutunmanın düşük olduğu bir senaryoda hatanın artması ve kalibre doğrusal modelin sistematik tahmin hatası olmalı.

## Yeni hesap · 12 bölüm ve 2.400 kare

[Ham kayıtlar](arsiv/tdrive/outputs/v1_1_optimized/logs/) her bölümde 200 kare ve 50 ms simülasyon adımı içeriyor. İlk karelerde fark olmadığı için 2.388 jerk değeri var. İvme farkı / 0,05 ve aktüatör dönüşü eksi gözlem başlangıcı yeniden hesaplandı ve kayıtla eşleşti. Aşağıdaki P95'ler birleştirilmiş karelerden geliyor. Bölüm P95 ortalaması ayrı bir istatistiktir.

|Kol|P95 ms|50 ms üzeri kare|Yanal tepe m/s²|Mutlak jerk P95 m/s³|Başlangıç reddi|Ret ve ax > 3,5|M22 alternatif|
|---|---:|---:|---:|---:|---:|---:|---:|
|W0|40,147|2|6,092|94,076|98|84|147|
|Rota hızlandırma|35,077|1|6,744|110,820|109|83|153|
|Doğrudan yol|39,518|0|6,601|104,535|109|86|182|
|Yeniden denetim|42,474|3|7,349|111,627|102|77|146|

[Hesap tablosu](bulgular/canli.csv) · [Kaynak değişimleri](bulgular/gecis.csv) · [Kolların bölüm sonuçları](arsiv/tdrive/outputs/v1_1_optimized/tables/live.csv)

![Komut kaynağı ve jerk ilişkisi](bulgular/gecis.png)

- 418 başlangıç reddinin 330'unda (%78,9) kaydedilen boyuna ivme 3,5 m/s² üzerindeydi. Bunlar aynı karedeki gözlemler. Çözücü reddinin tamamını ivmeye atamak için her kısıtın ayrı ret biti ve gerçek M14 başlangıç vektörü gerekiyor.
- M22 kaynak adı değişen 618 karede 232 kez (%37,5), değişmeyen 1.770 karede 195 kez (%11,0) mutlak jerk 50'yi geçti. Eşik üstü olaylar yaklaşık 3,4 kat sık. Aynı karedeki ivme komut uygulanmadan önce gözlenebildiği için ters yönlü ilişki mümkün. Kaynak değişiminin **bir sonraki karesinde** de 166/614 (%27,0) ve diğerlerinde 261/1.774 (%14,7) görülüyor. Dört kolun her birinde yön aynı.
- Değişim göstergesi primary_acados, m22_alternative ve m22_none arasındaki her geçişi kapsar. Bu oranlar bir arıza olasılığı veya nedensel etki tahmini değildir. Aynı Town04 rotası, kısa süre ve otokorelasyon genellemeyi sınırlar. Acil ve olağan devirler sonraki deneyde ayrılmalı.
- W0 ile rota kolunda dünya ilk eşleştirmede sıfırlanmadı. Sıralı koşunun etkisi olabilir. Bu nedenle ham farklar terfi kanıtı sayılmıyor. Toplam 0,553 km içinde sıfır temas, kaza riskinin düştüğünü göstermiyor.

## Araç modeli dört farklı yerde değiştirilebilir

|Katman|Yerel bulgu|Önerilen müdahale|Ayrıştırıcı ölçüm|
|---|---|---|---|
|Durum tahmini|[Sunucu 1371–1383](arsiv/tdrive/workers/taudrive_carla_server.py#L1371) vy=0, direksiyon ±0,5 ile sınırlandırılıyor, ivme −6 ile +4 aralığına kırpılıyor. M14 pozitif sınırı 3,5.|Ham ve M14'e geçen durumu aynı anda kaydet. Dünya hızını gövdeye dönüştür. Direksiyon birimini ölç. Doygunluk ve tahmin belirsizliği ayrı bayrak olsun.|Sıfır vy ile ölçülen vy kolunda bir adım yanal hız, yaw rate ve çapraz iz hatası. İhlali yok sayan kırpma veto.|
|Gövde ve lastik|[Parameters](arsiv/tdrive/src/taudrive/control/nmpc.py#L15) örnek 1.500 kg, 2.500 kg·m², 1,2/1,6 m ve 70/75 kN/rad değerleri taşıyor. [Sunucu](arsiv/tdrive/workers/taudrive_carla_server.py#L376) varsayılan değerleri kuruyor.|CARLA araç kimliği ve fizik ayarlarından erişilebilen değerleri al. Diğerlerini ayrı manevralarla tanımla. Parametre belirsizliğiyle test et.|Sabit yarıçap, değişen hız ve şerit değişiminde 0,1/0,5/1 s tahmin hataları. Başka rotada ve yükte doğrula.|
|Komut ve aktüatör|[Sunucu 1408–1426](arsiv/tdrive/workers/taudrive_carla_server.py#L1408) %55 NMPC ve %45 hız geri beslemesi kullanıyor. Gaz eşiği aşılınca 0,22 ofsetli dönüşüm uygulanıyor.|Hız dilimi başına ivme-gaz ve ivme-fren tablosu, ölü bölge, doyma ve gecikme çıkar. Ölçülen komutu sonraki duruma geri besle.|İstenen ve ölçülen ivme yanlılığı, ters işaret, gecikme, jerk, takip hatası ve duruş mesafesi.|
|Referans ve çözüm|[M13](arsiv/tdrive/src/taudrive/control/supervisor.py#L326) sonrasında rota tekrar üretilebiliyor. Hız ölçeklemesi aktörle karşılaşma zamanını değiştiriyor.|M09 sonrası geniş faz kontrol, M12 sonrası hız profili, sonra yeniden tam M13. M14'e onaylı dizinin aynı öneki verilir.|Yol ve zaman kimliği, süpürülmüş alan, fren mesafesi, ret nedenleri ve son yetki.|

[CARLA fizik API'si](https://carla.readthedocs.io/en/latest/python_api/) sürüm ve araç tipine göre doğrulanmalı. Motor ataletini gövde yaw ataleti olarak kullanma. Direksiyon komutu, teker açısı ve gövde dönüş hızı farklı büyüklüklerdir. Kalibrasyon senaryoları yalnız simülasyonda, izole geliştirme rotalarında koşulur.

## Deney sırası

1. **Açık çevrim tanılama.** Ayrı düz yol, sabit dönüş ve şerit değişimi koşularında hız, gerçek gövde hızı, boyuna ve yanal ivme, fren, gaz, teker açısı, komut ve ölçüm saatleri kaydedilir. Duruş, yokuş ve düşük tutunma ayrı tabaka. Kayıt tekrarında komut gecikmesini tahmin et. Parametreleri bir rotada uydurup diğerinde dondur.
2. **Durum × aktüatör.** Mevcut veya ölçülmüş başlangıç durumu ile mevcut veya kalibre komut tablosunu çaprazla. Aynı simülatör fiziği ve hava, her koşuda sıfırlanan dünya, eşli trafik tohumları. İlk denemede hız geri besleme oranı sabit. [Autoware kalibratörü](https://github.com/autowarefoundation/autoware_universe/blob/main/vehicle/autoware_accel_brake_map_calibrator/README.md) yöntem için referans. Hazır araç tablosunu taşımıyoruz.
3. **Hız profili × olağan geçiş.** [CommonRoad hız planı](https://github.com/CommonRoad/commonroad-velocity-planner) ve son uygulanan girişe göre fark maliyeti. Rota eğriliği yanında durma mesafesi ve gecikmeyi kullan. Örneğin 10 m/s hız, 3 m/s² sabit yavaşlama ve 0,2 s gecikmede düz yoldaki yaklaşık mesafe 18,7 m. N=10 ve 0,1 s ufuk sabit hızda yaklaşık 10 m görür. Dış hız planını daha ileriye bakacak şekilde test et. Bu hesap fiziksel güvence sağlamaz. Acil yolda fark cezası bekletmesi sıfır.
4. **Dinamik model × tutunma kestirimi.** Kalibre doğrusal ve doyumlu lastik modeli aynı simülasyon fiziğinde kıyaslanır. Sonra tutunma tahmini nominal, −%20 ve +%20 olacak şekilde tekrar edilir. E8'deki köşe sertliği değişimi fiziksel μ ölçümü sayılmaz. Aynı model hem tahmin hem değerlendirme aracı olursa hata yapay olarak azalabilir.
5. **Çözücü.** [C19 tablosunda](bulgular/c19.csv) 53 yapılandırmanın 43'ü 8, yedisi 7 ve üçü 6 kabul verdi. Doyumlu tire48/60/72 kolları 7, iç maliyetli tireh kolları 6. Önceki temel 45 adımda 18 başlangıç reddi, 12 geçersiz aday, 7 çözücü hatası ve 8 kabul vardı. Çözücüye ulaşmayan başlangıçları IRK düzeltmez. Fizik düzeltildikten sonra aynı girişle status, KKT, sert sınırlar ve P95 karşılaştırılır. Tanı açık ve kapalı iki ayrı geçmiş birleştirilmez.

Her basamakta aynı rota ailesinde ilerleme geriler, şerit veya temas artar, komut yetkisi bozulur ya da gecikmiş acil fren oluşursa önceki kol korunur. Deneysel kazanç yalnız kabul sayısıyla ilan edilmez. Raporlanan 4 m/s² hedefi, sunucudaki 7 m/s² M14 sınırı ve tarihsel 16,27 m/s² ölçümü farklı niceliklerdir.
