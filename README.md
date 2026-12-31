# τDRIVE · V4-Astra

[Karşılaştırma ölçütleri](docs/KARSILASTIRMA_METRIKLERI.md) · Tam rota, olay ve bileşen bazında gerekli kanıtlar, mevcut araçların kapsamı ve eksikler.

**Zaman kısıtı yok. Nominal seyir hedefi 50 km/sa.** Dondurulmuş 40 ve 50 km/sa tarifleri ayrı korunur. 65,44 saat yalnız ilerideki karşılaştırmaların tahminidir. [Kararların tarih sırası](docs/gecmis/06_KARAR_KRONOLOJISI.md) · [Hızlandırma hesabı](reports/pre_antigravity/KARSILASTIRMA_SURESI.md).

**[Güncel durum ve yapılacaklar](DURUM.md) · [Çalıştırma ve doğrulama](ASTRA_RUNBOOK.md) · [Geçmiş çalışmalar](docs/gecmis/README.md)**

Tek çalışma dizini `Astra-Runner/`, tek geliştirme dalı [main](https://github.com/furkanhanilci/tdrive/tree/main). **Kabul açık (NO-GO).** CARLA 0.9.15 üzerinde haritasız sürüş, öğrenilmiş planlama ve tek yazıcılı güvenlik denetimi araştırması. Bağımsız ön denetimden sonraki ilk iş plan kaybı ve fren bırakma davranışını aynı zaman çizelgesi üzerinde yeniden üretmek.

## Sistemin akışı

1. Altı kamera, radar ve ego ölçümleri birlikte zamanlanır. Takip, derinlik, maske ve kuşbakışı doluluk sahne kanıtını üretir.
2. M03 semantik çıktısı ve M05'in beş ufku geometrik kanıtla karşılaştırılır. M06 çelişkisinin karara yeterince ulaşıp ulaşmadığı inceleniyor.
3. M07, M08 ve geometri altışar aday sunar. M09–M10 havuzu ve özellikleri kurar. M26 ve doluluk desteği seçimi besler.
4. M24/M35 seçenek ve kaynak bilgisini taşır. M11 seçim yapar. M12 sınırlı düzeltme uygular. M13 veto edebilir.
5. M14 takip eder. M22 onayından sonra yalnız M15 Ackermann komutu yazar. Bağımsız acil fren aynı karede 0,95 ham fren ister.
6. Sürekli yürütücü plan ve takip saatlerini, sensör tazeliğini, geri okumayı ve bağımsız hakem sonuçlarını kaydeder.

## Nereden başlanır?

| Amaç | Dosya veya klasör |
|---|---|
| Sorunlar, öncelik ve karar | [DURUM.md](DURUM.md) |
| Yürütme, CPU testleri, yerel kaynaklar | [ASTRA_RUNBOOK.md](ASTRA_RUNBOOK.md) |
| Kaynak ve araçlar | [src](src/README.md) · [scripts](scripts/README.md) · [configs](configs) |
| Doğrulama | [Güncel testler](tests) · [Regresyon kaynağı](validation/README.md) · [Bütünlük](manifests) |
| 68 düğüm ve modül ilişkileri | [Mimari atlası](docs/research/current_phase/v4_onay/README.md) · [Modül denetimi](docs/audit/FULL_MODULE_AUDIT.md) |
| Ölçümler | [Rapor haritası](reports/README.md) · [100 adım](reports/pre_antigravity/E2E_INTEGRITY_AUDIT.md) · [18 karşılaştırma](reports/comparisons/README.md) |
| İnceleme ve tez | [Denetim](Denetim/README.md) · [Bekleyen manuel AETHRA](aethra/README.md) · [Tez kaynakları](sync_pack/README.md) |
| Önceki çalışmalar | [Zaman çizelgesi ve Git kayıtları](docs/gecmis/README.md) |

Kayıtlı 100 adımda hızlı hat P95 14,645 ms, sıcak RTF 0,534. Araç yalnız 4 karede 20 km/sa üzerine çıktı. Bu veri uzun süreli sürüş, üstünlük veya fiziksel araç güvenliği iddiası için yeterli değildir.
