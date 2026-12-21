"""Detaillierte Symbole in Schichten: jede Schicht mit eigener Farbe, dazu Tuschelinien und Glanzstriche.
Alle Formen im 100er-Raster, eigene Entwürfe."""
from paint import *
import icons as IC

INK = '#0b0708'

PAL = {
    'gold': ('#fff2b8', '#e2b448', '#7a4e10'),
    'silver': ('#ffffff', '#c8d0da', '#5a6470'),
    'lead': ('#d8dce4', '#8a909c', '#3a3e48'),
    'bone': ('#fffaf0', '#e8dcc0', '#9a8a66'),
    'wax': ('#fffdf4', '#efe2c4', '#a8946a'),
    'leather': ('#d8a878', '#9a6236', '#4a2810'),
    'wood': ('#c89a64', '#8a5a2c', '#3e2410'),
    'glass': ('#ffffff', '#d8eef6', '#7aa0b4'),
    'flame_out': ('#ffd27a', '#f07a22', '#a82a0c'),
    'flame_in': ('#fff8c8', '#ffd04a', '#f08a1a'),
    'core': ('#ffffff', '#fffbe8', '#ffe39a'),
    'red': ('#ff9a8a', '#d0242a', '#5a0810'),
    'green': ('#c8f0a0', '#4aa040', '#14400e'),
    'violet': ('#e8c8ff', '#9a5ad8', '#3a1660'),
    'blue': ('#d0f0ff', '#4aa8e8', '#0e3a6a'),
    'ice': ('#ffffff', '#cfeefa', '#5aa0c8'),
    'dark': ('#5a5058', '#2a2228', '#0e0a0e'),
    'white': ('#ffffff', '#f4efe6', '#b8ae9e'),
}


def pal(key, tint):
    if key == 'main':
        return (mix(tint, '#ffffff', .88), mix(tint, '#ffffff', .5), mix(tint, '#000000', .2))
    if key == 'tint':
        return (mix(tint, '#ffffff', .55), tint, mix(tint, '#000000', .55))
    return PAL[key]


def S(d, w):
    return stroke_to_fill(svg(d), w)


def star4(x, y, r):
    return svg('M%f %f Q%f %f %f %f Q%f %f %f %f Q%f %f %f %f Q%f %f %f %f Z' % (
        x, y - r, x + r * .18, y - r * .18, x + r, y, x + r * .18, y + r * .18, x, y + r,
        x - r * .18, y + r * .18, x - r, y, x - r * .18, y - r * .18, x, y - r))


# ---------- Entwürfe: (Schichten, Tuschelinien, Glanzstriche) ----------

def a_bolt():
    main = svg('M62 2 L22 54 H44 L30 98 L84 38 H58 L74 2 Z')
    branch = svg('M44 54 L18 70 L30 66 L22 82 L40 62 Z')
    sparks = union(star4(84, 14, 9), star4(14, 30, 7), star4(80, 76, 6))
    det = ['M66 8 L34 50', 'M52 46 L40 84', 'M74 42 L46 76']
    hi = ['M60 8 L32 46']
    return [(branch, 'main'), (main, 'main'), (sparks, 'white')], det, hi


def a_flame():
    out = IC.flame()
    mid = svg('M50 24 C58 40 74 50 72 70 C70 86 60 94 50 94 C38 94 28 86 28 70 C28 58 36 50 40 42 C42 52 46 56 50 58 C48 46 46 34 50 24 Z')
    core = svg('M50 56 C56 64 62 70 62 78 C62 88 56 92 50 92 C44 92 38 88 38 80 C38 74 42 70 44 66 C46 72 48 74 50 74 C49 68 48 62 50 56 Z')
    embers = union(circle(80, 22, 3.5), circle(22, 30, 2.8), circle(86, 46, 2.4))
    det = ['M50 10 C46 24 44 34 46 44', 'M30 50 C26 58 24 66 26 74', 'M72 40 C76 50 78 58 76 66']
    return [(out, 'flame_out'), (mid, 'flame_in'), (core, 'core'), (embers, 'flame_in')], det, ['M36 40 C32 48 30 56 31 64']


