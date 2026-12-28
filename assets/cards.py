"""生成网站横幅、按钮、项目卡片和图片卡：python3 assets/cards.py（只用标准库）"""
import base64
from build import ICONS, MAT, OUT, FACE, View, cat, draw, hexc, item, rgb, n

FONT = '-apple-system,"PingFang SC","Microsoft YaHei","Noto Sans CJK SC","Noto Sans SC",sans-serif'
UI = {
    'dark': dict(bg='#141b2a', line='#2b374f', title='#f1f5fc', text='#a9b6cc', tag='#7f8fab', slot='#1d273b', edge='#0c1220'),
    'light': dict(bg='#ffffff', line='#cfdae8', title='#172033', text='#50607a', tag='#71819b', slot='#eef4fb', edge='#dfe8f3'),
}
LANG = {'Java': '#e76f00', 'Kotlin': '#a97bff', 'JavaScript': '#f1e05a', 'Python': '#4b8bbe', 'Vue': '#41b883'}

def box(x, y, w, h, s=4):
    """带像素缺角的矩形路径"""
    return (f'M{x + 2 * s} {y}H{x + w - 2 * s}v{s}h{s}v{s}h{s}V{y + h - 2 * s}h-{s}v{s}h-{s}v{s}H{x + 2 * s}'
            f'v-{s}h-{s}v-{s}h-{s}V{y + 2 * s}h{s}v-{s}h{s}z')

def text(x, y, s, size, fill, weight=400, extra=''):
    s = s.replace('&', '&amp;').replace('<', '&lt;')
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}"{extra}>{s}</text>'

def image(name, x, y, w, h, extra=''):
    data = base64.b64encode((OUT / 'src' / f'{name}.webp').read_bytes()).decode()
    return f'<image href="data:image/webp;base64,{data}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"{extra}/>'

def save(name, w, h, body, css='', gap=6):
    """gap 是卡片下方的透明留白，让换行后的卡片之间有间距"""
    h += gap
    (OUT / f'{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>text{{font-family:{FONT}}}{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>"
        f'{body}</svg>', encoding='utf-8')

FLOAT = '.v path{stroke-width:.5;stroke-linejoin:round}.v{animation:f 3.6s ease-in-out infinite alternate}@keyframes f{from{transform:translateY(-3px)}to{transform:translateY(3px)}}'


# ---------- 个人网站横幅 ----------
def banner(mode):
    w, h = 846, 332
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h, 5)}"/></clipPath>'
         '<linearGradient id="s"><stop stop-color="#0b1c44" stop-opacity=".86"/><stop offset=".42" stop-color="#0b1c44" stop-opacity=".5"/>'
         '<stop offset=".66" stop-color="#0b1c44" stop-opacity="0"/></linearGradient>'
         '<radialGradient id="g"><stop stop-color="#ffd98a" stop-opacity=".75"/><stop offset="1" stop-color="#ffd98a" stop-opacity="0"/></radialGradient></defs>',
         f'<g clip-path="url(#c)">{image("site", 0, 0, w, h)}']
    if mode == 'dark':
        b.append(f'<rect width="{w}" height="{h}" fill="#0a1238" opacity=".5"/><circle class="l" cx="646" cy="41" r="120" fill="url(#g)"/>')
    b.append(f'<rect width="{w}" height="{h}" fill="url(#s)"/>')
    b.append(text(44, 78, 'JINKRA.SLATT.CN', 17, '#ffd98a', 700, ' letter-spacing="2.5"'))
    b.append(text(42, 130, '来海边坐坐', 46, '#fff', 800))
    b.append(text(44, 168, '跟着大连天气变化的像素海岸', 19, '#e3ecff'))
    b.append(text(44, 196, '相册、音乐、项目和一只会换装的黑猫', 19, '#e3ecff'))
    b.append('<g class="btn"><path d="M44 226h268v66H44z" fill="#0a1026"/><path d="M48 230h260v58H48z" fill="#f2643d"/>'
             '<path d="M48 230h260v5H53v53h-5z" fill="#ff9a78"/><path d="M308 230v58H48v-6h254v-52z" fill="#b8401f"/>'
             + text(72, 268, '进入个人网站', 25, '#fff', 800) +
             '<path class="ar" d="M262 255h16v-8h5v4h5v4h5v8h-5v4h-5v4h-5v-8h-16z" fill="#fff"/></g></g>')
    save(f'site-{mode}', w, h, ''.join(b),
         '.ar{animation:a 1.2s steps(3) infinite alternate}@keyframes a{to{transform:translateX(6px)}}'
         '.l{animation:l 3s ease-in-out infinite alternate}@keyframes l{from{opacity:.55}}', gap=0)


