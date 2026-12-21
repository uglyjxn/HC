"""Symbole als Silhouetten im 100er-Raster. Eigene Formen, nichts aus Hades."""
from paint import *

def bolt():
    return svg('M60 2 L20 56 H45 L34 98 L82 36 H56 L70 2 Z')

def flame():
    outer = svg('M50 2 C60 24 84 36 84 62 C84 84 68 98 50 98 C32 98 16 86 16 64 C16 46 28 36 34 26 C37 40 41 47 47 50 C44 32 42 16 50 2 Z')
    return outer

def flame_inner():
    return svg('M50 46 C56 58 68 64 68 76 C68 88 60 94 50 94 C40 94 32 88 32 78 C32 70 38 64 42 58 C44 66 46 70 50 70 C48 62 47 54 50 46 Z')

def feather():
    body = svg('M88 6 C54 6 26 32 18 72 L12 90 L26 84 C62 80 86 48 88 6 Z')
    cut = svg('M44 52 L62 38 L58 46 Z')
    return op(body, cut, '-')

def feather_quill():
    return stroke_to_fill(svg('M10 94 L62 36'), 4)

def snow():
    parts = [circle(50, 50, 9)]
    for a in range(0, 360, 60):
        for seg in ('M50 50 V8', 'M50 24 L38 13', 'M50 24 L62 13', 'M50 38 L42 31', 'M50 38 L58 31'):
            parts.append(tr(stroke_to_fill(svg(seg), 8 if seg.endswith('V8') else 6.5), rot=a, cx=50, cy=50))
    return union(*parts)

def snake():
    body = stroke_to_fill(svg('M24 92 C6 80 14 56 38 56 C62 56 82 46 76 26 C72 12 54 10 46 20'), 13)
    head = svg('M36 10 C44 4 58 8 58 18 C58 28 46 32 38 26 C32 22 32 14 36 10 Z')
    return union(body, head)

def eye():
    out = svg('M4 50 C24 20 76 20 96 50 C76 80 24 80 4 50 Z')
    return op(out, circle(50, 50, 17), '-')

def eye_pupil():
    return circle(50, 50, 9)

def coin():
    return circle(50, 50, 44)

def coin_mark():
    return op(circle(50, 50, 30), circle(50, 50, 24), '-')

def bell():
    body = svg('M50 12 C30 12 22 28 22 46 V62 L10 78 H90 L78 62 V46 C78 28 70 12 50 12 Z')
    loop = stroke_to_fill(svg('M42 12 C42 2 58 2 58 12'), 7)
    clap = circle(50, 86, 9)
    return union(body, loop, clap)

def watch():
    case = circle(50, 56, 38)
    crown = union(rect(43, 6, 14, 12), stroke_to_fill(svg('M40 6 H60'), 6))
    hands = union(stroke_to_fill(svg('M50 56 V32'), 6), stroke_to_fill(svg('M50 56 L66 64'), 6))
    face = op(circle(50, 56, 27), hands, '-')
    return op(union(case, crown), face, '-')

def potion():
    return svg('M40 4 H60 V28 C76 34 86 48 86 64 C86 84 70 98 50 98 C30 98 14 84 14 64 C14 48 24 34 40 28 Z')

def arrow():
    return svg('M50 4 L92 50 H66 V96 H34 V50 H8 Z')

def bag():
    b = svg('M14 36 H86 L78 96 H22 Z')
    h = stroke_to_fill(svg('M32 36 C32 10 68 10 68 36'), 8)
    return union(b, h)

def candle():
    body = rect(36, 46, 28, 50)
    fl = svg('M50 4 C56 16 64 22 64 32 C64 40 58 44 50 44 C42 44 36 40 36 32 C36 24 44 18 50 4 Z')
    return union(body, fl)

def keyhole():
    ring = op(circle(50, 50, 46), circle(50, 50, 36), '-')
    hole = union(circle(50, 40, 12), svg('M42 46 H58 L64 78 H36 Z'))
    return union(ring, hole)

def crown():
    return svg('M8 80 L14 26 L33 50 L50 12 L67 50 L86 26 L92 80 Z M10 86 H90 V96 H10 Z')

