"""Gemeißelte Symbole: nur scharfe Polygone, jede Kante mit eigener Facette (Licht von oben links),
erhabenes Plateau, harte Kontur mit Gehrung. Eigene Entwürfe im 100er-Raster."""
from paint import *

INK = '#0b0708'
LIGHT = (-0.6, -0.8)

PAL = {
    'gold': ('#fff4c0', '#f0c858', '#c08a28', '#6a420c'),
    'silver': ('#ffffff', '#dfe6ee', '#9aa6b4', '#46505c'),
    'lead': ('#e4e8ee', '#a8aeb8', '#6a707c', '#2e323a'),
    'bone': ('#fffcf2', '#efe4c8', '#bcaa84', '#6a5a3a'),
    'wax': ('#ffffff', '#f4ead2', '#c8b68e', '#7a6a48'),
    'leather': ('#e4b080', '#b47840', '#7a4820', '#3a1e0a'),
    'wood': ('#d8a868', '#9a6430', '#64380e', '#2e1806'),
    'glass': ('#ffffff', '#e2f4fa', '#9cc4d4', '#4a7488'),
    'flame': ('#fff6b0', '#ffc23a', '#f06a18', '#9a2008'),
    'core': ('#ffffff', '#fffbe0', '#ffe080', '#f0a030'),
    'red': ('#ffb0a0', '#e83a34', '#a8141c', '#4a040a'),
    'green': ('#d4f8a8', '#62c04a', '#2a7a22', '#0c3008'),
    'blue': ('#e0f6ff', '#5ab8f4', '#1e6ab0', '#0a2a5a'),
    'ice': ('#ffffff', '#e4f8ff', '#8ccce8', '#3a7aa0'),
    'dark': ('#6a6070', '#3a3240', '#1e1822', '#0a070c'),
    'white': ('#ffffff', '#f6f2ea', '#c8beb0', '#7a7064'),
}


def pal(key, tint):
    if key == 'main':
        return (mix(tint, '#ffffff', .92), mix(tint, '#ffffff', .62), mix(tint, '#ffffff', .2), mix(tint, '#000000', .45))
    if key == 'tint':
        return (mix(tint, '#ffffff', .6), mix(tint, '#ffffff', .2), tint, mix(tint, '#000000', .6))
    return PAL[key]


def P(*xy):
    return [(xy[i], xy[i + 1]) for i in range(0, len(xy), 2)]


def ngon(cx, cy, r, n=12, rot=0.0, ry=None):
    ry = ry or r
    return [(cx + r * math.cos(rot + i * math.tau / n), cy + ry * math.sin(rot + i * math.tau / n)) for i in range(n)]


def mirror_x(pts, cx=50):
    """Linke Hälfte spiegeln: pts geht von oben nach unten über die linke Seite."""
    return pts + [(2 * cx - x, y) for x, y in reversed(pts)]


def rot_pts(pts, a, cx=50, cy=50):
    ca, sa = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * ca - (y - cy) * sa, cy + (x - cx) * sa + (y - cy) * ca) for x, y in pts]


def shift(pts, dx, dy, s=1.0, cx=0, cy=0):
    return [(cx + (x - cx) * s + dx, cy + (y - cy) * s + dy) for x, y in pts]


# ---------- Entwürfe: Liste von (Punkte, Palette), Linien, Glanzpunkte ----------

def d_bolt():
    bolt = P(64, 0, 20, 56, 46, 52, 28, 100, 86, 36, 58, 40, 78, 0)
    shard = P(30, 60, 8, 74, 22, 72, 12, 90, 36, 66)
    lines = [P(70, 4, 50, 44), P(52, 46, 34, 92)]
    return [(shard, 'main'), (bolt, 'main')], lines, [(86, 12, 8), (14, 30, 6), (88, 70, 5)]