# ---------- 小按钮 ----------
def button(name, label, color, mode):
    w, h, t = 206, 54, UI[mode]
    save(f'btn-{name}-{mode}', w, h,
         f'<path d="{box(0, 0, w, h, 3)}" fill="{t["line"]}"/><path d="{box(2, 2, w - 4, h - 4, 3)}" fill="{t["bg"]}"/>'
         f'<path d="M20 21h12v12H20z" fill="{color}"/><path d="M20 21h12v3H20z" fill="#fff" opacity=".45"/>'
         + text(46, 33, label, 17, t['title'], 700) + f'<path d="M170 19h4v4h4v4h4v4h-4v4h-4v4h-4v-4h4v-4h4v-4h-4v-4h-4z" fill="{t["tag"]}"/>')


# ---------- 关于我 ----------
def about(mode):
    w, h, t, night = 420, 236, UI[mode], mode == 'dark'
    sky = ['#101a45', '#1b2a60', '#2b3c7a'] if night else ['#74c0f1', '#9bd3f6', '#c9e8fa']
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath></defs><g clip-path="url(#c)">']
    b += [f'<rect y="{i * 58}" width="{w}" height="{h}" fill="{c}"/>' for i, c in enumerate(sky)]
    if night:
        b += [f'<rect class="tw" style="animation-delay:-{i * .7:.1f}s" x="{(i * 97) % 410}" y="{(i * 53) % 130 + 6}" width="3" height="3" fill="#fff"/>' for i in range(24)]
        b.append('<path d="M330 28h40v40h-40z" fill="#f3efdc"/><path d="M330 28h14v14h-14zM354 48h9v9h-9z" fill="#d9d5c4"/>')
    else:
        b.append('<path d="M330 28h40v40h-40z" fill="#ffe066"/><path d="M336 34h28v28h-28z" fill="#fff0a3"/>'
                 '<path d="M28 46h64v12h26v12H46V58H28z" fill="#fff"/>')
    b.append(f'<rect y="174" width="{w}" height="70" fill="{"#17305e" if night else "#3f9fd6"}"/>'
             f'<path d="M0 204h{w}v40H0z" fill="{"#2f5a34" if night else "#7cbf4b"}"/><path d="M0 204h{w}v6H0z" fill="{"#46803f" if night else "#95d863"}"/>')
    v = View(0, 0, 11)
    cx, cy = v.at(4.5, 7, 2)
    v.ox, v.oy = 210 - cx, 128 - cy
    k = .8 if night else 1
    art = ''.join(s for _, s in draw(v, cat(), lambda m, side, *_: hexc([c * FACE[side] ** .8 * (1 if m == 'eye' else k) for c in rgb(MAT[m])])))
    b.append(f'<g class="cat">{art}</g></g>')
    save(f'about-cat-{mode}', w, h, ''.join(b),
         '.cat path{stroke-width:.6}.cat{transform-origin:210px 215px;animation:b 2.4s ease-in-out infinite alternate}@keyframes b{to{transform:scaleY(.975)}}'
         '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}')
    rows = [('坐标', '大连', '#4aa3ea'), ('身份', '开发者、摄影师', '#f2643d'), ('在做', 'MC 插件、桌面工具', '#6cb84a'), ('喜欢', '摄影、音乐、开发、游戏', '#ffc83d')]
    b = [f'<path d="{box(0, 0, w, h)}" fill="{t["line"]}"/><path d="{box(2, 2, w - 4, h - 4)}" fill="{t["bg"]}"/>',
         text(28, 50, 'Jinkra', 27, t['title'], 800), text(118, 50, '金坷垃', 16, t['tag'], 600)]
    for i, (key, val, c) in enumerate(rows):
        y = 70 + i * 38
        b.append(f'<path d="M28 {y}h364v31H28z" fill="{t["slot"]}"/><path d="M28 {y}h5v31h-5z" fill="{c}"/>'
                 + text(48, y + 21, key, 15, t['tag'], 700) + text(100, y + 21, val, 16, t['title'], 600))
    save(f'about-info-{mode}', w, h, ''.join(b))


