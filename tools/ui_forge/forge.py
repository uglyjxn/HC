"""UI-Schmiede: erzeugt alle gemalten UI-Grafiken als PNG (doppelte Auflösung).
Aufruf: python3 forge.py OUTDIR
"""
import sys, os, random, math
from paint import *
from frame import *
import icons as IC

GOLD = dict(base='#c79a3e', light='#f3d27a', shade='#6e4a16', deep='#3e2a0c', glint='#fff3b0')
INK = '#0b0708'
GODS = {'Perun': '#e8b93a', 'Brigid': '#e2622a', 'Morrigan': '#b0263e', 'Perchta': '#9fd8ee', 'Veles': '#4f9a52', 'Wodan': '#7d9cc4'}

def icon_at(path, x, y, size):
    """Symbol aus 100er-Raster auf Position und Größe bringen."""
    return tr(path, x - size / 2, y - size / 2, size / 100.0)

def painted_icon(c, path, x, y, size, base, shade=None, light='#ffffff', outline=None, glow_col=None):
    p = icon_at(path, x, y, size)
    if glow_col:
        glow(c, p, glow_col, size * 0.18, 0.9)
    ink(c, p, outline or max(1.6, size * 0.075), INK)
    d = size * 0.06
    cel(c, p, base, shade or mix(base, '#000000', 0.35), light, d=(d, d), tex=0.12)
    return p

# ---------- Rauten-Slot ----------
def slot(fn, god=None, symbol=None, size=60, empty_icon=None):
    pad = 14; W = size + pad * 2; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    outer = diamond(cx, cy, r + 1.5)
    if god:
        glow(c, diamond(cx, cy, r), GODS[god], 9, 0.55)
    fill(c, outer, INK)
    band = op(diamond(cx, cy, r), diamond(cx, cy, r - 4.2), '-')
    gold = GOLD if god else dict(base='#7d6a3c', light='#b39a5c', shade='#4a3a1c')
    cel(c, band, gold['base'], gold['shade'], gold['light'], d=(1.6, 1.6), tex=0.18)
    fill(c, op(diamond(cx, cy, r - 4.2), diamond(cx, cy, r - 5.6), '-'), INK)
    inner = diamond(cx, cy, r - 5.6)
    if god:
        col = GODS[god]
        fill(c, inner, col, shader=rad(cx, cy - r * 0.15, r * 0.95, [mix(col, '#ffffff', 0.55), col, mix(col, '#12081a', 0.65), '#0c0610'], [0, 0.3, 0.72, 1]))
        # Pinselstriche für den gemalten Eindruck
        rnd = random.Random(hash(god) & 0xffff)
        c.save(); c.clipPath(inner, doAntiAlias=True)
        for _ in range(14):
            a = rnd.uniform(0, math.tau); d = rnd.uniform(0, r * 0.7)
            x = cx + math.cos(a) * d; y = cy + math.sin(a) * d
            fill(c, tr(oval(-r * 0.35, -r * 0.08, r * 0.7, r * 0.16), x, y, rot=-35 + rnd.uniform(-15, 15)),
                 mix(col, '#ffffff', rnd.uniform(0.1, 0.6)), alpha=rnd.uniform(0.08, 0.22), blur=1.2)
        # harte Lichtkante oben links
        fill(c, op(inner, tr(inner, 5, 5), '-'), '#ffffff', alpha=0.22)
        noise(c, inner, 0.18, freq=0.09, seed=7)
        c.restore()
        painted_icon(c, symbol or IC.GOD_ICON[god](), cx, cy, size * 0.5, mix(col, '#ffffff', 0.82), mix(col, '#ffffff', 0.3), '#ffffff', glow_col=mix(col, '#ffffff', 0.4))
    else:
        fill(c, inner, '#141113', shader=rad(cx, cy - 4, r, ['#221c22', '#100c0f']))
        noise(c, inner, 0.10, freq=0.08)
        if empty_icon:
            p = icon_at(empty_icon, cx, cy, size * 0.44)
            fill(c, p, '#6e6371')
    save(s, fn)

def rarity_stripe(fn, size=60):
    """Weißer Streifen an der rechten oberen Kante, wird im Spiel eingefärbt."""
    pad = 14; W = size + pad * 2; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    band = op(diamond(cx, cy, r), diamond(cx, cy, r - 4.2), '-')
    half = poly([(cx, cy - r - 2), (cx + r + 2, cy), (cx + r * 0.55, cy), (cx, cy - r * 0.45)])
    fill(c, op(band, half, '&'), '#ffffff')
    save(s, fn)

