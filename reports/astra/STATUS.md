# Entegrasyon değerlendirmesi

**Dondurma kararı açık.** [68 düğüm](../../docs/audit/FULL_MODULE_AUDIT.md) · [V4 onay metni](../../docs/research/current_phase/v4_onay/SOZLESME.md) · [Makine kaydı](../../records/qualification.json).

## Tek müdahaleler

[Kuyruk 16](live16/intervention.json) ve [kuyruk 17](live17/intervention.json) birbirini izleyen sürüş kareleri değildir. Her birinde Town04 rota 107, tohum 307, 133 hazırlık komutu, ardından bir M11 kararı var. Kamera ve radar açık, otomatik vites. Navigasyon düz kesit için seyrek 50 m ileri hedef. Yolun puanlama geometrisi ve ego ışık API'si politikaya verilmedi. Bu denemeler kavşak genellemesini veya çarpışma güvenliğini doğrulamaz.

| Kayıt | Başlangıç km/sa | Gerçek a önce → sonra m/s² | Ham jerk m/s³ | M11 ve izleme → gönderim ms | Soğuk toplam s | Geri okuma |
|---|---:|---|---:|---:|---:|---|
| live7 | 42,53 | 4,439 → 3,114 | −26,51 | 37,35 | 41,22 | 18187 |
| live16 | 42,74 | 2,863 → 2,700 | −3,27 | 30,84 | 42,76 | 162 |
| live17 | 42,74 | 2,863 → 2,700 | −3,27 | 31,68 | 42,92 | 312 |