# ---------- 项目卡片 ----------
WORKS = [
    ('agent', '小金同学', ['住在桌面上的 Live2D 编程', '伙伴，把任务交给本机的', 'Codex 或 Claude Code'], 'JavaScript', 'Windows', '#6cb84a'),
    ('toolbox', '小金工具箱', ['开发、文本、媒体、文件、', 'AI 和系统小工具装在一起，', '都在本机处理'], 'JavaScript', 'Windows', '#e5533d'),
    ('downloader', '小金下载器', ['粘贴链接就能下载视频和', '音乐，默认选最高画质和', '音质，还能剪辑'], 'JavaScript', 'Windows', '#4aa3ea'),
    ('lyrics', '小金桌面歌词', ['自动跟随正在用的播放器，', '逐字填色，有 18 套主题'], 'Python', 'Windows', '#8f6be0'),
    ('bingo', 'SLATT Bingo', ['组队宾果：同一张 5×5', '卡牌，先连成一条线的', '队伍获胜'], 'Kotlin', 'MC 插件', '#e5533d'),
    ('firework', 'JinkraFireworks', ['在网页时间线上编排', '烟花秀，到点自动燃放，', '第一发可以对准整点'], 'Java', 'MC 插件', '#ffc83d'),
    ('shader', 'JinkraMineShader', ['在 Blender 里加载 MC', '光影包，自动生成 EEVEE', '环境和 PBR 材质'], 'Python', 'Blender 插件', '#8f6be0'),
    ('devloop', 'MC DevLoop', ['改完代码，一条命令热重载', '进运行中的游戏，还能自动', '跑测试'], 'Java', '开发工具', '#6cb84a'),
]

def work(i, icon, name, lines, lang, kind, accent, mode):
    w, h, t = 420, 168, UI[mode]
    b = [f'<defs><clipPath id="c"><path d="{box(2, 2, w - 4, h - 4)}"/></clipPath></defs>'
         f'<path d="{box(0, 0, w, h)}" fill="{t["line"]}"/><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
         f'<rect width="140" height="{h}" fill="{t["slot"]}"/><rect width="140" height="{h}" fill="{accent}" opacity=".16"/>'
         f'<path d="{"".join(f"M{x} {h - 8 - (x // 10 * 7 + i * 3) % 5 % 3 * 5}h10v60h-10z" for x in range(0, 140, 10))}" fill="{accent}" opacity=".3"/>'
         f'<rect x="140" width="2" height="{h}" fill="{t["edge"]}"/></g>',
         f'<g class="v" style="animation-delay:-{i * .6:.1f}s">{item(ICONS[icon], 7.4, 70, 78)}</g>',
         text(162, 44, name, 21, t['title'], 800)]
    b += [text(162, 72 + j * 22, s, 15, t['text']) for j, s in enumerate(lines)]
    b.append(f'<path d="M162 138h10v10h-10z" fill="{LANG[lang]}"/>' + text(178, 148, f'{lang}  ·  {kind}', 13, t['tag'], 600))
    save(f'work-{icon}-{mode}', w, h, ''.join(b), FLOAT)


# ---------- 全部项目 ----------
MORE = {
    '#f2933d': [('jmsl', 'JMSL', '一键部署整个群组服'), ('updatesync', 'ServerUpdateSync', '客户端和服务端资源同步'), ('danmaku', 'Jinkra 弹幕姬', '直播弹幕进 MC 聊天框')],
    '#4aa3ea': [('chat', 'JinkraChat', '跨服聊天、私聊和头像'), ('lobby', 'JinkraLobby', '统一的回大厅指令'), ('open', 'JinkraOpen', 'NPC 显示子服状态并送服'),
                ('gate', 'JinkraGate', '到开放时间才让玩家进'), ('sync', '跨服数据同步', '同步玩家数据，自动备份'), ('skin', 'JinkraLittleSkin', '离线服皮肤兜底')],
    '#6cb84a': [('tune', 'JinkraTune', '卡顿时自动降低视距'), ('load', 'JinkraLoad', '在 TAB 里显示服务器负载'), ('tabslim', 'JinkraTabSlim', '给 TAB 省带宽，自动分栏'),
                ('sysinfo', 'JinkraSysInfo', '整机内存、时间和倒计时'), ('console', 'JinkraConsole', '本机程序给代理发命令'), ('vpn', 'Jinkra VPN', '识别用 VPN 进服的玩家')],
    '#e5533d': [('maps', 'JinkraMaps', '提前生成 Bingo 地图'), ('creative', 'JinkraCreative', '创造服防火、防爆、限红石'), ('filter', 'JinkraFilter', '脏话打码，敏感词拦截'),
                ('pvpban', 'JinkraPVPban', 'PVP 管理'), ('terrain', '地形生成器', '调参数生成特殊地形')],
    '#8f6be0': [('agelens', 'AgeLens 适老镜', '网站适老化评审和整改'), ('roulette', '音效轮盘', '长按热键，把音效送进语音'), ('memory', 'claude-global-memory', 'Claude 全局设置和监控')],
}