# ---------- Ranken, Glocke, Schlüssel ----------
RED_LEAF = ('#c8241f', '#8e1212', '#ff7a62', '#4a0606')
def leaf(c, x, y, ang, L=17, wdt=7, seed=0, col=RED_LEAF):
    p = svg('M0 0 C%f %f %f %f %f 0 C%f %f %f %f 0 0 Z' % (L * .3, -wdt, L * .75, -wdt, L, L * .75, wdt, L * .3, wdt))
    p = tr(p, x, y, rot=ang, cx=0, cy=0)
    m = skia.Matrix(); m.setRotate(ang); m.postTranslate(x, y)
    ink(c, p, 2.4, INK)
    fill(c, p, col[0], shader=lin(x - L * .3, y - wdt, x + L * .6, y + wdt, [col[2], col[0], col[1]], [0, .45, 1]))
    lower = svg('M0 0 L%f 0 L%f %f L0 %f Z' % (L, L, wdt + 2, wdt + 2)); lower.transform(m)
    fill(c, op(p, lower, '&'), col[1])
    upper = svg('M%f %f C%f %f %f %f %f %f' % (L * .2, -1.2, L * .4, -wdt * .7, L * .7, -wdt * .7, L * .9, -1)); upper.transform(m)
    pt = skia.Paint(AntiAlias=True, Color=C(col[2]), Style=skia.Paint.kStroke_Style, StrokeWidth=1.3, StrokeCap=skia.Paint.kRound_Cap)
    pt.setAlphaf(.75); c.drawPath(upper, pt)
    vein = svg('M1 0 L%f 0' % (L * .85)); vein.transform(m)
    pt = skia.Paint(AntiAlias=True, Color=C(col[3]), Style=skia.Paint.kStroke_Style, StrokeWidth=1.1); c.drawPath(vein, pt)

def vine(c, x, y, length=200, flip=False, n=None, seed=1, col=RED_LEAF):
    rnd = random.Random(seed); sgn = -1 if flip else 1
    stem = svg('M%f %f C%f %f %f %f %f %f' % (x, y, x + 6 * sgn, y + length * .35, x - 4 * sgn, y + length * .7, x + 3 * sgn, y + length))
    ink(c, stem, 4.2, INK); line_p = skia.Paint(AntiAlias=True, Color=C('#5a1a0c'), Style=skia.Paint.kStroke_Style, StrokeWidth=2)
    c.drawPath(stem, line_p)
    n = n or int(length / 13)
    for i in range(n):
        t = i / max(1, n - 1); yy = y + t * length; side = 1 if i % 2 else -1
        xx = x + math.sin(t * 5) * 3 * sgn
        ang = (90 + side * (55 + rnd.uniform(-12, 12))) if True else 0
        L = 18 - t * 8 + rnd.uniform(-3, 3)
        leaf(c, xx, yy, ang, L=L, wdt=L * .42, col=col)

def bell_shape(c, x, y, size, metal=('#e0b84a', '#8a6416', '#fff0a8')):
    p = icon_at(IC.bell(), x, y, size)
    shiny(c, p, GOLD, size)
    engrave_path(c, svg('M%f %f H%f' % (x - size * .3, y + size * .12, x + size * .3)), GOLD, .9)
    engrave_path(c, svg('M%f %f H%f' % (x - size * .33, y + size * .2, x + size * .33)), GOLD, .9)

def key_shape(c, x, y, size, rot=0):
    p = tr(icon_at(IC.key(), x, y, size), rot=rot, cx=x, cy=y)
    shiny(c, p, GOLD, size)


def chain(c, x, y0, y1, col='#8a8f96'):
    y = y0
    while y < y1:
        o = oval(x - 3, y, 6, 9); ring = op(o, oval(x - 1.4, y + 2, 2.8, 5), '-')
        ink(c, ring, 1.6, INK); fill(c, ring, col); fill(c, oval(x - 2.4, y + 1, 1.4, 3), '#ffffff', alpha=.6); y += 7

def hanging(c, x, y, length, symbol, size, metal, col='#8a8f96'):
    chain(c, x, y, y + length, col)
    shiny(c, icon_at(symbol, x, y + length + size * .45, size), metal, size)

def shiny(c, p, metal, size):
    """Metallobjekt: Schlagschatten, Kontur, Glanzverlauf, harte Schattenkante, Lichtpunkt."""
    metal = dict(metal); metal.setdefault('deep', metal['shade']); metal.setdefault('glint', '#ffffff')
    fill(c, tr(p, size * .04, size * .06), '#000000', alpha=.55, blur=size * .05)
    ink(c, p, size * .075, INK)
    b = p.getBounds()
    fill(c, p, metal['base'], shader=lin(b.left(), b.top(), b.right(), b.bottom(), [metal['light'], metal['base'], metal['shade'], metal['base'], metal['deep']], [0, .3, .55, .75, 1]))
    sh = op(p, tr(p, -size * .06, -size * .05), '-'); fill(c, sh, metal['deep'], alpha=.7)
    li = op(p, tr(p, size * .03, size * .035), '-'); fill(c, li, metal['glint'], alpha=.8)
    noise(c, p, .2, freq=.4, seed=5)

