"""Detaillierte Rahmen für die Tafeln: gravierte Metallleisten, Nieten, Eckbeschläge, Damast."""
from paint import *

INK = '#0b0708'


def mshade(MET):
    return [MET['deep'], MET['shade'], MET['base'], MET['light'], MET['base'], MET['shade'], MET['deep']]


def metal_fill(c, path, MET, horizontal=True, seed=1, wear=True):
    """Metall mit Glanzband quer zur Leiste, harter Schatten, Körnung, Kratzer."""
    b = path.getBounds()
    if horizontal:
        sh = lin(0, b.top(), 0, b.bottom(), mshade(MET), [0, .12, .3, .42, .62, .86, 1])
    else:
        sh = lin(b.left(), 0, b.right(), 0, mshade(MET), [0, .12, .3, .42, .62, .86, 1])
    fill(c, path, MET['base'], shader=sh)
    noise(c, path, 0.22, freq=0.35, seed=seed)
    noise(c, path, 0.12, freq=0.03, seed=seed + 7, octaves=4)
    if wear:
        rnd = random.Random(seed)
        c.save(); c.clipPath(path, doAntiAlias=True)
        n = int((b.width() + b.height()) / 9)
        for _ in range(n):
            x = rnd.uniform(b.left(), b.right()); y = rnd.uniform(b.top(), b.bottom())
            a = rnd.uniform(-.5, .5) if horizontal else rnd.uniform(1.1, 2.0)
            L = rnd.uniform(2, 7)
            line(c, [(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], .5, MET['glint'], alpha=rnd.uniform(.15, .4))
        c.restore()


def groove(c, pts, MET, w=1.0):
    """Gravierte Linie: dunkle Kerbe mit heller Kante darunter."""
    line(c, pts, w * 1.3, MET['deep'], alpha=.85)
    line(c, [(x + .5, y + .7) for x, y in pts], w * .7, MET['glint'], alpha=.45)


def engrave_path(c, p, MET, w=1.0):
    pt = skia.Paint(AntiAlias=True, Color=C(MET['deep']), Style=skia.Paint.kStroke_Style, StrokeWidth=w * 1.3, StrokeCap=skia.Paint.kRound_Cap)
    pt.setAlphaf(.85); c.drawPath(p, pt)
    q = tr(p, .5, .7)
    pt2 = skia.Paint(AntiAlias=True, Color=C(MET['glint']), Style=skia.Paint.kStroke_Style, StrokeWidth=w * .7, StrokeCap=skia.Paint.kRound_Cap)
    pt2.setAlphaf(.45); c.drawPath(q, pt2)


def scrolls(c, x0, x1, yc, amp, MET, period=34, vertical=False):
    """Fortlaufende Rankengravur: Wellenlinie mit kleinen Spiralen."""
    p = skia.Path()
    n = int((x1 - x0) / period)
    if n < 1:
        return
    period = (x1 - x0) / n
    P = lambda u, v: (yc + v, u) if vertical else (u, yc + v)
    p.moveTo(*P(x0, 0))
    for i in range(n):
        a = x0 + i * period; s = 1 if i % 2 == 0 else -1
        p.cubicTo(*P(a + period * .25, -amp * s), *P(a + period * .75, -amp * s), *P(a + period, 0))
    engrave_path(c, p, MET, .9)
    for i in range(n):
        a = x0 + i * period + period * .5; s = 1 if i % 2 == 0 else -1
        cx, cy = P(a, -amp * s * .2)
        q = skia.Path(); r = amp * .55
        q.moveTo(*P(a, -amp * s * .75))
        q.cubicTo(*P(a + r * 1.2, -amp * s * .7), *P(a + r * 1.1, amp * s * .2), *P(a + r * .1, amp * s * .25))
        q.cubicTo(*P(a - r * .5, amp * s * .2), *P(a - r * .4, -amp * s * .3), *P(a + r * .25, -amp * s * .25))
        engrave_path(c, q, MET, .7)


def rivet(c, x, y, r, MET):
    o = circle(x, y, r)
    fill(c, circle(x + r * .25, y + r * .35, r * 1.05), '#000000', alpha=.5, blur=r * .4)
    ink(c, o, r * .45, INK)
    fill(c, o, MET['base'], shader=rad(x - r * .35, y - r * .4, r * 1.4, [MET['glint'], MET['light'], MET['base'], MET['shade'], MET['deep']], [0, .18, .45, .8, 1]))
    fill(c, circle(x - r * .3, y - r * .35, r * .25), '#ffffff', alpha=.85)


def finial(c, x, y, MET, flip=False, size=1.0):
    """Endstück der oberen Leiste: Kragen, Kugel, Spitze."""
    s = -1 if flip else 1; k = size
    collar = rect(x - 3 * k if not flip else x - 4 * k, y - 9 * k, 7 * k, 18 * k)
    ball = circle(x + s * 13 * k, y, 9 * k)
    spike = poly([(x + s * 20 * k, y - 4 * k), (x + s * 34 * k, y), (x + s * 20 * k, y + 4 * k)])
    for p in (spike, collar, ball):
        ink(c, p, 3.2 * k, INK)
    metal_fill(c, spike, MET, True, 11, False)
    metal_fill(c, collar, MET, False, 12, False)
    fill(c, ball, MET['base'], shader=rad(x + s * 10 * k, y - 4 * k, 12 * k, [MET['glint'], MET['light'], MET['base'], MET['shade'], MET['deep']], [0, .15, .45, .8, 1]))
    fill(c, circle(x + s * 10 * k, y - 4 * k, 2.2 * k), '#ffffff', alpha=.9)


def corner(c, x, y, MET, fx=1, fy=1, size=34):
    """Eckbeschlag: Winkelplatte mit eingerolltem Blatt und zwei Nieten."""
    S = size
    def P(u, v):
        return (x + fx * u, y + fy * v)
    d = 'M{} {} L{} {} C{} {} {} {} {} {} L{} {} L{} {} C{} {} {} {} {} {} Z'.format(
        *P(-6, -6), *P(S, -6), *P(S + 8, -6), *P(S + 10, 4), *P(S - 2, 6), *P(6, 6),
        *P(6, S - 2), *P(4, S + 10), *P(-6, S + 8), *P(-6, S))
    plate = svg(d)
    fill(c, tr(plate, 1.5, 2), '#000000', alpha=.55, blur=2.5)
    ink(c, plate, 3.4, INK)
    metal_fill(c, plate, MET, True, 21, True)
    leaf = svg('M{} {} C{} {} {} {} {} {} C{} {} {} {} {} {} Z'.format(*P(4, 4), *P(14, 2), *P(22, 12), *P(16, 18), *P(10, 22), *P(2, 14), *P(4, 4)))
    ink(c, leaf, 2.2, INK); metal_fill(c, leaf, MET, False, 22, False)
    engrave_path(c, svg('M{} {} C{} {} {} {} {} {}'.format(*P(6, 6), *P(10, 10), *P(12, 12), *P(15, 15))), MET, .8)
    rivet(c, *P(S - 4, 0), 2.6, MET)
    rivet(c, *P(0, S - 4), 2.6, MET)


def cartouche(c, cx, cy, MET, gem='#c0141c', rx=26, ry=17):
    """Medaillon in der Mitte der oberen Leiste mit Edelstein."""
    out = oval(cx - rx, cy - ry, rx * 2, ry * 2)
    for sgn in (-1, 1):
        wing = svg('M%f %f C%f %f %f %f %f %f C%f %f %f %f %f %f Z' % (
            cx + sgn * rx * .7, cy - ry * .6, cx + sgn * rx * 1.7, cy - ry * 1.1, cx + sgn * rx * 2.1, cy + ry * .1, cx + sgn * rx * 1.5, cy + ry * .5,
            cx + sgn * rx * 1.2, cy + ry * .8, cx + sgn * rx * .9, cy + ry * .4, cx + sgn * rx * .7, cy - ry * .6))
        ink(c, wing, 3, INK); metal_fill(c, wing, MET, True, 31, False)
        engrave_path(c, svg('M%f %f C%f %f %f %f %f %f' % (cx + sgn * rx * .95, cy - ry * .3, cx + sgn * rx * 1.5, cy - ry * .6, cx + sgn * rx * 1.75, cy, cx + sgn * rx * 1.4, cy + ry * .3)), MET, .7)
    fill(c, tr(out, 1.5, 2.5), '#000000', alpha=.5, blur=3)
    ink(c, out, 3.6, INK)
    metal_fill(c, out, MET, True, 32, False)
    inner = oval(cx - rx * .62, cy - ry * .62, rx * 1.24, ry * 1.24)
    ink(c, inner, 2, INK)
    fill(c, inner, gem, shader=rad(cx - rx * .2, cy - ry * .3, rx * .9, ['#ffffff', mix(gem, '#ffffff', .35), gem, mix(gem, '#000000', .6)], [0, .12, .5, 1]))
    fill(c, oval(cx - rx * .38, cy - ry * .45, rx * .3, ry * .2), '#ffffff', alpha=.8)
    glow(c, inner, gem, 6, .35)


def damask(c, body, X, Y, w, h, tint='#ffffff', alpha=.035, step=56):
    """Zartes Tapetenmuster auf der Tafel."""
    motif = svg('M0 -14 C6 -8 6 -2 0 2 C-6 -2 -6 -8 0 -14 Z M0 2 C8 4 12 10 8 14 C4 10 2 8 0 6 C-2 8 -4 10 -8 14 C-12 10 -8 4 0 2 Z')
    curl = svg('M-14 0 C-14 -8 -6 -10 -4 -4 M14 0 C14 -8 6 -10 4 -4')
    c.save(); c.clipPath(body, doAntiAlias=True)
    pt = skia.Paint(AntiAlias=True, Color=C(tint)); pt.setAlphaf(alpha)
    ps = skia.Paint(AntiAlias=True, Color=C(tint), Style=skia.Paint.kStroke_Style, StrokeWidth=1.1); ps.setAlphaf(alpha)
    j = 0
    yy = Y
    while yy < Y + h + step:
        xx = X + (step / 2 if j % 2 else 0)
        while xx < X + w + step:
            c.drawPath(tr(motif, xx, yy), pt); c.drawPath(tr(curl, xx, yy + 4), ps)
            xx += step
        yy += step * .8; j += 1
    c.restore()


def inner_shadow(c, body, r=10, alpha=.75):
    c.save(); c.clipPath(body, doAntiAlias=True)
    pt = skia.Paint(AntiAlias=True, Color=C('#000000'), Style=skia.Paint.kStroke_Style, StrokeWidth=r * 2)
    pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, r)); pt.setAlphaf(alpha)
    c.drawPath(body, pt); c.restore()


