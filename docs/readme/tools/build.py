"""Builds the pixel-art SVGs for the Relay README.

    python docs/readme/tools/build.py

Needs only Pillow. The font is Press Start 2P (OFL); every glyph is drawn
as SVG pixels, so GitHub loads nothing external.
The look mixes the two authors' profile styles: the teal sky, light rays,
cloud sea and salmon tones of Laki-man3 and the chocolate blocks, snow,
caramel and red of CHUKEPC. All texts live in the CONTENT block below.
"""
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, 'assets')

PX = 2      # one layout pixel = 2 screen px
W = 420     # width of the full-width blocks in layout pixels (840 px)

# ───────────────────────────── palette ──────────────────────────────
# CHUKEPC: chocolate, caramel, red tie
SNOW = '#fbf8f0'
PAPER = '#f6efe1'
CREAM = '#ecdcc2'
SAND = '#dec4a2'
LATTE = '#c3a488'
CARAMEL = '#d39a5b'
CARAMEL_DK = '#a8733f'
MILK = '#9b775f'
COCOA = '#8f5539'
CHOC = '#6b452f'
CHOC_DK = '#4f2a18'
INK = '#2e170b'
RED = '#c6423d'
RED_DK = '#8e2c28'
RED_LT = '#e07462'
GREY = '#8a7f76'
PINE = '#5b6a4e'
PINE_DK = '#3f4a37'
PINE_LT = '#7d8a68'
# Laki-man3: teal sky, salmon, maroon
MAROON = '#5e202a'
BRICK = '#b05355'
SALMON = '#dc9279'
PEACH = '#e9b194'
MAUVE = '#ac7475'
TEAL = '#83a7a9'
TEAL_DK = '#6d9597'
TEAL_DKK = '#4f7477'
TEAL_LT = '#9cb8b4'
RAY = '#afc3bb'
STONE = '#d2c1b3'

# ───────────────────────────── CONTENT ──────────────────────────────

TITLE = 'RELAY'
TAGLINE = 'Desktop API client · Windows · macOS · Linux'
VERSION = 'v1.5.1'

PLAYERS = [
    # file, title, avatar, handle, name, role lines, bar color, tag color
    ('player-chukepc.svg', 'PLAYER 1', 'avatar-chukepc.png', 'CHUKEPC', 'Artyom',
     ['Python backend', 'developer'], COCOA, RED, (95, 25, 375, 305)),
    ('player-lakiman3.svg', 'PLAYER 2', 'avatar-lakiman3.png', 'Laki-man3', 'Semyon',
     ['QA engineer', 'backend & APIs'], TEAL_DKK, BRICK, (36, 14, 346, 324)),
]

DOWNLOAD_TEXT = ['Ready-made installers for Windows, macOS and',
                 'Linux. No need to build anything.']

BUTTONS = [
    ('btn-releases.svg', 'download', 'Releases', 'Download from GitHub Releases'),
    ('btn-drive.svg', 'cloud', 'Google Drive', 'Download from Google Drive'),
    ('btn-guide.svg', 'book', 'Build guide', 'Step-by-step build guide'),
    ('btn-ru.svg', 'book', 'Русская версия', 'Русская версия README'),
]

FEATURES = [
    ('bolt', 'CORS-free HTTP engine',
     'Every method and body type, 12 auth schemes, redirect chain, '
     'timings and sizes.'),
    ('antenna', 'More than HTTP',
     'WebSocket, SSE, Socket.IO, MQTT, gRPC and GraphQL in the same app.'),
    ('folder', 'Collections & variables',
     'Environments and globals with {{var}} everywhere, resolved on hover.'),
    ('check', 'Scripts & tests',
     'Pre-request and test scripts with a sandboxed pm.* API.'),
    ('play', 'Collection runner',
     'Iterations, CSV/JSON data files, stop on failure and a JSON report.'),
    ('swap', 'Import, export, codegen',
     'Postman, OpenAPI, HAR and cURL in; code in 16 languages out.'),
    ('robot', 'AI assistant',
     'OpenAI, Anthropic, OpenRouter or a local model, tools with confirmation.'),
    ('palette', 'Plugins & themes',
     'Feature packs, sandboxed plugins, 15 themes and your own app icon.'),
    ('grid', 'Flexible workspace',
     'Movable panels, tab groups, find & replace, a trash that restores.'),
    ('lock', 'Local & private',
     'Data stays on your disk as JSON; secrets are encrypted by the OS.'),
]

SUPPORTS = [
    ('PROTOCOLS', TEAL_DKK, ['HTTP', 'WebSocket', 'SSE', 'Socket.IO', 'MQTT', 'gRPC', 'GraphQL']),
    ('AUTH', RED, ['Bearer', 'Basic', 'API key', 'OAuth 1.0', 'OAuth 2.0 + PKCE', 'Digest',
                   'AWS SigV4', 'Hawk', 'NTLM', 'JWT', 'ASAP', 'EdgeGrid']),
    ('IMPORT', CARAMEL_DK, ['Postman v2.1', 'OpenAPI 3', 'HAR', 'cURL', '.env', 'CSV']),
    ('BUILT WITH', BRICK, ['Electron', 'React', 'TypeScript', 'Monaco', 'Zustand',
                           'Tailwind', 'Vitest']),
]
SUPPORTS_FOCUS = ['HTTP', 'gRPC', 'OAuth 2.0 + PKCE', 'Postman v2.1', 'GraphQL', 'Electron']

SECTIONS = [
    ('section-screenshots.svg', 'SCREENSHOTS'),
    ('section-quickstart.svg', 'QUICK START'),
    ('section-docs.svg', 'DOCUMENTATION'),
    ('section-more.svg', 'UNDER THE HOOD'),
]

CREDITS = 'made with ♥ by CHUKEPC & Laki-man3'
T_DOWNLOAD, T_FEATURES, T_SUPPORTS, READY = 'DOWNLOAD', 'FEATURES', 'SUPPORTS', 'READY!'

