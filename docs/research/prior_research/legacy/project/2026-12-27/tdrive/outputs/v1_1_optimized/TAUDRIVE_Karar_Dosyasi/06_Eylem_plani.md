# 06 · Önerdiğim uygulama sırası

Bu sıra bir araştırma önerisidir. Kilitli önceki planın üstüne yazılmaz. Geliştirme başlamadan önce yeni protokol sürümü, sabit karşılaştırmalar ve ret koşulları ayrı mühürlenir. P0 ilk darboğazı görünür yapar, P1 ölçülebilir performans arar, P2 rol değiştirir. Araç kalibrasyonu ile bağımsız veri toplama eşzamanlı yürüyebilir.

|ID|Önkoşul|Önerilen işlem|Neden şimdi?|Devam veya geri alma|
|---|---|---|---|---|
|A01|Başlangıç|M00/M01/M16/M17/M19 ile aynı kare ve saat üzerinde deney kimliği, kamera, model, aday, fizik ve komut kaydı.|Eski C8 ve gerçek uzman üretimi karışırsa sonraki kazanımların kaynağı belirlenemez.|Tek yanlış veri erişimi, kayıp kimlik veya sahte tazelikte koşuyu geçersiz say.|
|A02|A01|M13 onaylı yol ile M14 girişinin eşitliğini, M15 fiili komutunu ve M22 ret sınıfını izole tekrar oynat.|24/24 laboratuvar eşitliğine rağmen canlıda dört şerit ihlali görüldü.|Geometri, koordinat ve zaman eşitliğini doğrula. Değişen referansta yeni M13 şart.|
|A03|A01|Dört oturumdan sekize, sonra on altıya gelişim pilotu. M20 ve M21 ile eşli olaylar topla.|Kritik durgun rejimde tek ayırt etmeyen doğrulama örneği var. Aynı sahnenin üç tohumu kapsamı artırmaz.|Her yeni oturumun kökeni ve istatistik bloğu doğrulanmadan eğitime girme.|
|A04|A01, A02|Başlangıç durumu, boyuna komut ve araç gecikmesini kalibre et.|418 başlangıç reddinin 330'unda aynı karede yüksek ivme var. Aracın örnek parametreleri ve kontrol dönüşümleri açık.|Ayrı rotada tahmin ve takip hatası azalmalı. İhlali kırparak düzelten veya duruşu uzatan kolu kapat.|
|A05|A04|Hız profilini ve olağan komut devrini ölç, sonra gerekirse lastik ve çözücü varyantına geç.|53 C19 ayarı 8/45 üstüne çıkamadı. Kaynak değişimiyle yüksek jerk birlikteliği var.|Acil fren gecikmesi, temas, şerit ve doğrulanmamış yol artışı sıfır. Konforu hareketsiz kalarak iyileştiren kol elenir.|
|A06|A01, A03|M02/M23 bağımsız algı, M03/M04 gerçek iddia, M05 hızlı uyarı, M06 algı kaybı ayrımı.|Sabit açık yol iddiası ve gerçek nesne kutularından türetilmiş özellikler kameradan çıkarım sorusunu açık bırakıyor.|Yanlış destek sıfır hedefiyle birlikte kapsama, izinli kalkış ve yaş ölç. Her olaya UNKNOWN veren kol elenir.|
|A07|A01, A03|Flow ve Diffusion gerçek işçilerini gölgede sürekli çalıştır. Aynı bütçede sabit ve olay tetiklemeli iş dağıt.|Altı aday için 2.345 ms gözlemi canlı kullanım riskini gösteriyor.|Özgün ve adaptör eşitliği, 10.000 çevrim, P3 P95 en çok 50 ms, azami yaş 0,5 s, kuyruk büyümesi ve üretici açlığı sıfır.|
|A08|A03, A06|M05 ufuk etiketlerini, M21 örnekleme stratejisini ve güncelleme sayısını çaprazla.|15 seçimin tümü ilk altı epoch içinde. Mevcut başlıkta zaman ayrımı zayıf.|Ufuk kontrolü ve bağımsız oturumda F1/NLL birlikte iyileşmezse eski başlığı koru.|
|A09|A02, A06, A07|M09 ve M13 ön filtresini, M10 frozen GTRS ve eski sıralayıcıyı aynı havuzda ölç.|İyi aday eksikliğini yanlış sıralamadan ayırır.|Maskeyi delen veya sözlükten aday seçen kol elenir. Durgun grupta zarar varsa genel ortalama ile gizleme.|
|A10|A04, A05, A09|M11/M12 ortamında fiziksel eylem etkisini doğrula. Aynı algoritmayı önce seçici, sonra davranış profili olarak sına.|Vekil maliyet sürekli eylemle değişirken kayıtlı fizik değişmiyor.|Farklı eylemlere duyarlı yeni durum ve ortak risk/ilerleme kazancı gerek. Sabit profil kazanıyorsa RL rolü terfi almaz.|
|A11|A08, A10|Gerekirse hata tipine göre M23 çoklu işgal, M14 katalog seçimi veya M07/M08 yeni uzman dene.|Hangi hatanın kaldığı bilinmeden ağır modül eklemek süreyi ve belirsizliği büyütür.|Aynı girdi, donanım ve bütçede kazanım yoksa yeni modülü çıkar. Altı çekirdek sütun kalır.|
|A12|Önceki uygun kollar|M18 müdahale, M19 çoklu tohum, etkileşim, dayanıklılık, test ve sürüm mühürleme.|Tek modül kazanımı sistemi geriletebilir.|Her sert kapı ve ortak ölçüm tamamlanmadan final yok. Başarısız final sonrası aynı setle yeniden seçim yok.|

