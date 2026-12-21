"""Kleine Malbibliothek für die UI-Grafiken (skia, Tusche plus Zellschattierung)."""
import math, re, random
import skia

SS = 2  # Ausgabe in doppelter Auflösung (1280x720-Layout -> 2560x1440)

def C(h, a=255):
    h = h.lstrip('#')
    if len(h) == 8:
        a = int(h[6:8], 16); h = h[:6]
    return skia.Color(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def mix(a, b, t):
    a = a.lstrip('#'); b = b.lstrip('#')
    ca = [int(a[i:i+2], 16) for i in (0, 2, 4)]; cb = [int(b[i:i+2], 16) for i in (0, 2, 4)]
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(ca, cb))

# ---------- SVG-Pfade ----------
_tok = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?')

def svg(d, sx=1, sy=1, ox=0, oy=0):
    """SVG-Pfad (absolut und relativ, inkl. A) in skia.Path. Optional skaliert/verschoben."""
    t = _tok.findall(d); i = 0; p = skia.Path(); cx = cy = 0; sx0 = sy0 = 0; cmd = None; lc = None
    def num():
        nonlocal i
        v = float(t[i]); i += 1; return v
    X = lambda x: x * sx + ox; Y = lambda y: y * sy + oy
    while i < len(t):
        if re.match('[A-Za-z]', t[i]):
            cmd = t[i]; i += 1
        rel = cmd.islower(); c = cmd.upper()
        bx, by = (cx, cy) if rel else (0, 0)
        if c == 'M':
            cx, cy = bx + num(), by + num(); p.moveTo(X(cx), Y(cy)); sx0, sy0 = cx, cy; cmd = 'l' if rel else 'L'
        elif c == 'L':
            cx, cy = bx + num(), by + num(); p.lineTo(X(cx), Y(cy))
        elif c == 'H':
            cx = (cx if rel else 0) + num(); p.lineTo(X(cx), Y(cy))
        elif c == 'V':
            cy = (cy if rel else 0) + num(); p.lineTo(X(cx), Y(cy))
        elif c == 'C':
            x1, y1, x2, y2, x, y = [num() for _ in range(6)]
            x1 += bx; y1 += by; x2 += bx; y2 += by; x += bx; y += by
            p.cubicTo(X(x1), Y(y1), X(x2), Y(y2), X(x), Y(y)); lc = (x2, y2); cx, cy = x, y
        elif c == 'S':
            x2, y2, x, y = [num() for _ in range(4)]
            x2 += bx; y2 += by; x += bx; y += by
            x1, y1 = (2 * cx - lc[0], 2 * cy - lc[1]) if lc else (cx, cy)
            p.cubicTo(X(x1), Y(y1), X(x2), Y(y2), X(x), Y(y)); lc = (x2, y2); cx, cy = x, y
        elif c == 'Q':
            x1, y1, x, y = [num() for _ in range(4)]
            p.quadTo(X(x1 + bx), Y(y1 + by), X(x + bx), Y(y + by)); cx, cy = x + bx, y + by
        elif c == 'A':
            rx, ry, rot, la, sw, x, y = [num() for _ in range(7)]
            x += bx; y += by
            p.arcTo(rx * sx, ry * sy, rot, skia.Path.ArcSize.kLarge_ArcSize if la else skia.Path.ArcSize.kSmall_ArcSize,
                    skia.PathDirection.kCW if sw else skia.PathDirection.kCCW, X(x), Y(y)); cx, cy = x, y
        elif c == 'Z':
            p.close(); cx, cy = sx0, sy0
        if c not in 'CS':
            lc = None
    return p

def tr(path, dx=0, dy=0, s=1, rot=0, cx=0, cy=0):
    m = skia.Matrix()
    m.setTranslate(dx, dy)
    if rot:
        m.preRotate(rot, cx, cy)
    if s != 1:
        m.preScale(s, s, cx, cy)
    q = skia.Path(path); q.transform(m); return q

def op(a, b, kind):
    k = {'-': skia.PathOp.kDifference_PathOp, '&': skia.PathOp.kIntersect_PathOp, '|': skia.PathOp.kUnion_PathOp}[kind]
    r = skia.Op(a, b, k)
    return r if r is not None else skia.Path()

