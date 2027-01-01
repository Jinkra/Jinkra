"""生成网站横幅、按钮、项目卡片和图片卡：python3 assets/cards.py（只用标准库）"""
import base64, json
from build import ICONS, OUT, item
from icons import ICONS as SMALL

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

EDGE = '.v path{stroke-width:.4;stroke-linejoin:round}'
FLOAT = '.v path{stroke-width:.5;stroke-linejoin:round}.v{animation:f 3.6s ease-in-out infinite alternate}@keyframes f{from{transform:translateY(-3px)}to{transform:translateY(3px)}}'


# ---------- 个人网站入口 ----------
def banner(name, w, h, scene, title, sub, btn):
    """scene: 背景图 (x, y, 宽, 高)；title/sub/btn: (x, y, 字号)"""
    bx, by, bs = btn
    bw, bh = bs * 10, bs * 2.6
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath><linearGradient id="s"><stop offset=".23" stop-color="#0b1c44"/>'
         '<stop offset=".5" stop-color="#0b1c44" stop-opacity=".66"/><stop offset=".76" stop-color="#0b1c44" stop-opacity=".05"/></linearGradient></defs>',
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#0b1c44"/>{image("site", *scene)}<rect width="{w}" height="{h}" fill="#0a1238" opacity=".18"/><rect width="{w}" height="{h}" fill="url(#s)"/></g>',
         text(title[0], title[1], '一切尽展于热爱之疆', title[2], '#fff', 800), text(sub[0], sub[1], 'jinkra.slatt.cn', sub[2], '#ffd98a', 600, ' letter-spacing="1"'),
         f'<path d="M{bx - 3} {by - 3}h{bw + 6}v{bh + 6:g}h-{bw + 6}z" fill="#0a1026"/><path d="M{bx} {by}h{bw}v{bh:g}h-{bw}z" fill="#f2643d"/>'
         f'<path d="M{bx} {by}h{bw}v4H{bx + 4}v{bh - 4:g}h-4z" fill="#ff9a78"/><path d="M{bx + bw} {by}v{bh:g}H{bx}v-4h{bw - 4}V{by}z" fill="#b8401f"/>',
         text(round(bx + bs * .9), round(by + bh / 2 + bs * .36), '进入个人网站', bs, '#fff', 800),
         f'<g class="ar"><path transform="translate({bx + bs * 7.7:g} {by + bh / 2 - bs * .55:g}) scale({bs / 22:g})" d="M0 8h14V0h5v4h5v4h5v8h-5v4h-5v4h-5v-8H0z" fill="#fff"/></g>']
    save(name, w, h, ''.join(b), '.ar{animation:a 1.2s steps(3) infinite alternate}@keyframes a{to{transform:translateX(5px)}}')


# ---------- 小按钮 ----------
def button(name, label, color, mode):
    w, h, t = 208, 54, UI[mode]
    save(f'btn-{name}-{mode}', w, h,
         f'<path d="{box(0, 0, w, h, 3)}" fill="{t["line"]}"/><path d="{box(2, 2, w - 4, h - 4, 3)}" fill="{t["bg"]}"/>'
         f'<path d="M20 21h12v12H20z" fill="{color}"/><path d="M20 21h12v3H20z" fill="#fff" opacity=".45"/>'
         + text(46, 33, label, 17, t['title'], 700) + f'<path d="M170 19h4v4h4v4h4v4h-4v4h-4v4h-4v-4h4v-4h4v-4h-4v-4h-4z" fill="{t["tag"]}"/>')


