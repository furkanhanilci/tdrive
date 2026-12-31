# AETHRA · Manuel çalışma sırası

**Başlangıç durumu NO-GO.** Bu dizin yalnız insan tarafından başlatılan, klasör tabanlı inceleme içindir. Kurulumda görev ve rapor yoktur. Her geçişte yeni bir oturum aç. İlgili satırdaki iki dosyayı sırayla ver. Diğer brifingler gerekmiyor. Kaynak ve telemetri inceleme girdisidir. Önceki raporlar sadece ilgili satır izin veriyorsa açılır.

Geliştirme kökü `v4-astra-continuous-runner` dalıdır. Tez dalındaki `sync_pack/aethra/` yayın kopyasıdır. Aşağıdaki yollar geliştirme köküne göredir. Örnek tur 1 için yazılmıştır. Sonraki manuel turda `tur1` yerine `tur2` gibi artan bir sayı kullan. Önceki raporu ezme.

| Sıra | Görev | Okunacak brifing | Okunacak yönerge | Ek delil ve yasaklar | Tek rapor hedefi |
|---|---|---|---|---|---|
|1|EDITH · Derin denetim|[EDITH/EDITH_BRIEFING.md](EDITH/EDITH_BRIEFING.md)|[EDITH/EDITH_DENETIM_YONERGESI.md](EDITH/EDITH_DENETIM_YONERGESI.md)|Yalnız kaynak, kayıt, test. Diğer raporlar kapalı.|`aethra/EDITH/reports/tur1_denetim.md`|
|2|DUM-E · Uygulama|[DUM-E/DUM-E_BRIEFING.md](DUM-E/DUM-E_BRIEFING.md)|[DUM-E/DUM-E_UYGULAMA_YONERGESI.md](DUM-E/DUM-E_UYGULAMA_YONERGESI.md)|EDITH denetiminden kanıtlı P0/P1.|`aethra/DUM-E/reports/tur1_onarim.md`|
|3|FRIDAY · Kör|[FRIDAY/FRIDAY_BRIEFING.md](FRIDAY/FRIDAY_BRIEFING.md)|[FRIDAY/FRIDAY_DENETIM_YONERGESI.md](FRIDAY/FRIDAY_DENETIM_YONERGESI.md)|EDITH, DUM-E ve JARVIS raporları kapalı.|`aethra/FRIDAY/reports/tur1_kor_denetim.md`|
|4|FRIDAY · Birleşik|[FRIDAY/FRIDAY_BRIEFING.md](FRIDAY/FRIDAY_BRIEFING.md)|[FRIDAY/FRIDAY_DENETIM_YONERGESI.md](FRIDAY/FRIDAY_DENETIM_YONERGESI.md)|Kendi mühürlü kör raporu, EDITH denetim ve DUM-E onarım.|`aethra/FRIDAY/reports/tur1_birlesik_denetim.md`|
|5|FRIDAY · Onarım|[FRIDAY/FRIDAY_BRIEFING.md](FRIDAY/FRIDAY_BRIEFING.md)|[FRIDAY/FRIDAY_DENETIM_YONERGESI.md](FRIDAY/FRIDAY_DENETIM_YONERGESI.md)|Kendi birleşik bulguları ve yeniden üretim.|`aethra/FRIDAY/reports/tur1_onarim.md`|
|6|JARVIS · Kör|[JARVIS/JARVIS_BRIEFING.md](JARVIS/JARVIS_BRIEFING.md)|[JARVIS/JARVIS_DENETIM_YONERGESI.md](JARVIS/JARVIS_DENETIM_YONERGESI.md)|EDITH, DUM-E ve FRIDAY raporları kapalı.|`aethra/JARVIS/reports/tur1_kor_denetim.md`|
|7|JARVIS · Birleşik|[JARVIS/JARVIS_BRIEFING.md](JARVIS/JARVIS_BRIEFING.md)|[JARVIS/JARVIS_DENETIM_YONERGESI.md](JARVIS/JARVIS_DENETIM_YONERGESI.md)|Kendi mühürlü kör raporu, önceki beş raporun tamamı.|`aethra/JARVIS/reports/tur1_birlesik_denetim.md`|
|8|JARVIS · Onarım|[JARVIS/JARVIS_BRIEFING.md](JARVIS/JARVIS_BRIEFING.md)|[JARVIS/JARVIS_DENETIM_YONERGESI.md](JARVIS/JARVIS_DENETIM_YONERGESI.md)|Kendi sentezi, yeniden doğrulama ve kapı kanıtları.|`aethra/JARVIS/reports/tur1_onarim.md`|
|9|FRIDAY · Peer-Check|[FRIDAY/FRIDAY_BRIEFING.md](FRIDAY/FRIDAY_BRIEFING.md)|[FRIDAY/FRIDAY_DENETIM_YONERGESI.md](FRIDAY/FRIDAY_DENETIM_YONERGESI.md)|JARVIS kör, birleşik ve onarım kayıtları ile son SHA. Salt okunur.|`aethra/FRIDAY/reports/tur1_peer_check.md`|
|10|EDITH · Final oyu|[EDITH/EDITH_BRIEFING.md](EDITH/EDITH_BRIEFING.md)|[EDITH/EDITH_DENETIM_YONERGESI.md](EDITH/EDITH_DENETIM_YONERGESI.md)|Aynı SHA ve ham kayıtlar. Başkasının oyu kapalı.|`aethra/EDITH/reports/tur1_final_oy.md`|
|10|DUM-E · Final oyu|[DUM-E/DUM-E_BRIEFING.md](DUM-E/DUM-E_BRIEFING.md)|[DUM-E/DUM-E_UYGULAMA_YONERGESI.md](DUM-E/DUM-E_UYGULAMA_YONERGESI.md)|Aynı SHA ve ham kayıtlar. Başkasının oyu kapalı.|`aethra/DUM-E/reports/tur1_final_oy.md`|
|10|FRIDAY · Final oyu|[FRIDAY/FRIDAY_BRIEFING.md](FRIDAY/FRIDAY_BRIEFING.md)|[FRIDAY/FRIDAY_DENETIM_YONERGESI.md](FRIDAY/FRIDAY_DENETIM_YONERGESI.md)|Aynı SHA ve ham kayıtlar. Başkasının oyu kapalı.|`aethra/FRIDAY/reports/tur1_final_oy.md`|
|10|JARVIS · Final oyu|[JARVIS/JARVIS_BRIEFING.md](JARVIS/JARVIS_BRIEFING.md)|[JARVIS/JARVIS_DENETIM_YONERGESI.md](JARVIS/JARVIS_DENETIM_YONERGESI.md)|Aynı SHA ve ham kayıtlar. Başkasının oyu kapalı.|`aethra/JARVIS/reports/tur1_final_oy.md`|