def d_flame():
    out = P(50, 0, 62, 22, 74, 10, 72, 34, 88, 30, 82, 56, 92, 66, 80, 90, 64, 100, 36, 100, 20, 90, 8, 66, 18, 56, 12, 30, 28, 34, 26, 10, 38, 22)
    mid = P(50, 30, 58, 46, 68, 40, 70, 62, 76, 70, 66, 90, 50, 96, 34, 90, 24, 70, 30, 62, 32, 40, 42, 46)
    core = P(50, 58, 58, 72, 60, 86, 50, 94, 40, 86, 42, 72)
    return [(out, 'flame'), (mid, 'flame'), (core, 'core')], [], [(84, 12, 5), (14, 16, 4)]


def d_feather():
    vane = P(94, 2, 84, 10, 88, 16, 76, 24, 80, 32, 66, 40, 70, 48, 56, 56, 60, 64, 44, 70, 46, 76, 30, 82, 22, 86,
             16, 80, 18, 70, 12, 64, 22, 56, 18, 48, 32, 42, 30, 34, 44, 30, 44, 20, 58, 18, 62, 8, 76, 8)
    shaft = P(4, 98, 8, 98, 92, 6, 88, 4)
    lines = [P(30, 74, 22, 62), P(44, 60, 34, 46), P(58, 46, 48, 32), P(72, 30, 62, 18), P(34, 72, 46, 74), P(48, 58, 62, 60), P(62, 44, 74, 44)]
    return [(vane, 'main'), (shaft, 'bone')], lines, [(80, 14, 4)]


def d_snow():
    shapes = []
    for k in range(6):
        a = k * math.pi / 3
        shapes.append((rot_pts(P(50, 22, 56, 14, 50, 30, 44, 14), a + math.pi / 6), 'ice'))
    for k in range(6):
        a = k * math.pi / 3
        shapes.append((rot_pts(P(50, 0, 58, 22, 54, 26, 62, 30, 52, 34, 50, 44, 48, 34, 38, 30, 46, 26, 42, 22), a), 'ice'))
    shapes.append((ngon(50, 50, 14, 6, math.pi / 6), 'blue'))
    return shapes, [], [(45, 44, 4), (50, 6, 4)]


def d_serpent():
    head = P(6, 40, 30, 18, 62, 12, 86, 20, 98, 36, 86, 44, 60, 46, 74, 58, 66, 66, 44, 58, 28, 66, 14, 58)
    jaw = P(14, 60, 30, 70, 46, 62, 66, 70, 60, 82, 36, 86, 18, 78)
    fang1 = P(30, 64, 36, 80, 40, 62)
    fang2 = P(52, 60, 56, 76, 60, 58)
    eye = P(60, 24, 74, 22, 76, 30, 62, 32)
    tongue = P(14, 60, 2, 76, 8, 72, 4, 90, 18, 68)
    lines = [P(36, 22, 44, 38), P(48, 16, 54, 34), P(86, 28, 96, 34)]
    return [(tongue, 'red'), (jaw, 'main'), (head, 'main'), (fang1, 'bone'), (fang2, 'bone'), (eye, 'gold')], lines, [(70, 25, 3)]


def d_eye():
    lid = P(0, 50, 18, 28, 40, 18, 60, 18, 82, 28, 100, 50, 82, 72, 60, 82, 40, 82, 18, 72)
    white = P(12, 50, 26, 34, 44, 28, 56, 28, 74, 34, 88, 50, 74, 66, 56, 72, 44, 72, 26, 66)
    iris = ngon(50, 50, 20, 8, math.pi / 8)
    pupil = P(50, 32, 56, 50, 50, 68, 44, 50)
    brow = P(8, 22, 30, 4, 70, 4, 92, 22, 76, 16, 50, 12, 24, 16)
    return [(brow, 'dark'), (lid, 'dark'), (white, 'white'), (iris, 'main'), (pupil, 'dark')], [], [(42, 40, 5)]


def d_coins():
    c1 = ngon(28, 40, 22, 10); c2 = ngon(72, 36, 20, 10)
    front = ngon(50, 62, 34, 12, math.pi / 12)
    mark = P(50, 44, 62, 62, 50, 80, 38, 62)
    lines = [P(50, 32, 50, 92), P(20, 62, 80, 62)]
    return [(c1, 'gold'), (c2, 'gold'), (front, 'gold'), (mark, 'gold')], [], [(36, 48, 5), (66, 24, 4)]