def metal_icon(c, symbol, x, y, size, metal, rot=0):
    p = tr(icon_at(symbol, x, y, size), rot=rot, cx=x, cy=y)
    shiny(c, p, metal, size)

def lantern(c, x, y, size, glow_col='#ffcf7a'):
    body = rect(x - size * .28, y, size * .56, size * .7); cap = poly([(x - size * .38, y), (x, y - size * .3), (x + size * .38, y)])
    base = rect(x - size * .34, y + size * .7, size * .68, size * .1)
    glow(c, circle(x, y + size * .35, size * .5), glow_col, size * .3, .6)
    for p in (body, cap, base): ink(c, p, size * .07, INK)
    fill(c, body, glow_col, shader=rad(x, y + size * .35, size * .4, ['#fff6d0', glow_col, '#a85a10']))
    line(c, [(x, y), (x, y + size * .7)], size * .05, INK); line(c, [(x - size * .28, y + size * .35), (x + size * .28, y + size * .35)], size * .05, INK)
    cel(c, cap, '#3a3438', '#1a1618', '#6a6068', d=(0, size * .04)); cel(c, base, '#3a3438', '#1a1618', '#6a6068', d=(0, size * .03))

def clock_face(c, x, y, r, metal):
    o = circle(x, y, r); ink(c, o, r * .14, INK); cel(c, o, metal['base'], metal['shade'], metal['light'], d=(r * .08, r * .08))
    face = circle(x, y, r * .74); fill(c, face, '#ece4d0'); ink(c, face, r * .05, INK)
    for i in range(12):
        a = i * math.pi / 6; line(c, [(x + math.cos(a) * r * .58, y + math.sin(a) * r * .58), (x + math.cos(a) * r * .68, y + math.sin(a) * r * .68)], r * .06, INK)
    line(c, [(x, y), (x, y - r * .5)], r * .08, INK); line(c, [(x, y), (x + r * .32, y + r * .14)], r * .08, INK)

GREEN_LEAF = ('#4f8a3a', '#2c5a22', '#9ad07a', '#14300c')
VIOLET_LEAF = ('#7a4ab0', '#4a2a78', '#c09ae8', '#1e0e36')
BLUE_LEAF = ('#4a7ab0', '#2a4a78', '#9ac0e8', '#0e1e36')
SILVER = dict(base='#a9b0b8', light='#eef2f6', shade='#5a6068', deep='#2e3238', glint='#ffffff')
BRONZE = dict(base='#a8743a', light='#e8b878', shade='#5a3a16', deep='#2e1c08', glint='#ffe0b0')
IRON = dict(base='#6c6a70', light='#a8a6ae', shade='#38363c', deep='#1a181c', glint='#d8d6de')
COPPER = dict(base='#b8663a', light='#f0a878', shade='#6a3016', deep='#341406', glint='#ffd0b0')

def decor_pause(c, X, Y, w, h, seed):
    vine(c, X + 10, Y + 2, length=min(150, h * .34), seed=seed)
    vine(c, X + w - 10, Y + 2, length=min(110, h * .26), flip=True, seed=seed + 5)
    bell_shape(c, X - 18, Y + 14, 52)
    key_shape(c, X + w + 18, Y + 4, 52, rot=-30)

def decor_segen(c, X, Y, w, h, seed):
    for x in (X + 40, X + w - 40):
        chain(c, x, Y + 20, Y + 62, '#c9a54a'); lantern(c, x, Y + 68, 46)

def decor_inventar(c, X, Y, w, h, seed):
    vine(c, X + 12, Y + 2, length=min(170, h * .3), seed=seed, col=GREEN_LEAF)
    vine(c, X + w - 12, Y + 2, length=min(120, h * .22), flip=True, seed=seed + 3, col=GREEN_LEAF)
    hanging(c, X - 14, Y + 14, 26, IC.watch(), 56, BRONZE, '#c09050')
    metal_icon(c, IC.bag(), X + w + 10, Y - 14, 66, BRONZE, rot=12)

def decor_talente(c, X, Y, w, h, seed):
    clock_face(c, X + w / 2, Y - 14, 30, SILVER)
    for x in (X + 40, X + w - 40):
        chain(c, x, Y + 20, Y + 90, '#9aa0a8')
        weight = svg('M%f %f H%f L%f %f H%f Z' % (x - 7, Y + 92, x + 7, x + 9, Y + 132, x - 9)); ink(c, weight, 3, INK)
        cel(c, weight, SILVER['base'], SILVER['shade'], SILVER['light'], d=(2, 2))
    vine(c, X + w - 14, Y + 2, length=min(90, h * .18), flip=True, seed=seed + 7, col=BLUE_LEAF)