def a_feather():
    vane = svg('M90 4 C60 4 30 26 20 66 L12 92 L28 82 C64 78 88 48 90 4 Z')
    notches = union(svg('M30 50 L44 44 L36 54 Z'), svg('M58 60 L68 48 L70 60 Z'), svg('M56 20 L66 18 L60 28 Z'))
    vane = op(vane, notches, '-')
    shaft = S('M8 96 L84 10', 3.6)
    det = []
    for i in range(2, 10):
        t = i / 11.0; x = 12 + 72 * t; y = 92 - 82 * t
        det.append('M%f %f L%f %f' % (x, y, x + 9 - t * 4, y + 6 - t * 2))
    return [(vane, 'main'), (shaft, 'bone')], det, ['M80 12 C66 14 46 28 34 52']


def a_snow():
    flake = IC.snow()
    gem = svg('M50 38 L60 44 V56 L50 62 L40 56 V44 Z')
    det = []
    for a in range(0, 360, 60):
        r = math.radians(a - 90)
        det.append('M%f %f L%f %f' % (50 + math.cos(r) * 14, 50 + math.sin(r) * 14, 50 + math.cos(r) * 40, 50 + math.sin(r) * 40))
    return [(flake, 'ice'), (gem, 'blue')], det, ['M46 42 L50 40']


def a_snake():
    body = stroke_to_fill(svg('M22 94 C4 80 12 54 38 54 C62 54 82 44 76 26 C72 14 56 12 48 20'), 15)
    head = svg('M34 8 C44 0 62 6 62 18 C62 30 46 34 36 28 C30 24 28 14 34 8 Z')
    tongue = S('M34 20 L22 22 M22 22 L16 18 M22 22 L16 26', 2.4)
    eye = circle(50, 14, 3.4)
    det = []
    pts = [(20, 88), (14, 76), (18, 64), (30, 56), (44, 54), (58, 52), (70, 46), (78, 36), (76, 26)]
    for x, y in pts:
        det.append('M%f %f L%f %f L%f %f' % (x - 4, y - 3, x, y + 1, x + 4, y - 3))
    return [(tongue, 'red'), (body, 'main'), (head, 'main'), (eye, 'gold')], det, ['M30 58 C44 58 62 52 70 42', 'M40 10 C46 6 54 6 58 12']


def a_eye():
    out = svg('M2 50 C24 16 76 16 98 50 C76 84 24 84 2 50 Z')
    white = svg('M12 50 C30 26 70 26 88 50 C70 74 30 74 12 50 Z')
    iris = circle(50, 50, 19)
    pupil = svg('M50 36 C55 44 55 56 50 64 C45 56 45 44 50 36 Z')
    lashes = union(*[S('M%f %f L%f %f' % (50 + 44 * math.cos(a), 50 - 30 * math.sin(a) - 2, 50 + 54 * math.cos(a), 50 - 40 * math.sin(a) - 4), 4) for a in [math.radians(d) for d in (35, 60, 90, 120, 145)]])
    det = ['M10 50 C30 22 70 22 90 50', 'M38 36 L42 40', 'M62 36 L58 40', 'M36 58 L41 56', 'M64 58 L59 56']
    return [(lashes, 'dark'), (out, 'dark'), (white, 'white'), (iris, 'main'), (pupil, 'dark')], det, ['M42 40 C44 37 47 36 50 36']


def a_coin():
    back1 = circle(30, 38, 24); back2 = circle(72, 34, 22)
    front = circle(50, 62, 32)
    rim = op(circle(50, 62, 32), circle(50, 62, 26), '-')
    bell = icon_at_path(IC.bell(), 50, 62, 30)
    det = ['M30 18 V24', 'M72 16 V22']
    return [(back1, 'gold'), (back2, 'gold'), (front, 'gold'), (rim, 'gold'), (bell, 'dark')], det, ['M28 56 C30 46 38 38 48 36']


def icon_at_path(p, x, y, size):
    return tr(p, x - size / 2, y - size / 2, size / 100.0)


