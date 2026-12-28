"""生成主页用到的全部 SVG：python3 assets/build.py（只用标准库）"""
import math, random, re
from pathlib import Path

OUT = Path(__file__).parent
YAW, PITCH = math.radians(18), math.radians(28)
C, S, SP, CP = math.cos(YAW), math.sin(YAW), math.sin(PITCH), math.cos(PITCH)


# ---------- 方块渲染 ----------
def rgb(h):
    return [int(h[i:i + 2], 16) for i in (1, 3, 5)]

def hexc(c):
    return '#' + ''.join(f'{max(0, min(255, round(v))):02x}' for v in c)

def n(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.').replace('-0.', '-.') or '0'

class View:
    def __init__(self, ox, oy, u):
        self.ox, self.oy, self.u = ox, oy, u

    def at(self, x, y, z):
        return (self.ox + self.u * (x * C + z * S),
                self.oy + self.u * ((z * C - x * S) * SP - y * CP))

    def face(self, side, x, y, z, k=1, h=1):
        """side: t 顶面 / f 正面 / l 左侧面；k 是方块边长，h 是侧面只画上面几成"""
        u = self.u * k
        X, Y, Z = (u * C, -u * S * SP), (0, u * CP * h), (u * S, u * C * SP)
        if side == 't':
            p, a, b = self.at(x, y + k, z), X, Z
        elif side == 'f':
            p, a, b = self.at(x, y + k, z + k), X, Y
        else:
            p, a, b = self.at(x, y + k, z), Z, Y
        return (f'M{n(p[0])} {n(p[1])}l{n(a[0])} {n(a[1])} {n(b[0])} {n(b[1])} '
                f'{n(-a[0])} {n(-a[1])}z')

def draw(view, cells, color, k=1):
    """cells: {(x,y,z): 材质}，只画露在外面的面，从远到近。返回 [(格子, svg)]"""
    out = []
    for (x, y, z) in sorted(cells, key=lambda p: (p[2], -p[0], p[1])):
        m, parts = cells[x, y, z], ''
        for side, nb in (('t', (x, y + 1, z)), ('l', (x - 1, y, z)), ('f', (x, y, z + 1))):
            if nb not in cells:
                c = color(m, side, x, y, z)
                if m == 'grass' and side != 't':
                    d = color('dirt', side, x, y, z)
                    parts += f'<path d="{view.face(side, x * k, y * k, z * k, k)}" fill="{d}" stroke="{d}"/>'
                    parts += f'<path d="{view.face(side, x * k, y * k, z * k, k, .34)}" fill="{c}" stroke="{c}"/>'
                    continue
                parts += f'<path d="{view.face(side, x * k, y * k, z * k, k)}" fill="{c}" stroke="{c}"/>'
        if parts:
            out.append(((x, y, z), parts))
    return out


# ---------- 主视觉 ----------
FONT = {'J': '..### ...#. ...#. ...#. ...#. #..#. .##..',
        'I': '### .#. .#. .#. .#. .#. ###',
        'N': '#...# ##..# ##..# #.#.# #..## #..## #...#',
        'K': '#...# #..#. #.#.. ##... #.#.. #..#. #...#',
        'R': '####. #...# #...# ####. #.#.. #..#. #...#',
        'A': '.###. #...# #...# ##### #...# #...# #...#'}
MAT = {'grass': '#7cbf4b', 'dirt': '#9a6b43', 'sand': '#ecd9a0', 'stone': '#9aa0a6', 'log': '#7a5533',
       'leaf': '#4f9a3f', 'white': '#f4f1ea', 'red': '#d9483b', 'dark': '#39414f', 'glass': '#ffe9a8',
       'black': '#34353f', 'pink': '#c98a8a', 'eye': '#ffd21f', 'beret': '#1f9a70', 'scarf': '#ea5a2c',
       'cream': '#efe3c8', 'camblue': '#2f86c0',
       'letter': '#f2643d', 'flower': '#ffd34d', 'path': '#cdb88a'}
FACE = {'t': 1.0, 'f': .86, 'l': .66}

def noise(*p):
    return random.Random(repr(p)).random()

def island():
    cells = {}
    for x in range(-6, 47):
        for z in range(-5, 9):
            edge = max(abs(x - 20) / 26.4, 0) ** 6 + (abs(z - 1.5) / 6.6) ** 4
            if edge + noise(x, z) * .22 > 1.02:
                continue
            cells[x, -1, z] = 'sand' if edge + noise(z, x) * .25 > .72 else 'grass'
    for x, z in ((-3, -2), (45, 3)):                       # 树
        for y in range(3):
            cells[x, y, z] = 'log'
        for dx in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cells[x + dx, 3, z + dz] = 'leaf'
                if not (dx and dz):
                    cells[x + dx, 4, z + dz] = 'leaf'
        cells[x, 5, z] = 'leaf'
    return cells

def letters():
    cells, x0 = {}, 0
    for i, ch in enumerate('JINKRA'):
        rows = FONT[ch].split()
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit == '#':
                    for z in (0, 1):
                        cells[x0 + c, 6 - r, z] = 'letter'
        x0 += len(rows[0]) + 2
    return cells

def sprite(rows, legend, z=0, depth=1):
    h = len(rows)
    return {(x, h - 1 - y, z + d): legend[ch] for y, row in enumerate(rows)
            for x, ch in enumerate(row) if ch != '.' for d in range(depth)}

def cat():
    """头像里的黑猫：绿贝雷帽、橙红围巾，双手抱着相机"""
    cells = {}
    def box(m, xs, ys, zs):
        cells.update({(x, y, z): m for x in range(*xs) for y in range(*ys) for z in range(*zs)})
    box('black', (1, 8), (0, 6), (0, 4))                               # 身体和脚
    box('black', (1, 3), (0, 1), (4, 6)); box('black', (6, 8), (0, 1), (4, 6))
    box('black', (0, 9), (7, 13), (0, 5))                              # 头
    box('scarf', (1, 8), (6, 7), (0, 5)); box('scarf', (7, 10), (5, 7), (4, 5)); box('scarf', (8, 9), (4, 5), (4, 5))
    for x in (1, 6):                                                   # 眼睛
        box('eye', (x, x + 2), (9, 11), (4, 5))
    cells[4, 8, 4] = 'pink'
    box('black', (0, 2), (13, 14), (1, 3)); box('black', (0, 1), (14, 15), (1, 3))
    box('black', (8, 9), (13, 15), (1, 3))
    box('beret', (3, 7), (13, 14), (0, 5)); box('beret', (2, 8), (14, 15), (0, 5))    # 窄帽圈，宽帽顶
    box('beret', (3, 7), (14, 15), (5, 6)); box('beret', (4, 5), (15, 16), (2, 3))
    box('cream', (2, 7), (2, 6), (4, 6)); box('camblue', (2, 3), (2, 4), (4, 6))   # 相机
    box('red', (3, 6), (2, 5), (6, 7)); cells[4, 3, 6] = 'dark'
    box('black', (1, 2), (2, 4), (4, 6)); box('black', (7, 8), (2, 4), (4, 6))
    return cells

def tower():
    """灯塔，用半格方块：石头基座、往上收的红白塔身、平台、玻璃灯室和红尖顶"""
    cells = {}
    def layer(y, m, inset, size=6):
        for x in range(inset, size - inset):
            for z in range(inset, size - inset):
                cells[x, y, z] = m
    for y in range(2):
        layer(y, 'stone', 0)
    for y in range(2, 14):
        m = 'red' if (y - 2) // 3 % 2 else 'white'
        layer(y, m, 1)
        if y >= 8:                                                     # 上半截削掉四角，显得更细
            for x in (1, 4):
                for z in (1, 4):
                    cells.pop((x, y, z), None)
    layer(14, 'dark', 0)                                               # 平台
    for y in (15, 16, 17):
        layer(y, 'glass', 1)
        for x in (1, 4):
            for z in (1, 4):
                cells[x, y, z] = 'dark'
    layer(18, 'red', 0)
    layer(19, 'red', 1)
    layer(20, 'red', 2)
    cells[2, 21, 3] = 'dark'
    for y in (2, 3):                                                   # 门和窗
        cells[2, y, 4] = cells[3, y, 4] = 'dark'
    cells[2, 6, 4] = cells[3, 10, 4] = 'glass'
    return cells

THEME = {
    'dark': dict(sky=['#0a1030', '#0f1840', '#172352', '#223064', '#304076'],
                 sea=['#13254f', '#102046', '#0d1a3b'], shallow='#1d3f6e', foam='#5f86b8', wave='#3a5c94'),
    'light': dict(sky=['#5fb4ee', '#78c2f2', '#93d0f5', '#afddf7', '#cdeaf9'],
                  sea=['#3f9fd6', '#3492cb', '#2a84bf'], shallow='#6fcfe0', foam='#e9fbff', wave='#8fd4ee'),
}
W, H, HORIZON = 1280, 600, 318
TOP, SHOW = 74, 492          # 只取画面中段，让主视觉矮一些

def hero(mode):
    night, T, v = mode == 'dark', THEME[mode], View(150, 440, 22.6)
    rnd = random.Random(7)

    def color(m, side, x, y, z):
        base, f = rgb(MAT[m]), FACE[side] * (.95 + .1 * noise(x, y, z, m))
        if not night:
            return hexc([c * f for c in base])
        if m == 'letter':                                              # 夜里字母点亮
            lit = rgb('#ffc65c') if (x * 3 + y * 5 + z) % 7 else rgb('#ffdc8c')
            return hexc([c * {'t': 1.06, 'f': 1, 'l': .74}[side] for c in lit])
        if m in ('glass', 'eye'):
            return hexc([c * (.8 + .2 * f) for c in rgb('#ffe08a')])
        amb = [c * f * k for c, k in zip(base, (.30, .37, .58))]
        if side != 'l':
            d = max(0, z - 1.5) if z > 1 else max(0, 1 - z) * 1.6
            g = .62 * math.exp(-d / 2.4) * math.exp(-max(0, y) / 4) * math.exp(-max(0, -x, x - 37) / 2.6)
            amb = [a + c * g * k for a, c, k in zip(amb, base, (1, .72, .34))]
        return hexc(amb)

    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {TOP} {W} {SHOW}" role="img" '
         f'aria-label="用方块搭成的 JINKRA 立在海边小岛上，旁边有灯塔和一只戴贝雷帽、抱着相机的黑猫">',
         '<style>path{stroke-width:.7;stroke-linejoin:round}'
         '.b{animation:drop .5s cubic-bezier(.3,1.35,.6,1) backwards}'
         '@keyframes drop{from{transform:translateY(-190px);opacity:0}45%{opacity:1}}'
         '.w{animation:wave 6s ease-in-out infinite alternate}@keyframes wave{to{transform:translateX(26px)}}'
         '.tail{animation:tail 2.4s steps(1) infinite}@keyframes tail{50%{transform:translate(0,-5px)}}'
         '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}'
         '.p{transform:translate(var(--x),var(--y));animation:burst 9s cubic-bezier(.1,.7,.3,1) infinite both}'
         '@keyframes burst{0%{transform:none;opacity:0}2%{opacity:1}'
         '20%{transform:translate(var(--x),var(--y));opacity:1}'
         '34%,100%{transform:translate(var(--x),calc(var(--y) + 26px));opacity:0}}'
         '.r{opacity:0;animation:rise 9s ease-out infinite both}'
         '@keyframes rise{0%{transform:translateY(var(--h));opacity:0}1%{opacity:1}9%{opacity:1}'
         '11%,100%{transform:none;opacity:0}}'
         '.beam{animation:beam 9s ease-in-out infinite}'
         '@keyframes beam{0%,100%{transform:scale(1);opacity:.85}38%{transform:scale(.55,.7);opacity:.5}50%{transform:scale(.3,.5);opacity:0}62%{transform:scale(.55,.7);opacity:.5}}'
         '.lamp{animation:lamp 9s ease-in-out infinite}@keyframes lamp{0%,100%{opacity:.55}50%{opacity:1}}'
         '.cl{animation:cloud 60s linear infinite alternate}@keyframes cloud{to{transform:translateX(130px)}}'
         '.g{animation:gull 9s ease-in-out infinite alternate}@keyframes gull{to{transform:translate(70px,-22px)}}'
         '@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>',
         f'<defs><clipPath id="c"><rect y="{TOP}" width="{W}" height="{SHOW}" rx="18"/></clipPath>'
         '<radialGradient id="glow"><stop stop-color="#ffb84d" stop-opacity=".42"/>'
         '<stop offset="1" stop-color="#ffb84d" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="lg"><stop stop-color="#fff0c0" stop-opacity=".8"/><stop offset=".35" stop-color="#ffd98a" stop-opacity=".35"/>'
         '<stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="bl" x1="1" x2="0"><stop stop-color="#ffe9a8" stop-opacity=".6"/>'
         '<stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="br"><stop stop-color="#ffe9a8" stop-opacity=".6"/>'
         '<stop offset="1" stop-color="#ffe9a8" stop-opacity="0"/></linearGradient></defs>',
         '<g clip-path="url(#c)">']
    rect = lambda x, y, w, h, c, extra='': f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{c}"{extra}/>'

    # 天空：色带之间用像素锯齿过渡
    band = HORIZON / 5
    for i, c in enumerate(T['sky']):
        o.append(rect(0, i * band, W, H, c))
        if i:
            d = ''.join(f'M{x} {n(i * band)}v-10h10v10z' for x in range(0, W, 10) if noise('sky', i, x) < .42)
            o.append(f'<path d="{d}" fill="{c}"/>')
    if night:
        for _ in range(95):
            x, y, s = rnd.randrange(0, W, 4), rnd.randrange(80, HORIZON - 30, 4), rnd.choice((2, 2, 3, 4))
            tw = f' class="tw" style="animation-delay:-{rnd.random() * 4:.1f}s"' if rnd.random() < .4 else ''
            o.append(rect(x, y, s, s, rnd.choice(('#fff', '#cfe0ff', '#ffe9c4')), tw or f' opacity="{rnd.uniform(.35, .9):.2f}"'))
        o.append(rect(630, 100, 56, 56, '#f3efdc') + rect(630, 100, 20, 20, '#d9d5c4') + rect(662, 124, 12, 12, '#d9d5c4')
                 + rect(642, 136, 8, 8, '#d9d5c4'))
    else:
        o.append(rect(612, 90, 84, 84, '#fff3b8', ' opacity=".45"') + rect(624, 102, 60, 60, '#ffe066') + rect(632, 110, 44, 44, '#fff0a3'))
        for cx, cy, sc, delay in ((50, 112, 1, 0), (330, 172, .7, -22), (740, 96, .8, -40), (1110, 90, .7, -10)):
            q = 20 * sc
            blocks = [(1, 0, 5), (0, 1, 8), (2, 2, 9)]
            o.append(f'<g class="cl" style="animation-delay:{delay}s">'
                     + ''.join(rect(cx + a * q, cy + b * q + q * .5, w * q, q, '#c4e2f3') for a, b, w in blocks)
                     + ''.join(rect(cx + a * q, cy + b * q, w * q, q, '#fff') for a, b, w in blocks) + '</g>')
        for gx, gy, dl in ((250, 210, 0), (300, 232, -3), (560, 176, -6)):
            o.append(f'<g class="g" style="animation-delay:{dl}s"><path d="M{gx} {gy}h6v4h6v4h6v-4h6v-4h6v4h-6v4h-6v4h-6v-4h-6v-4h-6z" fill="#fff"/></g>')

    # 海
    o.append(rect(0, HORIZON, W, H, T['sea'][0]) + rect(0, HORIZON + 60, W, H, T['sea'][1]) + rect(0, HORIZON + 160, W, H, T['sea'][2]))
    o.append(rect(0, HORIZON, W, 3, T['foam'], ' opacity=".5"'))
    for row in range(17):
        y = HORIZON + 10 + row * 16 + row * row * .12
        dash = ''.join(rect(rnd.randrange(-20, W, 6), y + rnd.choice((0, 6)), rnd.choice((18, 30, 48)), 3, T['wave'],
                            f' opacity="{rnd.uniform(.35, .9):.2f}"') for _ in range(9))
        o.append(f'<g class="w" style="animation-delay:-{row * .7:.1f}s">{dash}</g>')
    refl = '#f3efdc' if night else '#fff3b8'
    o.append('<g class="w">' + ''.join(rect(668 - w / 2 + (i % 2) * 8, HORIZON + 5 + i * 9, w, 4, refl, f' opacity="{.7 - i * .09:.2f}"')
                                      for i, w in enumerate((70, 54, 60, 38, 44, 22))) + '</g>')

    # 烟花（只在夜里）
    if night:
        shows = [(150, 176, 84, '#64b5f6', '#d7ecff', 0), (400, 158, 68, '#ff8a5c', '#ffe0a3', 2.3),
                 (520, 178, 52, '#81c784', '#e3ffd9', 4.4), (890, 128, 46, '#c79bff', '#f2e2ff', 6.1),
                 (270, 214, 54, '#ffd34d', '#fff6cf', 7.4), (290, 150, 54, '#ff7f9f', '#ffe1e8', 5.2),
                 (780, 140, 46, '#ffd34d', '#fff6cf', 1.4), (90, 226, 48, '#81c784', '#e3ffd9', 3.4)]
        for bx, by, rad, c1, c2, t in shows:
            o.append(f'<rect class="r" x="{bx - 2}" y="{by}" width="4" height="16" fill="{c2}" '
                     f'style="--h:{HORIZON + 60 - by}px;animation-delay:{t - .9:.1f}s"/>')
            g = ''
            for ring, cnt, c, s in ((1, 22, c1, 6), (.68, 16, c1, 5), (.38, 10, c2, 5)):
                for i in range(cnt):
                    a = 2 * math.pi * (i + ring) / cnt
                    r = rad * ring * (.93 + .14 * rnd.random())
                    g += (f'<rect class="p" x="{bx - s / 2:g}" y="{by - s / 2:g}" width="{s}" height="{s}" fill="{c}" '
                          f'style="--x:{r * math.cos(a):.0f}px;--y:{r * math.sin(a):.0f}px;animation-delay:{t}s"/>')
            o.append(g)

    # 小岛与浅滩
    land, word = island(), letters()
    ground = {(x, z) for x, y, z in land if y == -1}
    for reach, op in ((2, .4), (1, .75)):
        d = ''.join(v.face('t', x, -1.55, z) for x in range(-9, 50) for z in range(-8, 12)
                    if (x, z) not in ground and any((x + a, z + b) in ground for a in range(-reach, reach + 1)
                                                    for b in range(-reach, reach + 1) if abs(a) + abs(b) <= reach))
        o.append(f'<path d="{d}" fill="{T["shallow"]}" opacity="{op}"/>')

    placed = [(p, s) for p, s in draw(v, land, color)]
    order = sorted({(x, y) for x, y, _ in word})
    delay = {p: .25 + i * .017 for i, p in enumerate(order)}
    placed += [(p, f'<g class="b" style="animation-delay:{delay[p[:2]]:.2f}s">{s}</g>') for p, s in draw(v, word, color)]
    for i in range(26):                                                # 花草点缀
        x, z = rnd.randrange(-3, 40), rnd.choice((3, 4, 5, 6))
        if land.get((x, -1, z)) == 'grass' and not (22 <= x <= 32):
            c = color(rnd.choice(('flower', 'white', 'red', 'leaf')), 'f', x, 0, z)
            px, py = v.at(x + .5, 0, z + .5)
            placed.append(((x, 0, z), rect(px - 2, py - 9, 3, 9, color('leaf', 'f', x, 0, z)) + rect(px - 5, py - 14, 9, 7, c)))
    tx, ty = v.at(41, 0, -1)
    dim = (1.5, 1.38, 1.12) if night else (1, 1, 1)
    body = ''.join(s for _, s in draw(View(tx, ty, v.u), tower(), lambda m, side, x, y, z: hexc([c * (1 if m == 'glass' else d) for c, d in zip(rgb(color(m, side, 48, y, z)), dim)]), .5))
    placed.append(((41, 0, 1.5), body))
    placed.sort(key=lambda t: (t[0][2], -t[0][0], t[0][1]))
    back = [s for p, s in placed if p[2] < 0]
    front = [s for p, s in placed if p[2] >= 0]
    o += back
    if night:
        cx, cy = v.at(19, 3, 0)
        o.append(f'<ellipse cx="{n(cx)}" cy="{n(cy)}" rx="560" ry="190" fill="url(#glow)" transform="rotate(-8 {n(cx)} {n(cy)})"/>')
    if night:                                                          # 光束从灯室中心射出，画在字母和塔身后面
        lx, ly = v.at(42.5, 8.25, .5)
        at = f'style="transform-origin:{n(lx)}px {n(ly)}px"'
        o.append(f'<path class="beam" {at} d="M{n(lx)} {n(ly - 7)}L{n(lx - 560)} {n(ly - 46)}v92L{n(lx)} {n(ly + 7)}z" fill="url(#bl)"/>'
                 f'<path class="beam" {at} d="M{n(lx)} {n(ly - 7)}L{n(lx + 420)} {n(ly - 36)}v72L{n(lx)} {n(ly + 7)}z" fill="url(#br)"/>')
    o += front
    if night:
        lx, ly = v.at(42.5, 8.25, 1.5)
        o.append(f'<circle class="lamp" cx="{n(lx)}" cy="{n(ly)}" r="62" fill="url(#lg)"/>')

    # 猫：用更小的方块；夜里先垫一层亮边，免得黑猫融进背景
    k, (px, py) = .3, v.at(30.3, 0, 5.2)
    lit = lambda m, side, *_: color(m, side, 16, 0, 2)
    body = ''.join(s for _, s in draw(View(px, py, v.u), cat(), lit, k))
    fur = color('black', 'f', 16, 0, 2)
    rim = 'stroke="#ffd98a" fill="#ffd98a" style="stroke-width:4"'
    tail = 'M{0} {1}h12v-14h6v20h-18z'.format(n(px + 56), n(py - 15))
    if night:
        shape = ''.join(re.findall(r' d="([^"]+)"', body))
        o.append(f'<path class="tail" d="{tail}" {rim}/><path d="{shape}" {rim}/>')
    o.append(f'<path class="tail" d="{tail}" fill="{fur}"/>{body}')

    o.append('</g></svg>')
    (OUT / f'hero-{mode}.svg').write_text(''.join(o), encoding='utf-8')