def decor_einstellungen(c, X, Y, w, h, seed):
    metal_icon(c, IC.key(), X + w + 16, Y + 2, 60, IRON, rot=-30)
    metal_icon(c, IC.key(), X - 16, Y + 2, 60, GOLD, rot=60)
    vine(c, X + 12, Y + 2, length=min(80, h * .16), seed=seed, col=GREEN_LEAF)

def decor_station(c, X, Y, w, h, seed):
    vine(c, X + 10, Y + 2, length=min(130, h * .26), seed=seed, col=VIOLET_LEAF)
    metal_icon(c, IC.candle(), X - 14, Y - 12, 60, dict(base='#efe6cf', light='#ffffff', shade='#a89c80'))
    glow(c, circle(X - 14, Y - 36, 10), '#ffcf7a', 10, .9)
    metal_icon(c, IC.potion(), X + w + 12, Y - 8, 60, COPPER, rot=10)

STYLES = {
    'pause': dict(gem='#c0141c', body=['#343134', '#2a282a', '#211f21'], metal=GOLD, strip=('#d9d2bf', '#a39a86', '#ffffff'), marks='ticks', decor=decor_pause),
    'segen': dict(gem='#5fb0ff', body=['#2e2a33', '#27232b', '#1e1b22'], damask='#e8d8ff', metal=GOLD, strip=('#3a2a30', '#1e1418', '#6a4a50'), marks='diamonds', decor=decor_segen),
    'inventar': dict(gem='#4f9a52', body=['#302a25', '#28231f', '#1f1b18'], damask='#ffe0b0', metal=BRONZE, strip=('#6b4a2e', '#3a2614', '#9a7a52'), marks='rivets', decor=decor_inventar),
    'talente': dict(cartouche=False, gem='#9fd8ee', body=['#2a2d33', '#23262b', '#1b1d21'], damask='#d0e8ff', metal=SILVER, strip=('#dfe4ea', '#9aa2ac', '#ffffff'), marks='dial', decor=decor_talente),
    'einstellungen': dict(gem='#e8b93a', body=['#2c2b2d', '#252426', '#1d1c1e'], metal=IRON, strip=('#4a484e', '#2a282c', '#7a787e'), marks='rivets', decor=decor_einstellungen),
    'station': dict(gem='#9b6bd8', body=['#322a2a', '#2a2323', '#201b1b'], damask='#ffd0b0', metal=COPPER, strip=('#d9c8a8', '#a08a66', '#ffffff'), marks='zigzag', decor=decor_station),
}

