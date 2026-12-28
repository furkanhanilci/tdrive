### 1.4 · Yetki ve yedek geçişleri

**Araştırma ve ölçüm.** Entegrasyon planı `../TAUDRIVE_Entegrasyon/03_Plan/05_Kontrol_Runtime.md:29–40` geç kalan çözümün reddini, alternatifin doğrulanmasını ve yetkisiz çevrim için simülasyon hata prosedürünü ayırıyor. [AS-RTI](https://arxiv.org/abs/2403.07101) hazırlık ve geri besleme maliyetlerinin ayrı izlenmesini gerektiren bir örnek sunuyor. [TEST] `scripts/audit_astra/control.py:62–94` M13 dönüşünü sunucunun nihai beyanından önce yakalar. `control_probe.py` M05'e 65 ms gerçek bekleme ekler. Gecikme enjeksiyonu ile sayaç üzerine eklenen sanal gecikme farklı deneylerdir.

**CTL01 [SAFETY] CRITICAL · Proje özeli.** `src/taudrive/control/supervisor.py:353–380` tüm seçenekler elenince M22_NO_FEASIBLE_REFERENCE döndürüyor. `workers/taudrive_carla_server.py:1256–1267,1474–1479` bunu yeni bağımsız yol ile `accepted=True` yapıyor. Yol ikinci bir fiziksel kontrolden geçmeden M22 kanıtına giriyor. `outputs/figures/audit_astra/control_soak.csv:252–301` durgun ego, 5 m öndeki engel, 50/50 gerçek M13 reddi, 50/50 primary_acados yetkisi, gaz ve fren sıfır. Bu durum bir yetki zinciri açığıdır. Bu örnekte çarpışma ölçülmedi. Engel kaldırıldığında 50/50 yeniden gaz 0,533 (302–351). Mutlak kalıcı kilit iddiası bu örnekte yanlış. C8 durdurma koşulu sunucu 1287–1293'te CONTRADICTED ve mesafe <8 m veya kırmızı ışıktır. Ekip 10.3 bağımsız yol için tekrar doğrulama ve ayrı hata protokolü denemeli. Mevcut fren davranışı korunmuştur.

**CTL02 [SAFETY] CRITICAL · Proje özeli.** Sunucu 1357–1369 ve 1390, M22 saatini M14 başlangıcına bağlıyor. Alternatif tamamlanmasını 1460'ta en çok 2 ms olarak belirtiyor. `scripts/audit_astra/control_probe.log:4–7` toplam 145,313 ve 103,178 ms, M14 11,118 ve 5,528 ms. 50 ms isteklerinde ikisi de primary_acados kabulü aldı. Yalnız çözücü bütçesi uygulanabiliyor. Çevrim bütçesi için açılış, hazırlık, çözücü, gerçek yedek bitişi ve istemci gönderimini tek monoton eksende doğrulamadan sıfır gecikmiş kabul iddiasına veto.

**CTL03 [SAFETY] HIGH · Proje özeli.** `control_soak.csv:352–376` üç kamera kaybı ve +85 ms enjeksiyonunda 25/25 UNKNOWN, late, alternative, fren 0,65. Satır 377–401, +300 ms ile 25/25 expired, M15 ret, dönen fren 0,5. Sunucu 1525–1538 ve `experiments/carla_complete_c01_c24_and_c4.py:456–478` M15 reddinde de istemcinin komutu uygulayacağını gösteriyor. Simülasyon hata freni ayrı bir sınıf olarak kayda geçirilmeli. M17 bütünlüğü tek başına yetki zincirini ispatlamaz. `control_after.log:33` 4325 olay, 375 yazım, 25 ret ve geçerli iz. Komut davranışına dokunulmadı.

### 4.3 · Gerçek acados ve kinematik MPC

**Araştırma ve araç.** [acados Python API](https://docs.acados.org/python_interface/) ve [çözücü teşhisi](https://docs.acados.org/troubleshooting/index.html) doğrultusunda başlangıç doğrulaması, NLP durumu, QP durumu, adayın dinamik yeniden oynatılması ve yetki ayrı kaydedildi. [TEST] `control.py:22–55` E8'i orijinal doğrulama senaryolarında 45'er adım çalıştırır. İlk çağrıdaki hatayı gizlememek için Python istisnasını tekrar yükseltir. E8 214–245 sabit saat kullanır. Bunlar gerçek zaman garantisi ölçümleri değildir.

**CTL04 [FIX] HIGH · Proje özeli.** Önceki `workers/solver.py:363–378` erişimi `solver.get(k,"t")` kurulu API'de geçersiz. `scripts/audit_astra/control.log:1–4` ve `control_probe.log:3` lam boyutları 20, dokuz kez 10 ve 0. Yeni satırlar 363–377 yalnız desteklenen alanları taşır, eş yapılı iç kısıtların çarpanlarını kaydırır. Sınır aşamalarını kendi yerinde bırakır. `scripts/audit_astra/control.diff` tam yama. Çözücü katsayısı, iterasyon ve eşik aynı. Sunucu 1387 her adımda warm_start=None verdiği için bu değişiklik canlı C8 hızlandırması olarak sunulamaz.

|E8 · 45 adım|T10 acados|Yama öncesi|Yama sonrası|Kinematik yeniden koşum|
|---|---:|---:|---:|---:|
|C01|32|7|27|45|
|C02|37|2|45|45|
|C03|45|7|45|44|
|C04|45|13|45|45|
|C19|9|2|8|7|

Kanıt `outputs/tables/T10_nmpc.csv:2–21`, `outputs/figures/audit_astra/control_solves_before.csv`, `control_solves.csv:2–451`. T10 orijinali korunmuştur. Kinematik 186/225. `experiments/e8_control_benchmark.py:118–122` iki girişte sınır kırpması zaten mevcut. Kinematik C19 16 başlangıç, 13 geçersiz aday, 9 solver hatası. C01 ve C19 acados sonuçları tarihî tabloyu yakalamadı. Birebir tekrar iddiası reddedilir.

**CTL05 [OPT] HIGH · Evrensel standart.** C19 45 adımın 8'i kabul edildi. `control_solves.csv:190–207` 18 ret çözücüye ulaşmadı. İlk ret 9,0504 m/s², tepe 11,4646 m/s², model sınırı 8. E8 204,233,246,356–363 düşük tutunmayı bitki lastik katsayılarında uyguluyor. Kontrol modeli nominal, yedek direksiyon hızı sıfır. `src/taudrive/control/nmpc.py:256–266,402–427` başlangıcı ve adayları ayrıca eliyor. 12 sıfır durum kodlu aday geçersiz. Yedi acados status 4 ve yedi QP MINSTEP mesajı var (`control_after.log:5–19`). MINSTEP tek neden sayılamaz. C03 dur-kalk 45/45. Canlı C19 için aynı dağılım çıkarılamaz. Sunucu 1552, ham durum yerine uygunluğu ikili kodluyor.

**CTL06 [OPT] HIGH · Proje özeli.** `workers/solver.py:269–312,391–409` girişi sıfıra göre cezalandırıyor ve beş RTI çağrısına izin veriyor. IPOPT 128–140 ve M14 282–311 giriş farkı ve gevşeme cezası kullanıyor. acados doğrudan aynı problemi çözmüyor. [Çok aşamalı NMPC](https://arxiv.org/abs/2408.07382) ışığında Ekip 10.2 eş maliyet ve eş hesap bütçesi deneylerini ayrı raporlamalı.

### 4.6 · Koridor ve yanal iletim

**Araştırma ve test.** [Sağlam MPC](https://arxiv.org/abs/2402.13183) model ve izleme sapmasını ayrı incelemeyi destekliyor. [TEST] `tests/audit_astra/test_control.py:26–35` OBB ayırıcı eksen için dört dönüşte 5 cm örtüşme, temas ve 5 cm açıklığı ve argüman değişimini sınar. `src/taudrive/control/supervisor.py:155–163` ayrım ekseni aralığı Öklid uzaklığı için alt sınırdır.

**CTL07 [SAFETY] HIGH · Proje özeli.** Sunucu 1211–1227 rotaya göre 5,5 m tüp kullanıyor. Fiziksel bordür geometrisi kanıtı yok. Satırlar 1322–1355 varsayılan `track_accepted_ref=False` iken sıfır ofsetle yeniden rota üretip aynı referans kimliğini taşıyor. İstemci 439–455 bayrağı göndermiyor. `control_probe.log:4–7` aynı sahnede kapalı ve açık için M14 azami mutlak y değeri 0 ve 0,00029259 m. Bu, kaybın mekanizmasını gösterir. Kaçınma kazancı veya C13 nedenini ölçmez. Ölçek 0,999 altındayken açık bayrak da devre dışı. Ekip 10.3 yeniden doğrulama yapmadan açmamalı.

### 7.2 · Uzun koşum ve işlev maliyeti

**Araştırma ve deney.** [AS-RTI](https://arxiv.org/abs/2403.07101) hazırlık bütçesinden hareketle iki ayrı koşum yapıldı. [METRIC] `control_after.log:27–33` 400 sentetik karar, gerçek CPU ağırlıkları ve C çözücü. İlk 250 sabit durum için duvar P50/P95/P99/maksimum 34,277/38,160/41,971/42,837 ms, 50 ms aşımı 0. Önceki koşumda 1 aşım var. RSS 802,32→811,30 MiB. İz bellekte kaldığından bu fark sızıntı ispatı sayılmaz. `outputs/figures/audit_astra/control_soak.png` 3000×1140, 300 DPI. CARLA fizik, TCP ve GPU maliyeti hariçtir.

**CTL08 [METRIC] HIGH · Proje özeli.** Sunucu 867–868 ve 984 M05'i M06 süresine katıyor. `scripts/audit_astra/control_profile.log:4–22` 100 ek hareketli girişte P95 ms cinsinden M13 7,073, solve 5,918, score 5,328, M05 4,305, refine 4,010, generate_flow 2,797, generate_diffusion 1,941, canonicalize 1,731, json.dumps 0,705, M06 ground 0,110. İç içe ölçümler toplanamaz. Serileştirmenin baskın olduğu iddiası bu örnekle desteklenmiyor. [TEST] Çalıştırma komutları aşağıdadır.

```bash
export PYTHONPATH=. OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/astra_ctl_mpl
export LD_LIBRARY_PATH=/media/otonom/DATADRIVE1/taudrive_cache/acados/lib
.venv/bin/python scripts/audit_astra/control.py
.venv/bin/python -m scripts.audit_astra.control_probe
.venv/bin/python -m scripts.audit_astra.control_profile
mapfile -t suite < <(awk -F, '$1 ~ /^tests\/(.*\/)?test_.*\.py$/ {print $1}' scripts/audit_astra/inventory.csv)
.venv/bin/python -m pytest -q "${suite[@]}" tests/audit_astra/test_control.py -p no:cacheprovider --disable-warnings
```

[TEST] Envanterden seçilen taban ve 19 yeni vaka için `scripts/audit_astra/control_tests.log:3` sonucu 193 passed, 108 warnings, 59 subtests passed in 33.62s. `tests/audit_astra/test_control.py:11–24` gerçek ikinci çözümde kaydırılmış tohumu, 38–44 beş hata durumunda komut ve yeni tohum yokluğunu, 46–58 birleşik arıza ve süre aşımında yazma sayısını doğrular.
