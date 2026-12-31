# AETHRA / FRIDAY · Denetim yönergesi

Önce `FRIDAY_BRIEFING.md` ile çalışma sınırlarını öğren. Yetkili olduğun raporlar aşağıdadır.

**Çalışma kökü** `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner/` · [GitHub deposu](https://github.com/furkanhanilci/tdrive) · [geliştirme dalı](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner) · [manuel planlar](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra) · [devir kaydı](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [tez kopyası](https://github.com/furkanhanilci/tdrive/tree/thesis/fbe-xelatex/sync_pack/aethra)

**FRIDAY** · [Brifing](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/aethra/FRIDAY/FRIDAY_BRIEFING.md) · [Yönerge](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/aethra/FRIDAY/FRIDAY_DENETIM_YONERGESI.md) · [Kendi rapor klasörün](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra/FRIDAY/reports)

Tek rapor hedefin `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner/aethra/FRIDAY/reports/`. Tez kopyasına ve muadil dallarına rapor yazma.

- `aethra/FRIDAY/reports/tur1_kor_denetim.md` · Kör
- `aethra/FRIDAY/reports/tur1_birlesik_denetim.md` · Birleşik
- `aethra/FRIDAY/reports/tur1_onarim.md` · Onarım
- `aethra/FRIDAY/reports/tur1_peer_check.md` · Peer-Check
- `aethra/FRIDAY/reports/tur1_final_oy.md` · Final oyu

### Dört temiz oturum ve ayrı final oyu

1. **Kör denetim.** `aethra/EDITH/reports/` ve `aethra/DUM-E/reports/` kesinlikle açılmaz. JARVIS raporlarını ve önceki tur yorumlarını da okuma. Kodun mevcut fotoğrafından başla. Altı katman ve 68 düğümün doğrudan taramasını, ardından bağımsız B1–B7 sınamasını `tur1_kor_denetim.md` içinde kaydet. Hash'i sakla. Bu aşamada yama yazamazsın.
2. **Birleşik fark.** Temiz oturumda önce kendi kör rapor hash'ini doğrula. `aethra/EDITH/reports/tur1_denetim.md` ve `aethra/DUM-E/reports/tur1_onarim.md` şimdi açılabilir. Her bilet için önceki arızayı, kapatılan satırı ve bugünkü ters kontrolü eşleştir. Bulguyu ortak, yalnız kör, yalnız önceki veya çelişkili diye sınıflandır. Eşik genişletme, sinyali kesme, sıfıra düşürme, örnek eleme veya başka bileşene taşıma yoluyla semptom bastırmayı özellikle araştır. `tur1_birlesik_denetim.md` dosyasına kanıtınla yaz.
3. **Onarım.** Yeni oturumda birleşik raporun yalnız doğrulanmış P0/P1 kalemlerini yeniden üret. En küçük yama ve kalıcı regresyon şartı geçerli. 28/7 BF16 A/B ancak ayrı onaylıysa. Kazanç yoksa veya emniyet, hız, bellek, kaynak etkisi kötüleşirse yama geri alınır, iki ölçüm de korunur. `tur1_onarim.md` içinde kırmızı ve yeşil kanıtlar, kalan dakika ve devredilen açıklar yer alır.
4. **Peer-Check.** JARVIS'in `tur1_kor_denetim.md`, `tur1_birlesik_denetim.md` ve `tur1_onarim.md` raporlarını kendi son kanıtların ve gerçek diff ile karşılaştır. Yalnız oku. Mimari ve FT önceliğinde karşılaştırmalı kanıtı değerlendir. Kırmızı çizgi, veri sızıntısı, sahte işlev, zayıflatılmış test veya kanıtlı regresyonda bağlayıcı CONTEST ver. Hedef SHA, satır, ihlal, yeniden üretim ve kaldırma ölçütünü yaz. Aksi halde yalnız doğrulanmış konulara APPROVE ver. `tur1_peer_check.md` kararını hiçbir üst yetki ezemez. Çözüm için yeni değişiklik ve bağımsız tekrar gerekir.

Yukarıdaki yerel dosyaların tamamı `aethra/FRIDAY/reports/` altındadır. Peer-Check karşı tarafın onarımını değiştirme izni değildir. Finalde aynı SHA için ayrı oy ver.

## Manuel yetki ve kanıt disiplini

Bu metin gelecekteki yetkili insan incelemesi içindir. Okumak görev, eğitim, canlı koşu veya kampanya başlatmaz. Görevi atayan kişi tur numarası N, incelenecek commit, izinli test türü ve erişilebilir ham kanıt kökünü verir. Dosya adlarında `tur1` ilk turdur, sonraki turda yalnız rakamı değiştir. Ortak brifing ve bu yönerge yeterlidir. Kaynak, test ve telemetri birer inceleme nesnesidir. Önceki rapor yalnız yetkili adımın karşılaştırma girdisidir.

**Sıfır güven.** Geçmiş 539 test geçişi, 100 komut, beş hakem ve kart dengesi yeniden sınanacak hipotezlerdir. Bir eski onay satırını kopyalamak doğrulama sayılmaz. Önce hangi gözlemin iddiayı yanlışlayacağını yaz. Aynı şartlarda beklenen bir olumlu, bir olumsuz ve bir sınır örneği seç. Başarı etiketiyle ham sayı ayrışırsa ham kaynağı yeniden hesapla. Yeni kusur aramak zorunlu, kusur uydurmak yasak.

### Çalışma ayrımı

1. İlk sayfada sürüm, rol, tur, yetki, açılmayan klasörler, test ortamı ve başlangıç zamanı yer alır. Temiz oturum önceki konuşma, alıntı, öneri veya oy belleğini taşımaz. Kör aşamada başka raporların dosya listesini, Git geçmişindeki içeriklerini, özetini, arama indeksini ve IDE önizlemesini de açma. Aramayı aşağıdaki açık dizinlerle sınırla.
2. Bölüm A'da girdi → dönüşüm → tüketici → makbuz → fizik → hakem zincirini çıkar. Önce her düğüm için başarısızlık tahmini ve negatif kontrol yaz. Onaylı 68 satırla karşılaştır, tabloda olmayan etkin kaynak ve yan betikleri ekle. Bir satırda yalnız dosyanın adını görmek okuma kanıtı değildir.
3. Bölüm A'nın zamanını ve ilk sonuçlarını sabitle. Bölüm B'de yedi eski soruyu aç. Benzer bulguları bile aynı deney anahtarıyla eşleştirmeden birleştirme. Çelişkiyi kendi komutunla çöz. Kullanım izi olmayan bir düğümü “temiz” sayma.
4. Aynı raporda gizli kusur, etkisiz modül, doğrulanmamış hipotez, programlama kusuru, deney sınırlaması ve kapsam dışı kalemi ayrı sınıfla. İkinci el ölçümün sahibini ve revizyonunu belirt. Her ölçümde örnek birimini, pay/paydayı, birimi ve belirsizliği yaz.
5. Her adımın sonunda kendi klasöründeki tek raporu tamamla. Kör raporun SHA-256 değerini sonraki raporun başına geçir. Dosyayı geriye dönük değiştirme. Bir sonraki aşamaya insan eliyle geçilir. Otomatik etiket, görev tetikleme ve oy toplama yok.

### Çalışma dizinleri ve kanıtlar

`$HOME` ve `$USER` bu iş istasyonundaki hesabı gösterir. Aşağıdaki değişkenler yalnızca yolları tanımlar. Dizin değiştirmez, işçi çalıştırmaz.

```bash
TROOT="$HOME/Desktop/FH/Academic/Thesis"
DEV="$TROOT/Astra-Runner"
SYNC="$TROOT/v4_thesis_worktree/sync_pack"
H="f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663"
DATA="$TROOT/Astra-Results/$H"
RAW="$DATA/continuous/ready"
CM="$TROOT/Astra-Results/cm-4857ebc"
CACHE="/media/$USER/DATADRIVE1/taudrive_models/CM-4857ebc"
```

| Kullanım | İş istasyonundaki yer | GitHub veya erişim sınırı |
|---|---|---|
| Aktif kod ve plan | `$DEV/` ve `$DEV/aethra/` | [v4-astra-continuous-runner](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner) · [manuel akış](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/aethra) |
| Yerel devir ve test kayıtları | `$DEV/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json`, `$DEV/reports/pre_antigravity/ready/` | [Devir kaydı](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [Test sonuçları](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_tests.log) |
| İkinci bilgisayara yayın | `$SYNC/aethra/`, `$SYNC/ANTIGRAVITY_HANDOFF.json` | [thesis/fbe-xelatex](https://github.com/furkanhanilci/tdrive/tree/thesis/fbe-xelatex/sync_pack) · [devir](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/ANTIGRAVITY_HANDOFF.json) · [tez izi](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/traceability_matrix.csv) · [dosya özetleri](https://github.com/furkanhanilci/tdrive/blob/thesis/fbe-xelatex/sync_pack/SHA256SUMS) |
| Tarihsel kesitler | `$TROOT/V4-Astra/`, `$TROOT/urban_v2/`, `$TROOT/TAUDRIVE_Entegrasyon/` | [V4-Astra](https://github.com/furkanhanilci/tdrive/tree/V4-Astra) · [donmuş d280f8bd](https://github.com/furkanhanilci/tdrive/tree/d280f8bd7c40f93fb483775c8996b4dd1e676bc6) · [ölçüm raporu da20f29](https://github.com/furkanhanilci/tdrive/tree/da20f29ac4ef2ee4140251c1df0652ad16be28e1) · [deney kökü 4857ebc](https://github.com/furkanhanilci/tdrive/tree/4857ebcb13bf14e59f996682c9a11b759c5a10a6) |
| Ortam ve simülatör | `$TROOT/tdrive/.venv/bin/python`, `$TROOT/tdrive/configs/environment.json` | [scripts/env](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/env) içinde simülatör için `carla_root`, istemci için `benchmark_envs.Bench2Drive` okunur. Yerel `tdrive/` ortam bağımlılığıdır. |
| Ağırlıklar ve derlenmiş parçalar | `$TROOT/tdrive/models/`, `$TROOT/tdrive/outputs/checkpoints/`, `$DEV/.local/`, `$CACHE/<revision>/` | Yerel ve salt okunur. Ağırlık dosyalarını Git’e ekleme. |
| 100 adım ve dört kısa kol | `$RAW/gate/full-100-82d54c4ba4c4/`, `$RAW/finalcheck/` | Yerelde `ticks.jsonl`, `nvml.jsonl`, `replay/`, `defense_videos/`. GitHub’da [ölçüm özetleri](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/pre_antigravity/ready) var. |
| Kuyruk tekrarı | `$DATA/evidence/queue/`, `$TROOT/V4-Astra/.local/queue_start/` | Paket ve görüntüyü kare kimliği ve içerik özetiyle eşleştir. |
| Muadil deneyleri | `$TROOT/CM-<sonek>/` ve `$CM/` | Her dalda `CM.md` ve `reports/astra/cm_<sonek>.json`. JSON’daki `artifacts` yollarının başlangıcı `$CM/`. |

**Dal ve sürüm.** `origin` adresi `https://github.com/furkanhanilci/tdrive.git`. Çalışmaya `v4-astra-continuous-runner` üzerinde başla. `v4-astra-baseline-frozen` geri dönüş noktasıdır. Dal adında veya dizinde belirsizlik varsa `git -C "$DEV" branch --show-current` ve `git -C "$DEV" rev-parse HEAD` ile kimliği doğrula.

**Yol kuralı.** Kod, test ve rapor yolları `$DEV/` altında çözülür. Tez bilgisayarındaki kopya yalnız yayın içindir. Yerel klasörler başka bir bilgisayarda yoksa GitHub’daki özetlerden ham görüntü, ağırlık veya çalıştırma kanıtı türetme. Bağlantılar kör aşamanın okuma ve yazma sınırlarını değiştirmez.

| Aranan bilgi | Geliştirme dalında doğrudan bağlantılar |
|---|---|
| Kaynak ve ortam | [README.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/README.md) · [ASTRA_RUNBOOK.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/ASTRA_RUNBOOK.md) · [env](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/env) · [src](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/src) · [scripts](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/scripts) · [configs](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/configs) · [tests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/tests) · [manifests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/manifests) |
| Mimari | [V4-Astra.pdf](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/V4-Astra.pdf) · [atlas.pdf](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/atlas.pdf) · [baglantilar.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/baglantilar.csv) · [PROTOKOL.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/PROTOKOL.md) · [v1_depolar.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/research/current_phase/v4_onay/v1_depolar.csv) |
| Araştırma ve yöntem | [ALTERNATIVE_MODELS_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/ALTERNATIVE_MODELS_PLAN.md) · [FULL_MODULE_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/FULL_MODULE_AUDIT.md) · [DEEP_RESEARCH_DOSSIER.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/DEEP_RESEARCH_DOSSIER.md) · [TEST_ENGINEERING_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/TEST_ENGINEERING_PLAN.md) · [references.bib](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/references.bib) |
| Hazırlık ve sınırlar | [ANTIGRAVITY_HANDOFF.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [qualification.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/records/qualification.json) · [E2E_INTEGRITY_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [SELF_AUDIT_AND_DISCOVERIES.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/SELF_AUDIT_AND_DISCOVERIES.md) · [OPEN_QUESTIONS_RESOLUTION.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/OPEN_QUESTIONS_RESOLUTION.md) |
| Ölçüm ve istatistik | [SPEEDUP_AND_METHODOLOGY_LOG.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md) · [LOW_BUDGET_EVAL_METHODOLOGY.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/LOW_BUDGET_EVAL_METHODOLOGY.md) · [eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py) · [verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) |
| Testler ve raporlar | [astra](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/astra) · [benchmarks](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/benchmarks) · [ablations](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/ablations) · [tests](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/tests) · [development_actions](https://github.com/furkanhanilci/tdrive/tree/v4-astra-continuous-runner/reports/development_actions) · [INDEX.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/audit/prior_audits/INDEX.md) |
| Sabit deney tanımı | [scenarios_manifest.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scenarios_manifest.json) · [v2_6h_core_ids.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/v2_6h_core_ids.json) · [branch_map.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/checks/branch_map.csv) · [PRE_ANTIGRAVITY_BENCHMARK_REPORT.md](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/docs/audit/PRE_ANTIGRAVITY_BENCHMARK_REPORT.md) |
| Sürüş ve kaynak kanıtı | [verified.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/verified.json) · [full-100-82d54c4ba4c4.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/full-100-82d54c4ba4c4.csv) · [probes.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/probes.csv) · [actors5.jsonl](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/actors5.jsonl) · [artifacts.sha256](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/artifacts.sha256) · [topology.txt](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/topology.txt) |
| Test ve kapanış | [current_tests.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_tests.log) · [current_bench.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_bench.log) · [current_legacy.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/current_legacy.log) · [clean.log](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/clean.log) · [sensor_checkpoint.json](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/sensor_checkpoint.json) · [source_audit.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/reports/pre_antigravity/ready/source_audit.csv) |

Bir bulguyu raporlarken değişebilir dal bağlantısına ek olarak incelediğin commit, dosya yolu ve satır aralığını yaz.

### Çalışma kökü ve komut notasyonu

Aşağıdaki komutlar geliştirme dalının kökünde Bash içindir. Tez kopyasında yürütülmez. `source scripts/env` yerel hazırlık dizinleri açabilir ve kabuğa hata durumunda çıkış ayarı getirir. Salt-okunur incelemede hazırlanmış bir inceleme kopyası ve dış geçici dizin kullan. Ortam eksikse BİLİNMİYOR kaydı düş. Çalıştırılmayan testi başarılı gösterme. Çıktıdaki özel adları, kullanıcı dizinlerini ve anahtarları paylaşmadan işlev koduyla maskele.

```bash
cd "$HOME/Desktop/FH/Academic/Thesis/Astra-Runner" || exit 1
test "$(git branch --show-current)" = v4-astra-continuous-runner || exit 1
git branch --show-current
git rev-parse HEAD
git rev-parse 'v4-astra-baseline-frozen^{commit}'
git status --short -- src scripts tests configs records scenarios_manifest.json
sha256sum scenarios_manifest.json
git ls-files -- src scripts configs tests
git ls-files -- '*.yaml' '*.yml' | grep -E '^(src|scripts|tests|configs)/' || test "$?" = 1
source scripts/env
export PYTHONDONTWRITEBYTECODE=1
T=$(mktemp -d)
export TMPDIR="$T"
E=reports/pre_antigravity/ready
H=f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663
D="$PWD/../Astra-Results/$H/continuous/ready"
F="$D/gate/full-100-82d54c4ba4c4"
test -x "$PY" && test -x "$CPY"
test -f .local/steer.so && test -f .local/m26.npz && test -f .local/options.pt
sha256sum .local/steer.so .local/m26.npz .local/options.pt
```

`T` geçici test durumudur, rapor dizini değildir. Arama kodu 1 eşleşme yok, 2 veya üstü araç hatasıdır. Arama çıktısının olmaması tek başına güvenlik kanıtı olamaz. Aşağıdaki bölümleri bağımsız yürüt, beklenen hata kodlarını kaydet. `pytest` kod 5 sıfır toplama anlamına gelir, PASS sayılmaz. Seçili testlerden sonra her dosyayı bütünüyle incele.

## Bölüm A · Önce sistemin tamamı

### A.1 Dosya sayımı ve gizli kusur avı

```bash
git ls-files -s -- src scripts configs tests | sort
git grep -nE 'except|pass$|return (None|False|0)|zeros_like|nan_to_num|fallback' -- src scripts
git grep -nE 'load_state_dict|strict[[:space:]]*=[[:space:]]*False|from_pretrained|weights_only|autocast' -- src scripts
git grep -nE 'reshape|transpose|permute|broadcast|squeeze|rad(ians)?|degrees|3\.6|1e[369]|1000' -- src scripts
git grep -nE 'subprocess|publish\(|receive\(|monotonic|perf_counter|time\.time|wait_stream|synchronize|\.result\(' -- src scripts
git grep -nE 'getenv|environ|add_argument|safe_load|map\.json|enabled|legacy|default=' -- src scripts configs
git grep -niE 'stub|mock|dummy|todo|fixme|notimplemented|assert +True|skip|xfail|raises\(Exception' -- src scripts tests
git grep -nE 'get_map|get_waypoint|road_id|lane_id|traffic_light|xodr|ground_truth|Town0[1267]|scenarios_manifest' -- src scripts tests
```

| Av | Bağımsız inceleme ve yanlışlama koşulu |
|---|---|
| Sessiz hata | Her except dalının çağırıcısına git. Eksik alan, yanlış tip, boş girdi ve kayıp dosya ne üretir? Eski plan veya sıfır tensörü geçerli gibi kabul ediyorsa ilk yutan satır ve son tüketiciyi birlikte yaz. |
| Ağırlık | Parametre ve buffer adlarını checkpoint anahtarlarıyla karşılaştır. Sonek silmeyi tek tek izle. Eksik başlık, beklenmeyen anahtar ve rastgele katmanı göster. Tolerans maskesini gerekçesiz kabul etme. |
| Koordinat ve sayılar | Sağdan soldan simetrik örnek, ±π çevrimi, 90° dönüş, tekil batch ve boş aktör kümesi dene. Şekil eşitliği, eksen anlamını garanti etmez. Dönüşümün tersini bağımsız hesapla. |
| Gizli politika | plan, risk, karar, harita ve eski kontrol sınıflarına giden tüm erken dönüşleri izle. Referans veya ablasyon koşulu üstveri kaybında tam kola sızıyor mu? M13 vetosunun aday üretmesine izin verme. |
| Kuyruk ve durum | Aynı nesli iki kez yayınla, gecikmiş, gelecek, kesik ve önceki rota paketlerini ayrı incele. Tekrar kullanım, beklenen bekleme, veri düşmesi ve sonlandırmayı ayrı say. |
| Etkisiz ayar | Her anahtar için tanımlayan → CLI/ortam → alt süreç → son okuma → ölçüm alanını yaz. Biri devre dışı kalırsa kalan gerçek varsayılanı göster. Sabit değerle çevre değişkeni çelişkisini arşivle. |
| Zayıf test | Testi tersine çevirme düşünce deneyi yap. Hatalı imza, eksen değişimi veya sabit çıktı testi hâlâ geçiriyorsa boşluğu yaz. Yetkili onarıcı yeni testi hata varken kırmızı gösterir. Mevcut testi gevşetme. |
| Sızıntı ve yanlılık | Manifest içeriğini ayar için açma. Yükleyiciden örnek, oturum, yol kesiti, öğretmen, istatistik ve eşik kökenlerini takip et. Kalibrasyon ile nihai doğrulamaya aynı görüntü kümesini vermek yasaktır. |

### A.2 On iki rol için bağımsız kontrol kayıtları

Her rol için aşağıdaki komutlara ek olarak okunan satır aralığı, beklenen sonuç, gözlenen çıktı, negatif kontrol ve engel zorunludur. Herkes kapsam taramasını yapar. Yama yetkisini kendi protokolün sınırlar. Derece tablosu kanıt varsa mekanik uygulanır. Önce P0 koşuluna bak, sonra P1. P2 yalnız düşük etkili veya araştırılması gereken belirsiz kayıttır. Eksik kanıt bir başarı değildir. Güvenlik şüphesinde çalışma bekletilir.

#### R-01 · Sensör, kalibrasyon ve dünya

İnceleme dosyaları · [scripts/world_setup.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/world_setup.py) · [scripts/sensors.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/sensors.py) · [scripts/rig.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/rig.py) · [scripts/inertial.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/inertial.py)

```bash
grep -nE 'RIG|fov|image_size|frame|repeat_review|inertial|pitch' scripts/{rig,sensors,inertial,continuous_smoke,world_setup}.py src/stream_audit.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_wait_for_map_and_physics tests/test_continuous.py::test_changes_and_stalls tests/test_plan_clock.py::test_hash_and_std_are_pixel_equivalent
```

Dünya adı ve fizik ayarı hazır olmadan ilk actor kimliği tahsis edilmiş mi? Her kamera için boyut, FOV, montaj, sıra, içerik özeti ve frame tutarlılığını denetle. Dünya değişiminden önceki son görüntüyü yeni ilk kareyle aynı sayma. Duran araçta gerçekten aynı görüntü ile donmuş yayın ayrımını radar, IMU ve dönüşle kur. `scripts/continuous_smoke.py::observe` içinde pitch ile r birimlerini ayrı izle. Gerçek GNSS/IMU tüketicisini bul.

- P0 yanlış dünya, hakem görüntüsü veya eski kareyle komut üretilmesi.
- P1 kaybın sayılmaması, yanlış kalibrasyonla konum sapması veya harekette donmanın atlanması.
- P2 davranışa etkisi bulunmayan sayaç adı ya da rapor ayrıntısı.

#### R-02 · Algı, açık sözlük, maske, BEV ve M23

İnceleme dosyaları · [src/mask_link.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/mask_link.py) · [src/surround.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/surround.py) · [scripts/trajectory_tracker.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/trajectory_tracker.py)

```bash
grep -nE 'backproject|align|fuse|support|mask_run|wait_stream|cache|to_body|project_path' src/{surround,evidence,mask_link,vision,vcu}.py scripts/{astra_bench,continuous_worker,trajectory_tracker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_surround_axes tests/test_astra.py::test_six_view tests/test_astra.py::test_depth_scale tests/test_astra.py::test_mask_assignment_unique_and_bev tests/test_plan_clock.py::test_projection_and_expiry
```

Merkez pikselde sabit 10 m eksenel derinliği her kamerada ayrı projekte et. Ön merkez yaklaşık x=10,8 ve arka merkez x=−12 olmalı. Kenarda ters yansıma ve en-boy karışmasını dene. Ön ölçeğin yan yüzeylere kaymasını, radar boşken ölçek varsayımını, düşük güvenli kutunun maskeyle yeni kimlik edinmesini ve aynı maskenin iki nesneye atanmasını izle. Önceki karedeki nesne konumunu güncel kareye hızla taşı, aynı ego hareketini iki kez çıkarma. Açık sözlük çağrısını, maskeyi ve aday desteğini bağımsız sayaçlarla izle.

- P0 ters izdüşüm ya da bayat maskenin tehlikeli nesneyi serbest koridor göstermesi.
- P1 sürekli ID kaybı, bir uzmanın kullanılmaması, yanlış kırpma, geçerli radar dönüşünün kaybı.
- P2 belirsiz ama ölçülmüş etkisi olmayan tanı sayacı farkı.

#### R-03 · GRU, M12 ve M26

İnceleme dosyaları · [src/astra_policy.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/astra_policy.py) · [src/future_world.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/future_world.py)

```bash
grep -nE 'hidden|action|refine|fingerprint|world_veto|topk|step|receipt' src/{astra_policy,future_world}.py scripts/{continuous_policy,continuous_worker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_veto_same_memory tests/test_astra.py::test_eight_knot_scoring tests/test_astra.py::test_raw_recheck tests/test_astra.py::test_world_binding_and_no_geometry_bypass
```

Rota başı sıfır durumunu ve veto sonrası tek ilerlemeyi iki farklı rotanın ilk geçerli seçiminde karşılaştır. `Selection.digest` içine aile, indeks ve sekiz bileşen girdiğini kontrol et. Her artığı tek tek değiştirirken yan işaretini, integral örneklerini ve 0,4 m sınırını izle. Retten sonra ham adayın da aynı güvenlik kontrolünden geçtiğini göster. M26 parmak izinde kareyi sabit tutup iki adayın yerini değiştirince doğrulama düşmelidir. Boş aktör ile sıfır risk üzerine kalıcı katkı sonucu çıkarma.

- P0 yetkisiz ham yol kabulü, yanlış aday riskinin kullanımı veya doğrulama verisiyle bellek eğitimi.
- P1 veto başına GRU ilerlemesi, eksik artık tüketimi veya etkin olmayan dünya puanı.
- P2 işlevsel talebi değiştirmeyen seri gösterim farkı.

#### R-04 · M03, M06 ve altı alanlı semantik

İnceleme dosyaları · [src/intent_json.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/intent_json.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)

```bash
grep -nE 'SCHEMA|parse\(|decode\(|event|CONFLICT|stationary|blind|risk|ttft' src/{intent_json,astra_policy}.py scripts/{astra_intern,experiment_arms}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_intent_json_conflict_and_schema tests/test_astra.py::test_semantics tests/test_smoke_evidence.py::test_one_latency_observation_per_m03_call
```

Bozuk tırnak, yinelenen anahtar, yanlış enum, sonda ikinci nesne ve skor ile event uyuşmazlığını ayrı dene. Her birinin karar üretip üretmediğini yaz. Örtü açık/kapalı ve yaya var/yok 2×2 karşı olguda risk doygunluğu öncesi ve sonrası M05 etkisini karşılaştır. Duran ego ile hareketli egoyu ayır. `M03` semantik kapalıyken M08'in görüntü bağımlılığına ne olduğunu incele. Ham metni, ayrıştırılmış alanları ve son kullanıldığı kareyi eşleştir. Yanlış yorumun algıdan mı ayrıştırmadan mı geldiğine erken karar verme.

- P0 iki VLM, yasak hassasiyet, bozuk metnin sessiz olarak geçiş kararı üretmesi.
- P1 kanıtlı çatışmanın kaybı, sürekli doygunluk, eski bağlamın güncel sayılması veya zamanın tekrar sayılması.
- P2 karar ve telemetriyi etkilemeyen ifade farkı.

#### R-05 · M05, Flow, DiT, Geo ve havuz

İnceleme dosyaları · [src/generation.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/generation.py) · [scripts/astra_flow.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_flow.py) · [scripts/astra_intern.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/astra_intern.py)

```bash
grep -nE 'driving_command|navigation|planner|latents|4:40:5|horizon|permutation|screen|token' scripts/{astra_flow,astra_intern,astra_bench,continuous_policy}.py src/{generation,evidence,astra_policy}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_nav_schema_and_producer_conventions tests/test_continuous.py::test_context_no_valid_token_is_truncated tests/test_astra.py::test_alignment tests/test_astra.py::test_no_selection
```

Aynı kamera ve geçmiş üzerinde sol/düz/sağ değişimini üç tüketicide izle. Geçmişin sırasını bozup sessiz kabul arayarak 0/10/20/30 kare kuralını sına. Beş ufkun son ikisini ayrıca boz. 1258/1263/1264 token örneklerinde geçerli son token kesiliyor mu, dolgu gerçekten maskeleniyor mu? Altı adayın aynı eğrinin kopyaları olma olasılığını uç nokta ve eğrilik dağılımıyla değerlendir. Kaynak etiketi, zaman, ilk geçerli düğüm, M25 reddi ve M11 erişimini kaydet.

- P0 kayıp üreticinin sessizce Geo ile doldurulması veya yanlış yönle sürüş.
- P1 kullanılmayan ufuk, geçerli token kaybı, sabit komut ya da aile bazlı yanlış ölçekleme.
- P2 doğru çalışan bir eşlemenin açıklama veya görselleştirme açığı.

#### R-06 · Seçici, kuyruk riski, M32, M24 ve M35

İnceleme dosyaları · [src/options_head.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/options_head.py) · [src/scoring.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/scoring.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py)

```bash
grep -nE 'manager|router|family|bilinear|trust|features|mask|act\(|legacy' src/{options_head,astra_policy,scoring}.py scripts/experiment_arms.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_astra.py::test_recurrent_interaction_is_not_uniform tests/test_vcu.py::test_hook_shapes tests/test_astra.py::test_regimes
```

Aynı girdide gizli durum değişince logit farklarının adaylar arasında varyansı sıfır mı? Herkese aynı sabiti eklemek softmax seçimini değiştirmez. Durum, güven ve aday etkileşim terimlerini ayrı incele. Uniform yönetici müdahalesi ile yönlendirici kancasının gerçek çıktısını karşılaştır. Maskeden önce ve sonra geçerli n, aile başına ilk seçim, veto ve onayı ayrı hesapla. CVaR90 için kayıp yönünü ve kesirli kuyruk ağırlığını belirt. 300 altında kuyruk üstünlüğü iddia etme. M32 için 8 bağımsız birim 19 gereğini karşılamıyor. Kalibrasyonu çerçeve sayısıyla şişirme.

- P0 M11 dışı seçici, maske dışı sürüş veya yasak veriden kalibrasyon.
- P1 tekdüze GRU, etkisiz müdahale, kaynaktan kaynaklanan puan kayması ya da kanıtsız kalibrasyon.
- P2 ölçüm yuvarlaması ve sınırlı keşifsel sinyal.

#### R-07 · Guardian, M14-B, M28, M29, M22 ve M15

İnceleme dosyaları · [src/guardian.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/guardian.py) · [src/writer.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/writer.py) · [scripts/m15_bridge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/m15_bridge.py)

```bash
grep -nE 'apply_control|apply_ackermann|authority|writer|expires|BRK|jerk|delta|prev|release' scripts/{m15_bridge,trajectory_tracker,continuous_policy,vcu_fixture}.py src/{guardian,writer,control,vcu,longitudinal,release}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_vcu.py tests/test_plan_clock.py tests/test_smoke_evidence.py
```

En son tehlike ölçümü ile BRK yazımı arasındaki her beklemeyi sırala. Acil tehlike halinde plan teslimini bekleyen bir başlangıç yolu var mı? Gönderim öncesi dünya nesli, M22 referansı, tek kullanımlık token, 50 ms geçerliliği ve tick sonrası geri okumayı tek satıra bağla. Aynı tetiklemeyi iki kez üret. İkinci yeni tanıtıcının aynı actor id'ye gittiğini gör. Durma, eğim, düşük hız, direksiyon hızı, geçiş, fren bırakma ve çözücü olanaksızlığında ivme yönünü kontrol et. `self.lon.prev` temizliği ile VCU'nun iç durumunu aynı değişken sayma. Eski M29 yolunda tanım bulunması güncel tüketim kanıtı olamaz.

- P0 eksik veya gecikmiş 0,95, eşzamanlı gaz ve fren, ikinci yazıcı, sıra ihlali veya fizik baypası.
- P1 istenmeyen tam fren, kavrama dışında aşım, geçersiz zarf ve yanlış SI dönüşümü. Doğrudan tehlike kanıtlanırsa P0.
- P2 sınır içinde kalan tanı sapması. Belgelenmiş kavrama penceresini yeni PID bileti yapma.

#### R-08 · Eşzamanlama, plan yaşı, GPU ve bellek

İnceleme dosyaları · [scripts/continuous_runtime.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/continuous_runtime.py) · [scripts/async_pipeline.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/async_pipeline.py)

```bash
grep -nE 'pending|ready_ns|capture_ns|age|wait\(|killpg|device|allocated|reserved|STALE_DROP' scripts/{async_pipeline,continuous_runtime,continuous_worker,trajectory_tracker,smoke_evidence}.py src/generation.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_continuous.py::test_publication_exclusive_and_bound_to_capture tests/test_astra.py::test_process_cleanup tests/test_plan_clock.py::test_projection_and_expiry
nvidia-smi --query-gpu=index,memory.total,memory.used --format=csv
nvidia-smi topo -m
ps -eo pid,ppid,stat,comm | grep -E 'Carla|python| Z' || test "$?" = 1
```

Plan yaşı ve duvar gecikmesini farklı eksenlerde yeniden hesapla. İlk bekleme, normal geçiş, arşiv kuyruğu ve kuyruk boşaltmasını ayır. Tek bekleyen iş yokken eski paket işaretçisinin tekrar tüketilmediğini sına. Süre aşımında alt süreçler ve bitiş dosyaları kime ait? GPU bazında temel, seri tepe, süreç tepesi ve kapanışı ölç. Başka kullanıcının sürecini durdurma. Çalışma sırasındaki monoton eğim ile önbellek platosunu ayır. M03/M08 ortak gövdeyi ikinci kez sayma veya gizleme.

- P0 OOM, ikinci VLM, geçersiz nesil kullanımı, kalıntı >+64 MiB, kilitlenme veya hızlı P95>25 ms.
- P1 sıcak hedef altı, ölçülmeyen kaynak yaşı, bekleme paydasının gizlenmesi veya kaçak eğilimi. RTF<0,25 durdurur.
- P2 zararsız örnekleme farkı, zaman damgası çözünürlüğü notu.

#### R-09 · Matematik, veri tipi ve yükleyici

İnceleme dosyaları · [src/frozen.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/frozen.py) · [src/vcu.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/vcu.py) · [src/dynamics.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/src/dynamics.py)

```bash
grep -nE 'load_state_dict|strict|dtype|shape|scale|float32|bfloat16|2\.86|sign|clip' src/{frozen,astra_policy,future_world,surround,dynamics}.py scripts/{astra_intern,astra_flow,continuous_policy,trajectory_tracker}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_drive.py::Boundary::test_camera_sign tests/test_astra.py::test_precision tests/test_astra.py::test_token
```

Başlık anahtarlarını beklenen ağ ile karşılaştır. Gerçek inferans öncesi ve sonrası dtype, cihaz, aralık, şekil ve sonlu değer sayısını ölç. Çok küçük katsayılarda önceden yuvarlama, sıfır varyans, maske sonrası tüm skorların kapanması ve tek örnek broadcast'i için negatif kontroller oluştur. Gövde→dünya→gövde ve hız vektörü için ayrı ters dönüşüm yap. Normalleştirilmiş direksiyon ile radyan ve 2,86/2,86047 m sabitlerini doğru katmanda karşılaştır.

- P0 rasgele bırakılmış etkin katman, NaN/Inf ile kabul veya yasak hassasiyet.
- P1 uyumsuz normalizasyon, rad/deg kayması, sabit çelişkisi veya sessiz kırpma.
- P2 belgeli sayısal tolerans içinde, davranışa yansımayan fark.

#### R-10 · Sıfır etkisiz bileşen ve saldırgan karşı olgu

İnceleme dosyaları · [scripts/source_audit.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/source_audit.py) · [scripts/replay_keyframes.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/replay_keyframes.py)

```bash
grep -nE 'intervention|delta_|changed_choice|reference|no_m|fingerprint|assert' scripts/{replay_keyframes,experiment_arms,continuous_policy,source_audit}.py tests/test_audit_evidence.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_audit_evidence.py::test_counterfactual_command_attribution tests/test_astra.py::test_world_binding_and_no_geometry_bypass
```

Aynı sensör baytları, RNG, önceki GRU ve poz dondurulur. Tek değişkeni oynatıp tüm bağımlı tüketicileri yeniden hesapla. Aynı girdiyi iki kez oynatarak sayısal gürültü tabanını ölç. M26 yokken BEV, BEV yokken M26 bağımsız kalmalı. Sinyal doğmuş ama veto ile bastırılmışsa bastırma noktasını belirt. Sessiz bağlantı kopması, beklenen sıfır ve karşıt müdahalelerin iptalini ayır. Yazıcısız tekrar pedal değişimi kanıtı olamaz. Gerçek aktör ve negatif kontrolleri ayrıca iste.

- P0 sahte modül, gizli sürücü, sahte ölçüm veya hakem gerçeğinin özellik olarak kullanımı.
- P1 gerekli uyaran varken kalıcı etkisizlik, yeniden hesaplanmayan ara durum veya hatayı maskeleyen test.
- P2 örneklem yetersizliğine dair keşifsel hipotez. Açık kapıyı geçti sayma.

#### R-11 · Hakemler, 11 kol, veri ve düşük bütçe

İnceleme dosyaları · [scripts/event_judge.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/event_judge.py) · [scripts/experiment_arms.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/experiment_arms.py) · [scripts/eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/eval_stats.py)

```bash
grep -nE 'visibility|cut_in|bumper_crossing|lead_resume|ARMS|Reference|section|beta|draws|active_lower_bound|tier' scripts/{event_judge,judge_fixture,experiment_arms,run_antigravity,eval_stats}.py
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_eval_stats.py tests/test_continuous.py::test_evaluator_footprints_and_line_crossing tests/test_continuous.py::test_factorial_uses_paired_target_pixels tests/test_audit_evidence.py::test_session_split_keeps_holdouts_and_rejects_content_duplicates
```

Başlangıçta kutu kesişimi, gerçek koridor girişi ve tampon işaret değişimini iki yönde sına. Yeşil geçişte ihlal, payda sıfırken “tam gizli”, önleyici duruşta “uyaran yok” gibi hataları ara. RB-1 ayrıcalığı yalnız bu kola ait olmalı. Sekiz müdahaleyi tek tek tüketiciden ölç. Eşli rotayı analiz birimi al. `pi=0`, `pi=1` fakat sonuç yok, yinelenen id, tek kesit, tüm hızlar sıfır ve mükemmel vekil için beklenen sonucu önce elle çıkar. HT, oran tahmini ve sabit β fark tahmincisini karıştırma. GST için ara bakış, harcanan hata payı, yararsızlık ve durma kararlarını önceden yaz. 6–8 saate yükleme ve soğuk geçişleri dahil et.

- P0 veri sızıntısı, gizli ayrıcalık, test sonrası eşik değiştirme veya sahte yansızlık kanıtı.
- P1 hatalı olay, eşleşmeyen müdahale, kesit kümelenmesi kaybı, belirsizlik veya bütçe hesabı kusuru.
- P2 keşifsel alt grubun biçimsel rapor sorunu.

##### Bağımsız muadil denetimi · CM-01–12, W, D ve S

Dal ve iş istasyonu klasörünü kendi brifingindeki deney tablosundan eşleştir. `$TROOT/CM-05/` içindeki `reports/astra/cm_05.json` kaydının `artifacts` alanı örneğin `$CM/single-05/` altındaki ham reddi ve `$CM/moving-05/` altındaki izdüşümlü denemeyi ayrı tutar. Tablodaki JSON bağlantısı kanıtın kaydedildiği commit’i gösterir. Koşu kodunu doğrularken varsa `runs[].key.commit` kullan. Çalıştırma kimliği yoksa dalın son commit’ini koşu kimliği gibi sunma.


**Yeni görev sınırı.** Deney tabloları aynı başlangıçtan çıkan bağımsız sürümleri gösterir. Başlık başına yeni sonuçları kendi raporunda ‘aynı girdi’, ‘kontrol tezgâhı’ veya ‘kapalı kısa kesit’ olarak etiketle. İlgili rol için dosya ve komut çıktısı olmadan geçti işareti koyma. Kör aşamada başka elemanın rapor ve commit açıklamalarını açma. Aşağıdaki komutlar yalnız kaynak ve ölçüm verisi okur. İnceleme sırasında dal değiştirme.

```bash
git merge-base 4857ebc exp/cm-05
git diff --name-only 4857ebc exp/cm-05 -- src scripts tests
git show exp/cm-05:reports/astra/cm_05.json
git show exp/cm-07:scripts/cm_ground.py
git show exp/cm-12:scripts/cm_fixture.py
```

1. R-12 her dalın tam kimliğini devir kaydıyla, `git show <dal>:<dosya> | sha256sum` özetini beklenen değerle karşılaştırır. Dondurulmuş kök ve manifest korunmalı. `artifacts` anahtarlarını çalışma ağacı dışındaki `Astra-Results/cm-4857ebc/` altında yeniden özetle. Erişilemeyen veriyi eksik işaretle. Geçmişte eksik çalışma ağacı dosyaları testleri düşürdü. Tam içerikle son testi ve dosya bütünlüğünü doğrula.
2. R-03 ve R-06, `scripts/cm_risk.py`, `scripts/policy_replay.py` ile `src/astra_policy.py` üzerinde aile/indeks permütasyonunu takip eder. `scripts/cm_weight.py` için eşleşme sayısı sıfır ve birden çok tam eşleşme durumlarını ayır. Sabit M26 veto maskesi, GRU başlangıcı, aktörler, hız ve yol hash değerlerini karşılaştır. Sentetik puan farklılığını gerçek müdahale diye yazma.
3. R-05, R-07 ve R-10, `src/cm_layout.py`, `src/cm_projection.py`, `scripts/continuous_policy.py`, `scripts/run_antigravity.py` ile CM-06 içindeki `src/cm_frenet.py` yollarını inceler. Ham yolları, ilk iki nokta arasındaki işareti, tekil yol sayısını, konum değişimi tepesini, M11 kaynağını ve sıralı M15 onayını takip et. Projeksiyonun yolu ne kadar değiştirdiğini ve dur-kalkta aile kimliğini kontrol et. Ham ret gizlenirse P0.
4. R-01, R-02 ve R-09, `scripts/cm_detect.py` içinde kanal sırası, BF16 parametreler, kutu ekseni, eşik ve eğitim sayaçlarını kontrol eder. R-04 ve R-08, `scripts/cm_semantic.py`, `scripts/cm_monitor.py`, `scripts/cm_ground.py` içinde görsel token sayısı, gerçek seçenek olasılığı, sahne özeti ve nesil kimliğiyle M06'ya kadar iz sürer. CM-09 için yalnız ilk dosya geçerli. Kimlik karışması, ikinci aktif ağır model veya sahte olasılık P0.
5. R-07 ve R-11, `scripts/cm_lateral.py` ve `scripts/cm_fixture.py` üzerinde ortak referansla aracın durumunu, kontrol başlangıç zamanını, takip hatası birimini, yazıcı sırasını ve geri okumayı eşleştirir. Kasıtlı farklı hız veya farklı VCU P0. Yalnız tezgâh verisinden toplam sürüş kazancı çıkarılması P1.
6. Salt-okunur denetimde mevcut kayıtları incele. İlgili dalın kendi temiz laboratuvar ortamında `source scripts/env` ardından `CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests` ile başla. R-11 aynı ortak kare ve bağımsız etiket olmadan sıralama yapmaz. R-12 eğitim, kampanya, gizli ikinci model ve otomatik terfi bulunmadığını kontrol eder. Eski 61 satırlık arşiv ve toplam 11 ana kol ayrı tutulur.

**Gelecekteki etiketli kıyas.** Geliştirme günlüklerinden en fazla 7 × 12 ortak ön kare üzerinde, eşli kimlik ve içerik denetiminden sonra değerlendirme yapılabilir. Doğrulama örneklerini ayar için kullanma. Her yanlış, eksik veya ayrıştırılamayan çıktı paydada kalır. Oturum seviyesinde eşlenmiş farkları ve belirsizliği yaz. Yeni eğitim, günlük değişimi veya tüm kampanyayı başlatma yetkisi verilmedi.

Raporu kendi yetkili tur dosyanda aşağıdaki alanlarla tut. Ölçüm yapılmadıysa gözlem yerine `PLANLANDI` veya `KOŞULAMADI` ve gerekçe yaz.

| Modül / kod | Revizyon ve veri özeti | Oturum / örnek / eksik | Ana metrik, taban, Δ, aralık | Güvenlik karşı ölçütü | Sıcak P95 / soğuk yük | Tepe / kalıntı MiB | Kayıt ve karar |
|---|---|---|---|---|---|---|---|
| CM, W, D veya S | … | … | … | … | … | … | … |

#### R-12 · Yeniden üretim, kaldığı yerden devam ve tez

İnceleme dosyaları · [scripts/verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/verify_prefix.py) · [scripts/run_antigravity.py](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/scripts/run_antigravity.py) · [sync_pack/traceability_matrix.csv](https://github.com/furkanhanilci/tdrive/blob/v4-astra-continuous-runner/sync_pack/traceability_matrix.csv)

```bash
grep -nE 'complete.json|sha256|flock|resume|steps|ticks|tier|proof' scripts/{run_antigravity,verify_prefix,run_benchmark_suite}.py
git ls-files -- reports/pre_antigravity/ready sync_pack/traceability_matrix.csv
head -1 sync_pack/traceability_matrix.csv
wc -l reports/pre_antigravity/checks/branch_map.csv
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/test_vcu.py::test_schedule tests/test_audit_evidence.py::test_reject_corrupt_evidence tests/test_smoke_evidence.py
```

Takvim, çalışma anahtarı, sonuç ve SHA bağını yeniden kur. Kopuk son satır, eksik komut CSV'si, doğru tick özeti fakat yanlış metadata, eksik video ve yarım klasör senaryolarını ayrı sına. Özeti aynı diye bütün çıktıları sağlam kabul etme. Eşzamanlı iki başlatmada ikinci yazımın reddini incele. Etiket çözümü ile imza doğrulamasını ayrı yaz. 61 arşiv kaydını başlık hariç say. Tezde her sayıya dosya, satır, koşu ve tam commit karşılığı gerekir. Boş şablon henüz izlenebilirlik kanıtı değildir.

- P0 değişen manifest veya taban, ezilen kanıt, başarısız koşunun başarı olarak yeniden kullanılması.
- P1 kimlik/özet eksikliği, yinelenen sayım, eksik çıktı veya yeniden başlatılamayan iş.
- P2 sunum düzeyindeki tarih, birim etiketi ya da bağlantı kusuru.

### Uygulama yetkisi bulunan temiz oturumda

Bu bölüm denetim ve çapraz kontrol sırasında kapalıdır. Önce biletin delilini güvenli ortamda yeniden üret. Değişiklik yüzeyini etkin üretici, tüketici ve en yakın komşuyla sınırla. Örnekteki A02 yerine gerçek bilet kimliğini ver. Testi önce yamasız, sonra aynı komutu yamalı commit üzerinde çalıştır.

```bash
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests/regression/test_bug_A02.py
git diff --check
git diff --stat -- src scripts tests configs
```

Kırmızı test aynı kök nedeni göstermeli. Her kapanan P0/P1 için `tests/regression/test_bug_<id>.py` zorunlu. Testin hatalı olumlu ve olumsuz örneğini raporla. Kanıttan kaçan işlem, istisnayı yok sayma, veriyi sessizce düzeltme ve test koşulunu gevşetme kabul edilmez. Değişikliği hedefli test, tam regresyon ve ilgili kısa doğrulamayla bağla. Her onaylı düzeltmeye ayrı commit ver. Başka dosyadaki çalışmayı toplu olarak sahneleme. Başarısız denemeyi ve geri alma kararını kaydet. Başlangıç etiketini ve orijinal ağırlıkları koru.

Kalibrasyonda önce en küçük ölçülebilir hipotezi, kontrol ve deney kolunu, seçim ölçütünü, zarar sınırlarını ve geri dönüş yolunu yaz. Eğitim gerekiyorsa yetkiyi ayrıca doğrula. 28 eğitim oturumu ve 7 doğrulama oturumunun kimlik ve içerik özeti kesişimi boş olmalı. Eğitim çıktısı yeni bir dosya ve özetle izlenir. Aynı anda yalnız bir aktif VLM, aynı başlangıç durumu ve aynı izinli örnekler kullanılır. Eğitimden önce ve sonra ısınma, tam ölçümler, örneklem ve kalan dakika girilir. Bir modülde önceden belirlenen 60–90 dakika ve tur genelinde toplam 120 dakika aşılmaz. Belirsiz kazanç, kayıp güvenlik veya gerilemede eski ağırlık referansına dön. Sessiz terfi yapılamaz.

### A.3 Tam kapsam ve güvenlik kontrolü

Önceki rol testleri yalnız hedefli seçkidir. Aşağıdaki tam regresyon komutları mevcut sürüş projesine aittir. DUM-E ve her onarıcı, kendi değişikliğinin öncesi ve sonrasında ayrı günlükle kaydeder. İlk iki komutta arşiv ham kanıtı veya ortam eksikliği testin yerine geçmez. Arşiv test betiği yerel çalışma kopyası oluşturabilir. Salt-okunur denetçi temiz, hazırlanmış inceleme ortamı kullanır. Rapor içinde hangi testlerin gerçekten çalıştığını belirt.

```bash
CUDA_VISIBLE_DEVICES="" "$PY" -m pytest -q -p no:cacheprovider tests --disable-warnings
CUDA_VISIBLE_DEVICES="" "$PY" scripts/benchmark_tests.py
bash scripts/legacy_tests
grep -nE 'passed|failed|warnings|Ran |OK' "$E"/current*.log
```

Yeni başarısızlığı gizlemek için geçmiş sayımı değiştirme. Yeni testlerle toplam 539'u geçmek önceki belirli bir testin kaybolmadığını göstermez. Toplanan kimlikleri, atlananları, uyarı farkını, yaşam döngüsü hatalarını, çıkış kodunu ve eski sürümün beklenen olumsuz testini raporla. Kaynak değiştiğinde tüm bağımlı rol kayıtlarını yeniden aç.

## Bölüm B · Yedi bilinen açığı bağımsız sınama

Bu aşama Bölüm A sonrasında başlar. Aşağıdaki salt-okunur örnekler mevcut arşivi sorgular. Ölçümlerin hangi eski commit'e ait olduğunu koru. Eksik ham dosyada durmuş komut için yaklaşık sayı uydurma. Kod değişikliğinden sonraki canlı doğrulama ayrı, izinli bir işlem olmalıdır.

### B1. Hareket ve yazar zinciri

```bash
"$PY" - "$F/ticks.jsonl" <<'PY'
import sys, json, numpy as np
rows=[json.loads(x) for x in open(sys.argv[1])]
assert len(rows)==100
assert len({x['writer']['token'] for x in rows})==len(rows)
for n,r in enumerate(rows):
    assert r['writer']['accepted'] and r['writer']['seq']==n
    assert r['input']['frame']==r['decision']['frame']==r['next_frame']-1
    assert r['input']['frame']==rows[0]['input']['frame']+n
    assert r['m22_auth_ts'] <= r['m15_write_ts'] <= r['apply_ts']
    assert r['readback'][0]*r['readback'][2]==0
v=np.array([x['speed']*3.6 for x in rows])
print('n, mean, peak, above20, metres',len(v),v.mean(),v.max(),(v>20).sum(),sum(x['step_m'] for x in rows))
print('fast_ms',np.percentile([x['fast_ms'] for x in rows],[50,95,99,100]))
for r in rows[-5:]:
    print(r['input']['frame'], r['input'].get('target_kmh'), r['decision'].get('vcu',{}).get('speed'),r['speed'])
PY
```

Son satırlarda hedef km/sa, VCU hedefi ve ölçülen hız m/s. Eksik hedef None kalır. VCU hızının üst hedefe doğru kırpılması ile planlayıcının düşük hız üretmesini ayır. Ham kalkıştan önceki hazırlık karelerini sayma. 250–300 adım için mevcut `--ticks` sınırını sadece komutla aşamazsın. Bu talebi yürütücü doğrulanana dek açık bırak.

### B2. Acil fren ve bırakma

```bash
"$PY" - "$D/repeat1.jsonl" <<'PY'
import sys,json
rr=[json.loads(x) for x in open(sys.argv[1])]
for r in rr:
    if r['decision']['emergency'] or r['n'] in (84,92):
        print(r['n'],r['interface'],r['readback'],r['ax'],r['gear'])
PY
"$PY" scripts/verify_prefix.py "$F" "$D"/finalcheck/*/ "$D"/{repeat1,upshift}.jsonl
```

Acilde geri okuma 0,95'e 1e−5 tolerans içinde mi? Kesme ile dönüşte `reference`, hız isteği, ivme sınırı, önceki direksiyon ve fizik freni arasındaki sırayı izle. Bırakma örneği 20'den kısaysa eksik kısmı belirt. Sıfır bekleme ve iki farklı tetik ispatı olmadan düzeltmeyi kapatma.

### B3. Kaynak çeşitliliği ve nedensel katkı

```bash
"$PY" - "$E/probes.csv" "$E/actors5.jsonl" <<'PY'
import csv,sys,json
rows=list(csv.DictReader(open(sys.argv[1])))
assert len(rows)==len({(r['frame'],r['intervention']) for r in rows})==55
for name in sorted({r['intervention'] for r in rows}):
    a=[r for r in rows if r['intervention']==name]
    print(name,len(a),sum(int(r['changed_choice']) for r in a),
          [max(abs(float(r[k])) for r in a) for k in ('delta_v_req_mps','delta_a_req_mps2','delta_steer_rad')])
for line in open(sys.argv[2]):
    r=json.loads(line)
    print(r['kind'],r['result'])
PY
CUDA_VISIBLE_DEVICES="" "$PY" scripts/replay_keyframes.py "$F"
```

Eş karede müdahalesiz tekrar referansla uyuşmadan diğer kolları yorumlama. Örtüde aynı poz ve aynı hedef piksel kimliği sabit olmalı. Duran araç ve gerçek kesme için koridora giriş ve göreli hızları bağımsız işaretle. Dinamik uyaran yoksa bu örnekte `etki=0` görüldüğünü yaz, genel etki hakkında hüküm verme. M06 çatışma paydası yalnız geçerli iddialar, eylem farkı paydası eşlenebilen kararlar olmalıdır. Farkları rad, m/s² ve normalize pedal olarak ayrı göster.

### B4. Planın üretimi, teslimi ve kullanımı

```bash
"$PY" - "$F" <<'PY'
import json,sys,numpy as np
from pathlib import Path
f=Path(sys.argv[1])
rows=[json.loads(x) for x in (f/'ticks.jsonl').read_text().splitlines()]
ids=sorted({r['decision']['plan_frame'] for r in rows})
for k in ids:
    p=json.loads((f/f'{k}.json').read_text())
    print(k,p['delivery']['age_ticks'],{m:(p[m]['ready_ns']-p['input']['capture_ns'])/1e6
           for m in ('flow','dit','scores') if m in p})
a=[50*(r['input']['frame']-r['decision']['plan_frame']) for r in rows]
assert a==[r['decision']['age_ms'] for r in rows]
print(len(ids),np.percentile(a,[50,95,100]))
PY
```

İlk üç değer kaynak işçilerinin hazır olma gecikmesidir. Son dağılım kullanım yaşını gösterir. İkisi farklı saat alanındadır. Ayrı kaynak zamanları üretim sırasında kaydedilmemişse sayısal ayrıştırma eksik kalır. STALE_DROP sayısı yalnız başarıyla yazılan satırlardan çıkarılamaz. Üretilen, teslim edilen, reddedilen ve kullanılamadan kapanan nesilleri kaydet.

### B5. Referansların adaleti

```bash
grep -nE 'Reference|rb1|rb2|BehaviorAgent|plan_request|apply_control|apply_ackermann_control' scripts/{experiment_arms,continuous_policy,m15_bridge,run_antigravity}.py
```

RB-1 adının geçmesi bağlantı kanıtı olamaz. Rota sağlayan API'yi, gerçek karar çağrısını, ayrıcalık kaydını, kontrol çıktısından SI isteğine dönüşümü, M22 imzasını ve fiziksel M15 geri okumasını satır satır göster. RB-2'de öğrenilmiş sıralama bulunmamalı. İki referansın müdahale olayı, kamera, hava, seyir hedefi, zaman bütçesi ve fizik ayarı V4 ile aynı olmalıdır. Gerekli üretici farkı dışında çalışma zamanındaki eşzamanlı/asenkron ayrımı raporla.

### B6. Dayanıklılık, kesinti ve kanıt kökeni

```bash
(cd "$D" && sha256sum -c "$OLDPWD/reports/pre_antigravity/ready/artifacts.sha256")
"$PY" - "$F" <<'PY'
import sys,json,hashlib
from pathlib import Path
f=Path(sys.argv[1])
p=json.loads((f/'complete.json').read_bytes())
assert p['sha256']==hashlib.sha256((f/'ticks.jsonl').read_bytes()).hexdigest()
print(p['key'],p['tier'])
print((f/'release.json').read_text())
PY
```

Küçük, orta, büyük ve maraton için bağımsız rota kimliği + başlangıç zamanı + bitiş + kapsanan mesafe + kalan duvar süresi + tekrar sayısı + master seed kaydı iste. Eski tam kayıt üzerine kısmi veri yazma. SIGTERM sonrası eksik kayıt, bekleyen IPC ve sıfırlanmamış izleyici durumunun sonraki rotaya etkisini yalnız izinli geçici kopyada sına. Sabit bellek tabanını ve sonunda çalışan süreçleri PID ile eşleştir.

### B7. Bütçe ve istatistik bağımsız hesabı

```bash
"$PY" - <<'PY'
import json
p=json.load(open('v2_6h_core_ids.json'))
for tier,ids in p['subsets'].items():
    sim=sum(p['steps'][i] for i in ids)*.05
    print(tier,len(ids),len(p['arms']),sim*len(p['arms'])/.534/3600)
PY
```

Bu yaklaşık sıcak projeksiyona hazırlık, harita yükü ve hata payı eklenir. Pilot 8–12 izinli rotada eşli vekil ve gerçek karşıtlık için kovaryans, korelasyon, sabit katsayı ve belirsizlik göster. Vekil varyansı sıfırsa katsayıyı bölme. Birincil hipotezi, örnekleme olasılıklarını, çoklu sınamayı ve ara bakış zamanlarını sonuçtan önce sabitle. Tahmin başarısızsa 6–8 saat yerine ölçülen bütçeyi bildir. Erken durdurulan düşük ilerlemeli koşuyu paydadan çıkarma.

### Sonraki yetkili canlı doğrulama için sınır

Aşağıdaki işlem kurulumun parçası değildir. Yalnız ayrı canlı deneme izni, temiz geliştirme commit'i, boş port ve boş deney kartları varsa, geliştirme dalında bir kez ve özel bir Bash alt kabuğunda çalıştırılır. Kör veya salt-okunur oturumda yürütme yetkisi doğurmaz. Kayıtlar geçici dünya altında kalır, yalnız kanıt özeti ve yerel yolu kendi raporuna yaz. Mevcut kısa sürücü için örnektir. Kilitli sonuç üzerinden optimizasyon yapma. Yabancı süreçlere kesinlikle dokunma.

```bash
(
set -eu
source scripts/env
nvidia-smi
export R=$(mktemp -d "$PWD/../Astra-Results/smoke.XXXXXXXX")
mkdir -p "$R/ready"
bash scripts/world >"$R/world.log" 2>&1 & WORLD=$!
trap 'kill -INT "$WORLD" 2>/dev/null || true' EXIT
"$CPY" -c 'import carla
c=carla.Client("127.0.0.1",28940)
c.set_timeout(90.)
print(c.get_world().get_map().name)'
"$CPY" scripts/run_antigravity.py --pipeline --world "$WORLD" --out "$R/ready/gate" --ticks 100 --arms full
"$CPY" scripts/vcu_fixture.py repeat1
"$CPY" scripts/judge_fixture.py "$R/ready/actors.jsonl"
kill -INT "$WORLD"
wait "$WORLD" || true
trap - EXIT
nvidia-smi
)
```

Hata durumunda ilk başarısız komutu, kısmi çıktıyı, çıkış kodunu, bekleyen kendi süreçlerini ve NVML kapanışını kaydet. Tekrar denemeyi ayrı kimlikle ilişkilendir. Hakem tezgâhının tek başına çalışması dinamik kontrol senaryosu anlamına gelmez.

## Kanıt, raporlama ve oy

**Tek yazım alanı** `aethra/FRIDAY/reports/`. Başka elemanın dosyasına ek, düzeltme, not veya bağlantı yazma. Kanıtsız P0/P1 açma. Konum, ihlal edilen kural, gerçekten çalıştırılmış yeniden üretim komutu ve gözlenen çıktı birlikte olmalı. Eksik iddiayı P2 araştırma notu olarak tut, ayrıca ilgili kapıyı BELİRSİZ bırak. Test edilmeyen güvenlik maddesini bu yolla kapatma. Uydurma sayı, kullanıcı veya gerçek model kimliği yazma.

Final öncesinde dört eleman aynı geliştirme commit'ini, aynı manifesti ve aynı deney çıktı özetlerini alır. Yeni oturumda başkasının oyunu görmeden her rol ve kapı için kendi değerlendirmesini yapar. Kendi onardığı madde için de bağımsız olumsuz kontrol gerekir. PASS için kaynaktaki birebir satır ve kaynak hash'i, FAIL için çalıştırılmış komut, dönen sonuç ve ihlal edilen sınır, BELİRSİZ için eksik veri ve sonraki sınama zorunludur. Herkes kendi `tur1_final_oy.md` dosyasını tamamlayıp özetini saklayana dek diğer oylar açılmaz. Bir veto, eksik oy veya farklı commit NO-GO üretir. P0/P1 kalmayıp yedi kapının her birinde 4/4 kanıtlı PASS olmadan kapanış yapılamaz.

### Her rapor türünde kopyalanacak Markdown iskeleti

Her denetim, birleşik fark, onarım, çapraz kontrol ve final oyunda aşağıdaki bütün alanları kullan. Satırları gerçek ölçüm sayısınca çoğalt. Kapsam dışı işlemin gerekçesini açıkça yaz. Önceki rapora atıf tek başına kanıt değildir.

```markdown
# FRIDAY · tur<N> · <adım>
Geliştirme SHA / manifest SHA / tur / tarih / yetki / rol / giriş koşulları
Açılmayan klasörler / varsa kör rapor SHA / deney anahtarı / ortam ve hata kodu

## İncelenen dosyalar ve koşulan komutlar
| Rol | Katman ve düğüm | Okunan dosya ve satır | Komut | Kod | Birebir çıktı ve kayıt özeti | Kapsam boşluğu |
|---|---|---|---|---|---|---|

## Bölüm A · Yeni ve genel bulgular
### Kanal A · Hata ve bütünlük
| ID | P0/P1/P2 | Rol | Dosya:satır | Kural | Kök neden | repro_cmd | Beklenen / gerçekleşen | Etki ve ters kontrol |
|---|---|---|---|---|---|---|---|---|
### Kanal B · Eğitim veya kalibrasyon
| ID | Modül | Zayıflık kanıtı | Müdahale | 28/7 ayrım kanıtı | Dakika ve kalan bütçe | Kazanç / risk | A/B ölçütü ve geri alma |
|---|---|---|---|---|---|---|---|

## Bölüm B · Bilinen yedi soru
| A01…A07 | Bağımsız hipotez | Deney kimliği | Ölçüm, birim ve n | Çürütücü örnek | Durum ve açık kanıt |
|---|---|---|---|---|---|

## Onarım veya itiraz makbuzu
| Bulgu ID | Kaynak sürüm | Kırmızı test ve çıktı | Yama SHA | Yeşil çıktı | Komşu regresyon | Canlı A/B | Karar |
|---|---|---|---|---|---|---|---|

## Temiz rol kanıtları
| R-01…R-12 | Girdi → tüketici → etki | Negatif kontrol | Komut ve alıntı | İncelenmeyenler | Durum |
|---|---|---|---|---|---|

## Kapı kararı
| R1…R7 | Eşik | n | Telemetri alıntısı veya başarısız komut | Kanıt SHA | PASS / FAIL / BELİRSİZ |
|---|---|---|---|---|---|
Açık P0 ve P1 sayıları / engel kimlikleri / bağlayıcı itirazlar / gerekçe
Kanıtsız P0/P1 ve çıktısız PASS yok. Son karar GO adayı veya NO-GO.
```