def d_bell():
    body = P(50, 8, 64, 12, 72, 24, 74, 56, 90, 78, 90, 86, 10, 86, 10, 78, 26, 56, 28, 24, 36, 12)
    crown = P(40, 2, 60, 2, 62, 12, 38, 12)
    clap = P(50, 84, 60, 92, 50, 100, 40, 92)
    rim = P(14, 76, 86, 76, 90, 86, 10, 86)
    lines = [P(28, 50, 72, 50), P(27, 56, 73, 56)]
    return [(crown, 'gold'), (clap, 'gold'), (body, 'main'), (rim, 'gold')], lines, [(36, 26, 5)]


def d_watch():
    bow = P(40, 2, 60, 2, 64, 12, 36, 12)
    crown = P(44, 10, 56, 10, 56, 20, 44, 20)
    case = ngon(50, 60, 40, 16, math.pi / 16)
    face = ngon(50, 60, 30, 12, math.pi / 12)
    hand1 = P(48, 60, 50, 34, 52, 60)
    hand2 = P(50, 57, 72, 66, 49, 63)
    lines = []
    for i in range(12):
        a = i * math.pi / 6; r0 = 20 if i % 3 else 16
        lines.append(P(50 + math.cos(a) * r0, 60 + math.sin(a) * r0, 50 + math.cos(a) * 26, 60 + math.sin(a) * 26))
    return [(bow, 'gold'), (crown, 'gold'), (case, 'gold'), (face, 'white'), (hand1, 'dark'), (hand2, 'dark')], lines, [(28, 40, 6)]


def d_cracked_watch():
    layers, lines, glints = d_watch()
    return layers, lines + [P(62, 36, 54, 50, 64, 58, 56, 78), P(54, 50, 42, 52)], glints


def d_flask(liquid='red'):
    flask = P(38, 16, 62, 16, 62, 34, 86, 54, 86, 86, 74, 98, 26, 98, 14, 86, 14, 54, 38, 34)
    liq = P(14, 62, 86, 62, 86, 86, 74, 98, 26, 98, 14, 86)
    cork = P(36, 2, 64, 2, 66, 18, 34, 18)
    seal = P(30, 28, 70, 28, 66, 36, 34, 36)
    return [(flask, 'glass'), (liq, liquid), (cork, 'wood'), (seal, 'red')], [], [(26, 66, 6), (40, 80, 3)]


def d_rankup():
    ch = lambda y: P(8, y + 26, 50, y, 92, y + 26, 92, y + 40, 50, y + 16, 8, y + 40)
    return [(ch(58), 'gold'), (ch(32), 'main'), (ch(6), 'white')], [], [(50, 10, 5)]


def d_bag():
    body = P(32, 30, 68, 30, 88, 52, 92, 80, 78, 98, 22, 98, 8, 80, 12, 52)
    neck = P(28, 14, 40, 24, 50, 18, 60, 24, 72, 14, 74, 30, 26, 30)
    tie = P(24, 28, 76, 28, 78, 36, 22, 36)
    coin = ngon(80, 18, 12, 8)
    lines = [P(30, 50, 22, 86), P(70, 50, 78, 86), P(50, 40, 50, 92)]
    return [(coin, 'gold'), (body, 'leather'), (neck, 'leather'), (tie, 'gold')], lines, [(20, 60, 5)]


def d_candle():
    dish = P(4, 84, 96, 84, 86, 98, 14, 98)
    handle = P(84, 70, 100, 74, 98, 90, 90, 88, 92, 80, 84, 78)
    wax = P(32, 40, 44, 44, 54, 38, 68, 42, 68, 86, 32, 86)
    drip = P(32, 40, 38, 40, 38, 62, 32, 66)
    fl = P(50, 0, 62, 18, 60, 32, 50, 38, 40, 32, 38, 18)
    core = P(50, 14, 55, 26, 50, 34, 45, 26)
    return [(handle, 'gold'), (dish, 'gold'), (wax, 'wax'), (drip, 'wax'), (fl, 'flame'), (core, 'core')], [], [(24, 88, 4)]