# Russian version: same blocks, saved with a -ru suffix
RU = dict(
    TAGLINE='API-клиент для Windows · macOS · Linux',
    PLAYERS=[
        ('player-chukepc.svg', 'ИГРОК 1', 'avatar-chukepc.png', 'CHUKEPC', 'Артём',
         ['Python-бэкенд', 'разработчик'], COCOA, RED, (95, 25, 375, 305)),
        ('player-lakiman3.svg', 'ИГРОК 2', 'avatar-lakiman3.png', 'Laki-man3', 'Семён',
         ['QA-инженер', 'бэкенд и API'], TEAL_DKK, BRICK, (36, 14, 346, 324)),
    ],
    DOWNLOAD_TEXT=['Готовые установщики для Windows, macOS и',
                   'Linux. Собирать ничего не нужно.'],
    BUTTONS=[
        ('btn-releases.svg', 'download', 'Релизы', 'Скачать из GitHub Releases'),
        ('btn-drive.svg', 'cloud', 'Google Диск', 'Скачать с Google Диска'),
        ('btn-guide.svg', 'book', 'Как собрать', 'Пошаговая инструкция по сборке'),
        ('btn-en.svg', 'book', 'English version', 'English README'),
    ],
    FEATURES=[
        ('bolt', 'HTTP-движок без CORS',
         'Все методы и типы тела, 12 схем авторизации, цепочка редиректов, '
         'тайминги и размеры.'),
        ('antenna', 'Не только HTTP',
         'WebSocket, SSE, Socket.IO, MQTT, gRPC и GraphQL в одном приложении.'),
        ('folder', 'Коллекции и переменные',
         'Среды и глобальные переменные, {{var}} везде, значение видно '
         'при наведении.'),
        ('check', 'Скрипты и тесты',
         'Pre-request и тестовые скрипты с API pm.* в песочнице.'),
        ('play', 'Раннер коллекций',
         'Итерации, файлы данных CSV/JSON, остановка при ошибке и отчёт в JSON.'),
        ('swap', 'Импорт, экспорт, кодоген',
         'Postman, OpenAPI, HAR и cURL на входе; код на 16 языках на выходе.'),
        ('robot', 'AI-ассистент',
         'OpenAI, Anthropic, OpenRouter или локальная модель; инструменты '
         'с подтверждением.'),
        ('palette', 'Плагины и темы',
         'Комплекты возможностей, плагины в песочнице, 15 тем и своя иконка.'),
        ('grid', 'Гибкое рабочее место',
         'Перемещаемые панели, группы вкладок, поиск с заменой, корзина '
         'с восстановлением.'),
        ('lock', 'Локально и приватно',
         'Данные хранятся у вас на диске в JSON, секреты шифрует ОС.'),
    ],
    SUPPORTS=[
        ('ПРОТОКОЛЫ', TEAL_DKK, ['HTTP', 'WebSocket', 'SSE', 'Socket.IO', 'MQTT', 'gRPC', 'GraphQL']),
        ('АВТОРИЗ.', RED, ['Bearer', 'Basic', 'API key', 'OAuth 1.0', 'OAuth 2.0 + PKCE', 'Digest',
                           'AWS SigV4', 'Hawk', 'NTLM', 'JWT', 'ASAP', 'EdgeGrid']),
        ('ИМПОРТ', CARAMEL_DK, ['Postman v2.1', 'OpenAPI 3', 'HAR', 'cURL', '.env', 'CSV']),
        ('СТЕК', BRICK, ['Electron', 'React', 'TypeScript', 'Monaco', 'Zustand',
                         'Tailwind', 'Vitest']),
    ],
    SECTIONS=[
        ('section-screenshots.svg', 'СКРИНШОТЫ'),
        ('section-quickstart.svg', 'БЫСТРЫЙ СТАРТ'),
        ('section-docs.svg', 'ДОКУМЕНТАЦИЯ'),
        ('section-more.svg', 'ПОД КАПОТОМ'),
    ],
    CREDITS='сделали с ♥ CHUKEPC и Laki-man3',
    T_DOWNLOAD='СКАЧАТЬ', T_FEATURES='ВОЗМОЖНОСТИ', T_SUPPORTS='ПОДДЕРЖКА', READY='ГОТОВ!',
)
SUFFIX = ''

# ───────────────────────────── font ─────────────────────────────────


class PixelFont:
    """Press Start 2P at its native 8 px size: every glyph is an 8×8 grid."""

    def __init__(self, path):
        self.font = ImageFont.truetype(path, 8)
        self.cache = {}

    def runs(self, ch):
        if ch not in self.cache:
            img = Image.new('L', (16, 16), 0)
            d = ImageDraw.Draw(img)
            d.fontmode = '1'
            d.text((4, 4), ch, font=self.font, fill=255)
            px = img.load()
            runs = []
            for y in range(16):
                x = 0
                while x < 16:
                    if px[x, y]:
                        s = x
                        while x < 16 and px[x, y]:
                            x += 1
                        runs.append((s - 4, y - 4, x - s))
                    else:
                        x += 1
            self.cache[ch] = runs
        return self.cache[ch]


FONT = PixelFont(os.path.join(HERE, 'fonts', 'PressStart2P-Regular.ttf'))


def tw(s, scale=1):
    return len(s) * 8 * scale


def wrap(text, width):
    """Word wrap; width is the line length in characters."""
    lines, cur = [], ''
    for word in text.split():
        cand = (cur + ' ' + word).strip()
        if len(cand) <= width:
            cur = cand
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


# ───────────────────────────── svg ──────────────────────────────────

BASE_CSS = (
    '@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}'
    '@keyframes fall{to{transform:translateY(var(--h))}}'
    '@keyframes drift{to{transform:translateX(-420px)}}'
    '@keyframes hide{from,to{opacity:0}}'
    '@keyframes bob{0%,49%{transform:translateY(0)}50%,100%{transform:translateY(2px)}}'
    '@media (prefers-reduced-motion:reduce){*{animation:none!important}}'
)


class Svg:
    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.css, self.defs, self.body = [BASE_CSS], [], []
        self.glyphs = {}
        self.n = 0

    def uid(self, p):
        self.n += 1
        return f'{p}{self.n}'

    def add(self, s):
        self.body.append(s)

    def rect(self, x, y, w, h, fill, attrs=''):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{attrs}/>')

    def glyph(self, ch):
        gid = 'g%x' % ord(ch)
        if gid not in self.glyphs:
            d = ''.join(f'M{x} {y}h{w}v1h-{w}z' for x, y, w in FONT.runs(ch))
            self.glyphs[gid] = f'<path id="{gid}" d="{d}"/>'
        return gid

    def text(self, x, y, s, fill, scale=1, attrs='', char_attrs=None):
        uses, cx = [], 0
        for i, ch in enumerate(s):
            if ch != ' ':
                extra = char_attrs(i) if char_attrs else ''
                uses.append(f'<use href="#{self.glyph(ch)}" x="{cx}"{extra}/>')
            cx += 8
        tr = f'translate({x} {y})' + (f' scale({scale})' if scale != 1 else '')
        self.add(f'<g transform="{tr}" fill="{fill}"{attrs}>{"".join(uses)}</g>')

    def stext(self, x, y, s, fill, shadow, scale=1, attrs=''):
        self.text(x + scale, y + scale, s, shadow, scale, attrs)
        self.text(x, y, s, fill, scale, attrs)

    def render(self):
        defs = ''.join(self.glyphs.values()) + ''.join(self.defs)
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w * PX}" '
            f'height="{self.h * PX}" viewBox="0 0 {self.w} {self.h}" '
            f'shape-rendering="crispEdges" role="img" aria-label="{esc(self.label)}">'
            f'<title>{esc(self.label)}</title>'
            f'<style>{"".join(self.css)}</style>'
            f'<defs>{defs}</defs>{"".join(self.body)}</svg>')

    def save(self, name):
        name = name.replace('.svg', SUFFIX + '.svg')
        path = os.path.join(ASSETS, name)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(self.render())
        print(f'{name:22s} {os.path.getsize(path) / 1024:6.1f} KB')


def rrect_d(x, y, w, h, r=2):
    if r == 0:
        rs = [(x, y, w, h)]
    elif r == 1:
        rs = [(x + 1, y, w - 2, h), (x, y + 1, w, h - 2)]
    else:
        rs = [(x + 2, y, w - 4, h), (x + 1, y + 1, w - 2, h - 2), (x, y + 2, w, h - 4)]
    return ''.join(f'M{a} {b}h{c}v{e}h-{c}z' for a, b, c, e in rs)