def a_bell():
    body = svg('M50 12 C30 12 22 28 22 46 V62 L8 80 H92 L78 62 V46 C78 28 70 12 50 12 Z')
    loop = S('M42 12 C42 0 58 0 58 12', 7)
    clap = circle(50, 88, 9)
    band = op(body, union(rect(0, 0, 100, 60), rect(0, 70, 100, 40)), '-')
    det = ['M24 52 H76', 'M22 58 H78', 'M30 30 C34 22 40 18 46 17']
    return [(loop, 'gold'), (clap, 'gold'), (body, 'main'), (band, 'gold')], det, ['M32 22 C28 30 27 42 27 56']


def a_watch():
    case = circle(50, 58, 38); crown = union(rect(43, 6, 14, 10), S('M38 8 H62', 6)); bow = op(circle(50, 16, 10), circle(50, 16, 5), '-')
    face = circle(50, 58, 29)
    hands = union(S('M50 58 V36', 4.5), S('M50 58 L66 66', 4.5), circle(50, 58, 4))
    det = []
    for i in range(12):
        a = math.radians(i * 30)
        r0 = 22 if i % 3 else 19
        det.append('M%f %f L%f %f' % (50 + math.cos(a) * r0, 58 + math.sin(a) * r0, 50 + math.cos(a) * 26, 58 + math.sin(a) * 26))
    return [(bow, 'gold'), (crown, 'gold'), (case, 'gold'), (face, 'white'), (hands, 'dark')], det, ['M24 44 C28 34 36 26 46 23']


def a_cracked_watch():
    layers, det, hi = a_watch()
    det = det + ['M60 34 L54 48 L62 56 L56 74', 'M54 48 L44 50']
    return layers, det, hi


def a_potion(liquid='red'):
    flask = svg('M40 18 H60 V34 C76 40 86 52 86 66 C86 86 70 98 50 98 C30 98 14 86 14 66 C14 52 24 40 40 34 Z')
    liq = op(flask, rect(0, 0, 100, 60), '-')
    cork = rect(38, 4, 24, 16)
    bubbles = union(circle(40, 76, 4), circle(58, 70, 3), circle(50, 86, 2.5))
    det = ['M38 20 H62', 'M16 62 C34 58 66 58 84 62']
    return [(flask, 'glass'), (liq, liquid), (bubbles, 'white'), (cork, 'wood')], det, ['M26 58 C22 66 22 76 28 84', 'M44 22 V32']


def a_rankup():
    ch = lambda y: svg('M14 %f L50 %f L86 %f V%f L50 %f L14 %f Z' % (y + 22, y, y + 22, y + 36, y + 14, y + 36))
    c1, c2, c3 = ch(56), ch(30), ch(4)
    det = ['M20 84 L50 66 L80 84', 'M20 58 L50 40 L80 58']
    return [(c1, 'gold'), (c2, 'main'), (c3, 'white')], det, ['M18 30 L50 10']


def a_bag():
    body = svg('M30 30 C14 44 8 66 14 82 C20 96 80 96 86 82 C92 66 86 44 70 30 Z')
    neck = svg('M34 18 C40 26 60 26 66 18 L72 30 C60 36 40 36 28 30 Z')
    tie = S('M34 30 C40 36 60 36 66 30 M50 34 C44 44 40 48 34 50 M50 34 C56 44 62 46 68 48', 3.6)
    coin = circle(76, 22, 9)
    det = ['M22 60 C34 56 66 56 78 60', 'M30 44 C26 56 24 68 26 80', 'M70 44 C74 56 76 68 74 80']
    return [(coin, 'gold'), (body, 'leather'), (neck, 'leather'), (tie, 'gold')], det, ['M24 66 C22 74 24 82 30 86']


def a_candle():
    dish = svg('M8 84 H92 C92 92 80 96 50 96 C20 96 8 92 8 84 Z')
    handle = op(circle(86, 80, 10), circle(86, 80, 5), '-')
    wax = svg('M34 40 H66 V84 H34 Z M34 40 C34 48 38 52 40 50 C42 48 42 44 44 44 V40 Z')
    drip = svg('M56 40 C56 50 60 56 62 54 C64 52 62 46 64 42 Z')
    fl = svg('M50 4 C58 14 62 22 62 28 C62 36 56 40 50 40 C44 40 38 36 38 28 C38 22 44 14 50 4 Z')
    core = svg('M50 18 C54 24 56 28 56 31 C56 35 53 37 50 37 C47 37 44 35 44 31 C44 28 46 24 50 18 Z')
    det = ['M50 40 V44', 'M38 52 V78']
    return [(handle, 'gold'), (dish, 'gold'), (wax, 'wax'), (drip, 'wax'), (fl, 'flame_out'), (core, 'core')], det, ['M38 50 V80']


