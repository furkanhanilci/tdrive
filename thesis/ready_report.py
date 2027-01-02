"""Results document and figures from the output of ready_analysis.py.

usage: ready_report.py ANALYSIS.json FOLDER      writes FOLDER/SONUCLAR.md and FOLDER/sekil_*.png
"""
import json
import sys
from pathlib import Path

import numpy as np

from analysis import compare
from ready_analysis import NEED, first_rules, public

NAMES = dict(N0='Sayı, sessiz', N1='Sayı, açıklamalı', K0='Söz, sessiz', K1='Söz, açıklamalı', P0='Özet görüntü', RB='Kural tabanlı (RB-2)',
             W0='Cümle yok', W1='Kendi cümlesi', W2='Başka rotanın cümlesi', W3='Hep "kırmızı ışık"',
             T1='Öğretmen', T2='Öğretmen + bozulmuş', T3='DAgger', T4='DAgger + bozulmuş',
             H0night='Gece, sessiz', H1night='Gece, açıklamalı', H0blur='Bulanık, sessiz', H1blur='Bulanık, açıklamalı',
             H0late5='Komut 0,25 s geç', H0late10='Komut 0,5 s geç', H0late20='Komut 1 s geç',
             Dsame='Olağan söz', Dpara='Aynı anlamda başka söz', Dwrong='Sağ ile sol ters')
MAIN = ('N0', 'N1', 'K0', 'K1', 'P0', 'RB')
ENDS = dict(finished='Vardı', collision='Çarptı', stuck='Takıldı', time='Süre bitti')
SENT = dict(red_seen='Işık kırmızıyken kırmızıyı söyledi', car_true='"Önde araç" doğru', side_car_true='"Yanda / çaprazda araç" doğru (alt sınır)')
INK, SOFT, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'
COLOR = dict(finished='#257de0', collision='#f47230', stuck='#00b894', time='#f2a600')


def tr(x, n=1, sign=False):
    return f'{x:{"+" if sign else ""}.{n}f}'.replace('.', ',')


def name(arm):
    return NAMES.get(arm) or NAMES.get(arm.split('-')[0], arm)


def endings(rows):
    out = {}
    for r in rows.values():
        out[r['why']] = out.get(r['why'], 0)+1
    return out


def means(rows):
    v = [dict(r, **public(r), first=first_rules(r)['ds']) for r in rows.values()]
    m = {k: float(np.mean([x[k] for x in v])) for k in ('ds', 'success', 'rc', 'first', 'mean_kmh', 'too_fast', 'ax_p95', 'jerk_p95')}
    return dict(m, n=len(v), hits=sum(sum(x['contacts'].values()) for x in v), red=sum(x['red'] for x in v))


def in_points(key, q):
    k = 100. if 'success' in key or key == 'Q1' else 1.
    return [k*q[x] for x in ('mean', 'low', 'high')]


def effects(block):
    """(name, difference, low, high), success in points of a hundred."""
    return [(k, *in_points(k, q)) for k, q in block.items()]


def lines(block, holm=False):
    out = ['| Karşılaştırma | n | Fark | %95 aralık | p |'+(' Holm p | Karar |' if holm else ''), '|---|---|---|---|---|'+('---|---|' if holm else '')]
    for k, q in block.items():
        d, lo, hi = in_points(k, q)
        row = f"| {k} | {q['n']} | {tr(d, sign=True)} puan | [{tr(lo, sign=True)}; {tr(hi, sign=True)}] | {tr(q['p'], 3)} |"
        if holm:
            row += f" {tr(q['p_holm'], 2)} | {'fark var' if q['p_holm'] < .05 else 'fark gösterilemedi'} |"
        out.append(row)
    return out


def overview(rows, arms):
    out = ['| Kol | Sürüş | Sürüş puanı | Başarı | Rota tamamlama | Temas | Kırmızı geçiş | Ort. hız | Eski süre kuralıyla puan |', '|---|---|---|---|---|---|---|---|---|']
    for a in arms:
        if rows.get(a):
            m = means(rows[a])
            out.append(f"| {a} · {name(a)} | {m['n']} | {tr(m['ds'])} | %{tr(100*m['success'], 0)} | %{tr(m['rc'], 0)} | {m['hits']} | {m['red']} | {tr(m['mean_kmh'])} km/h | {tr(m['first'])} |")
    return out


