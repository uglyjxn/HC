# Malt die Grafiken der Run-Karte nach assets/map/ (Häuser, Dom, Siegel).
# Stil wie district/*.png: dunkle Tuschekontur, senkrechte Tonbänder, Pinselkratzer, warme Fenster.
# Dom und Siegel entstehen aus den Overhaul-Grafiken assets/hub/wall.png und district/rug_*.png.
# Aufruf aus dem Projektordner:  python tools/build_map.py   (braucht pillow und numpy)
from pathlib import Path
import random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "map"
OUT.mkdir(parents=True, exist_ok=True)
S = 3  # Überabtastung
INK = (16, 15, 24, 255)
SNOW = [(196, 212, 236), (160, 182, 216), (226, 236, 250)]
BRASS = (201, 165, 74, 255)


def shade(col, k):
	return tuple(max(0, min(255, int(c * k))) for c in col[:3]) + (255,)


class Sheet:
	def __init__(self, w, h, seed):
		self.w, self.h = w, h
		self.im = Image.new("RGBA", (w * S, h * S))
		self.d = ImageDraw.Draw(self.im)
		self.r = random.Random(seed)

	def pts(self, p):
		return [(x * S, y * S) for x, y in p]

	def poly(self, p, fill, line=INK, width=2.2):
		self.d.polygon(self.pts(p), fill=fill)
		if line:
			q = self.pts(p)
			self.d.line(q + [q[0], q[1]], fill=line, width=int(width * S), joint="curve")

	def line(self, p, col, width=1.6):
		self.d.line(self.pts(p), fill=col, width=max(1, int(width * S)), joint="curve")

	def dot(self, x, y, rx, ry, fill, line=None, width=1.5):
		self.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=fill, outline=line, width=int(width * S))

	# Fläche mit Tonbändern und Kratzern, auf ein Vieleck beschnitten.
	def paint(self, p, base, rows=0, line=INK):
		mask = Image.new("L", self.im.size)
		ImageDraw.Draw(mask).polygon(self.pts(p), fill=255)
		x0, x1 = min(q[0] for q in p), max(q[0] for q in p)
		y0, y1 = min(q[1] for q in p), max(q[1] for q in p)
		lay = Image.new("RGBA", self.im.size, shade(base, 1))
		d = ImageDraw.Draw(lay)
		x = x0
		while x < x1:
			w = self.r.uniform(4, 13)
			d.rectangle([x * S, y0 * S, (x + w) * S, y1 * S], fill=shade(base, self.r.uniform(0.82, 1.16)))
			x += w
		if rows:
			y, odd = y1, 0
			while y > y0:
				for k in range(int((x1 - x0) / 9) + 3):
					bx = x0 - 6 + k * 9 + odd * 4.5
					d.rounded_rectangle([bx * S, (y - rows) * S, (bx + 9) * S, y * S], 2 * S, fill=shade(base, self.r.uniform(0.78, 1.2)), outline=shade(base, 0.45), width=S)
				y -= rows
				odd ^= 1
		for _ in range(int((x1 - x0) * (y1 - y0) / 34)):
			sx, sy, n = self.r.uniform(x0, x1), self.r.uniform(y0, y1), self.r.uniform(2, 7)
			d.line([sx * S, sy * S, (sx + n) * S, (sy + self.r.uniform(-1, 1)) * S], fill=shade(base, self.r.choice([0.5, 0.6, 1.45, 1.6])), width=int(0.8 * S))
		self.im.paste(lay, (0, 0), mask)
		self.d = ImageDraw.Draw(self.im)
		if line:
			self.line(list(p) + [p[0], p[1]], line, 2.2)

	# Schneewulst entlang einer Kante, mit unregelmäßiger Unterseite.
	def snow(self, a, b, thick=5):
		n = max(5, int(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 / 5))
		top, low = [], []
		for i in range(n + 1):
			t = i / n
			x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
			k = thick * (0.55 + 0.45 * np.sin(np.pi * t))
			top.append((x, y - k * self.r.uniform(0.55, 0.8)))
			low.append((x, y + k * self.r.uniform(0.2, 1.0)))
		self.poly(top + low[::-1], SNOW[1], INK, 1.5)
		self.poly([(x, y + 0.6) for x, y in top] + [(x, y - thick * 0.25) for x, y in low[::-1]], SNOW[0], None)
		self.line([(x, y + 1.2) for x, y in top], SNOW[2], 1.1)

	def window(self, x, y, w, h, lit):
		arch = [(x, y + h), (x, y + h * 0.35), (x + w / 2, y), (x + w, y + h * 0.35), (x + w, y + h)]
		self.poly(arch, (255, 176, 74, 255) if lit else (22, 27, 42, 255), INK, 2)
		if lit:
			self.poly([(x + w * .25, y + h - 1), (x + w * .25, y + h * .5), (x + w / 2, y + h * .3), (x + w * .75, y + h * .5), (x + w * .75, y + h - 1)], (255, 226, 130, 255), None)
		self.line([(x + w / 2, y), (x + w / 2, y + h)], INK, 1.2)
		self.line([(x, y + h * .58), (x + w, y + h * .58)], INK, 1.2)
		self.line([(x - 1.5, y + h + 1), (x + w + 1.5, y + h + 1)], SNOW[0] + (255,), 1.6)
		if lit:
			self.glows.append((x + w / 2, y + h / 2, w * 2.3))

	glows = ()

	def done(self):
		im = self.im.resize((self.w, self.h), Image.LANCZOS)
		if not self.glows:
			return im
		halo = np.zeros((self.h, self.w), float)
		yy, xx = np.mgrid[0:self.h, 0:self.w]
		for x, y, r in self.glows:
			halo = np.maximum(halo, np.clip(1 - np.hypot(xx - x, yy - y) / r, 0, 1) ** 1.6)
		a = np.asarray(im).astype(float)
		inside = a[..., 3:] / 255
		a[..., :3] += halo[..., None] * np.array([120, 62, 14]) * inside
		return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")