def a_escutcheon():
    plate = svg('M50 4 C66 4 82 10 86 22 C90 40 84 70 50 96 C16 70 10 40 14 22 C18 10 34 4 50 4 Z')
    hole = union(circle(50, 40, 11), svg('M43 46 H57 L62 74 H38 Z'))
    rivets = union(circle(28, 20, 3.5), circle(72, 20, 3.5), circle(50, 86, 3.5))
    det = ['M20 26 C24 16 36 12 50 12 C64 12 76 16 80 26', 'M22 40 C26 60 36 74 50 86']
    return [(plate, 'main'), (hole, 'dark'), (rivets, 'gold')], det, ['M24 24 C22 34 24 46 28 56']


def a_crown():
    body = svg('M8 80 L12 28 L32 52 L50 10 L68 52 L88 28 L92 80 Z')
    band = rect(8, 70, 84, 18)
    gems = union(circle(12, 26, 6), circle(50, 10, 7), circle(88, 26, 6))
    jewels = union(diamond(50, 79, 6), circle(28, 79, 4), circle(72, 79, 4))
    det = ['M10 72 H90', 'M32 52 L34 70', 'M68 52 L66 70']
    return [(body, 'gold'), (band, 'gold'), (gems, 'red'), (jewels, 'red')], det, ['M16 34 L18 66', 'M46 22 L40 50']


def a_tower():
    body = svg('M28 98 V44 H72 V98 Z')
    roof = svg('M22 46 L50 2 L78 46 Z')
    clock = circle(50, 58, 11)
    win = svg('M43 96 V82 C43 74 57 74 57 82 V96 Z')
    det = ['M28 70 H72', 'M28 84 H43', 'M57 84 H72', 'M38 44 V70', 'M62 44 V70', 'M50 58 V51', 'M50 58 L55 61', 'M36 30 L50 8 L64 30']
    return [(roof, 'red'), (body, 'main'), (clock, 'white'), (win, 'dark')], det, ['M32 48 V90']


def a_glove():
    g = IC.glove()
    cuff = rect(28, 82, 40, 14)
    det = ['M42 36 V54', 'M52 36 V54', 'M62 38 V56', 'M30 62 C40 66 58 66 70 62', 'M24 40 L32 50']
    return [(g, 'leather'), (cuff, 'leather')], det + ['M30 86 H66', 'M30 92 H66'], ['M38 14 V30']


def a_heart():
    h = IC.heart()
    plates = ['M50 20 V90', 'M14 36 C30 44 70 44 86 36', 'M22 60 C36 66 64 66 78 60']
    riv = union(*[circle(x, y, 2.8) for x, y in ((34, 40), (66, 40), (40, 64), (60, 64), (50, 80))])
    return [(h, 'lead'), (riv, 'silver')], plates, ['M18 24 C22 14 34 12 40 18']


def a_mirror():
    frame = op(oval(20, 2, 60, 70), oval(28, 10, 44, 54), '-')
    glass = oval(28, 10, 44, 54)
    handle = svg('M44 70 H56 L60 98 H40 Z')
    knob = circle(50, 72, 7)
    det = ['M40 18 L58 40 L46 52 L60 62', 'M58 40 L66 34']
    return [(handle, 'silver'), (glass, 'glass'), (frame, 'silver'), (knob, 'silver')], det, ['M34 22 C34 16 40 14 44 14']


def a_rosary():
    beads = [circle(50 + 32 * math.cos(a), 40 + 32 * math.sin(a), 6) for a in [i * math.tau / 14 for i in range(14)] if not (1.25 < a < 1.9)]
    cross = union(rect(45, 70, 10, 28), rect(36, 78, 28, 9))
    link = S('M50 72 V66', 3)
    det = ['M50 74 V96', 'M38 82 H62']
    return [(union(*beads), 'dark'), (link, 'silver'), (cross, 'silver')], det, ['M24 26 L28 22']


