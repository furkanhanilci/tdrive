# 14 · Muadillerle karşılaştırma

**Soru:** Kullandığımız sürücü, yayımlanmış öğrenilmiş sistemlere ve kural tabanlı bir sürücüye göre nerede?

| Karşılaştırma | Rotalar | Nasıl? | Durum |
|---|---|---|---|
| Kural tabanlı RB-2 | 30 ana rota | Biz koşturuyoruz, eşli | Ana sürüşlerden sonra |
| UniAD-Base, UniAD-Tiny, VAD | Bench2Drive 220 | Yayımlanmış rota rota sonuçla eşli | RB-2'den sonra |
| TransFuser++, ORION, DriveAdapter, TCP, SimLingo | Bench2Drive 220 | Makalelerdeki ortalamalar | Aynı tabloda |
| Dilin katkısı | Bench2Drive 220 | N1 − N0, eşli | Aynı koşuda |

## Yayımlanmış sonuçlar

| Sistem | Dil | Sürüş puanı | Başarı, % | Kaynak |
|---|---|---|---|---|
| SimLingo | Var | 85,07 | 67,27 | [arXiv 2605.08830](https://arxiv.org/pdf/2605.08830) tablosu |
| TransFuser++ | Yok | 84,21 | 67,27 | [arXiv 2603.25946](https://arxiv.org/pdf/2603.25946) tablosu |
| ORION | Var | 77,74 | 54,62 | [arXiv 2605.08830](https://arxiv.org/pdf/2605.08830) tablosu |
| DriveAdapter | Yok | 64,22 | 33,08 | [arXiv 2603.25946](https://arxiv.org/pdf/2603.25946) tablosu |
| UniAD-Base | Yok | 45,81 | 16,36 | [Bench2DriveZoo](https://github.com/Thinklab-SJTU/Bench2DriveZoo) |
| VAD | Yok | 42,35 | 15,00 | Aynı |
| UniAD-Tiny | Yok | 40,73 | 13,18 | Aynı |
| TCP | Yok | 40,70 | 15,00 | [arXiv 2603.25946](https://arxiv.org/pdf/2603.25946) tablosu |

Tezde her sayı sistemin kendi makalesinden doğrulanıp yazılacak. Burada ikincil tablolardan alındılar.

## Nasıl okunur?

- Sonucumuz özgün SimLingo'ya yakın çıkarsa kurulum doğrudur. Bu tek başına bizim katkımız değildir.
- Bizim katkımız eşli farklardadır: dil (N1 − N0) ve sonradan eklenecek iyileştirme kolu.
- Kural ve sınırlar: `thesis/ON_KAYIT.md`, Ek 3. Kod: `thesis/b2d.py`, `thesis/b2d_agent.py`.