# ---------- Tafel mit Rahmen ----------
def panel(fn, w, h, decor=True, seed=2, style='pause'):
    ST = STYLES[style]; MET = ST['metal']
    m = 70  # Rand für Zierwerk
    s, c = surface(w + 2 * m, h + 2 * m); X = m; Y = m
    rnd = random.Random(seed)
    # Schlagschatten der ganzen Tafel
    fill(c, rect(X - 4, Y + 4, w + 8, h + 6), '#000000', alpha=.6, blur=10)
    # Fläche: Verlauf, Damast, Körnung, Innenschatten, Zierlinie
    body = rect(X + 4, Y + 18, w - 8, h - 22)
    fill(c, body, '#2b2a2c', shader=lin(0, Y, 0, Y + h, ST['body']))
    damask(c, body, X, Y + 18, w, h, tint=ST.get('damask', '#ffffff'), alpha=.03)
    noise(c, body, 0.10, freq=0.012, seed=seed, octaves=4)
    noise(c, body, 0.08, freq=0.3, seed=seed + 1)
    c.save(); c.clipPath(body, doAntiAlias=True)
    fill(c, body, '#000000', shader=rad(X + w / 2, Y + h * .45, max(w, h) * .75, ['#00000000', '#00000000', '#00000080'], [0, .55, 1]))
    c.restore()
    inner_shadow(c, body, 9, .8)
    inner_border(c, X + 4, Y + 22, w - 8, h - 30, MET, inset=10)
    # Seitenleisten mit Gravur und Nieten
    for side in (0, 1):
        sx = X - 7 if side == 0 else X + w - 7
        bar = rect(sx, Y + 18, 14, h - 22)
        fill(c, tr(bar, 2, 2), '#000000', alpha=.5, blur=3)
        ink(c, bar, 4.5, INK)
        metal_fill(c, bar, MET, False, seed + side)
        groove(c, [(sx + 3.5, Y + 24), (sx + 3.5, Y + h - 10)], MET, .8)
        groove(c, [(sx + 10.5, Y + 24), (sx + 10.5, Y + h - 10)], MET, .8)
        c.save(); c.clipPath(rect(sx + 4.5, Y + 30, 5, h - 50), doAntiAlias=True)
        scrolls(c, Y + 30, Y + h - 20, sx + 7, 2.2, MET, period=22, vertical=True)
        c.restore()
        yy = Y + 60
        while yy < Y + h - 40:
            rivet(c, sx + 7, yy, 2.4, MET); yy += 90
    # untere Leiste
    bot = poly([(X - 12, Y + h + 4), (X + 2, Y + h - 10), (X + w - 2, Y + h - 10), (X + w + 12, Y + h + 4)])
    fill(c, tr(bot, 0, 3), '#000000', alpha=.5, blur=3)
    ink(c, bot, 4.5, INK); metal_fill(c, bot, MET, True, seed + 5)
    groove(c, [(X + 6, Y + h - 5), (X + w - 6, Y + h - 5)], MET, .8)
    c.save(); c.clipPath(bot, doAntiAlias=True)
    scrolls(c, X + 20, X + w - 20, Y + h - 1, 2.0, MET, period=26)
    c.restore()
    # Eckbeschläge unten
    corner(c, X - 4, Y + h - 2, MET, 1, -1, 30)
    corner(c, X + w + 4, Y + h - 2, MET, -1, -1, 30)
    # obere Leiste: dicker Balken mit Gravur, Endstücke
    top = rect(X - 14, Y - 14, w + 28, 26)
    fill(c, tr(top, 0, 4), '#000000', alpha=.6, blur=5)
    ink(c, top, 5, INK)
    metal_fill(c, top, MET, True, seed + 9)
    groove(c, [(X - 10, Y - 9), (X + w + 10, Y - 9)], MET, .9)
    groove(c, [(X - 10, Y + 7), (X + w + 10, Y + 7)], MET, .9)
    c.save(); c.clipPath(rect(X - 10, Y - 8, w + 20, 14), doAntiAlias=True)
    scrolls(c, X - 4, X + w + 4, Y - 1, 4.0, MET, period=34)
    c.restore()
    line(c, [(X - 10, Y - 12.5), (X + w + 10, Y - 12.5)], 1.2, MET['glint'], alpha=.9)
    for sx in (X - 4, X + w + 4):
        rivet(c, sx, Y - 1, 3, MET)
    finial(c, X - 16, Y - 1, MET, flip=True)
    finial(c, X + w + 16, Y - 1, MET)
    # Zierstreifen unter der Leiste
    strip = rect(X + 2, Y + 12, w - 4, 10)
    ink(c, strip, 3.6, INK)
    fill(c, strip, ST['strip'][0], shader=lin(0, Y + 12, 0, Y + 22, [ST['strip'][2], ST['strip'][0], ST['strip'][0], ST['strip'][1]], [0, .25, .6, 1]))
    noise(c, strip, .25, freq=.3, seed=seed + 4)
    xx = X + 18
    mark = ST['marks']
    while xx < X + w - 18:
        if mark == 'ticks':
            for k in (0, 5):
                line(c, [(xx + k, Y + 14), (xx + k + rnd.uniform(-.6, .6), Y + 20)], 1.9, INK)
            xx += rnd.choice([26, 30, 34])
        elif mark == 'diamonds':
            d = diamond(xx, Y + 17, 3.6); ink(c, d, 1.4, INK); fill(c, d, MET['light']); fill(c, diamond(xx - .8, Y + 16.2, 1.2), '#ffffff', alpha=.8); xx += 24
        elif mark == 'rivets':
            rivet(c, xx, Y + 17, 2.2, MET); xx += 20
        elif mark == 'dial':
            big = (int((xx - X) / 12) % 5) == 0
            line(c, [(xx, Y + 13), (xx, Y + (21 if big else 17))], 1.8 if big else 1.1, INK); xx += 12
        else:
            line(c, [(xx - 6, Y + 20), (xx, Y + 14), (xx + 6, Y + 20)], 1.6, INK); xx += 22
    if ST.get('cartouche', True):
        cartouche(c, X + w / 2, Y - 1, MET, ST.get('gem', '#c0141c'))
    if decor:
        ST['decor'](c, X, Y, w, h, seed)
    save(s, fn)

# ---------- Lebensbalken ----------
def hp_frame(fn, w=214, h=22):
    m = 30; s, c = surface(w + 2 * m, h + 2 * m); X = m; Y = m
    outer = rect(X, Y, w, h)
    ink(c, outer, 5, INK)
    band = op(outer, rect(X + 4, Y + 4, w - 8, h - 8), '-')
    cel(c, band, '#9b8b55', '#4e4628', '#e2d49a', d=(0, 2), tex=0.22)
    fill(c, rect(X + 4, Y + 4, w - 8, h - 8), '#050304')
    ink(c, rect(X + 4, Y + 4, w - 8, h - 8), 1.2, INK)
    # Ranke links oben
    curl = svg('M%f %f C%f %f %f %f %f %f C%f %f %f %f %f %f' % (X + 2, Y - 1, X - 2, Y - 10, X + 8, Y - 14, X + 14, Y - 8, X + 18, Y - 4, X + 26, Y - 6, X + 30, Y - 2))
    ink(c, curl, 4, INK); line_c = skia.Paint(AntiAlias=True, Color=C(GOLD['base']), Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, StrokeCap=skia.Paint.kRound_Cap); c.drawPath(curl, line_c)
    curl2 = tr(curl, 0, 0); m2 = skia.Matrix(); m2.setScale(-1, 1, X + w / 2, 0); curl2.transform(m2)
    ink(c, curl2, 4, INK); c.drawPath(curl2, line_c)
    leaf(c, X - 4, Y + h * .45, 200, L=12, wdt=5); leaf(c, X - 2, Y + h * .65, 150, L=10, wdt=4.5)
    save(s, fn)