def skull():
    head = svg('M50 6 C24 6 10 24 10 46 C10 60 18 70 26 74 V92 H74 V74 C82 70 90 60 90 46 C90 24 76 6 50 6 Z')
    holes = union(oval(24, 38, 20, 22), oval(56, 38, 20, 22), svg('M50 62 L56 74 H44 Z'))
    teeth = union(rect(38, 82, 3, 10), rect(48.5, 82, 3, 10), rect(59, 82, 3, 10))
    return op(op(head, holes, '-'), teeth, '-')

def key():
    bow = op(circle(24, 24, 20), circle(24, 24, 10), '-')
    shaft = stroke_to_fill(svg('M36 36 L88 88'), 10, cap='butt')
    bits = union(stroke_to_fill(svg('M74 74 L64 84'), 9, 'butt'), stroke_to_fill(svg('M84 84 L76 92'), 9, 'butt'))
    return union(bow, shaft, bits)

# Strichsymbole für leere Slots (als Füllform)
def l_sabre():
    return union(stroke_to_fill(svg('M24 76 L80 20'), 7), stroke_to_fill(svg('M14 66 C20 80 30 86 36 86'), 6),
                 stroke_to_fill(svg('M80 20 L88 12'), 4))

def l_burst():
    return stroke_to_fill(svg('M50 8 L58 38 L88 30 L66 52 L84 78 L54 66 L44 94 L38 64 L10 70 L32 50 L14 24 L44 36 Z'), 6)

def l_wedge():
    return stroke_to_fill(svg('M50 8 L76 90 H24 Z M50 34 V72'), 7)

def l_dash():
    return stroke_to_fill(svg('M58 12 A8 8 0 1 1 57.9 12 M48 30 L62 28 L72 42 L84 46 M60 32 L52 52 L64 62 V82 M52 52 L42 74 L28 80 M12 40 H30 M8 52 H24 M14 64 H28'), 7)

def l_bell():
    return stroke_to_fill(svg('M50 14 C34 14 28 28 28 44 V60 L18 74 H82 L72 60 V44 C72 28 66 14 50 14 Z M42 86 H58'), 7)

GOD_ICON = {'Perun': bolt, 'Brigid': flame, 'Morrigan': feather, 'Perchta': snow, 'Veles': snake, 'Wodan': eye}

def tower():
    """Glockenturm mit Spitzdach: Symbol für den Boss."""
    body = svg('M30 98 V44 H70 V98 Z')
    roof = svg('M24 46 L50 4 L76 46 Z')
    win = union(svg('M42 70 V58 C42 52 58 52 58 58 V70 Z'), rect(44, 82, 12, 16))
    clock = op(circle(50, 32, 8), circle(50, 32, 4.5), '-')
    return op(op(union(body, roof), win, '-'), circle(50, 32, 8), '-') if False else op(union(body, roof), union(win, op(circle(50,32,8), circle(50,32,5.5),'-')), '-')

def heart():
    return svg('M50 92 C20 70 6 52 6 32 C6 16 18 6 32 6 C42 6 48 12 50 20 C52 12 58 6 68 6 C82 6 94 16 94 32 C94 52 80 70 50 92 Z')

def mirror():
    glass = op(oval(22, 4, 56, 66), oval(30, 12, 40, 50), '-')
    shine = stroke_to_fill(svg('M38 26 L52 20'), 5)
    handle = svg('M45 68 H55 L58 98 H42 Z')
    return union(glass, shine, handle)

def glove():
    return svg('M30 96 V52 L18 34 C14 28 22 22 27 28 L34 38 V12 C34 6 42 6 42 12 V36 V6 C42 0 52 0 52 6 V36 V10 C52 4 62 4 62 10 V38 V18 C62 12 72 12 72 18 V64 C72 78 66 86 66 96 Z')

def beads():
    parts = [circle(50 + 34 * math.cos(a), 44 + 34 * math.sin(a), 6.5) for a in [i * math.pi * 2 / 12 for i in range(12)] if not (1.2 < a < 1.95)]
    cross = union(rect(46, 72, 8, 26), rect(38, 80, 24, 7))
    return union(cross, *parts)

def whistle():
    tube = svg('M8 40 H62 C80 40 94 52 94 66 C94 82 80 94 64 94 C48 94 38 84 36 70 H8 Z')
    hole = rect(40, 40, 10, 10)
    return op(tube, union(hole, circle(64, 66, 12)), '-')