def document(d):
    rows, q = d['rows'], d['questions']
    done = min((len(rows.get(a, {})) for a in MAIN[:5] if a in rows), default=0)
    out = ['# Sonuçlar: hazır modelle sürüşler', '', 'Ölçüler ve sorular `ON_KAYIT.md` içinde, sürüşlerden önce kilitlendi. Bu dosyayı `ready_report.py` üretir, elle değiştirilmez.', '']
    if 'main' not in q:
        out += [f'**ARA DURUM: {done} / {NEED} rota. Sınama yapılmaz, sayılar değişecek.**', '']
    out += ['## 1. Ana sürüşler', '', *overview(rows, MAIN), '', '![Puanlar](sekil_puan.png)', '', '![Sürüşler nasıl bitti](sekil_bitis.png)', '']
    if 'main' in q:
        first = {k: v for k, v in q['main'].items() if k in ('Q1', 'Q2', 'Q3')}
        rest = {k: v for k, v in q['main'].items() if k not in first}
        out += ['### Birincil sorular', '', 'Q1: açıklama cümlesi, başarı (N1 − N0). Q2: özet görüntü, rota tamamlama (P0 − N0). Q3: DAgger + bozulmuş örnek, sürüş puanı (T4 − T1).', '', *lines(first, True), '']
        if rest:
            out += ['### İkincil karşılaştırmalar, sürüş puanı (düzeltmesiz p)', '', *lines(rest), '', '![Farklar](sekil_fark.png)', '']
    if d.get('sentences'):
        out += ['## 2. Cümlelerin doğruluğu', '', '| Kol | '+' | '.join(SENT.values())+' |', '|---|'+'---|'*len(SENT)]
        for a, c in d['sentences'].items():
            if 'car_true' in c:
                out.append(f'| {a} · {name(a)} | '+' | '.join(f"%{tr(100*c[k]['share'], 0)} ({c[k]['n']})" if k in c else '—' for k in SENT)+' |')
        out += ['', 'Parantez içi: cümle sayısı. Art arda yinelenen aynı cümle bir kez sayılır.', '']
    for key, head, arms in (('learning', '3. Öğrenme stratejileri', [a for a in rows if a[0] == 'T']), ('sentences', '4. Cümle sürüşü yönlendiriyor mu?', ('W0', 'W1', 'W2', 'W3'))):
        if any(a in rows for a in arms):
            out += [f'## {head}', '', *overview(rows, arms), '']
            if key in q:
                out += [*lines(q[key]), '', f'![Farklar](sekil_{key}.png)', '']
    if q.get('harm'):
        out += ['## 5. Dayanıklılık (betimleyici)', '', *lines({f'{name(k.split("-")[0])}, {m}': v for k, b in q['harm'].items() for m, v in (('puan', b['ds']), ('success', b['success']))}), '', '![Farklar](sekil_harm.png)', '']
    if 'rule_based' in q:
        out += ['## 6. Kural tabanlı sistem', '', 'RB-2 altı kamera, radar ve hız görür, SimLingo tek kamera. Fark yalnız planlamaya bağlanamaz.', '', *lines(q['rule_based']), '']
    if q.get('by_map'):
        out += ['## 7. Modelin eğitimde görmediği harita (betimleyici)', '', '| Kol | Town06: n | Puan | Öbür haritalar: n | Puan |', '|---|---|---|---|---|']
        for a, b in q['by_map'].items():
            if a in MAIN and len(b) == 2:
                out.append(f"| {a} · {name(a)} | {b['unseen']['n']} | {tr(b['unseen']['ds'])} | {b['seen']['n']} | {tr(b['seen']['ds'])} |")
        out += ['', 'İki grubun rotaları farklıdır, fark haritaya tek başına bağlanamaz.', '']
    out += ['## 8. Hız ve konfor (betimleyici)', '', '| Kol | Hedef hızın üstünde geçen süre | İvme, %95 | Jerk, %95 |', '|---|---|---|---|']
    for a in MAIN:
        if rows.get(a):
            m = means(rows[a])
            out.append(f"| {a} · {name(a)} | %{tr(100*m['too_fast'], 0)} | {tr(m['ax_p95'])} m/s² | {tr(m['jerk_p95'])} m/s³ |")
    out += ['', 'Modele hedef hız söylenmez.', '']
    arms = [a for a in MAIN[:5] if rows.get(a)]
    shared = set.intersection(*[set(rows[a]) for a in arms]) if arms else set()
    if shared and all('idle' in rows[a][r] for a in arms for r in shared):
        out += ['## 9. Keşif: sebepsiz duruş (ön kayıtta yok)', '', f'En uzun duruş: kırmızı ya da sarı ışık yok, 15 m içinde önde kimse yok. {len(shared)} ortak rota. Ölçü sonuçlar görüldükten sonra seçildi, kanıt değil ipucudur.', '',
                '| Kol | Ortalama en uzun duruş | 30 saniyeyi aşan sürüş |', '|---|---|---|']
        for a in arms:
            v = [rows[a][r]['idle'] for r in shared]
            out.append(f'| {a} · {name(a)} | {tr(np.mean(v))} s | {sum(x > 30 for x in v)} |')
        out += ['', '| Fark | n | Saniye | %95 aralık | p (düzeltmesiz) |', '|---|---|---|---|---|']
        for a, b in (('N1', 'N0'), ('K1', 'K0')):
            if a in arms and b in arms:
                q = compare(*[{r: rows[x][r]['idle'] for r in shared} for x in (a, b)])
                out.append(f"| {a}-{b} | {q['n']} | {tr(q['mean'], sign=True)} s | [{tr(q['low'], sign=True)}; {tr(q['high'], sign=True)}] | {tr(q['p'], 3)} |")
        out.append('')
    return '\n'.join(out)


