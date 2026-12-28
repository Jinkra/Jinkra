"""把 GitHub 公开的贡献日历画成方块群岛：python3 assets/heatmap.py [用户名]（只用标准库）"""
import datetime as dt, math, re, sys, urllib.request
from build import C, S, SP, CP, FACE, View, hexc, n, noise, rgb
from cards import box, save, text

LAND = ['', '#5fae48', '#a5d64c', '#ffc83d', '#ff7a45']                # 1 到 4 档：草、嫩草、金、橙
SKIN = {
    'dark': dict(sky=('#0b1330', '#1b2a60'), sea='#1c3a78', ink='#f1f5fc', soft='#a9b9dc', num='#ffd98a', dim=.94),
    'light': dict(sky=('#d9effc', '#a9dcf7'), sea='#58b4e4', ink='#13305c', soft='#3f6690', num='#d9481f', dim=1),
}

def fetch(user):
    """[(日期, 次数, 档位)]，按日期排序"""
    req = urllib.request.Request(f'https://github.com/users/{user}/contributions', headers={'User-Agent': 'Mozilla/5.0'})
    page = urllib.request.urlopen(req, timeout=30).read().decode()
    tips = dict(re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*(\S+)', page))
    days = []
    for tag in re.findall(r'<td[^>]*data-date[^>]*>', page):
        get = lambda k: re.search(rf'\b{k}="([^"]*)"', tag).group(1)
        count = tips[get('id')].replace(',', '')
        days.append((dt.date.fromisoformat(get('data-date')), int(count) if count.isdigit() else 0, int(get('data-level'))))
    if len(days) < 360:
        raise SystemExit('没有读到完整的贡献日历，保留原图')
    return sorted(days)

def streak(days):
    best = run = 0
    for _, c, _ in days:
        run = run + 1 if c else 0
        best = max(best, run)
    return best

def column(v, x, z, h, color, k=.88):
    """一根方块柱：顶面、正面、左侧面"""
    u, o = v.u * k, (1 - k) / 2
    (tx, ty), H = v.at(x + o, h, z + o), h * v.u * CP
    X, Z = (u * C, -u * S * SP), (u * S, u * C * SP)
    c = lambda side: hexc([q * FACE[side] * (1.06 if side == 't' else 1) for q in rgb(color)])
    p = lambda a, b, d, s: f'<path d="M{n(a)} {n(b)}{d}z" fill="{c(s)}"/>'
    return (p(tx, ty, f'l{n(Z[0])} {n(Z[1])}v{n(H)}l{n(-Z[0])} {n(-Z[1])}', 'l')
            + p(tx + Z[0], ty + Z[1], f'l{n(X[0])} {n(X[1])}v{n(H)}l{n(-X[0])} {n(-X[1])}', 'f')
            + p(tx, ty, f'l{n(X[0])} {n(X[1])} {n(Z[0])} {n(Z[1])} {n(-X[0])} {n(-X[1])}', 't'))

def render(name, days, mode, w, h, weeks, u, origin, small=False):
    t = SKIN[mode]
    start = days[0][0] - dt.timedelta((days[0][0].weekday() + 1) % 7)   # 周日开头，和 GitHub 一致
    last = (days[-1][0] - start).days // 7
    v, first = View(*origin, u), last - weeks + 1
    cols, months, seen, top = {}, [], None, max(days, key=lambda d: d[1])
    beacon = ''
    for date, count, level in days:
        x, z = (date - start).days // 7 - first, (date - start).days % 7
        if x < 0:
            continue
        if z == 0 and date.month != seen:
            if x < weeks - 1 and (not months or x - months[-1][0] > 2):
                months.append((x, f'{date.month}月'))
            seen = date.month
        tall = .55 + math.log2(1 + count) * .62 if count else .22
        base = LAND[level] if count else t['sea']
        shade = t['dim'] * (.93 + noise(date.isoformat()) * .14)
        cols.setdefault(x, []).append((z, column(v, x, z, tall, hexc([q * shade for q in rgb(base)]))))
        if date == top[0]:
            bx, by = v.at(x + .5, tall, z + .5)
            beacon = (f'<path class="bm" d="M{n(bx - u * .3)} {n(by)}V{n(max(by - 120, 6))}h{n(u * .6)}V{n(by)}z" fill="url(#b)"/>')
    night = mode == 'dark'
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath><linearGradient id="s" x2="0" y2="1"><stop stop-color="{t["sky"][0]}"/><stop offset="1" stop-color="{t["sky"][1]}"/></linearGradient>'
         f'<linearGradient id="b" x2="0" y2="1"><stop stop-color="#ffd98a" stop-opacity="0"/><stop offset="1" stop-color="{"#ffe9b0" if night else "#ff9a5c"}" stop-opacity=".9"/></linearGradient></defs>'
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="url(#s)"/>']
    if night:
        b += [f'<rect class="tw" style="animation-delay:-{i % 7 * .6:.1f}s" x="{int(noise("x", i) * w)}" y="{int(noise("y", i) * h * .55)}" width="2.5" height="2.5" fill="#fff" opacity=".7"/>' for i in range(w // 12) if noise('x', i) * w > 440 or noise('y', i) * h * .55 > 98]
    else:
        b += [f'<path d="M{x} {y}h48v9h22v9h-88v-9h18z" fill="#fff" opacity=".85"/>' for x, y in ((w * .6, 26), (w * .3, 92))[small:]]
    for x in sorted(cols, reverse=True):
        b.append(f'<g class="k" style="animation-delay:{x * 28}ms">' + ''.join(s for _, s in sorted(cols[x])) + '</g>')
    b.append(beacon + '</g>')
    fs = 12 if not small else 13
    for x, label in months:
        px, py = v.at(x + .2, 0, 8.1)
        b.append(text(n(px), n(py + 5), label, fs, t['soft'], 700))
    for z, label in ((1, '一'), (3, '三'), (5, '五')):
        px, py = v.at(-.5, 0, z + .9)
        b.append(text(n(px), n(py), label, fs - 1, t['soft'], 600, ' text-anchor="end"'))
    total, active = sum(d[1] for d in days), sum(d[1] > 0 for d in days)
    b.append(text(28, 60, f'{total:,}', 46, t['num'], 800) + text(28, 84, '过去一年的贡献', 14, t['soft'], 600))
    facts = [('活跃', f'{active} 天'), ('最长连续', f'{streak(days)} 天'), ('最多一天', f'{top[1]} 次')]
    fx, fy, step = (170, 40, 104) if not small else (170, 40, 74)
    for i, (key, val) in enumerate(facts):
        b.append(text(fx + i * step, fy + 18, val, 19 if not small else 17, t['ink'], 800) + text(fx + i * step, fy - 4, key, 12, t['soft'], 600))
    lx, ly = w - 28 - 5 * 18 - 26, h - 26
    b.append(text(lx - 8, ly + 11, '少', 12, t['soft'], 600, ' text-anchor="end"') + text(lx + 96, ly + 11, '多', 12, t['soft'], 600))
    b += [f'<path d="M{lx + i * 18} {ly}h13v13h-13z" fill="{c or t["sea"]}"/>' for i, c in enumerate(LAND)]
    save(name, w, h, ''.join(b),
         '.k{animation:k .6s cubic-bezier(.2,.9,.3,1.2) both}@keyframes k{from{transform:translateY(-12px)}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'
         '.bm{animation:bm 2.6s ease-in-out infinite alternate}@keyframes bm{from{opacity:.45}}'
         '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.1}}')


if __name__ == '__main__':
    days = fetch(sys.argv[1] if len(sys.argv) > 1 else 'Jinkra')
    for mode in SKIN:
        render(f'heatmap-{mode}', days, mode, 846, 316, 53, 14.6, (34, 228))
        render(f'heatmap-mobile-{mode}', days, mode, 420, 270, 26, 14, (36, 188), True)
