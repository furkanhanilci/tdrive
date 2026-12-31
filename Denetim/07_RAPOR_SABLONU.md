# 07 | Teslim edilecek bağımsız inceleme kaydı

[Başlangıç](README.md) · [Ortam ve `$O`](01_DIZINLER_VE_KAYNAKLAR.md)

## A kaydı

`$O/A/01_bagimsiz.md` içine aşağıdaki şablonu kopyala. `A/rol_kapsami.csv`, `A/dugum_kapsami.csv` ve `A/bulgular.csv` dosyalarını satır satır doldur. Rol tablosunda aynı kontrolün farklı dosyalarını gerekirse yeni satırlarla genişlet. CSV hücrelerinde virgül veya satır sonu varsa çift tırnak kullan. Çıkış kodu ve kısa alıntıyı metne koy, uzun çıktıyı aynı oturumdaki log dosyasına bağla.

```markdown
# Bağımsız inceleme | A
Tarih / UTC · dal · tam SHA · yerel farklar · değişmez etiket hedefi · manifest SHA-256
Ortam · yorumlayıcı · bağımlılıklar · doğrulanamayan yerel yollar · önbilgiye maruziyet
Sayımlar · kapsanan dosya/toplam · roller/12 · düğüm/68 · ek yollar · çalışmayan komutlar

## R-xx | Kapsam ve kanıt
| Dosya ve satırlar | Fonksiyon ve tüketici | Komut ve çıkış kodu | Gerçek çıktı alıntısı | Olumsuz kontrol | Sonuç |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

## Kanal A | Hata ve bütünlük
### D-001 · kısa başlık
- Rol / katman / düğüm / öncelik / ilgili kapı
- İhlal edilen sözleşme ve beklenen davranış
- İlk yanlış satır → etkilenen tüketici → karar ya da fizik kanalı
- Tekrar komutu, ortam, veri özeti, gözlenen değer ve birim
- Alternatif açıklama, yanlışlayıcı test ve sonuç
- Etkilenen payda, şiddet, kanıt sınırı ve en küçük regresyon testi tasarımı

## Kanal B | Kalibrasyon veya öğrenme adayı
- Kanıtlı zayıflık, hangi bağlantı veya veri hataları elendi?
- Oturum ayrılığı, ağırlık özeti, hedef, kontrol kolu ve sabit tutulacak değişkenler
- Tahmini dakika, MiB, beklenen kazanım, güvenlik riski ve iptal koşulu
- İzinli veri kanıtı yoksa öneri durumu BLOKE. Burada eğitim yapılmaz.

## Bulgu çıkmayan roller
| Rol | Sınanan yanlış hipotez | Kaynak ve test çıktısı | Kanıtlamadığı nokta |
|---|---|---|---|
| … | … | … | … |
```

**Kanıt derecesi.** K0 erişilemedi. K1 kaynakta tanım ve çağrı. K2 yürütülmüş hedefli birim testi. K3 kimliği doğrulanmış gerçek çalışma kaydı. K4 aynı girdiyle izole müdahale ve tüketici farkı. K5 eşli kapalı çevrim sonuçları ve belirsizlik. Bunlar toplanabilir bir skor oluşturmaz. Her iddiayı destekleyen dereceleri ayrı yaz. Bir gerileme kanıtını yüksek dereceli farklı bir sonuçla örtemezsin.

**A kaydını sabitle.** A aşaması bitmeden B dosyalarını okuma. Özet, ilk raporun sonraki karşılaştırmada değişip değişmediğini ölçer. Bu yerel kayıt kriptografik imza veya değiştirilemez arşiv garantisi sağlamaz.

```bash
test -s "$O/A/01_bagimsiz.md" || exit 1
test ! -e "$O/A.sha256" || exit 1
( cd "$O" && find A -type f -print0 | LC_ALL=C sort -z | xargs -0 sha256sum > A.sha256 && sha256sum -c A.sha256 ) || exit 1
sha256sum "$O/A.sha256"
```

## B kaydı ve son söz

`$O/B/02_karsilastirma.md` içinde arşiv iddialarını yeniden hesapla. `B/aciklar.csv`, `B/muadiller.csv` ve `B/kapilar.csv` satırlarını doldur. B'de ilk kez bulduğun hataları `B/yeni_bulgular.csv` içine boş bulgu şablonuyla kaydet. Her deney için eşlenen örnek, ham kayıt, yanlış pozitif kontrolü ve eksik payda miktarını yaz. Sıfır ölçümü ile ölçülemeyen alanı ayır.

```markdown
# Bağımsız inceleme | B
İlk raporun SHA-256 değeri · karşılaştırılan sürümler · yerel ölçüm kökleri
| Soru | İlk geçiş bulgusu | Arşiv iddiası | Yeniden hesap ve n | Uyuşmazlığın olası nedeni | Hüküm |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

## Muadiller
| Kod | Dal ve koşu commit’i | Deney düzeyi | Gerçek ölçüm ve birimi | Uygun eş | Sınır |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

## Kapı görüşü
| R1–R7 | Koşul | Kanıt dosyası ve satırı | Alıntı veya tekrar komutu | Sonuç ve engel |
|---|---|---|---|---|
| … | … | … | … | … |
```

**Yalnız B aşamasında** [ölçüm planı](../docs/KARSILASTIRMA_METRIKLERI.md) ile karşılaştır. B raporuna her iddia için şu satırı ekle. Ölçütü hesaplamak pahalıysa gereken veri ve hakemi açık yaz. Ölçüm yapılamadığında ucuz bir vekile PASS verme.

| İddia ve kol | Kaynak protokol ve sürüm | Birincil sonuç ve tamamlayıcı ölçüler | Birim, payda, n, ufuk | Kod ve ham kanıt | Durum ve çıkarım sınırı |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

`$O/SONUC.md` ilk satırında ön kararı ve kritik sebebini belirt. Açık P0/P1/P2 sayıları, doğrulanamayan riskler, ilk kez bulunan kusurlar, değişen yorumlar, muadil deneylerinin kapsamı ve kalan en küçük doğrulama adımlarını listele. P0/P1 için dosya ve satır, ihlal edilen kural ve tekrar komutu zorunludur. Tüm PASS satırlarında gerçek çıktı alıntısı, örnek sayısı ve ilgili kesit olmalıdır. Planlanmış bir testi yapılmış gibi sunma.

```bash
test "$(git rev-parse HEAD)" = "$REV" || exit 1
sha256sum -c "$O/A/kaynak.sha256" || exit 1
git status --porcelain=v1 --untracked-files=all -- src scripts configs tests records scenarios_manifest.json > "$O/B/son.txt"
diff -u "$O/A/baslangic.txt" "$O/B/son.txt"
( cd "$O" && sha256sum -c A.sha256 ) || exit 1
printf '%s\n' "$O/SONUC.md"
```

Fark varsa zorla düzeltme. İnceleme sırasında değişen dosyayı ve hangi kanıtlara etkisi olduğunu bildir. Sonuç yolunu yalnız kullanıcıya ver. Başka bir süreç başlatma.