def rrect(svg, x, y, w, h, fill, r=2, attrs=''):
    svg.add(f'<path fill="{fill}" d="{rrect_d(x, y, w, h, r)}"{attrs}/>')


def framed(svg, x, y, w, h, fill, border=CHOC_DK, r=2):
    rrect(svg, x, y, w, h, border, r)
    rrect(svg, x + 1, y + 1, w - 2, h - 2, fill, max(r - 1, 0))


def grid_paths(grid, attrs=''):
    """{(x, y): color} → one <path> per color, rows merged into runs."""
    rows = {}
    for (x, y), c in grid.items():
        if c:
            rows.setdefault(c, {}).setdefault(y, []).append(x)
    out = []
    for c, ys in rows.items():
        d = []
        for y, xs in ys.items():
            xs.sort()
            s = p = xs[0]
            for x in xs[1:] + [None]:
                if x is not None and x == p + 1:
                    p = x
                    continue
                d.append(f'M{s} {y}h{p - s + 1}v1h-{p - s + 1}z')
                if x is not None:
                    s = p = x
        out.append(f'<path fill="{c}" d="{"".join(d)}"{attrs}/>')
    return ''.join(out)


def sprite(rows, colors, x=0, y=0):
    g = {}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in colors:
                g[(x + i, y + j)] = colors[ch]
    return g


def put(svg, grid, x, y, s=1, attrs=''):
    svg.add(f'<g transform="translate({x} {y}) scale({s})"{attrs}>{grid_paths(grid)}</g>')


# ───────────────────────────── sprites ──────────────────────────────

ICONS = {
    'bolt': [
        '......oo....',
        '.....oyo....',
        '....oyyo....',
        '...oyyo.....',
        '..oyyyoooo..',
        '.oyyyyyyyo..',
        '.ooooyyyo...',
        '....oyyo....',
        '...oyyo.....',
        '...oyo......',
        '...oo.......',
        '............'],
    'chart': [
        '............',
        '.........oo.',
        '.........rr.',
        '......oo.rr.',
        '......yy.rr.',
        '...oo.yy.rr.',
        '...mm.yy.rr.',
        '...mm.yy.rr.',
        '...mm.yy.rr.',
        '.oooooooooo.',
        '............',
        '............'],
    'cubes': [
        '....oooo....',
        '....oyyo....',
        '....oyyo....',
        '....oooo....',
        '.....oo.....',
        '..oooooooo..',
        '..o......o..',
        'oooo....oooo',
        'orro....omm.',
        'orro....ommo',
        'oooo....oooo',
        '............'],
    'check': [
        '...oooooo...',
        '..oyyyyyyo..',
        '.oooooooooo.',
        '.owwwwwwwwo.',
        '.owwwwwwrwo.',
        '.owwwwwrrwo.',
        '.owrwwrrwwo.',
        '.owrrrrwwwo.',
        '.owwrrwwwwo.',
        '.owwwwwwwwo.',
        '.oooooooooo.',
        '............'],
    'glass': [
        '.oooooooooo.',
        '..oyyyyyyo..',
        '..oyyyyyyo..',
        '...oyyyyo...',
        '....oyyo....',
        '.....oo.....',
        '....owwo....',
        '...owwywo...',
        '..owwyyywo..',
        '..oyyyyyyo..',
        '.oooooooooo.',
        '............'],
    'note': [
        '.....ooooo..',
        '.....orrro..',
        '.....oooro..',
        '.....o..ro..',
        '.....o..ro..',
        '.....o..ro..',
        '..oooo..ro..',
        '.orrro.ooo..',
        '.orrro.orro.',
        '..oooo.orro.',
        '........oo..',
        '............'],
    'gift': [
        '...o....o...',
        '..oyo..oyo..',
        '...oyooyo...',
        '.oooooooooo.',
        '.orrryyrrro.',
        '.oooooooooo.',
        '..orryyrro..',
        '..orryyrro..',
        '..odryyrdo..',
        '..odryyrdo..',
        '..oooooooo..',
        '............'],
    'search': [
        '..oooo......',
        '.owwwwo.....',
        'owwyywwo....',
        'owywwwwo....',
        'owwwwwwo....',
        'owwwwwwo....',
        '.owwwwo.....',
        '..ooooyo....',
        '......oyo...',
        '.......oyo..',
        '........oyo.',
        '.........oo.'],
    'coin': [
        '....oooo....',
        '..ooyyyyoo..',
        '.oyyyoyyyyo.',
        '.oyyowoyyyo.',
        'oyyowwwoyyyo',
        'oyowwwwwoyyo',
        'oyyowwwoyydo',
        '.oyyowoyydo.',
        '.oyyyoyyddo.',
        '..ooyddddo..',
        '....oooo....',
        '............'],
    'laptop': [
        '............',
        '..oooooooo..',
        '..owwwwwwo..',
        '..owrrwwwo..',
        '..owwmmmwo..',
        '..owmmwwwo..',
        '..owwwwwwo..',
        '..oooooooo..',
        '.ommmmmmmmo.',
        'oooooooooooo',
        '............',
        '............'],
    'lock': [
        '....oooo....',
        '...o....o...',
        '..o......o..',
        '..o......o..',
        '.oooooooooo.',
        '.oyyyyyyyyo.',
        '.oyyyooyyyo.',
        '.oyyyooyyyo.',
        '.oyyyyoyyyo.',
        '.oddddddddo.',
        '.oooooooooo.',
        '............'],
    'mail': [
        '............',
        '............',
        'oooooooooooo',
        'oowwwwwwwwoo',
        'owowwwwwwowo',
        'owwowwwwowwo',
        'owwwowwowwwo',
        'owwwwoowwwwo',
        'owwwwwwwwwwo',
        'oooooooooooo',
        '............',
        '............'],
    'plane': [
        '..........oo',
        '........oowo',
        '......oowwso',
        '....oowwwso.',
        '..oowwwwsso.',
        'oowwwwwssso.',
        '..ooowwsso..',
        '....owwsso..',
        '....owsoo...',
        '....oso.....',
        '....oo......',
        '............'],
    'horn': [
        '.........oo.',
        '.......oowo.',
        '.....oowwwo.',
        '.ooooowwwwo.',
        '.oyyyowwwwo.',
        '.oyyyowwwwo.',
        '.ooooowwwwo.',
        '..or.oowwwo.',
        '..or...oowo.',
        '..oo.....oo.',
        '............',
        '............'],
}
ICON_COLORS = dict(o=CHOC_DK, y=CARAMEL, r=RED, m=MILK, w=SNOW, d=CARAMEL_DK, s=SAND)

PINE_TREE = [
    '.......ss.......',
    '......sggs......',
    '.....sgllgs.....',
    '......gggg......',
    '....sgglggs.....',
    '...sglggggls....',
    '.....gggggg.....',
    '...sgggglgggs...',
    '..sglggggggls...',
    '....ggggggggg...',
    '..sggglggggggs..',
    '.sglgggggglgggs.',
    '...ggggggggggg..',
    '.sgggggglgggggs.',
    'sggglggggggglggs',
    '......cccc......',
    '......cddc......',
]
PINE_COLORS = dict(s=SNOW, g=PINE, l=PINE_LT, c=CHOC, d=CHOC_DK)

