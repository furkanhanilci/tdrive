# NAVSIM mini • sürüş oturumu ayrımı

## Bulgu

Farklı günlük adları ve farklı SHA-256 değerleri aynı sürüşten gelen iki kesiti ayırmıyor. Başlangıç bölünmesinde 62 günlük, 50 araç ve tarih öneki vardı. İki zaman aralığı birbirinden ayrı olsa bile aynı oturumun yol ve ışık koşulları ilişkili olabilir. Altı ortak oturum bulduk. Üçü eğitim ve test, ikisi eğitim ve doğrulama, biri eğitim ve kalibrasyon arasındaydı. Aynı karelerin iki kez kullanıldığına dair bulgu yok.

## Karar

[Gruplu doğrulamadaki bağımsız grup ilkesi](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupKFold.html) uyarınca [bölüm denetçisi](../../../scripts/session_split.py) son iki sayısal aralıktan önceki kayıt önekini grup olarak alır. K-katlı yeniden örnekleme yapmaz. Test, doğrulama ve kalibrasyon etiketleri korunur. Eğitimde çakışan yedi kesit atılır. Test dosyalarının içerikleri kullanılmaz. [Manifest özeti](../../../reports/astra/session_split.json) tüm 50 oturum için bölüm kesişiminin sıfır olduğunu gösteriyor.

| Deney | İlk bölüm | Oturum ayrılmış |
|---|---:|---:|
| Eğitim günlükleri | 35 | 28 |
| M26 eğitim pencereleri | 117599 | 89823 |
| M26 ADE, m | 0,7326 | 0,7416 |
| M26 FDE, m | 1,6762 | 1,6981 |
| M26 hata P95, m | 3,4592 | 3,5048 |
| M11 seçilen yörünge ADE, m | 0,2540 | 0,2540 |
| M35 çıkarıldığında ADE, m | 1,867 | 2,778 |
| Flow seçimleri | 21/21 | 21/21 |

[Önceki uyarlama](../../../reports/astra/pre_session_split/) ile [yeni M26](../../../reports/astra/world_fit.json) ve [yeni M11](../../../reports/astra/options_fit.json) aynı 7 doğrulama günlüğü üzerinde kıyaslandı. M26 için 18.527 aktör penceresi ve sabit hız referansı 0,7796 m ADE. M11 için 7 sahne × 3 tohum, bağımsız örnek sayısı 21 sayılmadı. İlk kayıtlı ego geleceğiyle koşullama sadece çevrimdışı tahmin deneyi içindir. M26 sürüşte adayın ikinci saniyedeki pozunu kullanır.

Çakışmasız uyarlama varsayılan deney oldu. Eğitim verisi dışarıda tutulan temel modeller için bu denetim tam ön eğitim bağımsızlığı sağlamaz. Aynı kentte coğrafi yakınlık ve doğrulama kümesine tekrar bakma etkisi sürer. Çalışma ayrı bir test puanı üretmedi.