live7 ile izleyen koşularda hazırlık profili değişti. Bunlar tek değişkenli ablasyon değildir. live16 ve 17'de aynı araç, ön koşul ve tohum kullanıldı. 17'de [CasADi QRQP](https://web.casadi.org/api/html/db/d30/group__conic.html) ile bir saniye boyunca 20 ivme kararını içeren izleme eklendi. Ayrıca semantik çelişki denetimi ve ışık geçmişi değişti. 16'da kaba talep −0,843, 17'de ilk QP adımı +2,663 m/s². İki denemede de hızla azalan tork nedeniyle ilk fiziksel komut aynı gaza ulaştı. QP'nin komuta ilave faydası kanıtlanmadı. 17'de M12 önerisi yeniden reddedildi, aynı ham aday doğrulandı. Üst katman denemelerinin bitimi ile M11 başlangıcı, M11 ve kontrol → gönderim, gerçek geri okuma farklı saatlerdir. Hızlı çekirdeğin ayrı sürekli P95 değeri ölçülmedi.

[VRAM](live17/gpu.csv) 79 eşzamanlı gözlem, GPU 0 / 1 için tur tepeleri 16769 / 18738 MiB. [Ham iz](live17/monitor.jsonl) örneklemeli. [İşçi süreleri](live17/timing.csv) çekirdeklerin ayrık yeniden çalıştırmalarıdır. DINO ve SAM olayında birer örnek var. M03 üç çıkarımda medyan 442,38 ms, medyan ilk alan 90,27 ms. M07 altı tekrarda P95 1151 ms, M08 on iki tekrarda 55,61 ms. Aynı sürede çalışan modüller toplanmaz. İlk başarısız OOM [joint5](joint5/heads.error) saklandı. Model çalıştıran ardışık süreçler geçti, uzun süreli kaçak deneyi yapılmadı.

## Gerçek fren fiziği

[Ham ölçüm ve hareketli SG](physics.csv) 20 Hz, SG beş örnek, ikinci derece, türev aralığı 0,05 s, hareketli hız >0,5 m/s. Bölümler bir sonraki fizik örneğine göre sınıflandırıldı. Acil frenlerle çakışan bırakma kareleri BRK içinde. Kayıtlı direksiyon, talep ve BRK ile fizik tekrarları tam AI sürüşü değildir. Eşleştirme için tarihsel pilot3 sabit oranı kullanıldı, canlı müdahaleler otomatik vitesli. Aşağıdaki değerler m/s³.

| Senaryo | Deney | Bırakma P95 | Bırakma tepe | Tüm iz tepe | İvme ihlali |
|---|---|---:|---:|---:|---:|
| Örtülü yaya | B | 6,56 | 7,72 | 25,31 | 0 |
| Örtülü yaya | C | 88,52 | 174,30 | 174,30 | 1 |
| Örtülü yaya | D | 6,44 | 6,71 | 25,30 | 0 |
| Örtülü yaya | E | 6,41 | 10,15 | 25,30 | 0 |
| Ön araç | B | 7,23 | 133,65 | 133,65 | 1 |
| Ön araç | C | 0,00 | 0,00 | 185,64 | 1 |
| Ön araç | D | 0,00 | 0,00 | 152,31 | 1 |
| Ön araç | E | 6,19 | 114,69 | 114,69 | 0 |

C düşük hızda duruş profilini erken devreye aldı ancak tepe daha erken gerçekleşti. D kavrama eşiğine yakın fren talebini küçülttü. E normal frenden süzülmeye geçti. Üçünde de 198–202, 211–214 ve 331 numaralı BRK emirleri 0,95. E ön araç son yaklaşmada hâlâ sürünüyor. [İz](E_lead_resume_slew.csv) içinde 331'de yaklaşık 0,29 m/s hız kaldı. Anında fren ile hız tek örnekte sıfıra inerken iki fizik örneği arasında kaçınılmaz yüksek türev oluştu. Ön araç olayında bırakma penceresinde hareketli SG örneği yok. Ham tepe gizlenmedi. E'nin örtülü yaya bırakma tepesi B'ye göre kötüleşti. C ve D elendi, E geliştirme düzeyinde. [Autoware](https://autowarefoundation.github.io/autoware_universe/main/control/autoware_pid_longitudinal_controller/) ve [Ruckig](https://arxiv.org/abs/2105.04830) durum takibi ve sınırlı türev yaklaşımını motive eder. CARLA darbesinin iç motor mekanizması kesin doğrulanmadı.

[Otomatik vites hazırlığı](live17.approach.csv) sırasında 87. örnekte 4,62 m/s² var. Deney 8–15 salt hazırlık ölçümleriydi. 10'da hız önkoşulu sağlanamadı. Deneysel kavrama telafisi 6,98 ve 10,57 m/s çevresinde ölçülen vites anlarına özgü. Negatif pedal test uyaranı olarak uygulandı, BRK sınıfına eklenmedi. Gerçek araç veya üretim parametresi olarak kullanılmamalı. Kontrol referansı için 0,2 m/s² adım sınırı gerçek ivme garantisi vermez. Tüm izde duruş, kalkış ve vites geçişi kabulü sağlanmadı.

## Sınırlı uyarlama

[Önceki teşhis](SELECTION.md) · [Deney ](pre_session_split/options_fit.json) · [Canlı karar karşı olguları](live17/audit.json). 655 FP32 parametreli başlık, donuk PPO aday temsili ile GRU durumunun eleman bazlı çarpımını, üç seçenekli üst bağlamı ve kaynak güvenini kullanır. [FiLM](https://arxiv.org/abs/1709.07871) koşullama fikrinden yararlanıldı. Eğitim öğretmen taklididir. PPO veya hiyerarşik RL yeniden eğitimi yapılmadı.

İlk uyarlamada 35 eğitim, 8 kalibrasyon, 7 doğrulama günlüğü. Günlük başına ilk sahne ve 3 tohum. 80 çağ boyunca yalnız eğitim verisi, her 5 çağda kalibrasyon kaybı ile seçim. Kullanılmayan 12 test günlüğü. Önceki temel ağırlıkların tüm ön eğitim verisiyle kesişim garanti edilmez. Geometrik ailede düz koridor ve gözlenen hız kullanıldı. NAVSIM aktör etiketleri çevrimdışı özellik vekilidir. Dört saniyelik kaydedilmiş sürüşe yakınlık sadece taklit ölçüsüdür.

Doğrulamada günlük ortalama ADE 6,332 → 0,254 m fakat tüm 21 seçim Flow oldu. Eğitimde de 105/105 Flow. Yönlendirme çıkarılınca 18 seçim değişti ve ADE 1,867 m oldu. Yönetici ve çarpım terimini ayrı ayrı çıkarmak doğrulama seçimlerini değiştirmedi. Seçimin tek kaynağa yığılması ve dar örneklem nedeniyle bu ağırlıklar kontrollü deney içindir. Canlı 17'de M26 sonrası yalnız dört geometri kaldı. GRU etkisi logitlerde farklılaştı. Sürekli davranışta üstünlük veya her bileşenin faydası gösterilmedi.

## Oturum ayrımı sonrası son ölçüm

[Yeni ayrım](../../docs/research/emergent_research/session_split.md) ile M26 ve M11 yeniden uyarlandı. Eski ölçümler [ayrı saklandı](pre_session_split/). [18](live18/intervention.json) ve [19](live19/intervention.json) aynı kuyruk senaryosunda otomatik vites ile ayrı müdahalelerdir.

| Deneme | Kare | Hız km/sa | Önce ve sonra ivme m/s² | Jerk m/s³ | M11 → gönderim ms | Soğuk toplam s | GPU 0 / 1 MiB | Eşzamanlı örnek |
|---|---|---:|---|---:|---:|---:|---|---:|
| [18](live18/gpu.csv) | 431 → 432 | 42,74 | 2,863 → 2,700 | −3,270 | 23,43 | 42,50 | 16769 / 18800 | 80 |
| [19](live19/gpu.csv) | 581 → 582 | 42,74 | 2,863 → 2,700 | −3,269 | 24,69 | 43,52 | 16769 / 18641 | 81 |

İki soğuk başlatmada OOM görülmedi. Başlangıçtan sonuna tüm denemelerde OOM sıfır iddiası yok. [19. işçi ölçümü](live19/timing.csv) M03 medyan 438,31 ms, ilk alan medyanı 89,67 ms. M07 P95 1111,01 ms, M08 P95 51,08 ms, M26 P95 5,80 ms. M07 ile M03 GPU 0 üzerinde yarışıyor. GPU 0 kullanım medyanı %100. M03 ile DiT aynı işçi içindeki ayrı GPU bileşenleri. [Hazırlık](live19.approach.csv) 87. örnek 4,61685 m/s². Tek adım ölçümlerinden hızlı döngü P95 sonucu türetilmedi.

### Müdahale 19 • aynı girdili karşı olgular

[Ayrıntılı kayıt](live19/audit.json) yalnız ilk gerçek kararın ardından üretilmiştir. Bütün tekrarlar ilk kararın boş GRU geçmişinden başlar. Birinci seçim ve M13 sonrası onaylanan ham aday farklı olabilir. Çıkarma denemeleri fizik simülasyonuna yazılmaz.

| Denetim | M11 ilk → onay | Hedef ivme m/s² | En büyük yol farkı m | En büyük komut farkı |
|---|---|---:|---:|---:|
| Etkin başlık | Geo 2 → Geo 2 | 2,663 | 0 | 0 |
| M26 tahmini çıkarıldı, BEV desteği korundu | Flow 4 → Flow 5 | 3,063 | 22,709 | 0,050715 |
| M26 ve BEV desteği birlikte çıkarıldı | Flow 4 → Flow 5 | 3,063 | 22,709 | 0,050715 |
| Yalnız adayların BEV destek özelliği çıkarıldı | Geo 2 → Geo 2 | 2,663 | 0 | 0 |
| Yönetici, yönlendirici veya GRU çarpımı ayrı ayrı çıkarıldı | Geo 2 → Geo 2 | 2,663 | 0 | 0 |
| Uyarlanmamış başlık | Geo 5 → Geo 2 | 2,663 | 0 | 0 |

Fiziksel aktüasyona gönderilen tek satır etkin başlıktır. Yol farkı sekiz zaman noktasında eşlenmiş konumların en büyük Öklid mesafesidir. Komut farkı gaz, direksiyon, fren vektörünün en büyük mutlak bileşen farkıdır. M26 tahmini bu tek girdide hem 10⁻⁶ hem 0,01 eşiğini aştı. Ayrı BEV desteği ve üst başlıkta sıfır fark bu kare için belgeleniyor. M26'nın güvenliği iyileştirdiği veya Flow seçiminin daha kötü olacağı bu deneyden çıkarılamaz.
