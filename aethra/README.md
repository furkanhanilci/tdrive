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

## Sınırlı muadil planı · henüz koşulmadı

Ana 11 sürüş kolu korunur. Ek kıyas **üç başlıkta üçer muadil** içerir. Her satırın kendi referansı ayrıdır. Aynı anda tek değişken değişir. Altı dış ağırlık ve üç risk kestirim yöntemi, üç ayrı tabloda değerlendirilir.

| Sıra | Modül | Karşılaştırma | Öncelikli soru |
|---|---|---|---|
| 1 | M26 → M11 | W1 mesafe ağırlığı, W2 rastgele eşikler, W3 yeniden örneklemeli orman | Risk tahmini iyileşince aynı 18 yolun veto ve seçim dağılımı değişiyor mu? |
| 2 | Ana nesne tespiti | D1 yakın sürüm, D2 küçük gövde, D3 klasik geniş gövde | Yaya ve bisikletli yakalama artışı yanlış alarm pahasına mı geliyor? |
| 3 | M03 → M06 | S1, S2, S3 tek ön görüntülü semantik kıyas | Tehlikede yanlış açık kararı ve geçersiz yanıt azalıyor mu? |

Her brifing değişkenleri ve sabit katalog revizyonlarını, her yönergenin R-11 bölümü eşli ölçümü açıklar. Tam sürüş, dış model kurulumu veya toplu tarama başlatılmaz. Bu güncelleme eski geniş muadil yasağını yalnız bu dokuz hücre için daraltır. 61 satırlık arşiv ve birleşim matrisi açılmaz. Yedi açık ve NO-GO sürer.
