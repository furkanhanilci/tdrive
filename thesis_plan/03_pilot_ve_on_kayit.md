# 3 · Pilot ve ön kayıt

## Pilot

- 42 rotanın **dışından** 6 rota: 2 küçük, 2 orta, 2 büyük. Üç kol, toplam 18 sürüş.
- Amaç hata bulmak, gerçek süreyi ölçmek ve ölçütlerin çalıştığını görmek.
- Pilot sonuçları tezde üstünlük kanıtı olarak kullanılmaz ve sürüş ayarı bunlara göre değiştirilmez.

## Nerede öne çıkmayı bekliyoruz?

Senaryo odağını güçlü olmayı beklediğimiz konulara göre kurabiliriz. Bunu **sonuçları görmeden** yazarız, böylece seçim savunulabilir olur.

| Beklenti | Senaryo paketi | Gerekçe | Risk |
|---|---|---|---|
| Haritası olmayan veya değişmiş yol | `routing`, `planning` | Sistem HD harita istemez, RB-1 ister | Çizgisiz yolda bugün kalkamıyoruz (D-038) |
| Anlam gerektiren durum (arıza, kuyruk, yol çalışması) | `cognition` | VLM sahneyi yorumlar | VLM'in karara etkisi bugün çok küçük (D-031) |
| Örtülme ve kısa süreli kayıp | `memory`, `surround` | Takip ve çevre algısı | Aktörlü canlı kanıt yok |
| Sensör ve veri hatası | `freshness`, `recovery` | Eski veri reddi ve denetimli duruş | Gereksiz duruş ilerlemeyi düşürür |

Geride kalabileceğimiz yerler de ön kayda yazılır: açık yolda ortalama hız, kalkış, hesaplama maliyeti ve konfor.

## İki senaryo kümesi

1. **Ana küme:** Kilitli 42 rotanın 30 küçük, orta ve büyük rotası. Maratonlar [ayrı ölçülür](13_sure_optimizasyonu.md).
2. **Odak kümesi:** Yukarıdaki paketlerden, 42 rotanın dışından 24 küçük ve orta rota. Dört gruptan altışar rota, sabit tohumla ve sonuçlar görülmeden çekilir ([grup dağılımı](11_testler_ve_senaryolar.md#113-odak-kümesi)).

İki küme ayrı tablolarda verilir. Bütün sonuçlar raporlanır. Güçlü çıktığımız konular odak kümesi, olay kırılımı ve örnek sürüşlerle ayrıca vurgulanır.

Haritasız yol iddiası için RB-1 iki koşulda koşulur: güncel haritayla ve ilgili yol bölümü haritadan çıkarılmış olarak. Böylece karşılaştırma harita bağımlılığını doğrudan ölçer.

## Ön kayıtta sabitlenecekler

- **Birincil ölçüt:** rota başına sürüş skoru.
- **Birincil güvenlik ölçütü:** km başına çarpışma.
- Karşılaştırma çiftleri: `full`–`rb1` ve `full`–`rb2`.
- Aynı rotada eşli fark, 10.000 tekrarlı bootstrap ile %95 güven aralığı (tohum 307).
- Başarı oranında kesin McNemar testi, çoklu karşılaştırmada Holm düzeltmesi.
- Zaman aşımı, çökme ve geçersiz uyaranın nasıl sayılacağı.

30 eşli rota, %80 güçle ancak yaklaşık 0,53 standart sapmalık farkları yakalar. Daha küçük farklarda "fark yok" değil "kanıt yetmedi" yazılır.