def hp_fill(fn, w=204, h=14, colors=('#d03a34', '#a52624', '#7a1816'), tip='#ff2a22'):
    s, c = surface(w, h)
    r = rect(0, 0, w, h)
    fill(c, r, colors[0], shader=lin(0, 0, 0, h, list(colors)))
    fill(c, rect(0, 1.5, w, 2), '#ffffff', alpha=.22)
    noise(c, r, 0.18, freq=.1)
    fill(c, rect(w - 3, 0, 3, h), tip)
    save(s, fn)

# ---------- Kugeln über Türen ----------
def orb(fn, color, symbol, elite=False, W=96):
    H = W * 1.5; s, c = surface(W + 40, H + 40); ox = 20; oy = 20
    cx = ox + W / 2; R = W * 0.36; cy = oy + H * 0.47
    glow(c, circle(cx, cy, R * 1.25), color, R * .5, 0.55)
    # Bügel hinten
    for sgn in (-1, 1):
        arc = svg('M%f %f C%f %f %f %f %f %f' % (cx + sgn * R * .55, cy - R * 1.05, cx + sgn * R * 1.55, cy - R * .6, cx + sgn * R * 1.55, cy + R * .7, cx + sgn * R * .55, cy + R * 1.15))
        ink(c, arc, 7, INK)
        pt = skia.Paint(AntiAlias=True, Color=C(GOLD['shade']), Style=skia.Paint.kStroke_Style, StrokeWidth=3.2, StrokeCap=skia.Paint.kRound_Cap); c.drawPath(arc, pt)
    # Glas
    g = circle(cx, cy, R)
    ink(c, g, 6, INK)
    fill(c, g, color, shader=rad(cx, cy + R * .12, R * 1.05, [mix(color, '#ffffff', .55), color, mix(color, '#05030a', .6), '#05030a'], [0, .32, .72, 1]))
    noise(c, g, 0.12, freq=.08)
    # Innenschein und Spiegelung
    fill(c, op(g, tr(g, -R * .18, -R * .18), '-'), '#000000', alpha=.35)
    fill(c, tr(oval(-R * .26, -R * .12, R * .52, R * .24), cx - R * .42, cy - R * .5, rot=-35), '#ffffff', alpha=.85)
    fill(c, circle(cx - R * .1, cy - R * .62, R * .06), '#ffffff', alpha=.7)
    painted_icon(c, symbol, cx, cy + R * .05, R * 1.05, mix(color, '#ffffff', .85), mix(color, '#ffffff', .35), '#ffffff', glow_col='#ffffff')
    # Deckel mit Ring
    cap = svg('M%f %f L%f %f L%f %f L%f %f Z' % (cx - R * .62, cy - R * .92, cx - R * .38, cy - R * 1.22, cx + R * .38, cy - R * 1.22, cx + R * .62, cy - R * .92))
    ring = op(circle(cx, cy - R * 1.42, R * .2), circle(cx, cy - R * 1.42, R * .1), '-')
    for p in (ring, cap):
        ink(c, p, 5, INK); cel(c, p, GOLD['base'], GOLD['shade'], GOLD['light'], d=(2, 2), tex=.2)
    band = rect(cx - R * .7, cy - R * .98, R * 1.4, R * .14)
    ink(c, band, 4, INK); cel(c, band, '#3a2c1a', '#1a120a', '#7a6040', d=(0, 1.5))
    # Sockel
    base = svg('M%f %f H%f L%f %f H%f Z' % (cx - R * .6, cy + R * 1.0, cx + R * .6, cx + R * .9, cy + R * 1.32, cx - R * .9))
    ink(c, base, 5, INK); cel(c, base, GOLD['base'], GOLD['shade'], GOLD['light'], d=(0, 2.5), tex=.2)
    foot = rect(cx - R * .95, cy + R * 1.32, R * 1.9, R * .14)
    ink(c, foot, 4, INK); cel(c, foot, '#3a2c1a', '#1a120a', '#7a6040', d=(0, 1.5))
    if elite:
        d = diamond(cx + R * .95, cy - R * .7, R * .26)
        glow(c, d, '#ff3a2a', 6, .9); ink(c, d, 4, INK); cel(c, d, '#d8241c', '#7a0a0a', '#ff9a80', d=(1.5, 1.5))
    save(s, fn)

