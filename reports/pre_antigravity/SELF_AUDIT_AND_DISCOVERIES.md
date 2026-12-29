# Bağımsız denetim · Sürekli çalışma dalı

**KALAN AÇIKLAR** · Aşağıdaki deney dalı adları iş listesidir. Yalnız doğrulanmış sürekli taban sonrasında oluşturulabilirler. Kaynak satırları 0b114ca içindir.

|Bulgu ID|Tespit yeri|Sınıf|Risk / Etki|Uygulanan onarım, dal ve doğrulama|
|---|---|---|---|---|
|A01|scripts/benchmark_routes.py:6–68|A|Sıralı rota karması ortak kesiti gizler|scripts/audit_routes.py ile 1.920 rota yeniden üretildi, phase0/overlap.csv|
|A02|scripts/benchmark_audit.py:87–95|A|Dal haritası yalnız eski tabanı biliyordu|write_map ile 51+10 satır, etiket gelmeden runner kimliği boş|
|A03|scripts/world_setup.py:33, discarded/ego1.log|A|Harita kimliği erken kontrol, python -O altında assert kalkar|Harita hazır bariyeri ve yanlış kimlik testi gerekli|
|A04|scripts/sensors.py:20–32|A|Artan frame aynı donmuş pikseli gizler, frames listesi sınırsız|İçerik hash, sınırlı geçmiş ve hareket altında denetim gerekli|
|A05|scripts/astra_bench.py:205, scripts/response_probe.py:13–20|A|Tek karar bariyeri, yanlış nesil ve sonsuz bekleme riski|Sürekli işçi, tek yönlü saat, sınırlı sıra ve timeout gerekli|
|A06|scripts/policy_replay.py:34, scripts/astra_flow.py:27|A|Düz hedef, sabit komut, her kararda yeni bellek|Seyrek NAV, kalıcı rota durumu, veto testi gerekli|
|A07|scripts/astra_intern.py:20–26|A|Değişken token sayısı, kesme riski|Gerçek uzunluk ve maske testi gerekli|
|A08|src/frozen.py:106, warnings.txt|A|Tokenizer uyumsuzluğu şüphesi|scripts/audit_loaders.py 0/65 fark, davranış değişikliği yapılmadı|
|A09|scripts/live_tick.py:64–70|A|Tek yazma teyidi sürekliliğe yetmez|Her fizik adımında alındı ve geri okuma gerekli|
|A10|src/dynamics.py:70, scripts/policy_replay.py:93|A|2,86 m ile teknik model arasında 0,47 mm|Derlenmiş model kaynağı ve kalibrasyon bağı doğrulanmadan değiştirilmedi|
|A11|scripts/benchmark_spawns.py:25|A|Önceki kayıtları durumdan bağımsız tamam sayma riski|Yeni durumlar başarısız denemeyi ayrıca saklamalı|
|A12|scripts/policy_replay.py:90–97|A|Acil koşulda bile tüm adaylar veto edilirse M15 öncesi RuntimeError|Ayrı BRK yolunu model beklemesine bağlamadan doğrulamak gerekli|
|A13|docs/audit/references.bib, arXiv250213923|A|Tarayıcı kısaltması yazar adındaydı|27 meta yazarı yeniden alındı|
|B01|src/astra_policy.py:35–55|B|v=0 ve CONFLICT doygunluğu|exp/self-fix-conflict-rest, exp/self-fix-semantic-saturation. phase0/speed.csv|
|B02|src/evidence.py:45, scripts/astra_bench.py:164–170|B|Yan algı MOT dışında, ön ölçek diğer görüşlerde|exp/self-fix-side-mot ve exp/self-fix-depth-extrinsics|
|B03|scripts/astra_bench.py:20–22|B|SAM zamansal bellek çağrılmıyor|exp/self-fix-sam-memory. Anahtar uyumu tek başına bellek kanıtı vermiyor|
|B04|docs/audit/FULL_MODULE_AUDIT.md SSD ve PAIR|B|SSDLite bağımsız katkı ve stereo belirsiz|exp/l1-det-join, exp/l1-stereo. %4,04 ortak görünüm stereo doğruluğu vermez|
|B05|reports/astra/options_fit.json|B|Üretici yığılması|exp/self-fix-family-collapse, eğitim yalnız izinli oturumlar|
|B06|docs/audit/FULL_MODULE_AUDIT.md M32–34|B|8 kalibrasyon birimiyle %95 garanti kurulamaz|exp/l4-scene-cal, exp/self-fix-ood, exp/self-fix-recovery. Kalibrasyon açık|
|B07|docs/audit/FULL_MODULE_AUDIT.md GTRS/M37|B|Öğretmen ve Pareto seçimi çevrimdışı|exp/self-fix-gtrs, exp/self-fix-pareto. Sahte canlı çağrı eklenmedi|
|B08|reports/astra/live19.approach.csv:89, physics.csv|B|Vites ve fren bırakma darbeleri|exp/l5-shift ve exp/l5-stop-nmpc, BRK korunur|
|B09|src/options_head.py:13–25 ve phase0/speed.csv|B|M35 ilk vetoyu değiştirirken son karar değişmeyebilir|exp/l4-option-stop. Veto öncesi ve sonrası ayrı sayılmalı|
