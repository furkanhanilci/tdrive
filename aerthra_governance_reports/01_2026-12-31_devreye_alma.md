# 01 · V4-Astra devreye alma turu

31 Aralık 2026 · dal `V4_aethra` · kod `077f439` · **NO-GO sürüyor**

V4 uçtan uca çalışıyor, ancak "kusursuza yakın" değil. Güvenlik ve komut zincirindeki ciddi hatalar giderildi. En büyük açık sorun, aracın virajlı boş yolda hızını koruyamaması.

## Düzeltilenler

| Hata | Önce | Sonra | Kanıt türü |
|---|---|---|---|
| Komutlar kendi adımına yetişmiyordu, acil fren dahil | 320 komutta 32 kayıp | 320 komutta 0 | Canlı, tam sensör yükü |
| 50 km/sa hedefi aşılıyordu | 52,5–56,2 km/sa | 50,0–50,2 km/sa | Canlı düz yol tezgâhı, 2 tekrar |
| Yakın engel, şerit veya plan kaybında komut yoktu | Sürüş hatayla bitiyordu | Aynı adımda acil fren veya denetimli duruş | Test. Engel önünde canlı deneme yok |
| Fren bırakılırken pedal 1,0'a sıçrıyordu | 1,0 | 0,76'dan düzgün iniyor | Canlı tezgâh, 2 tekrar |
| Geciken plan sürüşü frensiz kesiyordu | Kesinti | Plan atılıyor, sürüş sürüyor | Test ve canlıda bir olay |
| Çöken modül sürüşü frensiz kesiyordu | Kesinti | Araç durduruluyor, koşu başarısız sayılıyor | Yalnız test |

Modül kapatılmadı, kural tabanlı yedek sürücü eklenmedi, eşik gevşetilmedi, eğitim yapılmadı.

## Doğrulama

- 156 güncel, 13 karşılaştırma ve 351 eski test geçti.
- 600 adımlık ilk canlı deneme 198. adımda kesildi ve komut kaybı hatasını ortaya çıkardı. Sonraki dördü temassız tamamlandı.
- Hızlı hat P95 yaklaşık 16 ms (sınır 25). Sıcak RTF 0,51–0,55 (hedef 0,50).

## Açık kalanlar

1. **Viraj.** Tam sistem ortalama 8–16 km/sa gidiyor. Plan şeritten 1 m sapınca M13 reddediyor ve araç duruyor.
2. **Plan gecikmesi.** Planlar 19–24 adımda geliyor, sınır 24.
3. **Aktörsüz yolda bir acil fren.** 9 adım sürdü, kaynağı doğrulanmadı.
4. **Kapsam.** Dinamik aktör, tam rota ve diğer senaryolar denenmedi. M32, M33, M34 ve GTRS canlı hatta bağlı değil.