# ---------- Kleinteile ----------
def medal(fn, symbol, color='#6a5878', size=42):
    pad = 10; W = size + 2 * pad; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    o = circle(cx, cy, r + 1.5); fill(c, o, INK)
    ringp = op(circle(cx, cy, r), circle(cx, cy, r - 3.5), '-')
    cel(c, ringp, GOLD['base'], GOLD['shade'], GOLD['light'], d=(1.5, 1.5), tex=.2)
    inner = circle(cx, cy, r - 4.5)
    fill(c, inner, color, shader=rad(cx - 3, cy - 4, r, [mix(color, '#ffffff', .35), color, mix(color, '#000000', .6)]))
    painted_icon(c, symbol, cx, cy, size * .55, '#efe8f4', '#9a8aa8', '#ffffff')
    save(s, fn)

def coin_icon(fn, size=22):
    pad = 6; W = size + 2 * pad; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    co = circle(cx, cy, r); ink(c, co, 2.6, INK)
    cel(c, co, '#e6b030', '#9a6410', '#fff0a0', d=(1.6, 1.6), tex=.2)
    ink(c, circle(cx, cy, r * .62), 1.4, '#7a4a08')
    fill(c, icon_at(IC.bell(), cx, cy, r * 1.0), '#8a5a0a', alpha=.8)
    save(s, fn)

def currency_icon(fn, symbol, color, size=22):
    pad = 6; W = size + 2 * pad; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    co = circle(cx, cy, r); ink(c, co, 2.4, INK)
    ringp = op(co, circle(cx, cy, r - 2.2), '-'); cel(c, ringp, GOLD['base'], GOLD['shade'], GOLD['light'], d=(1, 1))
    fill(c, circle(cx, cy, r - 2.2), color, shader=rad(cx - 2, cy - 2, r, [mix(color, '#ffffff', .5), color, mix(color, '#000000', .55)]))
    painted_icon(c, symbol, cx, cy, size * .6, '#ffffff', mix(color, '#ffffff', .4), '#ffffff', outline=1.3)
    save(s, fn)

def gem(fn, size=26):
    W = size + 12; s, c = surface(W * .8, W); cx = W * .4; cy = W / 2
    p = poly([(cx, cy - size / 2), (cx + size * .36, cy), (cx, cy + size / 2), (cx - size * .36, cy)])
    ink(c, p, 3, INK)
    fill(c, p, '#c9a54a')
    q = poly([(cx, cy - size / 2 + 3), (cx + size * .36 - 3, cy), (cx, cy + size / 2 - 3), (cx - size * .36 + 3, cy)])
    fill(c, q, '#e02a1a', shader=rad(cx, cy + 2, size * .5, ['#ffd0a0', '#ff4a22', '#a01008', '#3a0404'], [0, .25, .65, 1]))
    fill(c, poly([(cx, cy - size / 2 + 3), (cx - size * .36 + 3, cy), (cx, cy)]), '#ffffff', alpha=.25)
    save(s, fn)

def token(fn, color='#c27a3a', size=17):
    pad = 5; W = size + 2 * pad; s, c = surface(W, W); cx = cy = W / 2; r = size / 2
    o = circle(cx, cy, r); ink(c, o, 2.4, INK)
    ringp = op(o, circle(cx, cy, r - 2), '-'); cel(c, ringp, GOLD['base'], GOLD['shade'], GOLD['light'], d=(1, 1))
    fill(c, circle(cx, cy, r - 2), color, shader=rad(cx - 1.5, cy - 2, r, ['#ffe4b8', color, mix(color, '#000000', .6)]))
    save(s, fn)

def keycap(fn, w=30, h=22):
    s, c = surface(w + 8, h + 8)
    r = skia.Path(); r.addRoundRect(skia.Rect.MakeXYWH(4, 4, w, h), 4, 4)
    ink(c, r, 2.4, INK); cel(c, r, '#e8e2d6', '#8f877a', '#ffffff', d=(0, 2.5), tex=.12)
    save(s, fn)

def banner(fn, w=980, h=92):
    m = 90; s, c = surface(w + 2 * m, h + 2 * m); X = m; Y = m
    body = rect(X, Y, w, h)
    fill(c, body, '#100e11', shader=lin(0, Y, 0, Y + h, ['#1a171b', '#0c0a0d']))
    noise(c, body, .08, freq=.02, octaves=4)
    for yy in (Y, Y + h):
        bar = rect(X - 6, yy - 3, w + 12, 6); ink(c, bar, 4, INK); cel(c, bar, GOLD['base'], GOLD['shade'], GOLD['light'], d=(0, 2))
    for side in (0, 1):
        bx = X - 30 if side == 0 else X + w + 30
        bell_shape(c, bx, Y + 20, 56)
        bell_shape(c, bx + (30 if side == 0 else -30), Y + 48, 38)
        for k in range(5):
            leaf(c, bx + (side * -2 + 1) * (8 + k * 7), Y + 62 + k * 6, (20 if side == 0 else 160) + k * 8, L=16, wdt=6.5)
    save(s, fn)

