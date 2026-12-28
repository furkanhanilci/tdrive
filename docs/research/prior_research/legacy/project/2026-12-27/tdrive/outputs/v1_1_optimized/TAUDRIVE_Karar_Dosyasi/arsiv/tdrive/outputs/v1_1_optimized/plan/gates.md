### O15 · MDO ve kanıt

A bölümü kaynak iddialarının karar defteridir. Tekrarlanan dosyalar D/plan/sources.sha256 üzerinden tekilleştirildi. Bir önerinin TEYİT kararı yalnız deney planına kabul anlamındadır. 50 ısınma sonrası 1.000 sentetik C8 girişinde sunucu P95 37,195 ms, M13 6,305, solve 5,402, score 4,590, M05 4,289. D/plan/hotpath.py ve D/tables/baseline.csv. Bu ölçüm canlı CARLA değildir. Etkileşim için iki kol da bağımsız kazanırsa aynı giriş ve aynı tohumda dört hücreyle I=y11−y10−y01+y00. Açılmayan hücreye sıfır yazılmaz.

### O16 · Terfi ve karşıolgusal sınama

[RLiable](https://github.com/google-research/rliable) IQM ve rastgeleliğe duyarlılık, [karşıolgusal sadakat](https://arxiv.org/abs/2510.00047) olumsuz kontrol sağlar. Aynı başlangıç durumundan null, ilgisiz, seçimi değiştiren müdahale ve tehlike ayrı yürütülür. M11 indeksinden M13 kabulüne, M22 kaynağına, M15 ve gerçek fren eylemine kadar karşılaştırılır. Aday değişip fiziksel sonuç değişmezse dar boğaz raporlanır. Her zamanlama farkı için sahne ya da ardışık blok düzeyinde 20.000 eşli bootstrap, IQM, yarım bağ PI, iki yönlü işaret permütasyonu ve aile içinde Holm uygula. Tek şehirden şehir genellemesi yok. Birleşik adayın 42/43/44 ve yeterli maruziyette her sert kısıtı sağlaması, en az bir asıl ölçütte iyileşmesi ve hiçbirinde gerilememesi zorunlu. Aksi halde final erişimi yok.

## C · Terfi sınırları ve uygulama sırası

|Ölçüt|Başlangıç|Hedef ve koşul|
|---|---|---|
|PDMS v1.1|87,68 karma|89–91. Ortak örnekler ayrıca|
|EPDMS v2.1.2|87,82 yalnız ilk aşama|89–90. İkinci aşamasız tam puan iddiası yok|
|Kent DS / RC|69,63 / %74,84|73–76 / ≥%85. Ortak 46 DS ≥52,42|
|Temas karesi / duraklama|8 / 11|≤5 / ≤5. Yeni temas 0. Aktör, olay, km ve saat paydaları şart|
|Küresel yanal tepe|16,27|≤4 m/s²|
|20 Hz jerk|83,13 bölüm P95 ortalaması|Ham birleşik P95 ve bölüm P95 ortalaması ≤50 m/s³|
|CVaR90 / ilerleme|138,70 / %85,78|≤130,1 / ≥%90 aynı havuz tanımı|
|P3|96,36 vekil|Gerçek 10.000 çevrim P95 ≤50 ms, yaş ≤0,5 s, büyüme 0|
|CARLA|46,15 sunucu|Gözlemden uygulamaya P95 ≤25 ms|
|M13/M22/M15/M17|Tarihsel sayaç yetersiz|Geçersiz yol, yanlış kabul, çift yazma ve kopuk iz toplamı 0|
|Yazılım|243|Eski kimlik kaybı 0, yeni hata 0|

1. Dalga 0. Kaynak özetleri → test engeli ve ayrım → başlangıç ölçümü → tek saat, temas ve fren kaydı. Kesişim, kayıp telemetri veya izsiz yetki varsa ilgili dal geri alınır. Başarısız ürün dalından bağımsız deneyler yalnız temiz başlangıç üzerinden yürütülür.
2. Dalga 1. Ayrı derleme ve profil → eşlik → zamanlama. Sayısal optimizasyonda geçersiz kabul artışı 0 ve daha yüksek çözüm oranı, hız optimizasyonunda karar sapması 0 ve daha düşük eşli P95 gerekir. Durum değiştirici kolların canlı terfisi ortak kapıya bağlı.
3. Dalga 2. Üç görünüm doğrulama → çift havuz → rejimlere ayrılmış sıralama. Kayıp görüş, test erişimi, daha düşük sürülebilirlik veya herhangi bir rejimde düşüş ret.
4. Dalga 3. Yalnız temiz eğitim → kalibrasyon → politika. Eş bütçede NLL artışı, 4 s F1 düşüşü, kuyruk artışı, ilerleme düşüşü veya kapanmamış oturum ihlali ret.
5. Dalga 4. Tehlike sınıfı → toparlanma → geometri. Kırmızıda kalkış, eski kanıtla izin, yeni çarpışma ya da gerileyen RC sayısı 0. Neden kaydı olmayan hareket kabul edilmez.
6. Dalga 5. Etkileşim → XAI → tüm testler → değişiklik istatistiği → toplu terfi. Ağırlık ve topoloji özeti kilitlenmeden nihai veri açılamaz. Altı sütunun her biri karar yoluna bağlı olmalı. Bir eksik ölçüm dahi nihai başarı hükmünü engeller.

Matriste ! aynı kaynağı veya kısıtı paylaşanlar, + veri bağımlılığı, · ayrı deney, − köşegen. Puan 5×deneysel + 4×teknik + 4×güvenlik + 3×kazanç + 2×uyum + 2×tekrar. Her değerlendirme 1–5 arası uzman önceliği, maliyet puana girmez.