def d_card():
    back = P(48, 6, 92, 14, 78, 96, 34, 88)
    front = P(10, 14, 56, 8, 66, 90, 20, 96)
    moon = P(38, 36, 50, 30, 44, 44, 48, 58, 36, 54, 32, 44)
    star = P(42, 66, 45, 72, 52, 73, 46, 77, 48, 84, 42, 80, 36, 84, 38, 77, 32, 73, 39, 72)
    lines = [P(16, 20, 52, 14, 60, 84, 24, 90, 16, 20)]
    return [(back, 'dark'), (front, 'main'), (moon, 'gold'), (star, 'gold')], lines, [(60, 18, 4)]


def d_chain():
    l1 = P(4, 56, 22, 38, 40, 40, 30, 52, 22, 50, 14, 58)
    l2 = P(60, 40, 78, 38, 96, 56, 86, 58, 78, 50, 70, 52)
    gem = P(50, 24, 72, 50, 50, 84, 28, 50)
    shards = P(36, 66, 30, 80, 40, 74)
    return [(l1, 'silver'), (l2, 'silver'), (gem, 'red'), (shards, 'silver')], [P(50, 24, 50, 84), P(28, 50, 72, 50)], [(42, 40, 5)]


def d_tower():
    spire = P(50, 0, 66, 34, 34, 34)
    wingl = P(34, 30, 4, 18, 14, 30, 2, 36, 18, 40, 30, 44)
    wingr = [(100 - x, y) for x, y in wingl]
    body = P(30, 34, 70, 34, 72, 100, 28, 100)
    clock = ngon(50, 52, 10, 8, math.pi / 8)
    door = P(42, 100, 42, 84, 50, 76, 58, 84, 58, 100)
    lines = [P(30, 68, 72, 68), P(50, 52, 50, 45), P(50, 52, 55, 55)]
    return [(wingl, 'dark'), (wingr, 'dark'), (spire, 'red'), (body, 'main'), (clock, 'white'), (door, 'dark')], lines, [(40, 20, 4)]


def d_ducat():
    coin = ngon(50, 50, 46, 14)
    inner = ngon(50, 50, 34, 14)
    mark = P(50, 26, 62, 40, 60, 64, 72, 74, 28, 74, 40, 64, 38, 40)
    lines = [P(68, 6, 58, 30, 70, 42, 60, 62)]
    return [(coin, 'gold'), (inner, 'gold'), (mark, 'gold')], lines, [(26, 26, 6)]


def d_glove():
    g = P(24, 98, 22, 62, 6, 46, 10, 36, 20, 38, 30, 50, 28, 14, 34, 8, 42, 10, 44, 40, 46, 4, 54, 2, 60, 6, 60, 40,
          62, 8, 70, 6, 76, 10, 74, 44, 78, 22, 86, 20, 90, 26, 84, 66, 76, 98)
    cuff = P(20, 78, 80, 78, 78, 98, 22, 98)
    riv = [ngon(34, 88, 4, 4), ngon(50, 88, 4, 4), ngon(66, 88, 4, 4)]
    lines = [P(44, 42, 44, 64), P(60, 42, 60, 64), P(74, 46, 72, 64)]
    return [(g, 'leather'), (cuff, 'leather')] + [(r, 'silver') for r in riv], lines, [(34, 22, 4)]


def d_heart():
    h = P(50, 26, 62, 10, 82, 6, 96, 20, 96, 42, 50, 96, 4, 42, 4, 20, 18, 6, 38, 10)
    seam = [P(50, 26, 50, 96), P(6, 38, 94, 38), P(20, 62, 80, 62)]
    riv = [ngon(x, y, 3.5, 4) for x, y in ((28, 38), (72, 38), (36, 62), (64, 62), (50, 80))]
    return [(h, 'lead')] + [(r, 'silver') for r in riv], seam, [(20, 18, 5)]


def d_mirror():
    frame = ngon(50, 38, 36, 8, math.pi / 8)
    glass = ngon(50, 38, 26, 8, math.pi / 8)
    handle = P(44, 70, 56, 70, 60, 100, 40, 100)
    lines = [P(36, 20, 54, 40, 42, 52, 60, 60), P(54, 40, 66, 30)]
    return [(handle, 'silver'), (frame, 'silver'), (glass, 'glass')], lines, [(36, 24, 5)]