def a_vial():
    return a_potion('green')


def a_whistle():
    tube = svg('M4 44 L22 38 H80 C92 38 96 46 96 52 C96 58 92 66 80 66 H22 L4 60 Z')
    holes = union(circle(48, 52, 5.5), circle(68, 52, 5.5))
    cord = op(circle(92, 74, 12), circle(92, 74, 8), '-')
    det = ['M22 40 V64', 'M30 40 V64']
    return [(cord, 'leather'), (tube, 'bone'), (holes, 'dark')], det, ['M24 43 H84']


def a_ducat():
    coin = circle(50, 50, 44)
    rim = op(circle(50, 50, 44), circle(50, 50, 36), '-')
    face = icon_at_path(IC.bell(), 50, 50, 42)
    det = ['M62 8 L54 30 L64 40 L56 58', 'M54 30 L42 34']
    for i in range(24):
        a = i * math.tau / 24
        det.append('M%f %f L%f %f' % (50 + 38 * math.cos(a), 50 + 38 * math.sin(a), 50 + 42 * math.cos(a), 50 + 42 * math.sin(a)))
    return [(coin, 'gold'), (rim, 'gold'), (face, 'dark')], det, ['M18 36 C22 24 32 14 44 10']


ART = {
    'Perun': a_bolt, 'Brigid': a_flame, 'Morrigan': a_feather, 'Perchta': a_snow, 'Veles': a_snake, 'Wodan': a_eye,
    'gold': a_coin, 'erinnerung': a_bell, 'relikt': a_watch, 'heilung': a_potion, 'stufe': a_rankup, 'laden': a_bag,
    'ruhe': a_candle, 'begegnung': a_escutcheon, 'elite': a_crown, 'boss': a_tower,
    'ducat': a_ducat, 'gloves': a_glove, 'heart': a_heart, 'mirror': a_mirror, 'rosary': a_rosary,
    'vial': a_vial, 'watch': a_cracked_watch, 'whistle': a_whistle,
}


def draw_art(c, name, x, y, size, tint='#ffffff', glow_col=None, outline=1.0):
    layers, det, hi = ART[name]()
    k = size / 100.0
    place = lambda p: tr(p, x - size / 2, y - size / 2, k)
    paths = [(place(p), pal(key, tint)) for p, key in layers]
    sil = union(*[p for p, _ in paths])
    if glow_col:
        glow(c, sil, glow_col, size * .16, .85)
    fill(c, tr(sil, size * .03, size * .05), '#000000', alpha=.6, blur=size * .035)
    ink(c, sil, max(1.4, size * .085 * outline), INK)
    for p, (li, mi, dk) in paths:
        ink(c, p, max(.8, size * .035), INK)
        b = p.getBounds()
        fill(c, p, mi, shader=lin(b.left(), b.top(), b.right(), b.bottom(), [li, mi, mi, dk], [0, .35, .6, 1]))
        fill(c, op(p, tr(p, -size * .05, -size * .045), '-'), dk, alpha=.75)
        fill(c, op(p, tr(p, size * .025, size * .03), '-'), '#ffffff', alpha=.7)
        noise(c, p, .16, freq=.5, seed=4)
    for d in det:
        pt = skia.Paint(AntiAlias=True, Color=C(INK), Style=skia.Paint.kStroke_Style, StrokeWidth=max(.7, size * .022), StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join)
        pt.setAlphaf(.85)
        c.save(); c.clipPath(sil, doAntiAlias=True); c.drawPath(place(svg(d)), pt); c.restore()
    for d in hi:
        pt = skia.Paint(AntiAlias=True, Color=C('#ffffff'), Style=skia.Paint.kStroke_Style, StrokeWidth=max(.7, size * .028), StrokeCap=skia.Paint.kRound_Cap)
        pt.setAlphaf(.85)
        c.save(); c.clipPath(sil, doAntiAlias=True); c.drawPath(place(svg(d)), pt); c.restore()
    return sil