## Erişim ve sıra

- FRIDAY kör oturumunda `aethra/EDITH/reports/`, `aethra/DUM-E/reports/` ve `aethra/JARVIS/reports/` açılmaz. JARVIS kör oturumunda `aethra/EDITH/reports/`, `aethra/DUM-E/reports/` ve `aethra/FRIDAY/reports/` açılmaz. Önceki tur içerikleri, commit açıklamalarındaki bulgu metinleri, indeksler ve diğer konuşma özetleri de kapalıdır. Sadece kaynak ağacı ile filtrelenmiş kanıt ver. Klasör kuralı işletim sistemi erişim kontrolü sağlamaz.
- Dördüncü ve yedinci satırdan önce ilgili kör raporu kapat ve `sha256sum` ile özetini al. Birleşik raporun ilk satırlarına bu özeti ve sürümü yaz. Bir önceki raporu görmüş oturum kör görev alamaz. Kör dosya sonradan değiştirilmez.
- Raporların tamamı sadece sahibinin `reports/` dizinine yazılır. Salt-okunur adımda kod, test ve yapılandırma değişmez. DUM-E yalnız EDITH kaynaklı kanıtlı P0/P1 için yetkilidir. Onarımda kalıcı kırmızı/yeşil test ve kısa A/B gerekir. FRIDAY ve JARVIS'in eğitim yetkileri ayrı onaya ve ortak bütçeye bağlıdır.
- Onuncu adımın dört satırı aynı aşamadır. Dört oy birbirinden bağımsız hazırlanır. Tüm oylar kapanmadan içerik açılmaz. Açık P0/P1, bağlayıcı CONTEST, eksik kanıt veya R1–R7'de 4/4 dışı sonuç NO-GO üretir. Karar manuel verilir. Etiket ve kampanya bu paketin görevi değildir.
- İlk temiz oturum için geliştirme kökünde `cat aethra/EDITH/EDITH_BRIEFING.md aethra/EDITH/EDITH_DENETIM_YONERGESI.md` çalıştır. Komut yalnız metni gösterir. Dosyaları okuyacak kişiye başlangıç SHA'sını ve inceleme iznini ayrıca bildir.