MUG = [
    '.oooooooooo...',
    '.ossssssssoooo',
    '.occcccccco..o',
    '.owwwwwwwwo..o',
    '.owrrwrrwwo..o',
    '.owwwwwwwwo.o.',
    '.owwrrwwrro.o.',
    '.owwwwwwwwoo..',
    '..owwwwwwo....',
    '...oooooo.....',
]
MUG_COLORS = dict(o=CHOC_DK, s=CREAM, c=CHOC, w=SNOW, r=RED)


def gift(x, y, w, h, body, body_dk, ribbon):
    g = {}
    for j in range(h):
        for i in range(w):
            c = body if i < w - 3 else body_dk
            if j == 0 or j == h - 1 or i == 0 or i == w - 1:
                c = CHOC_DK
            elif i == w // 2 or i == w // 2 - 1 or j == 3:
                c = ribbon
            g[(x + i, y + j)] = c
    # bow
    cx = x + w // 2 - 1
    for dx, dy in [(-3, -2), (-2, -3), (-2, -2), (-1, -1), (0, -1), (1, -1), (2, -1),
                   (3, -2), (3, -3), (4, -2), (-1, -2), (2, -2)]:
        g[(cx + dx, y + dy)] = ribbon
    for dx, dy in [(-3, -3), (-4, -2), (-3, -1), (4, -3), (5, -2), (4, -1), (-2, -4), (3, -4)]:
        g[(cx + dx, y + dy)] = CHOC_DK
    return g


# ───────────────────────────── scene ────────────────────────────────

SKY = ['#6f4a37', '#7a5440', '#855e49', '#916953', '#9d745d', '#a98068', '#b58c74', '#c09a81']