# ---------- 关于我 ----------
def about(mode):
    w, h, t, night = 420, 300, UI[mode], mode == 'dark'
    sky = ['#101a45', '#1b2a60', '#2b3c7a'] if night else ['#74c0f1', '#9bd3f6', '#c9e8fa']
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath></defs><g clip-path="url(#c)">']
    b += [f'<rect y="{i * 72}" width="{w}" height="{h}" fill="{c}"/>' for i, c in enumerate(sky)]
    if night:
        b += [f'<rect class="tw" style="animation-delay:-{i * .7:.1f}s" x="{(i * 97) % 410}" y="{(i * 53) % 130 + 6}" width="3" height="3" fill="#fff"/>' for i in range(24)]
        b.append('<path d="M28 28h36v36H28z" fill="#f3efdc"/><path d="M28 28h13v13H28zM49 46h8v8h-8z" fill="#d9d5c4"/>')
    else:
        b.append('<path d="M28 26h36v36H28z" fill="#ffe066"/><path d="M34 32h24v24H34z" fill="#fff0a3"/>'
                 '<path d="M96 30h54v10h24v10h-60V40H96z" fill="#fff"/>')
    b.append(f'<rect y="214" width="{w}" height="90" fill="{"#17305e" if night else "#3f9fd6"}"/>'
             f'<path d="M0 262h{w}v40H0z" fill="{"#2f5a34" if night else "#7cbf4b"}"/><path d="M0 262h{w}v6H0z" fill="{"#46803f" if night else "#95d863"}"/>')
    ink, soft = ('#f1f5fc', '#c3d0ea') if night else ('#13305c', '#28507f')
    b.append(f'<g class="jin">{image("xiaojin", 212, 14, 151, 272)}</g></g>')
    b += [text(28, 98, '角色设定', 14, soft, 700, ' letter-spacing="2"'), text(27, 136, '小金同学', 32, ink, 800),
          text(28, 168, '冰蓝短发 · 金蓝异瞳', 15, soft, 600), text(28, 192, '熊猫帽衫 · 背带工装', 15, soft, 600)]
    b += [f'<path d="M{28 + i * 26} 224h20v20h-20z" fill="{c}" stroke="#fff" stroke-opacity=".7"/>'
          for i, c in enumerate(('#dff5ff', '#83ceff', '#ffc454', '#344e6b', '#111629'))]
    save(f'about-xiaojin-{mode}', w, h, ''.join(b),
         '.jin{animation:j 1.8s ease-in-out infinite alternate}@keyframes j{from{transform:translateY(-3px)}to{transform:translateY(3px)}}'
         '.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%{opacity:.15}}')
    rows = [('坐标', '大连', '#4aa3ea'), ('身份', '开发者、摄影师', '#f2643d'), ('在做', 'MC 插件、桌面工具', '#6cb84a'), ('喜欢', '摄影、音乐、开发、游戏', '#ffc83d')]
    b = [f'<path d="{box(0, 0, w, h)}" fill="{t["line"]}"/><path d="{box(2, 2, w - 4, h - 4)}" fill="{t["bg"]}"/>',
         text(28, 50, 'Jinkra', 27, t['title'], 800), text(118, 50, '金坷垃', 16, t['tag'], 600)]
    for i, (key, val, c) in enumerate(rows):
        y = 84 + i * 50
        b.append(f'<path d="M28 {y}h364v40H28z" fill="{t["slot"]}"/><path d="M28 {y}h5v40h-5z" fill="{c}"/>'
                 + text(48, y + 26, key, 15, t['tag'], 700) + text(100, y + 26, val, 17, t['title'], 600))
    save(f'about-info-{mode}', w, h, ''.join(b))