WALLS = [(74, 68, 100), (58, 78, 100), (84, 72, 92), (54, 88, 96)]
ROOFS = [(48, 58, 88), (44, 86, 90), (78, 50, 76), (56, 50, 80)]
WOOD = (134, 84, 50)
CELL = (160, 200)


def house(i):
	s = Sheet(*CELL, 700 + i)
	s.glows = []
	r = s.r
	w = r.choice([88, 100, 112, 124])
	h = r.choice([58, 70, 84])
	x0, x1, y1 = 80 - w / 2, 80 + w / 2, 194
	y0 = y1 - h
	wall, roof = WALLS[i % 4], ROOFS[(i * 3 + i // 4) % 4]
	timber = i % 3 != 1
	gable = i % 2 == 0
	s.dot(80, 193, w * .56, 6, (8, 9, 18, 150))
	peak = y0 - (w * .62 if gable else 40)
	# Schornstein hinter dem Dach
	cx = x0 + w * r.choice([.22, .72])
	s.paint([(cx, y0), (cx, peak + 6), (cx + 13, peak + 6), (cx + 13, y0)], (96, 68, 74), 6)
	s.snow((cx - 2, peak + 6), (cx + 15, peak + 6), 4)
	if gable:
		s.paint([(x0, y1), (x0, y0), (80, peak + 6), (x1, y0), (x1, y1)], wall, 0 if timber else 8)
	else:
		s.paint([(x0, y1), (x0, y0), (x1, y0), (x1, y1)], wall, 0 if timber else 8)
	if timber:
		t = lambda *p: (s.line(p, INK, 5.4), s.line(p, shade(WOOD, 1), 3))
		t((x0 + 3, y0), (x0 + 3, y1)); t((x1 - 3, y0), (x1 - 3, y1)); t((x0, y0 + 2), (x1, y0 + 2)); t((x0, y0 + h * .52), (x1, y0 + h * .52))
		t((x0 + 4, y1), (x0 + 17, y0 + h * .54)); t((x1 - 4, y1), (x1 - 17, y0 + h * .54))
		if gable:
			t((80, peak + 10), (80, y0)); t((80 - w * .22, y0), (80, y0 - w * .26)); t((80 + w * .22, y0), (80, y0 - w * .26))
	else:
		s.line([(x0, y1 - 6), (x1, y1 - 6)], shade(wall, .5), 2)
	n = 3 if w > 105 else 2
	for row in range(2 if h > 60 else 1):
		for k in range(n):
			wx = x0 + w * (k + 1) / (n + 1) - 7
			if row == 1 and k == n // 2:
				continue
			s.window(wx, y0 + 8 + row * (h * .5), 14, min(24, h * .34), r.random() < .52)
	dx = x0 + w * (n // 2 + 1) / (n + 1)
	s.paint([(dx - 9, y1), (dx - 9, y1 - 20), (dx, y1 - 28), (dx + 9, y1 - 20), (dx + 9, y1)], (112, 58, 42))
	s.dot(dx + 5, y1 - 11, 1.6, 1.6, BRASS)
	if gable:
		for a, b in [((x0 - 8, y0 + 7), (80, peak)), ((80, peak), (x1 + 8, y0 + 7))]:
			ox, oy = (0, 10)
			s.paint([a, b, (b[0], b[1] + 12), (a[0] + (7 if a[0] < 80 else 0), a[1] + 8), a] if a[0] < 80 else [a, b, (b[0] - 7, b[1] + 8), (a[0], a[1] + 12)], roof)
			s.snow(a, b, 7)
		s.dot(80, peak + w * .30, 7, 7, (255, 190, 88, 255) if r.random() < .6 else (22, 27, 42, 255), INK, 2)
	else:
		s.paint([(x0 - 9, y0 + 6), (x0 + 15, peak), (x1 - 15, peak), (x1 + 9, y0 + 6)], roof, 8)
		s.snow((x0 + 13, peak), (x1 - 13, peak), 9)
		s.snow((x0 - 8, y0 + 6), (x1 + 8, y0 + 6), 4)
		if w > 105:
			gx = 80 + r.choice([-22, 22])
			s.paint([(gx - 11, y0 - 5), (gx - 11, y0 - 20), (gx, y0 - 33), (gx + 11, y0 - 20), (gx + 11, y0 - 5)], wall)
			s.window(gx - 5, y0 - 22, 10, 14, True)
			s.snow((gx - 13, y0 - 19), (gx, y0 - 34), 4); s.snow((gx, y0 - 34), (gx + 13, y0 - 19), 4)
	return s.done()


def tree(i):
	s = Sheet(*CELL, 40 + i)
	s.dot(80, 193, 26, 5, (8, 9, 18, 150))
	if i % 2:  # verschneite Tanne
		for k in range(4):
			y, w = 178 - k * 24, 40 - k * 8
			s.paint([(80 - w, y), (80, y - 44), (80 + w, y), (80, y + 5)], (38, 74, 82))
			s.snow((80 - w * .9, y - 2), (80 - 2, y - 41), 5)
		s.paint([(76, 193), (76, 181), (84, 181), (84, 193)], WOOD)
	else:  # kahler Baum
		def branch(x, y, dx, dy, w, n):
			s.line([(x, y), (x + dx, y + dy)], INK, w + 2.4); s.line([(x, y), (x + dx, y + dy)], (74, 60, 78, 255), w)
			if n:
				for side in (-1, 1):
					branch(x + dx, y + dy, dx * .6 + side * s.r.uniform(9, 17), dy * .74, w * .66, n - 1)
			else:
				s.line([(x + dx * .3, y + dy * .3 - 2), (x + dx, y + dy - 2)], SNOW[0] + (255,), 1.6)
		branch(80, 193, 0, -46, 8, 3)
	return s.done()


def dom():
	# Fassade aus den Hofmodulen: unten Tor zwischen Fenstern, darüber Türme mit eigenen Helmen.
	wall = Image.open(ROOT / "assets/hub/wall.png").convert("RGBA")
	gate, glass = wall.crop((0, 0, 724, 724)), wall.crop((724, 0, 1448, 724))
	W, H = 900, 760
	im = Image.new("RGBA", (W, H))
	put = lambda src, x, y, w, h: im.alpha_composite(src.resize((w, h), Image.LANCZOS), (x, y))
	tower = glass.crop((238, 0, 492, 724))
	s = Sheet(W, H, 9)
	for x in (110, 600):  # Turmhelme
		s.paint([(x - 14, 212), (x + 95, 6), (x + 204, 212)], (62, 58, 98), 13)
		s.paint([(x + 95, 6), (x + 204, 212), (x + 112, 212)], (44, 42, 76), 13)
		s.snow((x - 14, 211), (x + 94, 8), 10); s.snow((x + 95, 8), (x + 204, 211), 5); s.snow((x - 16, 214), (x + 206, 214), 9)
	s.paint([(292, 330), (450, 178), (608, 330)], (62, 58, 98), 13)
	s.snow((290, 331), (450, 177), 11); s.snow((450, 177), (610, 331), 11)
	for x in (0, 760):  # Strebewerk
		s.paint([(x + 10, 480), (x + 70, 424), (x + 130, 480)], (56, 52, 88), 13)
		s.snow((x + 8, 481), (x + 70, 423), 8); s.snow((x + 70, 423), (x + 132, 481), 8)
	im.alpha_composite(s.done())
	put(glass.crop((62, 0, 262, 724)), 0, 480, 114, 280); put(glass.crop((468, 0, 668, 724)), 786, 480, 114, 280)
	for x in (110, 600):
		put(tower, x, 214, 190, 280)
		put(tower, x, 488, 190, 272)
	put(glass, 290, 330, 320, 180)
	put(gate, 290, 440, 320, 320)
	d = ImageDraw.Draw(im)
	for x in (205, 695, 450):
		y = 6 if x != 450 else 176
		d.line([x, y - 6 if y > 6 else 0, x, y + 10], fill=BRASS, width=5)
	# Nachtfärbung, damit der Dom im Dunkel der Karte sitzt.
	a = np.asarray(im).astype(float)
	fade = np.linspace(1.0, .82, H)[:, None, None]
	a[..., :3] = a[..., :3] * np.array([.80, .80, .94]) * fade
	return Image.fromarray(np.clip(a, 0, 255).astype("uint8"), "RGBA")


def seal(name, r, size=220):
	im = Image.open(ROOT / f"district/rug_{name}.png").convert("RGBA")
	cx, cy = im.width // 2, im.height // 2
	back = Image.new("RGBA", (size, size), (13, 18, 30, 255))
	back.alpha_composite(im.crop((cx - r, cy - r, cx + r, cy + r)).resize((size, size), Image.LANCZOS))
	mask = Image.new("L", (size * 4, size * 4))
	ImageDraw.Draw(mask).ellipse((6, 6, size * 4 - 6, size * 4 - 6), fill=255)
	back.putalpha(mask.resize((size, size), Image.LANCZOS))
	return back


def portrait(size=160):
	# Elias als runde Standortmarke.
	im = Image.open(ROOT / "ui_preview/elias_kopf.png").convert("RGBA")
	back = Image.new("RGBA", (size, size), (20, 48, 57, 255))
	k = int(size * 1.2)
	back.alpha_composite(im.resize((k, k), Image.LANCZOS).crop((k // 2 - size // 2, int(k * .08), k // 2 + size // 2, int(k * .08) + size)))
	mask = Image.new("L", (size * 4, size * 4))
	ImageDraw.Draw(mask).ellipse((6, 6, size * 4 - 6, size * 4 - 6), fill=255)
	back.putalpha(mask.resize((size, size), Image.LANCZOS))
	return back


def prop(x, w):
	# Requisit aus dem Hof, klein gerechnet und mit Fuß auf Zellenhöhe 194.
	im = Image.open(ROOT / "assets/hub/props.png").convert("RGBA").crop((x, 0, x + w, 724))
	im = im.crop(im.getbbox())
	im.thumbnail((156, 184), Image.LANCZOS)
	cell = Image.new("RGBA", CELL)
	cell.alpha_composite(im, ((CELL[0] - im.width) // 2, 196 - im.height))
	return cell


atlas = Image.new("RGBA", (CELL[0] * 8, CELL[1] * 3))
# Dritte Reihe: Laterne, Wasserspeier, Kutsche, Brunnen
for i, (x, w) in enumerate([(70, 353), (423, 467), (890, 703), (1593, 579)]):
	atlas.paste(prop(x, w), (i * CELL[0], 2 * CELL[1]))
for i in range(16):
	atlas.paste(house(i) if i < 12 else tree(i), (i % 8 * CELL[0], i // 8 * CELL[1]))
atlas.save(OUT / "houses.png")
dom().save(OUT / "cathedral.png")
seal("cathedral_gate", 246).save(OUT / "seal_boss.png")
seal("graveyard", 150).save(OUT / "seal_grim.png")
portrait().save(OUT / "elias.png")