# ---------- 像素物品 ----------
INK = {'k': '#2f3440', 'w': '#f6f4ee', 'g': '#a9b0bb', 'r': '#e5533d', 'o': '#f2933d', 'y': '#ffd34d', 'n': '#6cb84a',
       'd': '#3f8a3a', 'b': '#4aa3ea', 'c': '#9fdcff', 'v': '#8f6be0', 'p': '#ff9db0', 't': '#b07a48', 's': '#3a6fc4'}

ICONS = {
    'firework': '''
.....r.....
....rrr....
...rrrrr...
...wwwww...
...rwwrr...
...rrwwr...
...wrrww...
...wwrrw...
...rwwrr...
.....t.....
.....t.o...
...o.t.....
.....t..y..''',
    'agent': '''
ggggggggggggg
gggggggggnyrg
gkkkkkkkkkkkg
gkkkkkkkkkkkg
gknkkkkkkkkkg
gkknkkkkkkkkg
gkkknkkkkkkkg
gkknkkkkkkkkg
gknkkwwwwkkkg
gkkkkkkkkkkkg
ggggggggggggg''',
    'jmsl': '''
ggggggggggg
gkkkkkkkkkg
gknkykkwwkg
gkkkkkkkkkg
ggggggggggg
gkkkkkkkkkg
gknkykkwwkg
gkkkkkkkkkg
ggggggggggg
gkkkkkkkkkg
gknkbkkwwkg
gkkkkkkkkkg
ggggggggggg''',
    'toolbox': '''
....ggggg....
....g...g....
.rrrrrrrrrrr.
rrrrrrrrrrrrr
rrrrrrrrrrrrr
kkkkkyyykkkkk
rrrrryyyrrrrr
rrrrrrrrrrrrr
rrrrrrrrrrrrr
rrrrrrrrrrrrr''',
    'downloader': '''
....bbbb....
....bbbb....
....bbbb....
....bbbb....
.bbbbbbbbbb.
..bbbbbbbb..
...bbbbbb...
....bbbb....
.....bb.....
gg........gg
gg........gg
gggggggggggg
gggggggggggg''',
    'lyrics': '''
....vvvvvvv
....vvvvvvv
....vvvvvvv
....v.....v
....v.....v
....v.....v
..vvv...vvv
.vvvv..vvvv
.vvv...vvv.
...........
yyyyyywwwww
yyyyyywwwww''',
    'shader': '''
.....yyvv.....
...yyyyvvvv...
..yyyyyvvwvv..
.yyoyyyvvvvvv.
.yyyyyyvvvvvv.
yyyyyoyvwvvvvv
nnnyyyyvvvvsss
nnnnnyyvvsssss
.nnnnnnsssssw.
.ddnnnnssssss.
..ddddnssssk..
...dddddkkk...
.....ddkk.....''',
    'devloop': '''
....nnnnn..n.
..nnnnnnnnnn.
.nnn....nnnn.
.nn....nnnnn.
nn...........
nn..ttttt..bb
nn..ttttt..bb
....ttttt..bb
...........bb
.bbbbb....bb.
.bbbb....bbb.
.bbbbbbbbbb..
.b..bbbbb....''',
}