def boss_bar(fn, w=500, h=8):
    m = 16; s, c = surface(w + 2 * m, h + 2 * m); X = m; Y = m
    o = rect(X, Y, w, h); ink(c, o, 4, INK)
    band = op(o, rect(X + 2, Y + 2, w - 4, h - 4), '-'); cel(c, band, '#9b8b55', '#4e4628', '#e2d49a', d=(0, 1))
    fill(c, rect(X + 2, Y + 2, w - 4, h - 4), '#050304')
    for side in (0, 1):
        x = X - 6 if side == 0 else X + w + 6
        d = diamond(x, Y + h / 2, 7); ink(c, d, 3, INK); cel(c, d, GOLD['base'], GOLD['shade'], GOLD['light'], d=(1, 1))
    save(s, fn)

def emblem(fn, god, size=230):
    W = size + 80; s, c = surface(W, W); cx = cy = W / 2; col = GODS[god]
    glow(c, circle(cx, cy, size * .42), col, size * .2, .55)
    p = IC.GOD_ICON[god]()
    painted_icon(c, p, cx, cy, size * .8, mix(col, '#ffffff', .25), mix(col, '#000000', .35), mix(col, '#ffffff', .75), outline=size * .035, glow_col=col)
    save(s, fn)

ORBS = {
    'gold': ('#e8b23a', IC.coin_mark), 'erinnerung': ('#5fc8ff', IC.bell), 'relikt': ('#9b6bd8', IC.watch),
    'heilung': ('#e04a5a', IC.potion), 'stufe': ('#e8e2d4', IC.arrow), 'laden': ('#d8a24a', IC.bag),
    'ruhe': ('#ffcf7a', IC.candle), 'begegnung': ('#5ad0a0', IC.keyhole), 'elite': ('#ff5a3a', IC.crown), 'boss': ('#c0141c', IC.tower),
}

def main(out):
    os.makedirs(out, exist_ok=True); J = lambda n: os.path.join(out, n)
    for g in GODS:
        slot(J('slot_%s.png' % g.lower()), g)
        orb(J('orb_segen_%s.png' % g.lower()), GODS[g], IC.GOD_ICON[g]())
        emblem(J('emblem_%s.png' % g.lower()), g)
    for k, f in {'angriff': IC.l_sabre, 'special': IC.l_burst, 'ultimate': IC.l_bell, 'silberkeil': IC.l_wedge, 'dash': IC.l_dash, 'anrufung': IC.l_bell}.items():
        slot(J('slot_leer_%s.png' % k), empty_icon=f())
    slot(J('slot_leer.png'))
    rarity_stripe(J('slot_seltenheit.png'))
    for k, (col, f) in ORBS.items():
        orb(J('orb_%s.png' % k), col, f(), elite=k in ('elite', 'boss'))
    hp_frame(J('hp_rahmen.png')); hp_fill(J('hp_fuellung.png'))
    hp_fill(J('ruestung_fuellung.png'), h=6, colors=('#ffffff', '#d8e2ec', '#9aaabb'), tip='#ffffff')
    for k, (f, col) in {'ducat': (IC.coin_mark, '#7a5a2a'), 'gloves': (IC.glove, '#5a4a3a'), 'heart': (IC.heart, '#6a2a30'),
                        'mirror': (IC.mirror, '#4a5a6a'), 'rosary': (IC.beads, '#3a3040'), 'vial': (IC.potion, '#3a5a4a'),
                        'watch': (IC.watch, '#6a5878'), 'whistle': (IC.whistle, '#5a5040')}.items():
        medal(J('relikt_%s.png' % k), f(), col)
    coin_icon(J('waehrung_gold.png')); currency_icon(J('waehrung_erinnerung.png'), IC.bell(), '#3a8fc8')
    gem(J('silberkeil.png')); token(J('atemzug.png')); keycap(J('taste.png'))
    banner(J('banner.png')); boss_bar(J('bossleiste.png'))
    for name, (w, h) in {'pause': (364, 440), 'segen': (800, 500), 'inventar': (1120, 588), 'talente': (900, 540), 'einstellungen': (600, 580), 'station': (600, 580), 'steuerung': (500, 540)}.items():
        panel(J('tafel_' + name + '.png'), w, h, style=name if name != 'steuerung' else 'einstellungen', seed=len(name))

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'out')