## Zorunlu etkileşim taramaları

Her satır için 00 referans, 10 yalnız A, 01 yalnız B, 11 birlikte. Aynı başlangıçlar ve aynı donanımda sıra dengelenir. Etkileşim I = y11 − y10 − y01 + y00. Düşük iyi olan sonuçların yönü açık yazılır. Tek bir bileşik puan çarpışmayı veya geciken komutu örtemez.

|A|B|Öncelikli sonuç|Hangi kararı değiştirir?|
|---|---|---|---|
|Ölçülen M14 durumu|M15 komut tablosu|Başlangıç reddi ve duruş hatası|Model yanlılığı ile komut kazancını ayırır.|
|Hız profili|Olağan devir cezası|Ham jerk ve ilerleme|Yavaşlama mı, devirde süreklilik mi yararlı?|
|Oturum çeşitliliği|Eğitim süresi|Ufuk farkı ve NLL|Yeni veri geldiğinde daha uzun eğitim hakkı açılır mı?|
|M02 algı kanalı|M06 histerezisi|Yanlış destek ve gereksiz HOLD|Algı hatası kapı tarafından örtülüyor mu?|
|M13 ön eleme|M10 yeni skor|Geçerli aday kaybı ve karar süresi|Ön filtrenin sağladığı kazanç gerçekten sıralamaya mı ait?|
|M07 hedef çeşitliliği|M08 alternatif uzmanı|En iyi geçerli puan ve aile katkısı|Üreticiler birbirini tamamlıyor mu?|
|M11 tercih profili|M12 zaman düzeltmesi|Kuyruk, RC, şerit ve konfor|İki başlık aynı hareketi iki kez mi kısıtlıyor?|
|M05 erken işaret|M16 olay tetikleme|Yaş, P95 ve görev açlığı|Erken uyarı ağır işçiyi zamanında çağırabiliyor mu?|
|M23 yayılımı|M13 süpürülmüş iz|Yanlış açık koridor ve donma|Örtülmede aşırı temkinin kaynağı hangisi?|

## Ölçüm ve geri alma

1. Yeni aday için kaynak dosya, sabit ağırlık, giriş sözleşmesi, ölçüm koşulu, önceki kol kimliği ve geri dönüş işaretçisi önceden kaydedilir. Deney klasörü değişmez bir kimlik alır. Deneme kolları kaynak ağacına otomatik terfi etmez.
2. Her deneyde farklı trafik ve oturum bloklarında 42/43/44 eşli tohumları kullan. Pilot varyanstan, önceden seçilmiş anlamlı fark için gereken blok sayısını belirle. Dört klipten genelleme yapma. Nadir temaslarda olay, aktör, km ve saat paydalarını birlikte ver.
3. Her kolda ortalama, IQM, eşli iyileşme olasılığı ve 20.000 blok bootstrap %95 aralığı. Ana aile başına iki yönlü eşli permütasyon ve Holm. Başarı yönü önceden sabitlenir. Yetersiz güçteki sonuç beklemede kalır. Eşdeğerlik için ayrıca önceden belirlenmiş tolerans gerekir.
4. Güvenlik ve yetki hatasında aday kapatılır. Performans iyileşmeden maliyet artmışsa eski kol korunur. Mekanizma testi geçse bile sistem hedefi eksikse yalnız deney adayıdır. Başarısız ve eksik koşular ayrı kaydedilir.
5. Tüm yeni tablolar ve model denemeleri sürümlü çıktı alanında kalır. Üretim terfisinde salt okunur Audited yedeği doğrulanır. Özgün sonuçlar korunur. Geliştirme ağırlıkları, topoloji ve eşikler mühürlendikten sonra tek final.

## Terfi karnesi

|Ölçü|Tarihsel|Hedef|Son açık kanıt|
|---|---:|---:|---|
|NAVSIM v1 PDMS|87,68|89–91|Dört klipte 90,354 → 90,875. Final yok.|
|NAVSIM v2 ilk aşama|87,82|89–90|Dört klipte 94,078 → 94,131. Tam v2 protokolü ayrı.|
|CARLA kentsel DS / RC|69,63 / %74,84|73–76 / ≥%85|Tek kısa rota. Ortak 46 DS 52,42 ayrı izlenecek.|
|Temas karesi / donma|8 / 11|≤5 / ≤5|Kısa sürüşte temas gözlenmedi. Donma karşılaştırması eksik.|
|Yanal tepe / jerk P95|16,27 / 83,13|≤4 / ≤50|Geliştirme genel tepe 7,349. W0 birleşik jerk 94,076. Eski jerk bölüm ortalaması.|
|RL CVaR90 / ilerleme|138,70 / %85,78|≤130,1 / ≥%90|Yeni vekil havuzun 42,251 sonucu farklı ölçekte. İlerleme %73,232.|
|P3 / canlı P95|96,36 / 46,15 ms|≤50 / ≤25 ms|Eski P3 vekil. Yeni canlı en hızlı birleşik 35,077 ms.|
|M13, M15, M17, M22|Açık|0 yanlış yetki, doğrulanmamış yol, tekrar yazım ve iz kopması|Kısa izler geçse de uçtan uca kanıt eksik.|
|Yazılım|243|%100|Önceki geliştirme 314/314. Yeni kodda tekrar çalıştırılacak.|

**Karar** · Optimized terfisi beklemede. Son hakem kararı REJECT. İlk bütçe A01–A04 için ayrılır. Yüksek maliyetli eğitim kaynakları, ortamın eyleme duyarlı olduğu ve verinin çeşitlilik sağladığı gösterildiğinde kullanılır.
