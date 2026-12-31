# 04 · Bağımsız incelemeye yanıt ve onarımlar

31 Aralık 2026 · Sürüş kodu commit `0efb78c` · **NO-GO sürüyor.**

## İncelemedeki bulgular

| Bulgu | Doğrulama | Sonuç |
|---|---|---|
| B-01 düşük hızda fren darbesi | Doğru. Ham kayıttan aynı sayılar çıktı | Kısmen düzeltildi |
| B-02 duruş nedenleri 117 / 67 / 19 | Doğru | Üçü de açık, nedenleri aşağıda |
| B-03 plan yaşı | Doğru. Tahmin edilenden daha kırılgan | Darboğaz bulundu, onarım sırada |
| B-04 hata sonrası `STALE_DROP` | Doğru. Hata enjeksiyonuyla dört noktada da üretildi | Düzeltildi, canlıda sınandı |
| B-05 izlenebilirlik | Haklı. İstek ile gönderilen ayrı kayıtta değildi | Düzeltildi |
| Pasif modül | Aşağıdaki ayrım gerekli | Altı modül eksik |
| M11 veri yeterliliği | Haklı. Eski havuz viraj için yetersiz | Yeni havuz mümkün |

## B-01 · Fren darbesi

PhysX, sıfırdan büyük her frende (0,02 dahil) tekeri yaklaşık 0,4–0,5 m/s'de tek adımda kilitliyor. Sorun 0,45 değerine özgü değil, olağan Ackermann duruşunda da görülüyor. Denetimli duruş artık bu hızın üstünde freni sıfıra indiriyor, en çok 20 adım (1 s) yuvarlanıyor, sonra freni tutuyor. Hız artarsa hemen yeniden basıyor.

| Yer | İvme önce → sonra (m/s²) | Jerk önce → sonra (m/s³) | Duruş yolu önce → sonra |
|---|---|---|---|
| Düz | −10,1 → −5,1 | 200 → 101 | 3,68 → 4,16 m |
| İniş, 1,2° | −10,1 → −7,6 | 200 → 151 | 3,97 → 4,57 m |
| Çıkış, 1,0° | −10,7 → −3,8 | 204 → 76 | 3,69 → 4,12 m |

Tam mimaride iki duruş −5,0 ve −4,3 m/s² ile bitti. Darbe azaldı, kapanmadı. 40 adımlık yuvarlanma jerk'i 20–109'a indiriyordu, fakat plan kaybında tam duruşu geciktirdiği için alınmadı. Bir tehdit varsa BRK 0,95 aynı karede ve yumuşatmasız basar. Olağan Ackermann duruşundaki kilitlenme açık.

## B-04 ve B-05 · Komut yetkisi

Kazanç ayarı, gönderim, varış sorgusu veya `tick` hata verirse aynı karede artık yalnız BRK geçebilir. İkinci bir olağan komut yine reddedilir. Canlıda 3/3 denemede fren aynı karede 0,95 oldu.

Her satırda artık yetkilendirilen istek (`authorised`), gönderilen yük (`sent`), istenen kazanç (`gains`) ve sunucudan okunan kazanç (`gains_read`) var. RB kolları aynı uç noktayı kullanıyor. İlk kazanım: 1.200 adımın birinde kazanç değişikliği bir adım geç uygulanmış. Nedeni araştırılacak.

## Modüller pasifleştirildi mi?

**Bu dalda hiçbir modül kapatılmadı.** Taban sürümden beri değişen sürüş dosyaları yalnız komut, takip ve hata yönetimi. Üç sürüşün 82 planının hepsinde Flow, ortak başlık, algı ve politika işçileri çalıştı, kol `full`.

Ama "sıfır pasif modül" hedefi karşılanmıyor:

| Durum | Modüller |
|---|---|
| Taban sürümde de canlı yola bağlı değil | M29, M32, M33, M34, GTRS, M37 (M37 yalnız değerlendirme aracı) |
| Çalışıyor, etkisi zayıf | DiT üç sürüşte hiç son seçim olmadı. M35 güveninin standart sapması 0,005–0,011, neredeyse sabit |
| Çalışıyor, sahne sınamadı | M03 83/83 `clear` dedi. Bu koşularda dinamik aktör yok |

**1 Ocak 2027 düzeltmesi:** M29'un küçük bir parçası (pedal eğimi kestirimi) tabanın tek kararlı yolunda vardı, bkz. [Rapor 09](09_2027-01-01_kontrol_ve_m06.md).

## B-02 ve B-03 · Duruşlar ve plan yaşı

- **İleri referans kalmaması:** Planlar yakalama anındaki düşük hızdan üretiliyor, teslim edilene kadar araç hızlanıyor. Bir örnekte plan 1,1 m/s'de 4,4 m'lik yol verdi, araç o yolu 5,7 m/s ile tüketti. Çözüm adayı, planı teslim anındaki tahmini duruma göre üretmek.
- **Darboğaz Flow değil.** Flow 1,62 s'de, izler 1,90 s'de, son karar 2,00 s'de hazır. İzler son dört kareyi her planda baştan işliyor (önbellek 0 isabet) ve yaklaşık 0,45 s alıyor. Sırası değiştirilerek plan yaşı kısaltılabilir. Çıktının aynı kaldığı ölçülmeden alınmayacak.