SLOTS = [
    ('JAVA', '''
...w..w..
..w..w...
.........
rrrrrrr..
rwrrrrrrr
rwrrrrr.r
rwrrrrrrr
rrrrrrr..
.rrrrr...'''),
    ('KOTLIN', '''
vvvv..ppp
vvvv.ppp.
vvvvppp..
vvvppp...
vvooo....
vvvooo...
vvvvooo..
vvvv.ooo.
vvvv..ooo'''),
    ('PYTHON', '''
..bbbbb..
..bwbbb..
..bbbbb..
bbbbbbb.y
bbbbbbyyy
bb.yyyyyy
b.yyyyyyy
..yyywy..
..yyyyy..'''),
    ('JS', '''
yyyyyyyyy
yyyyyyyyy
yyyyyyyyy
yyykykkky
yyykykyyy
yyykykkky
ykykyyyky
ykkkykkky
yyyyyyyyy'''),
    ('TS', '''
sssssssss
sssssssss
sssssssss
swwwswwws
sswsswsss
sswsswwws
sswssssws
sswsswwws
sssssssss'''),
    ('VUE', '''
nnkk.kknn
nnnkkknnn
.nnkkknn.
.nnnknnn.
.nnnnnnn.
..nnnnn..
..nnnnn..
...nnn...
....n....'''),
    ('RUST', '''
..o.o.o..
.ooooooo.
oookkkooo
.ok...ko.
ook...koo
.ok...ko.
oookkkooo
.ooooooo.
..o.o.o..'''),
    ('C++', '''
..sssss..
.sbbbbbs.
sbbwwwbbs
sbwbbbbbs
sbwbbbbbs
sbwbbbbbs
sbbwwwbbs
.sbbbbbs.
..sssss..'''),
    ('LINUX', '''
...kkk...
..kwkwk..
..kyyyk..
.kkwwwkk.
.kwwwwwk.
kkwwwwwkk
k.wwwww.k
.yywwwyy.
.yyy.yyy.'''),
]
SMALL = {'J': '..#..#..##.####', 'A': '.#.#.#####.##.#', 'V': '#.##.##.##.#.#.', 'K': '#.##.###.#.##.#', 'O': '####.##.##.####',
         'T': '###.#..#..#..#.', 'L': '#..#..#..#..###', 'I': '###.#..#..#.###', 'N': '##.#.##.##.##.#', 'P': '####.#####..#..',
         'Y': '#.##.#.#..#..#.', 'H': '#.##.#####.##.#', 'S': '####..###..####', 'U': '#.##.##.##.####', 'E': '####..##.#..###',
         'R': '##.#.###.#.##.#', 'C': '####..#..#..###', '+': '....#.###.#....', 'X': '#.##.#.#.#.##.#'}