def stroke_to_fill(path, w, cap='round'):
    pt = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                    StrokeCap=skia.Paint.kRound_Cap if cap == 'round' else skia.Paint.kButt_Cap,
                    StrokeJoin=skia.Paint.kRound_Join)
    out = skia.Path(); pt.getFillPath(path, out); return skia.Op(out, out, skia.PathOp.kUnion_PathOp) or out

def union(*ps):
    r = skia.Path(ps[0])
    for q in ps[1:]:
        r = op(r, q, '|')
    return r

def rect(x, y, w, h):
    p = skia.Path(); p.addRect(skia.Rect.MakeXYWH(x, y, w, h)); return p

def circle(x, y, r):
    p = skia.Path(); p.addCircle(x, y, r); return p

def oval(x, y, w, h):
    p = skia.Path(); p.addOval(skia.Rect.MakeXYWH(x, y, w, h)); return p

def poly(pts, close=True):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if close:
        p.close()
    return p

def diamond(cx, cy, r):
    return poly([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)])

# ---------- Malen ----------
def surface(w, h):
    s = skia.Surface(int(w * SS), int(h * SS))
    c = s.getCanvas(); c.clear(skia.ColorTRANSPARENT); c.scale(SS, SS)
    return s, c

def fill(c, path, color, alpha=None, shader=None, blend=None, blur=0):
    pt = skia.Paint(AntiAlias=True, Color=C(color) if isinstance(color, str) else color)
    if alpha is not None:
        pt.setAlphaf(alpha)
    if shader is not None:
        pt.setShader(shader)
    if blend is not None:
        pt.setBlendMode(blend)
    if blur:
        pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    c.drawPath(path, pt)

def ink(c, path, w, color='#0b0708', rough=0.0, alpha=1.0, seed=1):
    pt = skia.Paint(AntiAlias=True, Color=C(color), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                    StrokeJoin=skia.Paint.kRound_Join, StrokeCap=skia.Paint.kRound_Cap)
    pt.setAlphaf(alpha)
    if rough:
        pt.setPathEffect(skia.DiscretePathEffect.Make(6, rough, seed))
    c.drawPath(path, pt)

def line(c, pts, w, color, alpha=1.0, cap=True):
    p = poly(pts, close=False)
    pt = skia.Paint(AntiAlias=True, Color=C(color), Style=skia.Paint.kStroke_Style, StrokeWidth=w,
                    StrokeCap=skia.Paint.kRound_Cap if cap else skia.Paint.kButt_Cap, StrokeJoin=skia.Paint.kRound_Join)
    pt.setAlphaf(alpha); c.drawPath(p, pt)

def lin(x0, y0, x1, y1, cols, pos=None):
    return skia.GradientShader.MakeLinear([skia.Point(x0, y0), skia.Point(x1, y1)], [C(x) for x in cols], pos)

def rad(cx, cy, r, cols, pos=None):
    return skia.GradientShader.MakeRadial(skia.Point(cx, cy), r, [C(x) if isinstance(x, str) else x for x in cols], pos)

def noise(c, path, alpha=0.12, freq=0.06, seed=3, mode=skia.BlendMode.kOverlay, octaves=3):
    c.save(); c.clipPath(path, doAntiAlias=True)
    pt = skia.Paint(Shader=skia.PerlinNoiseShader.MakeFractalNoise(freq / SS, freq / SS, octaves, seed))
    pt.setBlendMode(mode); pt.setAlphaf(alpha)
    b = path.getBounds(); c.drawRect(b.makeOutset(2, 2), pt); c.restore()

def cel(c, path, base, shade, light=None, d=(3, 3), dl=None, shade_alpha=1.0, light_alpha=1.0, tex=0.10, seed=3):
    """Grundfarbe, harte Schattenform (unten rechts), Lichtkante (oben links), Struktur."""
    fill(c, path, base)
    sh = op(path, tr(path, -d[0], -d[1]), '-')
    fill(c, sh, shade, alpha=shade_alpha)
    if light:
        dl = dl or (d[0] * 0.6, d[1] * 0.6)
        li = op(path, tr(path, dl[0], dl[1]), '-')
        fill(c, li, light, alpha=light_alpha)
    if tex:
        noise(c, path, tex, seed=seed)

def glow(c, path, color, r, alpha=0.8):
    fill(c, path, color, alpha=alpha, blur=r)

def save(s, fn):
    img = s.makeImageSnapshot(); img.save(fn, skia.kPNG)