def inner_border(c, X, Y, w, h, MET, inset=12):
    """Feine Zierlinie innen mit Eckschnörkeln."""
    x0, y0, x1, y1 = X + inset, Y + inset, X + w - inset, Y + h - inset
    for pts in ([(x0 + 18, y0), (x1 - 18, y0)], [(x0 + 18, y1), (x1 - 18, y1)], [(x0, y0 + 18), (x0, y1 - 18)], [(x1, y0 + 18), (x1, y1 - 18)]):
        line(c, pts, 1.0, MET['base'], alpha=.38)
    for (x, y, fx, fy) in ((x0, y0, 1, 1), (x1, y0, -1, 1), (x0, y1, 1, -1), (x1, y1, -1, -1)):
        q = svg('M%f %f C%f %f %f %f %f %f C%f %f %f %f %f %f' % (
            x + fx * 18, y, x + fx * 6, y, x + fx * 2, y + fy * 4, x + fx * 6, y + fy * 8,
            x + fx * 9, y + fy * 11, x + fx * 4, y + fy * 4, x, y + fy * 18))
        pt = skia.Paint(AntiAlias=True, Color=C(MET['base']), Style=skia.Paint.kStroke_Style, StrokeWidth=1.1, StrokeCap=skia.Paint.kRound_Cap)
        pt.setAlphaf(.5); c.drawPath(q, pt)
        fill(c, diamond(x + fx * 4, y + fy * 4, 2.2), MET['light'], alpha=.55)