## Ayrı dallarda muadil denetimi · kısa doğrulama

Ana sürüş kodu değişmedi. Deneyler aynı `4857ebcb13bf14e59f996682c9a11b759c5a10a6` kökünden ayrıldı. Üçer seçenekli dört CM grubu eski W, D ve S planını tamamlar. S2 ile CM-08 aynı adaydır. W2 ve W3 için izinli oturumlara ve 16 bileşenli artığa uyumlu hazır ağırlık bulunamadı. Yeni eğitim yasak olduğundan bu iki kol **koşulamadı**. Başka veriyle eğitilmiş bir ormanı bunların yerine koyma.

18 ayrı dalda yalnız entegrasyon dumanı alındı. Dalları otomatik birleştirme, yeni kampanya, eğitim veya oylama başlatma. Ana 11 kolun sonuçlarına deney kollarını katma. NO-GO ve yedi açık madde korunur. Her satırın `CM.md` dosyasıyla `reports/astra/cm_<son ek>.json` kaydı ilgili daldadır. Örnek olarak CM-05 için `git show exp/cm-05:reports/astra/cm_05.json` kullan. Kimliğin tamamı ve dosya özeti devir kaydındadır. Satırlardaki test sayıları ortak regresyonları tekrar içerir, toplanmaz.

| Kod | Dal | İncelenecek commit | Deney | Kanıt sınırı | Test |
|---|---|---|---|---|---:|
| CM-01 | `exp/cm-01` | `a76dba3cb4a1` | Ortalama | 3307 · komut eşit | 119 |
| CM-02 | `exp/cm-02` | `c18d74d51324` | Maksimum | 3307 · komut eşit | 119 |
| CM-03 | `exp/cm-03` | `11c1a5c1f584` | Ortalama + σ | 3307 · komut eşit | 119 |
| CM-04 | `exp/cm-04` | `e58e927f3fb3` | Flow | 18 yol, izdüşümlü 60/60 · P95 14.79 ms · sıcak 0.547 · tepe 12.12 km/sa | 119 |
| CM-05 | `exp/cm-05` | `64f8d97ce812` | DiT | 18 yol, izdüşümlü 60/60 · P95 15.37 ms · sıcak 0.524 · tepe 10.39 km/sa · ham 0/60 | 119 |
| CM-06 | `exp/cm-06` | `5447f2514fed` | Frenet beşinci derece | 18 yol, izdüşümlü 60/60 · P95 16.41 ms · sıcak 0.519 · tepe 16.64 km/sa | 119 |
| CM-07 | `exp/cm-07` | `bd1b8438deb5` | 3B semantik | 3 görüntü · kart 0 tepe 8292.50 MiB | 118 |
| CM-08 | `exp/cm-08` | `9b775ffe3594` | 2,2B semantik · S2 | 3 görüntü · kart 0 tepe 5646.50 MiB | 119 |
| CM-09 | `exp/cm-09` | `7305a85c9dcd` | Kural etiketi | 3307 · olasılık yok | 118 |
| CM-10 | `exp/cm-10` | `dfaaf4e3e80c` | Ön bakış | Tezgâh 100/100 · RMS 0.0665 m | 118 |
| CM-11 | `exp/cm-11` | `8ff23f1b67aa` | Ön aks takibi | Tezgâh 100/100 · RMS 0.0412 m | 118 |
| CM-12 | `exp/cm-12` | `e98efa943a94` | LQR | Tezgâh 100/100 · RMS 0.0239 m | 118 |
| W1 | `exp/cm-w1` | `8bb369b5cebb` | Ters mesafe | 3307 · komut eşit | 118 |
| D1 | `exp/cm-d1` | `baf4923f81c8` | Algı 1 | 3 görüntü · kart 0 tepe 1088.50 MiB | 118 |
| D2 | `exp/cm-d2` | `51b878f49d45` | Algı 2 | 3 görüntü · kart 0 tepe 1052.50 MiB | 118 |
| D3 | `exp/cm-d3` | `eaad96780324` | Algı 3 | 3 görüntü · kart 0 tepe 1252.50 MiB | 118 |
| S1 | `exp/cm-s1` | `dfc3682ccf60` | 2B semantik | 3 görüntü · kart 0 tepe 5186.50 MiB | 118 |
| S3 | `exp/cm-s3` | `927bf89ce477` | E2B semantik | 3 görüntü · kart 0 tepe 11508.50 MiB | 118 |
