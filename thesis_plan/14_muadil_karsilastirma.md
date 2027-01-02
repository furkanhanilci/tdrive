# 14 · Muadillerle karşılaştırma

**Soru:** Kullandığımız sürücü, yayımlanmış öğrenilmiş sistemlere ve kural tabanlı bir sürücüye göre nerede?

| Karşılaştırma | Rotalar | Nasıl? | Durum |
|---|---|---|---|
| Kural tabanlı RB-2 | 30 ana rota | Biz koşturuyoruz, eşli | Ana sürüşlerden sonra |
| UniAD-Base, UniAD-Tiny, VAD | Bench2Drive 220 | Yayımlanmış rota rota sonuçla eşli | RB-2'den sonra |
| TransFuser++, ORION, DriveAdapter, TCP, SimLingo | Bench2Drive 220 | Makalelerdeki ortalamalar | Aynı tabloda |
| Dilin katkısı | Bench2Drive 220 | N1 − N0, eşli | Aynı koşuda |

## Yayımlanmış sonuçlar

Her sayı sistemin kendi makalesinden okundu (2 Ocak 2027).

| Sistem | Dil | Algılayıcı | Sürüş puanı | Başarı, % | Kaynak |
|---|---|---|---|---|---|
| SimLingo | Var | Tek kamera | 85,07 ± 0,95 | 67,27 ± 2,11 | [Tablo 2](https://arxiv.org/html/2503.09594) |
| SimLingo-Base | Yok | Tek kamera | 85,94 | 66,82 | Aynı tablo |
| TransFuser++ | Yok | Kamera + lidar | 84,21 | 67,27 | [Tablo 4](https://arxiv.org/html/2412.09602v2) |
| ORION | Var | Kameralar | 77,74 | 54,62 | [Tablo 1](https://arxiv.org/html/2503.19755) |
| DriveAdapter * | Yok | 6 kamera | 64,22 | 33,08 | [Tablo 3](https://arxiv.org/html/2406.03877v3) |
| UniAD-Base | Yok | Kameralar | 45,81 | 16,36 | Aynı tablo |
| VAD | Yok | Kameralar | 42,35 | 15,00 | Aynı tablo |
| UniAD-Tiny | Yok | Kameralar | 40,73 | 13,18 | Aynı tablo |
| TCP * | Yok | Ön kamera | 40,70 | 15,00 | Aynı tablo |

\* Uzman sürücünün iç bilgisi de öğretilmiştir.

**Sürüm.** Bizim puanlayıcı v0.0.3'tür. Cezaları UniAD-Base ve VAD'nin yayımlanan 431 rota sonucuna uygulandı, hepsi aynen çıktı. Depo bugün v0.0.4'tedir ve sayıları farklıdır (ör. SimLingo 85,98, TCP 56,09). İki sürüm aynı tabloda karıştırılmaz.

**Uzman farkı.** SimLingo ve TransFuser++ PDM-Lite, öbürleri Think2Drive uzmanının sürüşleriyle eğitildi. Puan farkı yalnız mimariye bağlanamaz.

**Açıklama cümlesi.** SimLingo'nun yazarları cümlenin sürüşte istatistiksel olarak anlamlı kazanç sağlamadığını kendileri de yazıyor. Cümlesiz sonuçları (84,41 ve 64,84, Tablo 10) tabloyu doğrudan görmeden aktarıldı, teze girmeden yeniden okunacak. Bizim eklediğimiz soru: ortalama aynı kalırken hata türü değişiyor mu?

## Nasıl okunur?

- Sonucumuz özgün SimLingo'ya yakın çıkarsa kurulum doğrudur. Bu tek başına bizim katkımız değildir.
- Bizim katkımız eşli farklardadır: dil (N1 − N0) ve sonradan eklenecek iyileştirme kolu.
- Kural ve sınırlar: `thesis/ON_KAYIT.md`, Ek 3. Kod: `thesis/b2d.py`, `thesis/b2d_agent.py`.