# ---------- 项目卡片 ----------
WORKS = [
    ('agent', '小金同学', ['住在桌面上的 Live2D 编程', '伙伴，把任务交给本机的', 'Codex 或 Claude Code'], 'JavaScript', 'Windows', '#6cb84a'),
    ('toolbox', '小金工具箱', ['开发、文本、媒体、文件、', 'AI 和系统小工具装在一起，', '都在本机处理'], 'JavaScript', 'Windows', '#e5533d'),
    ('downloader', '小金下载器', ['粘贴链接就能下载视频和', '音乐，默认选最高画质和', '音质，还能剪辑'], 'JavaScript', 'Windows', '#4aa3ea'),
    ('lyrics', '小金桌面歌词', ['自动跟随正在用的播放器，', '逐字填色，有 18 套主题'], 'Python', 'Windows', '#8f6be0'),
    ('jmsl', 'JMSL', ['把子服放进文件夹，点一次', '就搭好整个群组服，还能', '定时开放、远程管理'], 'Java', 'Windows', '#f2933d'),
    ('firework', 'JinkraFireworks', ['在网页时间线上编排', '烟花秀，到点自动燃放，', '第一发可以对准整点'], 'Java', 'MC 插件', '#ffc83d'),
    ('shader', 'JinkraMineShader', ['在 Blender 里加载 MC', '光影包，一键套上天空、', '阳光、雾和水面'], 'Python', 'Blender 插件', '#8f6be0'),
    ('devloop', 'MC DevLoop', ['双击就能启动，改完代码', '直接热重载进游戏，还能', '自动跑测试'], 'Java', '开发工具', '#6cb84a'),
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
    '#f2933d': [('updatesync', 'ServerUpdateSync', '客户端和服务端资源同步'), ('danmaku', 'Jinkra 弹幕姬', '直播弹幕进 MC 聊天框')],
    '#4aa3ea': [('chat', 'JinkraChat', '跨服聊天、私聊和头像'), ('lobby', 'JinkraLobby', '统一的回大厅指令'), ('open', 'JinkraOpen', 'NPC 显示子服状态并送服'),
                ('gate', 'JinkraGate', '到开放时间才让玩家进'), ('sync', '跨服数据同步', '同步玩家数据，自动备份'), ('skin', 'JinkraLittleSkin', '离线服皮肤兜底')],
    '#6cb84a': [('tune', 'JinkraTune', '卡顿时自动降低视距'), ('load', 'JinkraLoad', '在 TAB 里显示服务器负载'), ('tabslim', 'JinkraTabSlim', '给 TAB 省带宽，自动分栏'),
                ('sysinfo', 'JinkraSysInfo', '整机内存、时间和倒计时'), ('console', 'JinkraConsole', '本机程序给代理发命令'), ('vpn', 'Jinkra VPN', '识别用 VPN 进服的玩家')],
    '#e5533d': [('bingo', 'SLATT Bingo', '组队宾果，先连成线获胜'), ('maps', 'JinkraMaps', '提前生成 Bingo 地图'), ('creative', 'JinkraCreative', '创造服防火、防爆、限红石'), ('filter', 'JinkraFilter', '脏话打码，敏感词拦截'),
                ('pvpban', 'JinkraPVPban', 'PVP 管理'), ('terrain', '地形生成器', '调参数生成特殊地形')],
    '#8f6be0': [('agelens', 'AgeLens 适老镜', '网站适老化评审和整改'), ('roulette', '音效轮盘', '长按热键，把音效送进语音'), ('memory', 'claude-global-memory', 'Claude 全局设置和监控'), ('repos', '还有更多', '去看全部仓库')],
}

def chip(key, name, desc, accent, mode):
    w, h, t = 278, 68, UI[mode]
    save(f'more-{key}-{mode}', w, h,
         f'<defs><clipPath id="c"><path d="{box(2, 2, w - 4, h - 4, 3)}"/></clipPath></defs><path d="{box(0, 0, w, h, 3)}" fill="{t["line"]}"/>'
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/><rect width="62" height="{h}" fill="{t["slot"]}"/>'
         f'<rect width="62" height="{h}" fill="{accent}" opacity=".2"/><rect y="{h - 6}" width="62" height="6" fill="{accent}"/></g>'
         f'<g class="v">{item(SMALL[key], 4, 32, 32)}</g>'
         + text(74, 31, name, 16, t['title'], 700) + text(74, 52, desc, 13, t['text']), EDGE)

def legend(mode):
    """全部项目的分类图例，颜色对应卡片左侧的色块"""
    t, x, b = UI[mode], 2, []
    for accent, label in zip(MORE, ('开服与直播', '群组服', '运行与监控', '玩法与管理', '其他')):
        b.append(f'<path d="M{x} 5h12v12H{x}z" fill="{accent}"/>' + text(x + 17, 16, label, 13, t['tag'], 600))
        x += 17 + len(label) * 13 + 14
    save(f'legend-{mode}', x - 12, 22, ''.join(b))


