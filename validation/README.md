# Regresyon kaynağı

`regression/` önceki değerlendirmelerde kullanılan sınama kodunu ve bağımlılıklarını korur. Bu dizin ayrı bir sürüş sürümü olarak çalıştırılmaz. Makineye özgü veri, harita bağlantıları ve derleyici girdileri `.local/regression/` içindedir. Kökten `bash scripts/legacy_tests` çalışır. Ana test komutu yalnız `tests/` dizinini hedefler. Test dosyası ile yerel kopya farkı için kökte `diff -qr -x __pycache__ validation/regression/tests .local/regression/tests` çalıştırın.

Güncel seçici ve artık hesapları [src/policy_core](../src/policy_core) üzerinden yüklenir. Test kopyası seçim yetkisine sahip değildir.