def sky(svg, w, h, top=0):
    pid = svg.uid('d')
    band = max(1, h // len(SKY))
    y = top
    for i, c in enumerate(SKY):
        hh = band if i < len(SKY) - 1 else h - (y - top)
        svg.rect(0, y, w, hh, c)
        if i < len(SKY) - 1:
            nxt = SKY[i + 1]
            svg.defs.append(
                f'<pattern id="{pid}{i}" width="2" height="2" patternUnits="userSpaceOnUse">'
                f'<rect width="1" height="1" fill="{nxt}"/><rect x="1" y="1" width="1" height="1" fill="{nxt}"/></pattern>')
            svg.rect(0, y + hh - 2, w, 2, f'url(#{pid}{i})')
        y += hh


def snow(svg, w, h, seed, n_small=70, n_big=22):
    """Two layers of falling snow, seamlessly looped over height h."""
    rnd = random.Random(seed)
    for cls, n, size, dur in (('sa', n_small, 1, 16), ('sb', n_big, 2, 9)):
        flakes = [(rnd.randrange(w), rnd.randrange(h)) for _ in range(n)]
        d = ''.join(f'M{x} {y}h{size}v{size}h-{size}z' + f'M{x} {y - h}h{size}v{size}h-{size}z'
                    for x, y in flakes)
        svg.css.append(f'.{cls}{seed}{{--h:{h}px;animation:fall {dur}s steps({h}) infinite}}')
        svg.add(f'<path class="{cls}{seed}" fill="{SNOW}" d="{d}"/>')


def ground(svg, w, surface, deep, cols):
    """Snow-capped chocolate blocks. cols is the height of every 12 px
    column, in blocks above the surface line."""
    g = {}
    for k in range((w + 11) // 12):
        bx = k * 12
        top = surface - 12 * (cols[k] if k < len(cols) else 0)
        for by in range(top, deep, 12):
            for j in range(12):
                for i in range(12):
                    if bx + i >= w or by + j >= deep:
                        continue
                    if i == 11 or j == 11:
                        c = CHOC_DK
                    elif i == 0 or j == 0:
                        c = COCOA
                    elif i == 10 or j == 10:
                        c = CHOC
                    else:
                        c = '#7a4a31'
                    g[(bx + i, by + j)] = c
        for i in range(12):
            if bx + i >= w:
                continue
            cap = 3 + (1 if (i + k * 5) % 7 in (1, 2, 3) else 0)
            for j in range(cap):
                g[(bx + i, top - 2 + j)] = SNOW if j < cap - 1 else CREAM
            if (i * 3 + k) % 7 == 2:
                g[(bx + i, top - 2 + cap)] = SNOW
    svg.add(grid_paths(g))


def far_trees(svg, w, base, seed, color):
    rnd = random.Random(seed)
    g = {}
    x = -4
    while x < w + 8:
        h = rnd.choice([10, 14, 18, 12])
        for j in range(h):
            half = j // 2
            for i in range(-half, half + 1):
                g[(x + i, base - h + j)] = color
        x += rnd.choice([7, 9, 11, 13])
    for xx in range(w):
        for j in range(base, base + 30):
            g[(xx, j)] = color
    svg.add(grid_paths({k: v for k, v in g.items() if 0 <= k[0] < w}))


def garland(svg, w, seed):
    """Pine garland along the top with blinking lights."""
    rnd = random.Random(seed)
    g = {}
    pts = []
    for x in range(w):
        sag = int(5 + 4 * abs(((x % 70) - 35) / 35.0) * -1 + 4)
        y0 = max(0, 7 - sag)
        for y in range(0, 4 + (7 - y0)):
            r = rnd.random()
            g[(x, y)] = PINE_DK if r < 0.45 else (PINE if r < 0.85 else PINE_LT)
        if x % 70 in (17, 52):
            pts.append((x, 4 + (7 - y0)))
    for x in range(0, w, 3):
        for y in range(0, 12):
            if (x, y) in g and (x, y + 1) not in g and rnd.random() < 0.5:
                g[(x, y + 1)] = PINE_DK
    svg.add(grid_paths(g))
    # lights
    cols = [RED, CARAMEL, SNOW, RED_LT]
    for k, x in enumerate(range(9, w, 23)):
        y = 6 + (k % 3)
        cls = f'l{k % 3}'
        svg.rect(x, y, 2, 1, CHOC_DK)
        svg.rect(x, y + 1, 2, 2, cols[k % len(cols)], f' class="{cls}"')
    svg.css.append('.l0{animation:blink 1.6s steps(1) infinite}'
                   '.l1{animation:blink 1.6s steps(1) .55s infinite}'
                   '.l2{animation:blink 2.3s steps(1) 1.1s infinite}')
    # baubles
    for i, (x, y) in enumerate(pts):
        c, cd = (RED, RED_DK) if i % 2 == 0 else (CARAMEL, CARAMEL_DK)
        svg.rect(x, y, 1, 3, CHOC_DK)
        svg.add(grid_paths(sprite(['.ooo.', 'occco', 'ocwco', 'occdo', '.ooo.'],
                                  dict(o=CHOC_DK, c=c, d=cd, w=SNOW), x - 2, y + 3)))


def stars(svg, w, top, h, seed, n=14):
    rnd = random.Random(seed)
    for k in range(n):
        x, y = rnd.randrange(w), top + rnd.randrange(h)
        svg.rect(x, y, 1, 1, SNOW, f' class="t{k % 3}"')
    svg.css.append('.t0{animation:blink 2.9s steps(1) infinite}'
                   '.t1{animation:blink 3.7s steps(1) 1s infinite}'
                   '.t2{animation:blink 4.4s steps(1) 2s infinite}')


def steam(svg, x, y):
    a = sprite(['.s...s', 's...s.', '.s...s', '..s.s.', '.s...s'], dict(s=SNOW))
    b = sprite(['..s.s.', '...s.s', '..s.s.', '.s...s', '..s.s.'], dict(s=SNOW))
    svg.add(f'<g transform="translate({x} {y}) scale(2)"><g class="st0">{grid_paths(a)}</g>'
            f'<g class="st1">{grid_paths(b)}</g></g>')
    svg.css.append('.st0{animation:blink 1.4s steps(1) infinite}'
                   '.st1{animation:blink 1.4s steps(1) .7s infinite}')


def cycle_delay(k, n, t):
    """Negative delay so that item k is 'on' during [k*t, (k+1)*t) of an n*t loop."""
    return -((n - k) % n) * t


def clouds(svg, w, top, seed, n, cls, dur, body, light):
    """Pixel clouds drifting left, seamlessly looped over width w."""
    rnd = random.Random(seed)
    pts = set()
    for _ in range(n):
        cx, cy = rnd.randrange(w), top + rnd.randrange(14)
        for _ in range(rnd.randint(3, 5)):
            ox, oy, r = cx + rnd.randint(-12, 12), cy + rnd.randint(-2, 2), rnd.randint(4, 8)
            for y in range(oy - r, oy + 1):
                for x in range(ox - r, ox + r + 1):
                    if (x - ox) ** 2 + (y - oy) ** 2 <= r * r:
                        pts.add((x % w, y))
    g = {}
    for (x, y) in pts:
        c = light if (x, y - 1) not in pts else body
        g[(x, y)] = c
        g[(x + w, y)] = c
    svg.css.append(f'.{cls}{{animation:drift {dur}s steps({w}) infinite}}')
    svg.add(f'<g class="{cls}">{grid_paths(g)}</g>')


def shooting_star(svg, x, y):
    d = ''.join(f'M{x + i} {y - i // 2}h1v1h-1z' for i in range(0, 12))
    svg.css.append('@keyframes shoot{0%,62%{opacity:0;transform:translate(0,0)}'
                   '63%{opacity:1;transform:translate(0,0)}'
                   '70%{opacity:1;transform:translate(-110px,55px)}'
                   '71%,100%{opacity:0;transform:translate(-110px,55px)}}'
                   '.shoot{animation:shoot 9s linear infinite}')
    svg.add(f'<g class="shoot"><path fill="{SNOW}" d="{d}"/>'
            f'<path fill="{CARAMEL}" d="M{x - 1} {y}h2v2h-2z"/></g>')


# ───────────────────────────── relay sprites ────────────────────────

ICONS.update({
    'antenna': [
        '............',
        '.o..oooo..o.',
        'o..o....o..o',
        'o.o..oo..o.o',
        'o.o.oyyo.o.o',
        'o..o.oo.o..o',
        '.o...oo...o.',
        '.....oo.....',
        '....oyyo....',
        '....oyyo....',
        '...oyyyyo...',
        '...oooooo...'],
    'folder': [
        '............',
        '.oooo.......',
        'oyyyyo......',
        'oyyyyoooooo.',
        'oyyyyyyyyyyo',
        'oooooooooooo',
        'oyyyyyyyyyyo',
        'oyyyyyyyyyyo',
        'oyyyyyyyyyyo',
        'oddddddddddo',
        'oooooooooooo',
        '............'],
    'play': [
        '............',
        '.oo.........',
        '.oroo.......',
        '.orrroo.....',
        '.orrrrroo...',
        '.orrrrrrro..',
        '.orrrrrrro..',
        '.orrrrroo...',
        '.orrroo.....',
        '.oroo.......',
        '.oo.........',
        '............'],
    'swap': [
        '.......o....',
        '.......oo...',
        '.oooooooyo..',
        '.oyyyyyyyyo.',
        '.oooooooyo..',
        '.......oo...',
        '...o...o....',
        '..oo........',
        '.oroooooooo.',
        'orrrrrrrrro.',
        '.oroooooooo.',
        '..oo........',
        '...o........'],
    'robot': [
        '.....o......',
        '....oyo.....',
        '..oooooooo..',
        '.owwwwwwwwo.',
        '.owoowwoowo.',
        '.owoowwoowo.',
        '.owwwwwwwwo.',
        '.owwrrrrwwo.',
        '.owwwwwwwwo.',
        '..oooooooo..',
        '.o.o....o.o.',
        '............'],
    'palette': [
        '...oooooo...',
        '..owwwwwwo..',
        '.owrwwwywwo.',
        'owwwwwwwwwwo',
        'owmwwwwwowwo',
        'owwwwwwo.oo.',
        'owwwwwwo....',
        'owywwwwwoo..',
        '.owwwrwwwwo.',
        '..owwwwwwo..',
        '...oooooo...',
        '............'],
    'grid': [
        '............',
        'oooooooooooo',
        'oyyyyoowwwwo',
        'oyyyyoowwwwo',
        'oyyyyoowwwwo',
        'oyyyyooooooo',
        'oyyyyoowwwwo',
        'oyyyyoowwwwo',
        'oyyyyoowwwwo',
        'oooooooooooo',
        '............',
        '............'],
    'download': [
        '.....oo.....',
        '....oyyo....',
        '....oyyo....',
        '....oyyo....',
        '..ooyyyyoo..',
        '...oyyyyo...',
        '....oyyo....',
        '.....oo.....',
        'o..........o',
        'o..........o',
        'oooooooooooo',
        '............'],
    'cloud': [
        '............',
        '............',
        '....oooo....',
        '...owwwwo...',
        '.ooowwwwoo..',
        'owwwwwwwwwo.',
        'owwwwwwwwwwo',
        'owwwwwwwwwwo',
        '.oooooooooo.',
        '............',
        '............',
        '............'],
    'book': [
        '............',
        '.oooo..oooo.',
        'owwwwoowwwwo',
        'owmmwoowmmwo',
        'owwwwoowwwwo',
        'owmmwoowmmwo',
        'owwwwoowwwwo',
        'owmmwoowmmwo',
        'owwwwoowwwwo',
        'oooooooooooo',
        '....oooo....',
        '............'],
})

MONITOR = [
    'oooooooooooooooo',
    'obbbbbbbbbbbbbbo',
    'obgggbbbbbbbbbbo',
    'obbbbbbbbbbbbbbo',
    'obggggggbbbbbbbo',
    'obbbbbbbbbbbbbbo',
    'obgggbgggbbbbbbo',
    'obbbbbbbbbbbbbbo',
    'oooooooooooooooo',
    '......occo......',
    '......occo......',
    '...oooooooooo...',
    '...occccccccoo..',
    '...oooooooooo...',
]

# ───────────────────────────── scene helpers ────────────────────────

TEAL_SKY = ['#7b9fa1', '#7fa3a5', '#83a7a9', '#88abad', '#8eb0b0', '#94b4b3']


def teal_sky(svg, w, h):
    pid = svg.uid('t')
    band = max(1, h // len(TEAL_SKY))
    y = 0
    for i, c in enumerate(TEAL_SKY):
        hh = band if i < len(TEAL_SKY) - 1 else h - y
        svg.rect(0, y, w, hh, c)
        if i < len(TEAL_SKY) - 1:
            nxt = TEAL_SKY[i + 1]
            svg.defs.append(
                f'<pattern id="{pid}{i}" width="2" height="2" patternUnits="userSpaceOnUse">'
                f'<rect width="1" height="1" fill="{nxt}"/><rect x="1" y="1" width="1" height="1" fill="{nxt}"/></pattern>')
            svg.rect(0, y + hh - 2, w, 2, f'url(#{pid}{i})')
        y += hh


def rays(svg, h):
    """Diagonal light rays that slowly breathe."""
    svg.css.append('@keyframes breathe{0%,100%{opacity:.55}50%{opacity:.25}}'
                   '.ry{animation:breathe 6s ease-in-out infinite}')
    for x0, width, c, delay in [(150, 16, TEAL_LT, 0), (178, 4, RAY, 1.5),
                                (236, 26, TEAL_LT, 3), (272, 3, RAY, 4.5)]:
        d = f'M{x0} 0h{width}L{x0 + width - h} {h}h-{width}z'
        svg.add(f'<path class="ry" style="animation-delay:{delay}s" fill="{c}" d="{d}"/>')


def cloud_sea(svg, w, base, seed, cls, dur, colors):
    """A bank of puffy clouds (Laki-man3 style), drifting and looped over w."""
    rnd = random.Random(seed)
    top, mid, low = colors
    g = {}
    for _ in range(26):
        cx, r = rnd.randrange(w), rnd.randint(7, 13)
        cy = base - rnd.randint(0, 8)
        for y in range(cy - r, base + 30):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r or y >= base:
                    rel = (y - (cy - r)) / (2 * r)
                    c = top if rel < 0.35 else (mid if rel < 0.7 else low)
                    k = (x % w, y)
                    if k not in g or g[k] == low or (g[k] == mid and c == top):
                        g[k] = c
    full = {}
    for (x, y), c in g.items():
        full[(x, y)] = c
        full[(x + w, y)] = c
    svg.css.append(f'.{cls}{{animation:drift {dur}s steps({w}) infinite}}')
    svg.add(f'<g class="{cls}">{grid_paths(full)}</g>')


def border(svg, w, h, c=CHOC_DK):
    svg.add(f'<path fill="{c}" d="M0 0h{w}v1h-{w}zM0 {h - 1}h{w}v1h-{w}zM0 0h1v{h}h-1zM{w - 1} 0h1v{h}h-1z"/>')


def window(svg, x, y, w, h, title, bar=TEAL_DKK):
    rrect(svg, x, y, w, h, CHOC_DK)
    rrect(svg, x + 1, y + 1, w - 2, h - 2, PAPER, 1)
    svg.rect(x + 1, y + 1, w - 2, 12, bar)
    svg.rect(x + 1, y + 2, w - 2, 1, TEAL if bar == TEAL_DKK else '#a8674a')
    svg.rect(x + 1, y + 13, w - 2, 1, CHOC_DK)
    svg.stext(x + 6, y + 4, title, SNOW, CHOC_DK)
    for i, c in enumerate([CARAMEL, SALMON, SNOW]):
        bx = x + w - 30 + i * 8
        svg.rect(bx, y + 4, 6, 6, CHOC_DK)
        svg.rect(bx + 1, y + 5, 4, 4, c)
    svg.rect(x + 3, y + h - 3, w - 6, 1, CREAM)


def portrait(path, size, box):
    im = Image.open(os.path.join(HERE, path)).convert('RGB').crop(box)
    im = ImageEnhance.Contrast(im).enhance(1.1)
    im = im.resize((size, size), Image.LANCZOS)
    q = im.quantize(16, method=Image.MEDIANCUT)
    pal = q.getpalette()
    px = q.load()
    return {(x, y): '#%02x%02x%02x' % tuple(pal[px[x, y] * 3:px[x, y] * 3 + 3])
            for y in range(size) for x in range(size)}


def bolt_tile(svg, x, y, s=2):
    """The Relay icon as a pixel tile: rounded teal square with a bolt."""
    n = 20
    g = {}
    for j in range(n):
        for i in range(n):
            corner = (i in (0, n - 1) and j in (0, 1, n - 2, n - 1)) or (j in (0, n - 1) and i in (1, n - 2))
            if corner:
                continue
            edge = i in (0, n - 1) or j in (0, n - 1) or (i in (1, n - 2) and j in (1, n - 2))
            g[(i, j)] = CHOC_DK if edge else (TEAL_DK if j > 13 else TEAL_DKK)
    bolt = ['.....oo.',
            '....oyo.',
            '...oyyo.',
            '..oyyo..',
            '.oyyyooo',
            'oyyyyyyo',
            'ooooyyo.',
            '...oyyo.',
            '..oyyo..',
            '..oyo...',
            '..oo....']
    for j, row in enumerate(bolt):
        for i, ch in enumerate(row):
            if ch == 'y':
                g[(i + 5, j + 4)] = SNOW
            elif ch == 'o':
                g[(i + 5, j + 4)] = MAROON
    svg.add(f'<g transform="translate({x} {y}) scale({s})">{grid_paths(g)}</g>')
    # flickering caramel spark on the bolt
    spark = {(i + 5, j + 4): CARAMEL for j, row in enumerate(bolt) for i, ch in enumerate(row) if ch == 'y'}
    svg.css.append('@keyframes zap{0%,86%,92%,100%{opacity:0}88%,90%,94%,96%{opacity:1}}'
                   '.zp{animation:zap 3.5s steps(1) infinite}')
    svg.add(f'<g class="zp" transform="translate({x} {y}) scale({s})">{grid_paths(spark)}</g>')


# ───────────────────────────── blocks ───────────────────────────────

def hero():
    H = 168
    svg = Svg(W, H, f'{TITLE} — {TAGLINE}')
    teal_sky(svg, W, H)
    rays(svg, H)
    stars(svg, W, 4, 40, 5, 10)
    clouds(svg, W, 12, 41, 3, 'ca', 170, TEAL_LT, RAY)
    cloud_sea(svg, W, 132, 7, 'cs1', 240, (STONE, '#c9b8aa', '#bba99b'))
    cloud_sea(svg, W, 140, 9, 'cs2', 140, (SNOW, PAPER, CREAM))
    snow(svg, W, H, 3, 40, 12)
    cols = [2, 2, 2, 1, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1, 2, 2, 2]
    ground(svg, W, 156, H, cols)
    # two terminals on their pillars, relaying packets
    put(svg, sprite(MONITOR, dict(o=CHOC_DK, b=CHOC, g=CARAMEL, c=CARAMEL)), 2, 104, 2)
    put(svg, sprite(MONITOR, dict(o=MAROON, b=TEAL_DKK, g=PEACH, c=SALMON)), W - 34, 104, 2)
    x0, x1 = 38, W - 38
    svg.add(f'<path fill="{SNOW}" opacity=".5" d="' + ''.join(
        f'M{x} 117h2v1h-2z' for x in range(x0, x1, 6)) + '"/>')
    dist = x1 - x0 - 6
    svg.css.append(
        f'@keyframes req{{0%{{transform:translateX(0);opacity:1}}45%{{transform:translateX({dist}px);opacity:1}}'
        f'46%,100%{{transform:translateX({dist}px);opacity:0}}}}'
        f'@keyframes res{{0%,50%{{transform:translateX(0);opacity:0}}51%{{opacity:1;transform:translateX(0)}}'
        f'96%{{transform:translateX(-{dist}px);opacity:1}}97%,100%{{opacity:0;transform:translateX(-{dist}px)}}}}'
        f'.rq{{animation:req 4s steps({dist // 2}) infinite}}.rs{{animation:res 4s steps({dist // 2}) infinite}}')
    for k in range(3):
        svg.add(f'<g class="rq" style="animation-delay:{k * 0.25:.2f}s">')
        framed(svg, x0, 114, 6, 6, CARAMEL, CHOC_DK, 0)
        svg.add('</g>')
        svg.add(f'<g class="rs" style="animation-delay:{k * 0.25:.2f}s">')
        framed(svg, x1 - 6, 114, 6, 6, SALMON, MAROON, 0)
        svg.add('</g>')
    # speech bubbles: GET on the left, 200 OK on the right
    svg.css.append('@keyframes b1{0%,44%{opacity:1}45%,100%{opacity:0}}'
                   '@keyframes b2{0%,50%{opacity:0}51%,95%{opacity:1}96%,100%{opacity:0}}'
                   '.b1{animation:b1 4s steps(1) infinite}.b2{animation:b2 4s steps(1) infinite}')
    svg.add('<g class="b1">')
    framed(svg, 6, 88, 30, 13, SNOW, CHOC_DK, 1)
    svg.text(9, 91, 'GET', RED_DK)
    svg.add('</g><g class="b2">')
    framed(svg, W - 62, 88, 56, 13, SNOW, MAROON, 1)
    svg.text(W - 59, 91, '200 OK', TEAL_DKK)
    svg.add('</g>')
    # title with the icon
    s = 5
    tt = tw(TITLE, s)
    total = 40 + 12 + tt
    tx = (W - total) // 2 + 52
    ty = 20
    bolt_tile(svg, tx - 52, ty)
    lo = svg.uid('c')
    svg.defs.append(f'<clipPath id="{lo}"><rect x="0" y="{ty + 20}" width="{W}" height="20"/></clipPath>'
                    f'<clipPath id="{lo}b"><rect x="0" y="{ty + 28}" width="{W}" height="14"/></clipPath>')
    svg.css.append('@keyframes wave{0%,24%,100%{transform:translateY(0)}8%,16%{transform:translateY(-3px)}}'
                   '.wv{animation:wave 3.2s steps(1) infinite}')
    for i, ch in enumerate(TITLE):
        x = tx + i * 8 * s
        svg.add(f'<g class="wv" style="animation-delay:{i * 0.14:.2f}s">')
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, -1), (-1, 1), (1, 1),
                       (2, 2), (3, 3), (2, 3), (3, 2), (1, 2), (2, 1), (0, 2), (2, 0)]:
            svg.text(x + dx, ty + dy, ch, MAROON, s)
        svg.text(x, ty, ch, SNOW, s)
        svg.add(f'<g clip-path="url(#{lo})">')
        svg.text(x, ty, ch, PEACH, s)
        svg.add(f'</g><g clip-path="url(#{lo}b)">')
        svg.text(x, ty, ch, CARAMEL, s)
        svg.add('</g></g>')
    # plate
    pw = tw(TAGLINE) + 26
    px = (W - pw) // 2
    py = 70
    rrect(svg, px + 2, py + 2, pw, 18, MAROON)
    framed(svg, px, py, pw, 18, BRICK, MAROON)
    svg.rect(px + 2, py + 2, pw - 4, 1, SALMON)
    svg.rect(px + 2, py + 15, pw - 4, 1, RED_DK)
    svg.stext(px + 8, py + 6, TAGLINE, SNOW, MAROON)
    svg.rect(px + 10 + tw(TAGLINE), py + 5, 6, 8, SNOW, ' class="cur"')
    svg.css.append('.cur{animation:blink 1.1s steps(1) infinite}')
    # version tag
    vw = tw(VERSION) + 8
    framed(svg, W - vw - 6, 5, vw, 13, CARAMEL, CHOC_DK, 1)
    svg.text(W - vw - 2, 8, VERSION, CHOC_DK)
    border(svg, W, H, MAROON)
    svg.save('hero.svg')


def player(name, title, avatar, handle, real, lines, bar, tag, box):
    w, h = 206, 92
    svg = Svg(w, h, f'{title}: {handle} ({real}), ' + ' '.join(lines))
    window(svg, 0, 0, w, h, title, bar)
    ps = 60
    px, py = 8, 22
    svg.rect(px - 2, py - 2, ps + 4, ps + 4, CHOC_DK)
    svg.rect(px - 1, py - 1, ps + 2, ps + 2, CARAMEL if bar != TEAL_DKK else SALMON)
    svg.add(grid_paths({(px + x, py + y): c for (x, y), c in portrait(avatar, ps, box).items()}))
    tx = px + ps + 10
    hw = tw(handle) + 8
    framed(svg, tx - 2, py - 1, hw, 13, tag, CHOC_DK, 1)
    svg.stext(tx + 2, py + 2, handle, SNOW, CHOC_DK)
    svg.text(tx, py + 18, real, CHOC_DK)
    for i, line in enumerate(lines):
        svg.text(tx, py + 32 + i * 10, line, MILK if bar != TEAL_DKK else TEAL_DKK)
    svg.css.append('.rd{animation:blink 1.2s steps(1) infinite}')
    svg.add('<g class="rd">')
    svg.text(w - 8 - tw(READY), h - 14, READY, tag)
    svg.add('</g>')
    svg.save(name)


def download():
    H = 14 + 10 + len(DOWNLOAD_TEXT) * 12 + 4
    svg = Svg(W, H, 'Download. ' + ' '.join(DOWNLOAD_TEXT))
    window(svg, 0, 0, W, H, T_DOWNLOAD)
    for i, line in enumerate(DOWNLOAD_TEXT):
        svg.text(12, 23 + i * 12, line, CHOC_DK)
    svg.css.append('.ar{animation:bob .9s steps(1) infinite}')
    svg.add('<g class="ar">')
    svg.text(12 + tw(DOWNLOAD_TEXT[-1]) + 8, 23 + (len(DOWNLOAD_TEXT) - 1) * 12, '↓', RED)
    svg.add('</g>')
    svg.save('download.svg')


def button(name, icon, label, aria):
    w = 12 + 16 + tw(label) + 12
    h = 26
    svg = Svg(w, h, aria)
    rrect(svg, 2, 2, w - 2, h - 2, CHOC_DK)
    framed(svg, 0, 0, w - 2, h - 2, CREAM, CHOC_DK)
    svg.rect(2, 2, w - 6, 1, SNOW)
    svg.rect(2, h - 5, w - 6, 1, SAND)
    svg.css.append('.ic{animation:bob 1.2s steps(1) infinite}')
    svg.add('<g class="ic">')
    put(svg, sprite(ICONS[icon], dict(ICON_COLORS, y=TEAL_DK, m=TEAL)), 10, 5)
    svg.add('</g>')
    svg.stext(28, 8, label, CHOC_DK, SAND)
    svg.save(name)


def features():
    blocks = [(icon, title, wrap(text, 44)) for icon, title, text in FEATURES]
    row = lambda t: max(28, 14 + 10 * len(t)) + 8
    H = 20 + sum(row(t) for *_, t in blocks) - 2
    svg = Svg(W, H, 'Features: ' + '; '.join(f'{a} — {b}' for _, a, b in FEATURES))
    window(svg, 0, 0, W, H, T_FEATURES)
    n, T = len(blocks), 0.9
    svg.css.append(f'@keyframes hop{{0%{{transform:translateY(-3px)}}{100 * 0.3 / (n * T):.2f}%,100%'
                   f'{{transform:translateY(0)}}}}.hp{{animation:hop {n * T:.2f}s steps(1) infinite}}')
    y = 20
    for k, (icon, title, lines) in enumerate(blocks):
        frame = CREAM if k % 2 == 0 else '#dfe8e3'
        framed(svg, 10, y + 1, 24, 24, frame, CHOC_DK)
        svg.rect(11, y + 2, 22, 1, SNOW)
        svg.rect(11, y + 23, 22, 1, SAND if k % 2 == 0 else TEAL_LT)
        svg.add(f'<g class="hp" style="animation-delay:{cycle_delay(k, n, T):.2f}s">')
        put(svg, sprite(ICONS[icon], ICON_COLORS), 16, y + 7)
        svg.add('</g>')
        tx = 44
        svg.text(tx, y + 3, title, RED_DK if k % 2 == 0 else TEAL_DKK)
        for i, line in enumerate(lines):
            svg.text(tx, y + 16 + i * 10, line, CHOC_DK)
        y += row(lines)
        if k < n - 1:
            svg.add(f'<path fill="{SAND}" d="' + ''.join(
                f'M{xx} {y - 5}h2v1h-2z' for xx in range(10, W - 10, 4)) + '"/>')
    svg.save('features.svg')


def supports():
    lx, cx1 = 10, W - 8
    cx0 = lx + max(tw(l) for l, _, _ in SUPPORTS) + 10
    rows = []
    for label, color, items in SUPPORTS:
        lines, cur, x = [], [], cx0
        for it in items:
            cw = tw(it) + 10
            if x + cw > cx1 and cur:
                lines.append(cur)
                cur, x = [], cx0
            cur.append((x, it))
            x += cw + 4
        lines.append(cur)
        rows.append((label, color, lines))
    H = 22 + sum(len(l) * 18 + 2 for *_, l in rows) + 4
    svg = Svg(W, H, 'Supports: ' + '; '.join(f'{a}: {", ".join(c)}' for a, _, c in SUPPORTS))
    window(svg, 0, 0, W, H, T_SUPPORTS)
    pos = {}
    y = 22
    for label, color, lines in rows:
        svg.text(lx, y + 4, label, color)
        for line in lines:
            for x, it in line:
                cw = tw(it) + 10
                focus = it in SUPPORTS_FOCUS
                fill = '#f5d6a6' if focus else '#f1e4cf'
                rrect(svg, x, y, cw, 15, CHOC_DK, 1)
                svg.rect(x + 1, y + 1, cw - 2, 13, fill)
                svg.rect(x + 1, y + 1, 2, 13, color)
                svg.rect(x + 3, y + 13, cw - 4, 1, CARAMEL if focus else SAND)
                svg.text(x + 6, y + 4, it, CHOC_DK)
                if focus:
                    pos[it] = (x, y, cw)
            y += 18
        y += 2
    order = [f for f in SUPPORTS_FOCUS if f in pos]
    n, T = len(order), 1.3
    svg.css.append(f'@keyframes sel{{0%{{opacity:1}}{100 / n:.2f}%,100%{{opacity:0}}}}'
                   f'.sel{{animation:sel {n * T:.2f}s steps(1) infinite}}')
    for k, it in enumerate(order):
        x, y, cw = pos[it]
        x0, y0, x1, y1 = x - 2, y - 2, x + cw + 1, y + 16
        d = ''.join(f'M{a} {b}h{c}v{e}h-{c}z' for a, b, c, e in [
            (x0, y0, 4, 1), (x0, y0, 1, 4), (x1 - 3, y0, 4, 1), (x1, y0, 1, 4),
            (x0, y1, 4, 1), (x0, y1 - 3, 1, 4), (x1 - 3, y1, 4, 1), (x1, y1 - 3, 1, 4)])
        svg.add(f'<path class="sel" style="animation-delay:{cycle_delay(k, n, T):.2f}s" fill="{BRICK}" d="{d}"/>')
    svg.save('supports.svg')


def section(name, title):
    H = 20
    svg = Svg(W, H, title.title())
    tw_ = tw(title) + 30
    rrect(svg, 0, 2, tw_, 16, MAROON)
    rrect(svg, 1, 3, tw_ - 2, 14, TEAL_DKK, 1)
    svg.rect(2, 4, tw_ - 4, 1, TEAL)
    put(svg, sprite(ICONS['bolt'], dict(o=MAROON, y=CARAMEL)), 5, 4)
    svg.stext(20, 6, title, SNOW, MAROON)
    # dotted trail with a running caramel spark
    x0 = tw_ + 6
    svg.add(f'<path fill="{SAND}" d="' + ''.join(f'M{x} 9h3v2h-3z' for x in range(x0, W - 2, 6)) + '"/>')
    dist = (W - 2 - x0) // 6 * 6
    svg.css.append(f'@keyframes run{{to{{transform:translateX({dist}px)}}}}'
                   f'.rn{{animation:run 3s steps({dist // 6}) infinite}}')
    svg.add(f'<path class="rn" fill="{CARAMEL}" d="M{x0} 9h3v2h-3z"/>')
    svg.save(name)


def footer():
    H = 58
    svg = Svg(W, H, CREDITS)
    teal_sky(svg, W, H)
    rays(svg, H)
    cloud_sea(svg, W, 30, 17, 'cs1', 200, (STONE, '#c9b8aa', '#bba99b'))
    cloud_sea(svg, W, 36, 19, 'cs2', 120, (SNOW, PAPER, CREAM))
    snow(svg, W, H, 8, 24, 8)
    cols = [1, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1]
    ground(svg, W, 50, H, cols)
    pw = tw(CREDITS) + 20
    px = (W - pw) // 2
    rrect(svg, px + 2, 10, pw, 16, MAROON)
    framed(svg, px, 8, pw, 16, PAPER, MAROON)
    heart = CREDITS.index('♥')
    svg.text(px + 10, 12, CREDITS[:heart], CHOC_DK)
    svg.css.append('@keyframes beat{0%,70%,100%{transform:scale(1)}80%{transform:scale(1.25)}}'
                   '.ht{transform-box:fill-box;transform-origin:center;animation:beat 1.4s steps(1) infinite}')
    svg.add('<g class="ht">')
    svg.text(px + 10 + heart * 8, 12, '♥', RED)
    svg.add('</g>')
    svg.text(px + 10 + (heart + 1) * 8, 12, CREDITS[heart + 1:], CHOC_DK)
    border(svg, W, H, MAROON)
    svg.save('footer.svg')


def build_all():
    hero()
    for p in PLAYERS:
        player(*p)
    download()
    for b in BUTTONS:
        button(*b)
    features()
    supports()
    for s_ in SECTIONS:
        section(*s_)
    footer()


if __name__ == '__main__':
    os.makedirs(ASSETS, exist_ok=True)
    for f in os.listdir(ASSETS):
        if f.endswith('.svg'):
            os.remove(os.path.join(ASSETS, f))
    build_all()
    globals().update(RU, SUFFIX='-ru')
    build_all()