# ---------- 章节标题和页尾 ----------
SECTIONS = [('about', '关于我', '#6cb84a'), ('heatmap', '热力图', '#f2a03d'), ('works', '代表作品', '#4aa3ea'), ('shots', '持续更新', '#8f6be0'), ('repos', '全部项目', '#f2933d'),
            ('tools', '快捷栏', '#25c9c4'), ('friends', '一起玩的朋友', '#e5533d')]
def section(key, title, accent, mode):
    w, h, t = 66 + len(title) * 26, 48, UI[mode]
    save(f'title-{key}-{mode}', w, h,
         f'<path d="{box(0, 0, 48, 48, 3)}" fill="{accent}" opacity=".24"/><path d="M9 45h30v3H9z" fill="{accent}"/>'
         f'<g class="v">{item(SMALL[key], 3.9, 24, 23)}</g>' + text(62, 34, title, 25, t['title'], 800), EDGE, 0)

def footer(mode):
    """页尾：接着头图的那片海，往下是沙地和海草"""
    w, h, night = 846, 92, mode == 'dark'
    sea = ['#1d3a70', '#17305e', '#12264c'] if night else ['#6cc3ea', '#4aa9dc', '#3390c8']
    sand, weed = ('#4c5263', '#2f5a34') if night else ('#efd9a0', '#57a344')
    b = [f'<defs><clipPath id="c"><path d="{box(0, 0, w, h)}"/></clipPath></defs><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{sea[0]}"/>']
    b += [f'<path class="w" style="animation-delay:-{i}s" d="M-40 {14 + i * 22}' + ''.join(f'h20v{-5 if j % 2 else 5}' for j in range(48)) + f'V{h}H-40z" fill="{sea[i + 1]}"/>' for i in range(2)]
    b.append('<path d="M0 92' + ''.join(f'V{80 - (i * 7 + i // 3) % 4 * 4}h18' for i in range(47)) + f'V92z" fill="{sand}"/>')
    b += [f'<path d="M{x} 82v-12h6v-12h6v-{8 + x % 3 * 6}h6v{20 + x % 3 * 6}h-6v12z" fill="{weed}"/>' for x in (46, 78, 250, 402, 588, 734, 790)]
    for i, (x, y, c) in enumerate(((150, 40, '#f2933d'), (330, 56, '#ffd34d'), (520, 38, '#e5533d'), (676, 54, '#f6f4ee'))):
        b.append(f'<g class="fish" style="animation-delay:-{i * 1.7}s"><path d="M{x} {y}h6v5h4v-5h18v4h5v7h-5v4h-18v-5h-4v5h-6z" fill="{c}"/><path d="M{x + 25} {y + 4}h3v3h-3z" fill="#1b2130"/></g>')
    b.append('</g>')
    save(f'footer-{mode}', w, h, ''.join(b),
         '.w{animation:w 5s steps(10) infinite alternate}@keyframes w{to{transform:translateX(38px)}}'
         '.fish{animation:s 7s ease-in-out infinite alternate}@keyframes s{to{transform:translate(46px,-5px)}}', 0)


# ---------- 图片卡 ----------
# (图片名, 标题, 项目名, 仓库)，star 数在 src/stars.json，由 stars.py 每天更新
SHOTS = [('shot-jmsl-hero', '一键部署群组服', 'JMSL', 'JMSL'), ('shot-downloader', '视频音乐一键下载', 'XJ Downloader', 'XJ-Downloader'),
         ('shot-firework', '编排 MC 烟花秀', 'JinkraFireworks', 'jinkra-firework'), ('shot-shader', 'Blender 加载光影包', 'JinkraMineShader', 'JinkraMineShader')]
