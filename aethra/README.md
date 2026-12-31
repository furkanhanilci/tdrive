# AETHRA · Manuel çalışma sırası

**31 Aralık 2026 · Güncel talimat.** Zaman kısıtı yok. Nominal seyir hedefi 50 km/sa. Kilitli 40 ve 50 km/sa tariflerini değiştirme. 65,44 saat ilerideki karşılaştırma sürüşlerine ait tahmindir. Tek dal `main`. Kör incelemede geçmiş bulguları açmadan kendi brifinginin geçerli kararlarını esas al.

**Başlangıç durumu NO-GO.** Bu dizin yalnız insan tarafından başlatılan, klasör tabanlı inceleme içindir. Kurulumda görev ve rapor yoktur. Her geçişte yeni bir oturum aç. İlgili satırdaki iki dosyayı sırayla ver. Diğer brifingler gerekmiyor. Kaynak ve telemetri inceleme girdisidir. Önceki raporlar sadece ilgili satır izin veriyorsa açılır.

**Çalışma kökü** `$HOME/Desktop/FH/Academic/Thesis/Astra-Runner/` · [GitHub deposu](https://github.com/furkanhanilci/tdrive) · [geliştirme dalı](https://github.com/furkanhanilci/tdrive/tree/main) · [manuel planlar](https://github.com/furkanhanilci/tdrive/tree/main/aethra) · [devir kaydı](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [tez aktarımı](https://github.com/furkanhanilci/tdrive/tree/main/sync_pack)

Geliştirme kökü `main` dalıdır. Tez aktarım dizini `sync_pack/` aynı dalda yer alır. Aşağıdaki yollar geliştirme köküne göredir. Örnek tur 1 için yazılmıştır. Sonraki manuel turda `tur1` yerine `tur2` gibi artan bir sayı kullan. Önceki raporu ezme.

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

## Çalışma dizinleri ve kanıtlar

`$HOME` ve `$USER` bu iş istasyonundaki hesabı gösterir. Aşağıdaki değişkenler yalnızca yolları tanımlar. Dizin değiştirmez, işçi çalıştırmaz.

```bash
TROOT="$HOME/Desktop/FH/Academic/Thesis"
DEV="$TROOT/Astra-Runner"
SYNC="$DEV/sync_pack"
H="f5f7796bbf4bddd05d626f89957f6c07984b43b6ef067190703d60cc49b9b663"
DATA="$DEV/.local/results/$H"
RAW="$DATA/continuous/ready"
CM="$DEV/.local/results/cm-4857ebc"
CACHE="/media/$USER/DATADRIVE1/taudrive_models/CM-4857ebc"
```

| Kullanım | İş istasyonundaki yer | GitHub veya erişim sınırı |
|---|---|---|
| Aktif kod ve plan | `$DEV/` ve `$DEV/aethra/` | [main](https://github.com/furkanhanilci/tdrive/tree/main) · [manuel akış](https://github.com/furkanhanilci/tdrive/tree/main/aethra) |
| Yerel devir ve test kayıtları | `$DEV/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json`, `$DEV/reports/pre_antigravity/ready/` | [Devir kaydı](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [Test sonuçları](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/current_tests.log) |
| Tez aktarımı | `$SYNC/traceability_matrix.csv` ve `$DEV/reports/pre_antigravity/` | [Tek dal kaynakları](https://github.com/furkanhanilci/tdrive/tree/main/sync_pack) · [El kitabı](https://github.com/furkanhanilci/tdrive/tree/main/aethra) |
| Geçmiş | `$DEV/docs/gecmis/` | [Kronoloji](https://github.com/furkanhanilci/tdrive/tree/main/docs/gecmis) · [Donmuş taban](https://github.com/furkanhanilci/tdrive/tree/d280f8bd7c40f93fb483775c8996b4dd1e676bc6) |
| Ortam ve simülatör | `$DEV/.local/runtime/.venv/bin/python`, `$DEV/.local/runtime/configs/environment.json` | [scripts/env](https://github.com/furkanhanilci/tdrive/blob/main/scripts/env) içinde simülatör için `carla_root`, istemci için `benchmark_envs.Bench2Drive` okunur. Yerel `tdrive/` ortam bağımlılığıdır. |
| Ağırlıklar ve derlenmiş parçalar | `$DEV/.local/runtime/models/`, `$DEV/.local/runtime/outputs/checkpoints/`, `$DEV/.local/`, `$CACHE/<revision>/` | Yerel ve salt okunur. Ağırlık dosyalarını Git’e ekleme. |
| 100 adım ve dört kısa kol | `$RAW/gate/full-100-82d54c4ba4c4/`, `$RAW/finalcheck/` | Yerelde `ticks.jsonl`, `nvml.jsonl`, `replay/`, `defense_videos/`. GitHub’da [ölçüm özetleri](https://github.com/furkanhanilci/tdrive/tree/main/reports/pre_antigravity/ready) var. |
| Kuyruk tekrarı | `$DATA/evidence/queue/`, `$DEV/.local/queue_start/` | Paket ve görüntüyü kare kimliği ve içerik özetiyle eşleştir. |
| Muadil deneyleri | `$DEV/reports/comparisons/` ve `$CM/` | [18 kayıt](https://github.com/furkanhanilci/tdrive/tree/main/reports/comparisons) · JSON içindeki ham yolları `$CM/` altında çöz. |

**Dal ve sürüm.** `origin` adresi `https://github.com/furkanhanilci/tdrive.git`. Çalışmaya `main` üzerinde başla. `v4-astra-baseline-frozen` geri dönüş noktasıdır. Dal adında veya dizinde belirsizlik varsa `git -C "$DEV" branch --show-current` ve `git -C "$DEV" rev-parse HEAD` ile kimliği doğrula.

**Yol kuralı.** Kod, test ve rapor yolları `$DEV/` altında çözülür. Tez bilgisayarındaki kopya yalnız yayın içindir. Yerel klasörler başka bir bilgisayarda yoksa GitHub’daki özetlerden ham görüntü, ağırlık veya çalıştırma kanıtı türetme. Bağlantılar kör aşamanın okuma ve yazma sınırlarını değiştirmez.

| Aranan bilgi | Geliştirme dalında doğrudan bağlantılar |
|---|---|
| Kaynak ve ortam | [README.md](https://github.com/furkanhanilci/tdrive/blob/main/README.md) · [ASTRA_RUNBOOK.md](https://github.com/furkanhanilci/tdrive/blob/main/ASTRA_RUNBOOK.md) · [env](https://github.com/furkanhanilci/tdrive/blob/main/scripts/env) · [src](https://github.com/furkanhanilci/tdrive/tree/main/src) · [scripts](https://github.com/furkanhanilci/tdrive/tree/main/scripts) · [configs](https://github.com/furkanhanilci/tdrive/tree/main/configs) · [tests](https://github.com/furkanhanilci/tdrive/tree/main/tests) · [manifests](https://github.com/furkanhanilci/tdrive/tree/main/manifests) |
| Mimari | [V4-Astra.pdf](https://github.com/furkanhanilci/tdrive/blob/main/docs/research/current_phase/v4_onay/V4-Astra.pdf) · [atlas.pdf](https://github.com/furkanhanilci/tdrive/blob/main/docs/research/current_phase/v4_onay/atlas.pdf) · [baglantilar.csv](https://github.com/furkanhanilci/tdrive/blob/main/docs/research/current_phase/v4_onay/baglantilar.csv) · [PROTOKOL.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/research/current_phase/v4_onay/PROTOKOL.md) · [v1_depolar.csv](https://github.com/furkanhanilci/tdrive/blob/main/docs/research/current_phase/v4_onay/v1_depolar.csv) |
| Araştırma ve yöntem | [ALTERNATIVE_MODELS_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/ALTERNATIVE_MODELS_PLAN.md) · [FULL_MODULE_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/FULL_MODULE_AUDIT.md) · [DEEP_RESEARCH_DOSSIER.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/DEEP_RESEARCH_DOSSIER.md) · [TEST_ENGINEERING_PLAN.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/TEST_ENGINEERING_PLAN.md) · [references.bib](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/references.bib) |
| Hazırlık ve sınırlar | [ANTIGRAVITY_HANDOFF.json](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json) · [qualification.json](https://github.com/furkanhanilci/tdrive/blob/main/records/qualification.json) · [E2E_INTEGRITY_AUDIT.md](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [SELF_AUDIT_AND_DISCOVERIES.md](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/SELF_AUDIT_AND_DISCOVERIES.md) · [OPEN_QUESTIONS_RESOLUTION.md](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/OPEN_QUESTIONS_RESOLUTION.md) |
| Ölçüm ve istatistik | [SPEEDUP_AND_METHODOLOGY_LOG.md](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/SPEEDUP_AND_METHODOLOGY_LOG.md) · [LOW_BUDGET_EVAL_METHODOLOGY.md](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/LOW_BUDGET_EVAL_METHODOLOGY.md) · [eval_stats.py](https://github.com/furkanhanilci/tdrive/blob/main/scripts/eval_stats.py) · [verify_prefix.py](https://github.com/furkanhanilci/tdrive/blob/main/scripts/verify_prefix.py) |
| Testler ve raporlar | [astra](https://github.com/furkanhanilci/tdrive/tree/main/reports/astra) · [benchmarks](https://github.com/furkanhanilci/tdrive/tree/main/reports/benchmarks) · [ablations](https://github.com/furkanhanilci/tdrive/tree/main/reports/ablations) · [tests](https://github.com/furkanhanilci/tdrive/tree/main/reports/tests) · [development_actions](https://github.com/furkanhanilci/tdrive/tree/main/reports/development_actions) · [Geçmiş](https://github.com/furkanhanilci/tdrive/blob/main/docs/gecmis/README.md) |
| Sabit deney tanımı | [scenarios_manifest.json](https://github.com/furkanhanilci/tdrive/blob/main/scenarios_manifest.json) · [v2_6h_core_ids.json](https://github.com/furkanhanilci/tdrive/blob/main/v2_6h_core_ids.json) · [branch_map.csv](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/checks/branch_map.csv) · [PRE_ANTIGRAVITY_BENCHMARK_REPORT.md](https://github.com/furkanhanilci/tdrive/blob/main/docs/audit/PRE_ANTIGRAVITY_BENCHMARK_REPORT.md) |
| Sürüş ve kaynak kanıtı | [verified.json](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/verified.json) · [full-100-82d54c4ba4c4.csv](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/full-100-82d54c4ba4c4.csv) · [probes.csv](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/probes.csv) · [actors5.jsonl](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/actors5.jsonl) · [artifacts.sha256](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/artifacts.sha256) · [topology.txt](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/topology.txt) |
| Test ve kapanış | [current_tests.log](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/current_tests.log) · [current_bench.log](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/current_bench.log) · [current_legacy.log](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/current_legacy.log) · [clean.log](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/clean.log) · [sensor_checkpoint.json](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/sensor_checkpoint.json) · [source_audit.csv](https://github.com/furkanhanilci/tdrive/blob/main/reports/pre_antigravity/ready/source_audit.csv) |

Bir bulguyu raporlarken değişebilir dal bağlantısına ek olarak incelediğin commit, dosya yolu ve satır aralığını yaz.

## Arşivde muadil denetimi · kısa doğrulama

Ana sürüş kodu değişmedi. Deneyler aynı `4857ebcb13bf14e59f996682c9a11b759c5a10a6` kökünden ayrıldı. Üçer seçenekli dört CM grubu eski W, D ve S planını tamamlar. S2 ile CM-08 aynı adaydır. W2 ve W3 için izinli oturumlara ve 16 bileşenli artığa uyumlu hazır ağırlık bulunamadı. Yeni eğitim yasak olduğundan bu iki kol **koşulamadı**. Başka veriyle eğitilmiş bir ormanı bunların yerine koyma.

18 deney için yalnız entegrasyon dumanı alındı. Özgün dal kimlikleri tarihsel kayıttır. Güncel [sonuç dizinini](https://github.com/furkanhanilci/tdrive/tree/main/reports/comparisons) kullan. Yeni kampanya, eğitim veya oylama başlatma. Ana 11 kola deney kollarını katma. Test sayıları ortak regresyonları tekrar içerir, toplanmaz.

| Kod | Kayıt ve özgün kimlik | Sabit kanıt ve yöntem | Deney | Kanıt sınırı | Test |
|---|---|---|---|---|---:|
| CM-01 | `cm_01.json` | [JSON · a76dba3cb4a1](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_01.json) | Ortalama | 3307 · komut eşit | 119 |
| CM-02 | `cm_02.json` | [JSON · c18d74d51324](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_02.json) | Maksimum | 3307 · komut eşit | 119 |
| CM-03 | `cm_03.json` | [JSON · 11c1a5c1f584](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_03.json) | Ortalama + σ | 3307 · komut eşit | 119 |
| CM-04 | `cm_04.json` | [JSON · e58e927f3fb3](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_04.json) | Flow | 18 yol, izdüşümlü 60/60 · P95 14.79 ms · sıcak 0.547 · tepe 12.12 km/sa | 119 |
| CM-05 | `cm_05.json` | [JSON · 64f8d97ce812](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_05.json) | DiT | 18 yol, izdüşümlü 60/60 · P95 15.37 ms · sıcak 0.524 · tepe 10.39 km/sa · ham 0/60 | 119 |
| CM-06 | `cm_06.json` | [JSON · 5447f2514fed](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_06.json) | Frenet beşinci derece | 18 yol, izdüşümlü 60/60 · P95 16.41 ms · sıcak 0.519 · tepe 16.64 km/sa | 119 |
| CM-07 | `cm_07.json` | [JSON · bd1b8438deb5](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_07.json) | 3B semantik | 3 görüntü · kart 0 tepe 8292.50 MiB | 118 |
| CM-08 | `cm_08.json` | [JSON · 9b775ffe3594](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_08.json) | 2,2B semantik · S2 | 3 görüntü · kart 0 tepe 5646.50 MiB | 119 |
| CM-09 | `cm_09.json` | [JSON · 7305a85c9dcd](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_09.json) | Kural etiketi | 3307 · olasılık yok | 118 |
| CM-10 | `cm_10.json` | [JSON · dfaaf4e3e80c](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_10.json) | Ön bakış | Tezgâh 100/100 · RMS 0.0665 m | 118 |
| CM-11 | `cm_11.json` | [JSON · 8ff23f1b67aa](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_11.json) | Ön aks takibi | Tezgâh 100/100 · RMS 0.0412 m | 118 |
| CM-12 | `cm_12.json` | [JSON · e98efa943a94](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_12.json) | LQR | Tezgâh 100/100 · RMS 0.0239 m | 118 |
| W1 | `cm_w1.json` | [JSON · 8bb369b5cebb](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_w1.json) | Ters mesafe | 3307 · komut eşit | 118 |
| D1 | `cm_d1.json` | [JSON · baf4923f81c8](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_d1.json) | Algı 1 | 3 görüntü · kart 0 tepe 1088.50 MiB | 118 |
| D2 | `cm_d2.json` | [JSON · 51b878f49d45](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_d2.json) | Algı 2 | 3 görüntü · kart 0 tepe 1052.50 MiB | 118 |
| D3 | `cm_d3.json` | [JSON · eaad96780324](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_d3.json) | Algı 3 | 3 görüntü · kart 0 tepe 1252.50 MiB | 118 |
| S1 | `cm_s1.json` | [JSON · dfc3682ccf60](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_s1.json) | 2B semantik | 3 görüntü · kart 0 tepe 5186.50 MiB | 118 |
| S3 | `cm_s3.json` | [JSON · 927bf89ce477](https://github.com/furkanhanilci/tdrive/blob/main/reports/comparisons/cm_s3.json) | E2B semantik | 3 görüntü · kart 0 tepe 11508.50 MiB | 118 |