def d_rosary():
    beads = []
    for i in range(12):
        a = -math.pi / 2 + i * math.tau / 13
        beads.append((ngon(50 + 34 * math.cos(a), 40 + 30 * math.sin(a), 6, 4), 'dark'))
    cross = P(45, 64, 55, 64, 55, 74, 66, 74, 66, 82, 55, 82, 55, 100, 45, 100, 45, 82, 34, 82, 34, 74, 45, 74)
    return beads + [(cross, 'silver')], [], [(30, 18, 3)]


def d_vial():
    v = P(42, 16, 58, 16, 58, 40, 72, 60, 72, 88, 60, 100, 40, 100, 28, 88, 28, 60, 42, 40)
    liq = P(28, 66, 72, 66, 72, 88, 60, 100, 40, 100, 28, 88)
    cork = P(40, 2, 60, 2, 62, 18, 38, 18)
    return [(v, 'glass'), (liq, 'green'), (cork, 'wood')], [], [(36, 70, 5), (52, 88, 3)]


def d_whistle():
    tube = P(2, 44, 24, 36, 84, 36, 98, 46, 98, 60, 84, 70, 24, 70, 2, 62)
    h1 = P(42, 46, 52, 46, 52, 56, 42, 56)
    h2 = P(62, 46, 72, 46, 72, 56, 62, 56)
    cord = P(84, 68, 96, 74, 92, 98, 70, 96, 74, 90, 86, 90, 88, 78, 80, 72)
    lines = [P(24, 38, 24, 68), P(32, 38, 32, 68)]
    return [(cord, 'leather'), (tube, 'bone'), (h1, 'dark'), (h2, 'dark')], lines, [(40, 40, 4)]


ART = {
    'Perun': d_bolt, 'Brigid': d_flame, 'Morrigan': d_feather, 'Perchta': d_snow, 'Veles': d_serpent, 'Wodan': d_eye,
    'gold': d_coins, 'erinnerung': d_bell, 'relikt': d_watch, 'heilung': d_flask, 'stufe': d_rankup, 'laden': d_bag,
    'ruhe': d_candle, 'begegnung': d_card, 'elite': d_chain, 'boss': d_tower,
    'ducat': d_ducat, 'gloves': d_glove, 'heart': d_heart, 'mirror': d_mirror, 'rosary': d_rosary,
    'vial': d_vial, 'watch': d_cracked_watch, 'whistle': d_whistle,
}


def area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2


def miter_ink(c, path, w):
    pt = skia.Paint(AntiAlias=True, Color=C(INK), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                    StrokeJoin=skia.Paint.kMiter_Join, StrokeMiter=3.0)
    c.drawPath(path, pt)