STAR = 'M8 .8l2.2 4.6 5 .7-3.6 3.5.9 5L8 12.2l-4.5 2.4.9-5L.8 6.1l5-.7z'
def shot(name, title, sub, repo, mode):
    w, h, t = 420, 282, UI[mode]
    stars = json.loads((OUT / 'src' / 'stars.json').read_text())[repo]
    label = str(stars) if stars < 1000 else f'{stars / 1000:.1f}k'
    cw = 36 + len(label) * 9
    cx, gold = w - 16 - cw, ('#ffc83d' if mode == 'dark' else '#e09a00')
    save(f'{name}-{mode}', w, h, f'<defs><clipPath id="c"><path d="{box(2, 2, w - 4, h - 4)}"/></clipPath></defs><path d="{box(0, 0, w, h)}" fill="{t["line"]}"/>'
         f'<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>{image(name, 0, 0, w, 230)}<rect y="230" width="{w}" height="2" fill="{t["line"]}"/></g>'
         f'<path d="{box(cx, 244, cw, 26, 2)}" fill="{t["slot"]}"/><path transform="translate({cx + 9} 249)" d="{STAR}" fill="{gold}"/>'
         + text(20, 262, title, 16, t['title'], 700) + text(cx - 10, 262, sub, 14, t['tag'], 600, ' text-anchor="end"')
         + text(cx + 29, 262, label, 14, t['title'], 700))

# ---------- 朋友 ----------
FRIENDS = [('slatt', 'SLATT Team', 'Minecraft 多元领域创作团队', 'slatt.cn', ('#12343c', '#bfe6e2')), ('paper', 'PaperServer', '纸服官方，MC 粉丝服务器', 'paperserver.cn', ('#5d3f73', '#ffe3c2')),
           ('xiaoyu', '小雨の个人空间', '分享生活和技术的地方', 'xyqaq.cn', ('#171a45', '#b9c3ee')), ('xiaoke', '小柯作品站', '分享技术与作品的地方', 'xiaoke.slatt.cn', ('#3b2752', '#ffdbe4'))]

def friend(key, name, desc, host, skies, mode):
    w, h, t = 420, 200, UI[mode]
    shore = base64.b64encode((OUT / 'src' / f'shore-{key}.png').read_bytes()).decode()
    save(f'friend-{key}-{mode}', w, h,
         f'<defs><clipPath id="c"><path d="{box(2, 2, w - 4, h - 4)}"/></clipPath><clipPath id="a"><path d="{box(24, 92, 72, 72, 3)}"/></clipPath></defs>'
         f'<path d="{box(0, 0, w, h)}" fill="{t["line"]}"/><g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="{t["bg"]}"/>'
         f'<rect width="{w}" height="118" fill="{skies[mode == "light"]}"/>'
         f'<image class="px" href="data:image/png;base64,{shore}" x="0" y="-13" width="{w}" height="131.25" preserveAspectRatio="none"/></g>'
         f'<path d="{box(20, 88, 80, 80, 3)}" fill="{t["bg"]}"/><path d="{box(24, 92, 72, 72, 3)}" fill="{t["slot"]}"/><g clip-path="url(#a)">{image(f"friend-{key}", 24, 92, 72, 72)}</g>'
         + text(116, 148, name, 19, t['title'], 800) + text(116, 175, desc, 14, t['text']) + text(400, 148, host, 13, t['tag'], 600, ' text-anchor="end"'),
         '.px{image-rendering:pixelated}')


if __name__ == '__main__':
    banner('site', 846, 116, (190, -3, 656, 258), (34, 54, 24), (35, 84, 16), (300, 32, 20))
    banner('site-mobile', 420, 190, (-165, -10, 663, 260), (24, 52, 26), (25, 82, 16), (27, 112, 21))
    for mode in UI:
        about(mode); legend(mode); footer(mode)
        for a in SECTIONS:
            section(*a, mode)
        for a in (('bilibili', '哔哩哔哩', '#fb7299'), ('douyin', '抖音', '#25c9c4'), ('mail', '发邮件', '#f2933d'), ('repos', '全部仓库', '#6cb84a')):
            button(*a, mode)
        for i, a in enumerate(WORKS):
            work(i, *a, mode)
        for accent, group in MORE.items():
            for a in group:
                chip(*a, accent, mode)
        for a in FRIENDS:
            friend(*a, mode)
        for a in SHOTS:
            shot(*a, mode)