def item(rows, u, ox, oy):
    """像手持物品那样，把像素画挤出成一层方块；(ox, oy) 是中心"""
    rows = rows.split()
    w, h = max(map(len, rows)), len(rows)
    cells = sprite([r.ljust(w, '.') for r in rows], INK, 0, 2)
    v = View(0, 0, u)
    cx, cy = v.at(w / 2, h / 2, 1)
    v.ox, v.oy = ox - cx, oy - cy
    return ''.join(s for _, s in draw(v, cells, lambda m, side, *_: hexc([c * FACE[side] ** .8 * (1.1 if side == 't' else 1.06) for c in rgb(m)])))

def hotbar():
    s, pad, h = 108, 10, 140
    w = s * 9 + pad * 2
    keys = ''.join(f'{i / 9 * 100:.2f}%{{transform:translateX({i * s}px)}}' for i in range(9))
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="快捷栏：Java、Kotlin、Python、JavaScript、TypeScript、Vue、Rust、C++、Linux">'
         '<style>path{stroke-width:.5;stroke-linejoin:round}'
         f'.s{{animation:s 13.5s steps(1) infinite}}@keyframes s{{{keys}}}'
         '@media(prefers-reduced-motion:reduce){.s{animation:none}}</style>'
         f'<rect width="{w}" height="{h}" rx="6" fill="#1b2130"/><rect x="4" y="4" width="{w - 8}" height="{h - 8}" rx="3" fill="#343d52"/>']
    for i, (label, rows) in enumerate(SLOTS):
        x = pad + i * s
        o.append(f'<path d="M{x + 3} {pad}h{s - 6}v{h - 2 * pad}h-{s - 6}z" fill="#262d3e"/>'
                 f'<path d="M{x + 3} {pad}h{s - 6}v4h-{s - 10}v{h - 2 * pad - 4}h-4z" fill="#141926"/>')
        o.append(item(rows, 6.4, x + s / 2, 58))
        q = 3
        lx = x + s / 2 - (len(label) * 4 - 1) * q / 2
        d = ''.join(f'M{lx + (j * 4 + p % 3) * q:g} {107 + p // 3 * q}h{q}v{q}h-{q}z'
                    for j, ch in enumerate(label) for p, bit in enumerate(SMALL[ch]) if bit == '#')
        o.append(f'<path d="{d}" fill="#f0f3fa"/>')
    o.append(f'<rect class="s" x="{pad}" y="{pad - 3}" width="{s}" height="{h - 2 * pad + 6}" rx="2" fill="none" stroke="#fff" stroke-width="5"/></svg>')
    (OUT / 'hotbar.svg').write_text(''.join(o), encoding='utf-8')


if __name__ == '__main__':
    hero('dark'); hero('light'); hotbar()
    for f in sorted(OUT.glob('*.svg')):
        print(f.name, f'{f.stat().st_size / 1024:.0f} KB')