def axes(w, h):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size': 10, 'text.color': INK, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': INK, 'axes.edgecolor': AXIS})
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.tick_params(length=0)
    ax.grid(axis='x', color=GRID, lw=.8)
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, path):
    fig.tight_layout()
    fig.savefig(path, facecolor='white')
    fig.clf()


def scores(rows, path):
    arms = [a for a in MAIN if rows.get(a)]
    fig, ax = axes(7.2, .62*len(arms)+1.3)
    rng = np.random.default_rng(307)
    for i, a in enumerate(arms):
        v = np.array([public(r)['ds'] for r in rows[a].values()])
        m = v[rng.integers(0, len(v), (10000, len(v)))].mean(1)
        ax.scatter(v, i+.24+rng.uniform(-.08, .08, len(v)), s=14, color='#9dc8f7', lw=0)
        ax.plot(np.percentile(m, [2.5, 97.5]), [i-.06]*2, color='#257de0', lw=2, solid_capstyle='round')
        ax.scatter([v.mean()], [i-.06], s=60, color='#257de0', edgecolor='white', lw=1.5, zorder=3)
        ax.text(v.mean(), i-.24, tr(v.mean()), ha='center', va='bottom', color=INK, fontsize=9)
    ax.set(yticks=range(len(arms)), yticklabels=[f'{a} · {name(a)}' for a in arms], xlim=(-2, 102), ylim=(len(arms)-.5, -.6), xlabel='Sürüş puanı. Büyük nokta: ortalama ve %95 aralık. Küçük noktalar: rotalar')
    save(fig, path)


def ends(rows, path):
    arms = [a for a in MAIN if rows.get(a)]
    fig, ax = axes(7.2, .5*len(arms)+1.5)
    left = np.zeros(len(arms))
    for k, label in ENDS.items():
        v = np.array([100*endings(rows[a]).get(k, 0)/len(rows[a]) for a in arms])
        ax.barh(range(len(arms)), v, left=left, height=.56, color=COLOR[k], edgecolor='white', lw=1.5, label=label)
        for i, x in enumerate(v):
            if x >= 6:
                ax.text(left[i]+x/2, i, tr(x, 0), ha='center', va='center', fontsize=9, color='#0b0b0b' if k == 'time' else 'white')
        left += v
    ax.set(yticks=range(len(arms)), yticklabels=[f'{a} · {name(a)}' for a in arms], xlim=(0, 100), ylim=(len(arms)-.5, -.6), xlabel='Sürüşlerin yüzdesi')
    ax.legend(ncol=4, frameon=False, loc='lower left', bbox_to_anchor=(0, 1.), fontsize=9)
    save(fig, path)


def forest(block, path):
    fig, ax = axes(7.2, .42*len(block)+1.2)
    for i, (_, d, lo, hi) in enumerate(block):
        ax.plot([lo, hi], [i, i], color='#257de0', lw=2, solid_capstyle='round')
        ax.scatter([d], [i], s=55, color='#257de0', edgecolor='white', lw=1.5, zorder=3)
        ax.annotate(tr(d, sign=True), (d, i), (0, 6), textcoords='offset points', ha='center', fontsize=9, color=INK)
    ax.axvline(0, color=SOFT, lw=1)
    ax.set(yticks=range(len(block)), yticklabels=[b[0] for b in block], ylim=(len(block)-.5, -.7), xlabel='Fark (puan) ve %95 aralık')
    save(fig, path)


def figures(d, folder):
    q = d['questions']
    scores(d['rows'], folder/'sekil_puan.png')
    ends(d['rows'], folder/'sekil_bitis.png')
    blocks = dict(fark=effects({k: v for k, v in q.get('main', {}).items() if k[0] != 'Q'}), learning=effects(q.get('learning', {})),
                  sentences=effects({k: v for k, v in q.get('sentences', {}).items() if k.endswith('ds')}),
                  harm=[(name(k.split('-')[0]), *effects({'ds': b['ds']})[0][1:]) for k, b in q.get('harm', {}).items()])
    for k, b in blocks.items():
        if b:
            forest(b, folder/f'sekil_{k}.png')


if __name__ == '__main__':
    d, folder = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'SONUCLAR.md').write_text(document(d))
    figures(d, folder)