| Koşu | Ort. / tepe km/sa | MRC / BRK | Düşen plan | Hızlı P95 | Sıcak RTF | Temas |
|---|---|---|---|---|---|---|
| 600f | 12,4 / 42,1 | 137 / 13 | 5 | 14,8 ms | 0,56 | 0 |
| 600g | 9,6 / 37,2 | 48 / 0 | 0 | 16,2 ms | 0,55 | 0 |

600f sırasında makinede ek disk ve CPU işi çalışıyordu. Beş planın düşmesinde payı olabilir, kanıtlanmadı. Araç 105 adım bayat plan nedeniyle durdu. Pay o kadar dar ki yan yük sürüşü bozabiliyor.

## Viraj · DiT de aynı sorunu yaşıyor

58 viraj, üç DiT ve iki yeni Flow tohumu. Oran 1,0 tam dönüş demek.

| Üretici | Girdi | Sağ | Sol | Sapma |
|---|---|---|---|---|
| Flow | Normal | 0,79 | 0,93 | 0,45 m |
| Flow | Düz geçmiş | 0,40 | 0,53 | 1,20 m (+0,75, GA 0,54–0,98) |
| DiT | Normal | 0,74 | 0,89–0,90 | 0,53 m |
| DiT | Düz geçmiş | 0,16–0,18 | 0,38–0,39 | 1,38 m (+0,85, GA 0,55–1,19) |
| DiT | Siyah görüntü | 0,46–0,47 | 0,48–0,50 | 1,0 m |

Sonuç tohuma bağlı değil. İki öğrenilmiş üretici de kendi geçmişine güçlü biçimde bağımlı, DiT daha fazla. Sahneler durağan; kapalı çevrim payı hâlâ ölçülmedi.

## M11 uyarlaması

Eski havuz her günlükten tek sahne alıyor: 28 eğitim sahnesinin 4'ünde, 7 doğrulama sahnesinin 1'inde en az 2 m yanal hareket var. Geometrik adayları da düz yol varsayıyor. Bununla eğitim yapılmayacak. Görüntüler ikinci diskte: aynı günlüklerde **387 eğitim ve 119 doğrulama viraj penceresi** var. Havuz bunlardan yeniden üretilecek.

`general-medium-52` Town04'te, `prior_exposure` bölümünde. Tutulan 960 senaryodan değil, ama manifestte. Kayıtları eğitim, ayar veya aday seçiminde kullanılmayacak. Önceki eğitimsiz A/B'de ve bütün sürüşlerde kullanıldığı nihai raporda belirtilecek.

## Kararlar

**VLM.** Seçimi kullanıcı bana bıraktı.

| Model | Rol | Gerekçe |
|---|---|---|
| InternVL (ReCogDrive 2B) | Mevcut referans | DiT aynı gövdeyi kullanıyor |
| **Qwen3-VL-4B** | Ana aday | Apache-2.0, 8,9 GB, kurulu Transformers sınıfı destekliyor |
| Qwen3-VL-2B | Boyut etkisi | Aynı aile, diskte |
| Gemma 4 E2B | Farklı aile | Diskte, duman testi yapılmış |
| Cosmos-Reason2-2B | İsteğe bağlı | Tabanı Qwen3-VL-2B, sürüş uyarlamasının etkisini ayırır. NVIDIA lisans onayı gerekiyor |

**1 Ocak 2027 düzeltmesi:** E4B deney havuzuna geri alındı, bkz. [Rapor 08](08_2027-01-01_denetim_talimatlari.md). İlk karar: Gemma 4 E4B elendi: 17,9 GB, Flow ile aynı karta sığmıyor. Bu modelleri aynı sürüş testinde karşılaştıran bir yayın bulunamadı, sıralamayı kendi testimiz verecek. Sürüşte her zaman tek VLM kalır.

**Disk.** İkinci diskte 635 GB boş yer vardı. Qwen3-VL-4B oraya indi. Hiçbir şey silinmedi.

**Hız.** Ölçüt sabit 50 km/sa değil. Yol, viraj ve trafik izin verdiğinde 50'ye çıkabilmeli ve o hızda güvenli kalmalı; güvenlik gerekçesiyle yavaş gitmek başarı sayılmaz. Raporlarda ortalama hızın yanında, izin verilen hızın ne kadarının kullanıldığı verilecek.

## Kanıt

Testler: 167 güncel, 13 benchmark, 351 eski test geçti. 100 adımlık canlı kapı 100/100, sıcak RTF 0,53, kapanış +0 / −16 MiB.

Ham kayıtlar, sahneler ve betikler `/media/otonom/DATADRIVE1/taudrive_archive/20261231` altında, 2.663 dosya, `SHA256SUMS` özeti `c1c4d38218bfbbe3…`.

## Sıradaki iş

1. İz hazırlığını Flow ile paralel yapıp plan yaşını düşürmek, çıktı eşitliğini kanıtlamak.
2. Planı teslim anındaki duruma göre üretmeyi denemek.
3. Viraj havuzunu üretip M11 uyarlamasını en çok 90 dakikada eğitmek.
4. M33, M34 ve M32'yi canlı yola bağlamak, ardından GTRS ve M29.
5. Büyük benchmark ancak bunlardan sonra.
