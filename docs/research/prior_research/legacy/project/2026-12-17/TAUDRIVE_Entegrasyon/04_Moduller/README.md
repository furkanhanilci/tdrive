# Modül dizini

Her satır bir geliştirme paketidir. Boyut, takvim ve kod satırı tahmini içermez. M tek ve sınırları belirli adaptörü, L birden fazla arayüz veya eğitim adımını, XL hem yöntem tasarımı hem sistem düzeyinde doğrulama gereken işi gösterir. Önerilen yollar yeni repoda açılacak dosyalardır.

| Modül | Boyut | Önerilen dosya | Deney |
|---|---|---|---|
| [M00 · Gözlem ve veri kökeni](M00.md) | M | `io/observations.py` | E1 |
| [M01 · Zaman ve koordinat hizalama](M01.md) | L | `io/scene.py` | E1 E9 |
| [M02 · Bağımsız görsel kanıt](M02.md) | XL | `perception/export.py` | E5 E9 E13 |
| [M03 · Görsel dil modeli](M03.md) | L | `semantics/teacher.py` | E4 E11 |
| [M04 · Yapılandırılmış gerekçe](M04.md) | M | `semantics/claims.py` | E4 E5 E10 |
| [M05 · Beş ufuklu kompakt anlam modeli](M05.md) | L | `semantics/compact.py` | E4 E11 E12 |
| [M06 · İddia ve kanıt eşleştirme](M06.md) | XL | `grounding/verify.py` | E5 E10 |
| [M07 · Akış eşleme ile plan üretimi](M07.md) | L | `planners/flow.py` | E1 E2 E4 |
| [M08 · Difüzyon ile plan üretimi](M08.md) | XL | `planners/diffusion.py` | E1 E2 E9 |
| [M09 · Ortak aday havuzu](M09.md) | M | `planning/canonical.py` | E1 E2 E7 |
| [M10 · Kontrol duyarlı aday değerlendirme](M10.md) | XL | `planning/features.py` | E3 E6 E8 |
| [M11 · Bellekli risk duyarlı seçici](M11.md) | XL | `policy/selector.py` | E3 E4 E5 E6 |
| [M12 · Sınırlı yörünge düzeltmesi](M12.md) | L | `policy/residual.py` | E7 E8 |
| [M13 · Fiziksel uygulanabilirlik ve alternatifler](M13.md) | XL | `control/supervisor.py` | E6 E7 E8 |
| [M14 · Dinamik doğrusal olmayan MPC](M14.md) | XL | `control/nmpc.py` | E8 E17 |
| [M15 · Tek araç komut yazıcısı](M15.md) | L | `vehicle/writer.py` | E8 E9 E17 |
| [M16 · Asenkron çalışma ve bilgi yaşı](M16.md) | L | `runtime/scheduler.py` | E9 E12 E16 |
| [M17 · Karar izi ve yeniden üretim](M17.md) | M | `trace/events.py` | E1–E18 |
| [M18 · Karşıolgusal açıklama](M18.md) | L | `explain/replay.py` | E10 E10-H |
| [M19 · Değerlendirme ve belirsizlik](M19.md) | L | `evaluation/metrics.py` | E1–E18 E10-H |
| [M20 · Karşılaştırma adaptörleri](M20.md) | L | `baselines/registry.py` | E1 E3 E8 E18 |
| [M21 · Veri üretimi ve alan aktarımı](M21.md) | L | `data/iteration.py` | E9 E13 E14 E15 |
| [M22 · Bağımsız komut yetkilendirme](M22.md) | XL | `runtime/guardian.py` | E8 E9 E16 E17 |
| [M23 · Kanıtın karar anına taşınması](M23.md) | L | `perception/propagate.py` | E5 E9 E16 |