def chisel(c, pts, tones, bevel):
    """Facetten je Kante, Plateau in der Mitte."""
    path = poly(pts)
    li, ml, md, dk = tones
    fill(c, path, md)
    sgn = 1 if area(pts) > 0 else -1
    n = len(pts)
    plateau = op(path, stroke_to_fill(path, bevel * 2, cap='butt'), '-')
    ring = op(path, plateau, '-')
    c.save(); c.clipPath(ring, doAntiAlias=True)
    for i in range(n):
        (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
        ex, ey = x1 - x0, y1 - y0; L = math.hypot(ex, ey) or 1
        nx, ny = -ey / L * sgn, ex / L * sgn   # nach innen
        d = -(nx * LIGHT[0] + ny * LIGHT[1])     # Außennormale gegen Licht
        tone = li if d > .45 else (ml if d > 0 else (md if d > -.45 else dk))
        k = bevel * 1.6
        quad = poly([(x0 - ex / L * k, y0 - ey / L * k), (x1 + ex / L * k, y1 + ey / L * k),
                     (x1 + nx * k + ex / L * k, y1 + ny * k + ey / L * k), (x0 + nx * k - ex / L * k, y0 + ny * k - ey / L * k)])
        fill(c, quad, tone)
    c.restore()
    b = plateau.getBounds()
    fill(c, plateau, ml, shader=lin(b.left(), b.top(), b.right(), b.bottom(), [ml, ml, md], [0, .55, 1]))
    pt = skia.Paint(AntiAlias=True, Color=C(dk), Style=skia.Paint.kStroke_Style, StrokeWidth=max(.5, bevel * .22), StrokeJoin=skia.Paint.kMiter_Join)
    pt.setAlphaf(.55); c.drawPath(plateau, pt)


def shade(c, pts, tones):
    """Gemalte Schattierung: Verlauf, harter Kernschatten mit Schraffur, Reflexlicht, Lichtkante."""
    path = poly(pts)
    li, ml, md, dk = tones
    b = path.getBounds(); S = max(b.width(), b.height())
    cx, cy = b.centerX(), b.centerY()
    fill(c, path, ml, shader=lin(cx + LIGHT[0] * S * .6, cy + LIGHT[1] * S * .6, cx - LIGHT[0] * S * .6, cy - LIGHT[1] * S * .6,
                                 [li, ml, ml, md], [0, .3, .55, 1]))
    c.save(); c.clipPath(path, doAntiAlias=True)
    k = S * .2
    core = op(path, tr(path, LIGHT[0] * k, LIGHT[1] * k), '-')
    fill(c, core, dk, alpha=.62)
    hatch = skia.Paint(AntiAlias=True, Color=C(dk), Style=skia.Paint.kStroke_Style, StrokeWidth=max(.4, S * .012))
    hatch.setAlphaf(.55)
    c.save(); c.clipPath(core, doAntiAlias=True)
    step = max(1.6, S * .055)
    t = b.left() - b.height()
    while t < b.right():
        c.drawLine(t, b.bottom(), t + b.height(), b.top(), hatch); t += step
    c.restore()
    refl = op(core, tr(path, LIGHT[0] * S * .05, LIGHT[1] * S * .05), '-')
    fill(c, refl, md, alpha=.8)
    pt = skia.Paint(AntiAlias=True, Color=C('#000000'), Style=skia.Paint.kStroke_Style, StrokeWidth=S * .12)
    pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, S * .05)); pt.setAlphaf(.35)
    c.drawPath(path, pt)
    rim = op(path, tr(path, -LIGHT[0] * S * .045, -LIGHT[1] * S * .045), '-')
    fill(c, rim, li, alpha=.95)
    c.restore()


def glint(c, x, y, r):
    fill(c, svg('M%f %f L%f %f L%f %f L%f %f Z M%f %f L%f %f L%f %f L%f %f Z' % (
        x, y - r, x + r * .22, y, x, y + r, x - r * .22, y, x - r, y, x, y - r * .22, x + r, y, x, y + r * .22)), '#ffffff', alpha=.95)


def draw_art(c, name, x, y, size, tint='#ffffff', glow_col=None, outline=1.0):
    layers, lines, glints = ART[name]()
    k = size / 100.0
    T = lambda pts: [(x - size / 2 + px * k, y - size / 2 + py * k) for px, py in pts]
    shapes = [(T(p), pal(key, tint)) for p, key in layers]
    sil = union(*[poly(p) for p, _ in shapes])
    if glow_col:
        glow(c, sil, glow_col, size * .16, .85)
    fill(c, tr(sil, size * .035, size * .05), '#000000', alpha=.65, blur=size * .02)
    miter_ink(c, sil, max(1.6, size * .09 * outline))
    bevel = max(1.0, size * .07)
    for pts, tones in shapes:
        miter_ink(c, poly(pts), max(.9, size * .03))
        shade(c, pts, tones)
    for ln in lines:
        pt = skia.Paint(AntiAlias=True, Color=C(INK), Style=skia.Paint.kStroke_Style, StrokeWidth=max(.6, size * .022), StrokeJoin=skia.Paint.kMiter_Join)
        pt.setAlphaf(.8)
        c.save(); c.clipPath(sil, doAntiAlias=True); c.drawPath(poly(T(ln), close=False), pt); c.restore()
    for gx, gy, gr in glints:
        (px, py), = T([(gx, gy)])
        glint(c, px, py, gr * k * 1.6)
    return sil