def chip(key, name, desc, accent, mode):
    w, h, t = 277, 68, UI[mode]
    v = View(0, 0, 17)
    cx, cy = v.at(.5, .5, .5)
    v.ox, v.oy = 34 - cx, 34 - cy
    cube = ''.join(s for _, s in draw(v, {(0, 0, 0): 'x'}, lambda m, side, *_: hexc([c * {'t': 1.12, 'f': .95, 'l': .72}[side] for c in rgb(accent)])))
    save(f'more-{key}-{mode}', w, h,
         f'<path d="{box(0, 0, w, h, 3)}" fill="{t["line"]}"/><path d="{box(2, 2, w - 4, h - 4, 3)}" fill="{t["bg"]}"/>'
         f'<path d="M12 12h44v44H12z" fill="{t["slot"]}"/><path d="M12 12h44v3H15v41h-3z" fill="{t["edge"]}"/>{cube}'
         + text(68, 31, name, 16, t['title'], 700) + text(68, 52, desc, 13, t['text']))


# ---------- 图片卡 ----------
SHOTS = [('shot-firework', '烟花秀网页编辑器', 'JinkraFireworks'), ('shot-danmaku', 'B 站和抖音弹幕同屏', 'Jinkra 弹幕姬'),
         ('shot-lyrics', '18 套歌词主题', '小金桌面歌词'), ('shot-jmsl', '群组服控制台', 'JMSL')]
PHOTOS = [('photo-sunset', '日落时分的跨海大桥'), ('photo-harbor', '蓝调夜色与海面倒影'), ('photo-road', '高架桥上的金色车流'), ('photo-planet', '暮色中的城市星球')]

def shot(name, title, sub, mode):
    w, h, t = 420, 282, UI[mode]
    save(f'{name}-{mode}', w, h, f'<defs><clipPath id="c"><path d="{box(2, 2, w - 4, h - 4)}"/></clipPath></defs><path d="{box(0, 0, w, h)}" fill="{t["line"]}"/>'
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>{image(name, 0, 0, w, 230)}<rect y="230" width="{w}" height="2" fill="{t["line"]}"/></g>'
         + text(20, 262, title, 16, t['title'], 700) + text(400, 262, sub, 14, t['tag'], 600, ' text-anchor="end"'))

def photo(name, title):
    w, h = 420, 250
    save(name, w, h, f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath><linearGradient id="s" x2="0" y2="1"><stop offset=".62" stop-opacity="0"/><stop offset="1" stop-opacity=".72"/></linearGradient></defs>'
         f'<g clip-path="url(#c)">{image(name, 0, 0, w, h)}<rect width="{w}" height="{h}" fill="url(#s)"/></g>' + text(20, 230, title, 17, '#fff', 700))


if __name__ == '__main__':
    for mode in UI:
        banner(mode)
        about(mode)
        for a in (('bilibili', '哔哩哔哩', '#fb7299'), ('douyin', '抖音', '#25c9c4'), ('mail', '发邮件', '#f2933d'), ('repos', '全部仓库', '#6cb84a')):
            button(*a, mode)
        for i, a in enumerate(WORKS):
            work(i, *a, mode)
        for accent, group in MORE.items():
            for a in group:
                chip(*a, accent, mode)
        for a in SHOTS:
            shot(*a, mode)
    for a in PHOTOS:
        photo(*a)
