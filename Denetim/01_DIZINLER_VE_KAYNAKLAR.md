# 01 | Çalışma alanı ve kaynak haritası

[Başlangıca dön](README.md). Bash içinde iki komut bloğunu aynı terminalde sırayla hazırla. Tablolarda geçmiş kanıtların konumları da var. Bunlar yalnız B aşamasında açılır. Yerel yol bulunamadığında benzer adlı başka sürümü sessizce kullanma.

### Çalışma dizinleri ve kanıtlar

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
| Aktif kod ve plan | `$DEV/` ve `$DEV/Denetim/` | [main](https://github.com/furkanhanilci/tdrive/tree/main) · [bağımsız denetim](https://github.com/furkanhanilci/tdrive/tree/main/Denetim) |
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

## Temiz oturum ve ayrı kayıt alanı

`scripts/env` depoda dizin açabildiği için bu incelemede doğrudan yüklenmez. Aşağıda aynı yorumlayıcı ve kaynak yolları seçilir. `$O` yalnız yeni oturuma ait köktür. Başarısız bir önkoşuldan sonra ilgili testi çalıştırma. SHA farklıysa sürüm ve veri iddialarını durdur, nedeni kaydet. Kodu geri alma.

```bash
cd "$DEV" || exit 1
export GIT_OPTIONAL_LOCKS=0 PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
( cd Denetim && sha256sum -c SHA256SUMS ) || exit 1
test "$(git branch --show-current)" = main || exit 1
test "$(git rev-parse 'v4-astra-baseline-frozen^{commit}')" = d280f8bd7c40f93fb483775c8996b4dd1e676bc6 || exit 1
printf '%s  scenarios_manifest.json\n' "$H" | sha256sum -c - || exit 1
umask 077
REV=$(git rev-parse HEAD)
O=$(mktemp -d "$DEV/Denetim/raporlar/$(date -u +%Y%m%dT%H%M%SZ)_$(git rev-parse --short=12 HEAD)_XXXXXX") || exit 1
printf '%s\n' "$O"
mkdir "$O/tmp" "$O/A" "$O/B"
cp Denetim/sablonlar/{rol_kapsami,dugum_kapsami,bulgular}.csv "$O/A/"
cp Denetim/sablonlar/{kapilar,aciklar,muadiller}.csv "$O/B/"
export TMPDIR="$O/tmp" XDG_CACHE_HOME="$O/tmp" ROOT="$DEV" BASE="$DEV"
export PY="$DEV/.local/runtime/.venv/bin/python"
CONF="$DEV/.local/runtime/configs/environment.json"
CPY=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["benchmark_envs"]["Bench2Drive"])' "$CONF")
CARLA=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["carla_root"])' "$CONF")
export CARLA CPY PYTHONPATH="$DEV/src:$DEV/scripts:$CARLA/PythonAPI/carla"
E=reports/pre_antigravity/ready
D="$RAW"
F="$D/gate/full-100-82d54c4ba4c4"
git status --porcelain=v1 --untracked-files=all -- src scripts configs tests records scenarios_manifest.json > "$O/A/baslangic.txt"
printf '%s\n' "$REV" > "$O/A/commit.txt"
git ls-files -z -- src scripts configs tests | xargs -0 sha256sum > "$O/A/kaynak.sha256"
test -x "$PY" && test -x "$CPY" && test -d "$CARLA"
sha256sum .local/steer.so .local/m26.npz .local/options.pt
```

Başlangıçta yerel değişiklik varsa satır aralığını ve dosya özetini ayrıca yaz. `HEAD` tek başına bu kaydı temsil edemez. Dosya envanterine Git dışında kalan etkin ayar veya çalışma zamanı bağımlılıklarını ayrı listele. Terminal yeniden açılırsa eski `$O` yolunu notlarından geri al, kimlik ve özetleri kontrol et. İkinci bir raporu ilkinin üzerine yazma.

## Kanıtın yeri

- Sabit satır bağlantısı `https://github.com/furkanhanilci/tdrive/blob/<40-haneli-commit>/<yol>#L<ilk>-L<son>` biçimindedir. Örnek [M15 köprüsü](https://github.com/furkanhanilci/tdrive/blob/7894a5acef28e51cab8d6bce623a0997c5994a03/scripts/m15_bridge.py). Değişebilen dal bağlantısını gezinmek için kullan.
- Çalışma ağacı dışındaki JSONL ve görüntüler için yerel bağıl yol, SHA-256, satır, senaryo ve kare anahtarını ver. Ham dosyayı, erişim anahtarını veya ortamın tamamını rapora kopyalama. Özel adlar yerine modül kodunu yaz.
- Kodun incelendiği commit, ölçümün üretildiği commit ve ölçümün Git'e eklendiği commit farklı olabilir. `git rev-parse` etiketin hedefini gösterir. İmza doğrulaması ayrı bir işlemdir.
