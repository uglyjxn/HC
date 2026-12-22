"""Rendert Wände, Gewölbeflanke und Boden der Katakomben nach assets/crypt/.

python tools/crypt/build.py [wall vault floor]     ohne Namen alle, rund eine Minute
Nutzt die Figurenschmiede (tools/bestiary/forge.py) und den Baukasten der Requisiten (tools/props/kit.py).
Wand und Flanke zeigt eine Kamera genau von vorn, den Boden eine Kamera genau von oben.
Braucht: numpy numba scikit-image opencv-python-headless pillow imagequant
"""
import math
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools/props'), str(ROOT / 'tools/bestiary')]
import forge  # noqa: E402

OUT = ROOT / 'assets/crypt'


def camera(ground, up):
	forge.GROUND, forge.UP = ground, up
	forge.VIEW = forge.unit((0, -up, ground)).astype(np.float32)


import kit  # noqa: E402
from kit import TAU, Prop, V, ball, box, cyl, ring, spike, tube  # noqa: E402
from models import arch  # noqa: E402
from catacombs import SAND, femur  # noqa: E402

_solid = forge.solid


def solid(prims, k, res):
	"""Sehr dünne Teile fallen sonst durchs Raster."""
	try:
		return _solid(prims, k, res)
	except ValueError:
		return _solid(prims, k, res * .4)


forge.solid = solid


def save(img, name):
	im = Image.fromarray(img)
	try:
		import imagequant
		im = imagequant.quantize_pil_image(im, dithering_level=.4, max_colors=256, min_quality=0, max_quality=98)
	except ImportError:
		pass
	OUT.mkdir(parents=True, exist_ok=True)
	im.save(OUT / f'{name}.png')
	print(name, im.size, flush=True)


# ------------------------------------------------------------------ Wand: drei Felder je 24 x 24 Einheiten
W, H = 24.0, 24.0


def frame(p, seed):
	"""Gemauerter Grund, Pfeiler an beiden Rändern (halb), Sockel und Gesims. Die Felder stoßen nahtlos aneinander."""
	p.each('void', [box((0, 6, H / 2), (W / 2 + 1, .5, H / 2 + 1), bevel=.05)], .4)
	for s in (-1, 1):
		x = s * W / 2
		p.each('stone', [box((x, 1.2, H / 2), (1.15, 1.8, H / 2 + 1), bevel=.2)], .22)
		for z in (2.2, 7.6, 13.2, 18.6):
			p.each('pale', [box((x, .9, z), (1.45, 1.9, .42), bevel=.18)], .15)
		for z, k in ((4.9, 1), (10.4, .95), (15.9, 1)):
			p.skull(x, -.9, z - .9, 1.0 * k, 0)
	p.each('stone', [box((x, .7, .75), (3.0, 1.8, .75), bevel=.2) for x in (-9, -3, 3, 9)], .2)
	p.each('dark', [box((x, .9, H - 1.0), (3.0, 1.9, .8), bevel=.2) for x in (-9, -3, 3, 9)], .2)
	p.each('pale', [box((0, .3, H - 2.05), (W / 2, 1.9, .28), bevel=.1)], .17)


def masonry(p, skip):
	p.wall(-11.2, 11.2, 2.6, 1.6, lambda x: H - 1.8, 'stone', 1.75, 3.3, z0=1.5, skip=skip, alt='dark')


def gate():
	"""Eisernes Gittertor im Spitzbogen, Rahmen aus Gebein, großer Schädel im Schlussstein."""
	p = Prop(91, rim='ff9a48', height=60)
	frame(p, 1)
	hole = lambda x, z: abs(x) < 7.4 and z < 11 or math.hypot(abs(x) + 3.4, max(0, z - 10)) < 10.6
	masonry(p, hole)
	p.each('ember', [box((0, 5.2, 8), (7, .2, 1.1), bevel=.05)], .3)
	p.each('plank', [box((-6 + i * 1.72 + .1, 4.2, 9), (.8, .5, 9.4), bevel=.12) for i in range(8)], .19)
	for z in (3.4, 9.4, 14):
		p.each('iron', [box((0, 3.5, z), (6.8, .3, .42), bevel=.1)], .15)
		p.each('gold', [ball((x, 3.1, z), .3) for x in np.arange(-6, 6.1, 1.5)], .1)
	p.each('void', [box((0, 3.4, 9), (.1, .35, 9.4), bevel=.02)], .1)
	for s in (-1, 1):
		p.each('iron', [ring((s * 1.7, 2.7, 7.4), (0, 1, 0), 1.0, .22)], .1)
		p.skull(s * 1.7, 2.9, 8.0, .75, 0)
	# Bogen: Schenkelknochen quer zur Laibung, darauf Schädel
	n = 15
	for s in (-1, 1):
		for i in range(6):
			z = 2.1 + i * 1.45
			p.each('bone', [ball((s * 7.9, .9, z), (.72, .9, .6)), ball((s * 8.9, .9, z + .1), (.6, .8, .55))], .12)
		for i in range(8):
			a = .02 + i * .145
			c = V(-s * 3.6, .9, 10.6)
			d = V(s * math.cos(a), 0, math.sin(a))
			p.each('bone', [ball(c + d * 11.4, (.75, .9, .75)), ball(c + d * 12.4, (.6, .8, .6))], .12)
	p.skull(0, -.6, 17.0, 1.9, 0)
	for s in (-1, 1):
		femur(p, (s * 1.0, .2, 17.6), (s * 4.6, .4, 20.2), .5)
		p.each('iron', [cyl((s * 9.9, -.6, 7.0), (s * 9.9, -.6, 7.4), 1.0, 1.2, .1), tube([(s * 9.9, 1.2, 5.8), (s * 9.9, -.6, 6.0), (s * 9.9, -.6, 7.0)], .25)], .11)
		p.candle(s * 9.9, -.6, 7.4, 2.2, .55)
	return p


def loculi():
	"""Grabnischen: zwei Reihen Fächer mit Gerippen, Särgen, Urnen und vielen Kerzen."""
	p = Prop(92, rim='ff9a48', height=60)
	frame(p, 2)
	cells = [(-5.4, 2.6), (5.4, 2.6), (-5.4, 11.6), (5.4, 11.6)]
	hole = lambda x, z: any(abs(x - cx) < 4.4 and cz < z < cz + 5.6 or math.hypot((x - cx) / 4.4, (z - cz - 5.4) / 2.4) < 1 and z > cz + 4 for cx, cz in cells)
	masonry(p, hole)
	for i, (cx, cz) in enumerate(cells):
		p.each('ember' if i in (1, 2) else 'fire', [ball((cx + (1.6 if i % 2 else -1.4), 5.4, cz + 2.8), (2.4, .2, 1.8))], .2)
		rim = [(cx - 4.5, 1.6, cz), (cx - 4.5, 1.6, cz + 5)] + [(cx - math.cos(a) * 4.5, 1.6, cz + 5.2 + math.sin(a) * 2.4) for a in np.linspace(0, math.pi, 11)] + [(cx + 4.5, 1.6, cz + 5), (cx + 4.5, 1.6, cz)]
		p.fuse('pale', [tube(rim, .42)], .05, .15)
		p.each('stone', [box((cx, 1.6, cz - .2), (5.0, 1.9, .42), bevel=.15)], .16)
	# Gerippe
	for cx, cz, s in ((-5.4, 2.9, 1), (5.4, 11.9, -1)):
		p.skull(cx - s * 3.0, 1.8, cz + .1, 1.15, 0)
		p.fuse('bone', [tube([(cx - s * 1.9, 2, cz + .9), (cx + s * .8, 2, cz + .7)], .3)], 0, .1)
		p.each('bone', [ring((cx - s * (1.6 - i * .55), 2, cz + 1.0), (1, 0, 0), .85 - .06 * i, .17) for i in range(5)] + [tube([(cx - s * (1.6 - i * .55), .9, cz + .4), (cx - s * (1.5 - i * .55), .8, cz + 1.7)], .17) for i in range(5)], .09)
		femur(p, (cx + s * .9, 1.7, cz + .7), (cx + s * 3.6, 1.5, cz + .6), .33)
		femur(p, (cx + s * .9, 2.4, cz + 1.1), (cx + s * 3.4, 2.4, cz + 1.3), .33)
	# Sarg und Urnen
	p.each('plank', [box((5.6, 2.2, 4.1), (3.5, 1.2, 1.2), bevel=.2)], .16)
	p.each('gold', [box((5.6, .9, 4.2), (.2, .2, .8), bevel=.05), box((5.6, .9, 4.4), (.6, .2, .2), bevel=.05)], .1)
	p.skull(3.6, 1.8, 5.2, .95, 10)
	for x, m, r in ((-7.8, 'brick', 1.0), (-5.6, 'red', 1.25), (-3.2, 'brick', .95)):
		p.fuse(m, [ball((x, 2, 11.9 + r), (r, r, r * 1.05)), cyl((x, 2, 11.9 + r * 1.7), (x, 2, 11.9 + r * 2.5), r * .5, r * .65, .08)], .3, .12)
		p.each('gold', [ring((x, 2, 11.9 + r * 1.1), (0, 0, 1), r * .98, .12)], .09)
	for x, z, hs in ((-1.9, 2.7, (1.4,)), (8.7, 2.7, (2.4, 1.5)), (2.4, 2.7, (1.8,)), (-8.8, 2.7, (2.0,)), (-1.8, 11.7, (2.6,)), (8.7, 11.7, (1.2, 2.2)), (2.0, 11.7, (1.7,)), (-9.2, 11.7, (1.6,)), (5.2, 11.7, (1.0,)), (-4.4, 11.7, (1.1,))):
		p.candles(x - .1, .6, z - .1, hs, 1.1)
	for x in (-9.4, -5.4, -1.4, 1.4, 5.4, 9.4):
		p.fuse('wax', [tube([(x, -.3, 11.2), (x + .1, -.35, 11.2 - p.u(.5, 1.6))], [.28, .1])], 0, .09)
	return p


def skulls():
	"""Beinhauswand: Kreuz und Stundenkranz aus Schädeln zwischen geschichteten Knochen."""
	p = Prop(93, rim='6fae9a', height=60)
	frame(p, 3)
	c = V(0, 1.4, 12.2)
	r = 6.6
	spots = [(math.sin(TAU * i / 13) * r, c[2] + math.cos(TAU * i / 13) * r) for i in range(13)]
	near = lambda x, z: any(math.hypot(x - a, z - b) < 1.35 for a, b in spots) or math.hypot(x, z - c[2]) < 3.0
	z = 2.1
	row = 0
	while z < H - 3:
		x = -10.1 + (row % 2) * .62
		while x < 10.4:
			if not near(x, z):
				k = .56 if abs(math.hypot(x, z - c[2]) - r) > 1.0 else .5
				p.each('bone', [ball((x, 2.0 + p.u(-.15, .15), z), (k * p.u(.95, 1.12), .8, k * p.u(.9, 1.1)))], .12)
			x += 1.24
		z += 1.12
		row += 1
	p.each('dark', [box((0, 3.6, H / 2), (11, .8, H / 2), bevel=.1)], .3)
	for i, (a, b) in enumerate(spots):
		p.skull(a, .9, b - 1.25, 1.22, 0)
	p.each('ember', [ball(c + V(0, 1.0, 0), (2.4, .4, 2.4))], .16)
	p.skull(0, .1, c[2] - 2.1, 2.05, 0)
	for a in (45, 135, 225, 315):
		d = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a)))
		femur(p, c + d * 2.7 - V(0, .4, 0), c + d * 5.2 - V(0, .4, 0), .42)
	for x in (-9.0, 9.0):
		p.each('stone', [box((x, .3, 1.8), (1.5, 1.3, .35), bevel=.12)], .13)
		p.candles(x, -.2, 2.1, (1.4, 2.4, 1.1), .95)
	return p


def tile(make):
	camera(.0001, 1.0)
	p = make()
	s = 724 / W / forge.DENSITY
	return p.image(s, 181, H * s, 0)


def wall(makers=(gate, loculi, skulls)):
	with Pool(3) as pool:
		ims = pool.map(tile, makers)
	im = np.concatenate(ims, 1)[:724]
	# Rand der Felder ist deckend
	back = np.array([12, 11, 24], np.float32)
	a = im[..., 3:].astype(np.float32) / 255
	im = np.dstack([im[..., :3] * a + back * (1 - a), np.full(im.shape[:2], 255.)]).round().astype(np.uint8)
	# Nach oben läuft die Wand in den Schatten des Gewölbes
	y = np.linspace(0, 1, im.shape[0])[:, None, None]
	f = .62 + .38 * np.clip(y / .45, 0, 1)
	im[..., :3] = (im[..., :3] * f).astype(np.uint8)
	save(im, 'wall')


# ------------------------------------------------------------------ Flanke unter dem Plateau, 400 x 324 (doppelt gerendert)
def flank():
	p = Prop(94, rim='4fd8c0', height=60)
	p.each('void', [box((0, 7, 12), (14, .5, 14), bevel=.05)], .4)
	n = 27.0
	hole = lambda x, z: any(abs(x - cx) < 3.6 and 4 < z < 11 or math.hypot(x - cx, z - 11) < 3.6 for cx in (-6.75, 6.75))
	z = 21.6
	p.wall(-13.5, 13.5, 2.4, 2, lambda x: 21.0, 'dark', 2.1, 3.6, z0=5.0, skip=hole, alt='stone')
	p.each('stone', [box((-10.1 + i * 6.75, 1.6, 21.3), (3.3, 2.0, .8), bevel=.25) for i in range(4)], .2)
	for cx in (-6.75, 6.75):
		p.fuse('stone', [tube([(cx - 3.9, 1.6, 5), (cx - 3.9, 1.6, 11)] + [(cx - math.cos(a) * 3.9, 1.6, 11 + math.sin(a) * 3.9) for a in np.linspace(.1, math.pi - .1, 11)] + [(cx + 3.9, 1.6, 11), (cx + 3.9, 1.6, 5)], .7)], 0, .18)
		p.skull(cx, .6, 14.6, 1.1, 0)
		for i in range(5):
			p.skull(cx - 2.6 + i * 1.3, 4 + p.u(-.4, .4), 6.2 + p.u(0, .5), .8, p.u(-25, 25))
		for i in range(7):
			p.each('bone', [ball((cx - 3 + i, 3.2, 5.7), (.5, .6, .45))], .12)
		p.candle(cx + 1.8, 2.8, 7.3, 1.5, .4, 'ghost')
	# Wurzeln und Ketten hängen in die Tiefe
	for x, l in ((-13.0, 9), (-1.2, 13), (.9, 7), (2.4, 10), (11.6, 8)):
		p.fuse('plank', [tube([(x, .4, 21), (x + .7, .2, 21 - l * .35), (x - .3, .3, 21 - l * .7), (x + .4, .3, 21 - l)], [.42, .34, .24, .06])], 0, .12)
	return p


def vault(make=flank):
	camera(.0001, 1.0)
	s = 800 / 27.0 / forge.DENSITY
	im = make().image(s, 200, 22 * s, 0)
	out = np.zeros((648, 800, 4), np.uint8)
	h = min(648, im.shape[0])
	out[:h] = im[:h]
	a = out[..., 3:].astype(np.float32) / 255
	col = out[..., :3] * a + np.array([10, 9, 20]) * (1 - a)
	y = np.linspace(0, 1, 648)[:, None, None]
	fade = np.clip(1 - (y - .30) / .62, 0, 1) ** 1.2
	deep = np.array([6, 24, 30], np.float32)
	col = col * fade * .86 + deep * (1 - fade)
	alpha = np.clip((1 - y) / .22, 0, 1) * 255
	out = np.dstack([col, np.broadcast_to(alpha, (648, 800, 1))]).round().astype(np.uint8)
	out = cv2.resize(out, (400, 324), interpolation=cv2.INTER_AREA)
	save(out, 'vault')


# ------------------------------------------------------------------ Boden, kachelbar
def floor():
	"""Grabplatten im Verband, von oben. Jede Platte am Rand liegt auch auf der Gegenseite."""
	camera(1.0, .0001)
	L = 48.0
	p = Prop(95, rim='3c5a58', height=6)
	rnd = random.Random(7)
	rows = 8
	h = L / rows
	each = []
	for r in range(rows):
		cuts, x = [], (r % 2) * 2.4
		first = x
		while x < first + L - .01:
			w = rnd.choice((4.6, 6.2, 7.8, 9.2))
			w = min(w, first + L - x)
			if first + L - x - w < 3.2:
				w = first + L - x
			cuts.append((x, w))
			x += w
		for x, w in cuts:
			each.append((x + w / 2, (r + .5) * h, w / 2 - .16, h / 2 - .16, rnd.uniform(-.12, .12), rnd.choice(('stone', 'stone', 'dark', 'slab', 'slab')), rnd.random()))
	for cx, cy, a, b, tilt, m, kind in each:
		for ox in (-L, 0, L):
			for oy in (-L, 0, L):
				x, y = cx + ox, cy + oy
				if x + a < -1 or x - a > L + 1 or y + b < -1 or y - b > L + 1:
					continue
				q = (x - L / 2, y - L / 2)
				p.fig.add(p.mat(m), 'root', [box((*q, 0), (a, b, .5), (tilt * 8, tilt * 10, 0), .3)], 0, .24)
				if kind < .13 and a > 2.9:
					p.fig.add(p.mat('dark'), 'root', [tube([(q[0] - a * .6, q[1], .42), (q[0] + a * .6, q[1], .42)], .16), tube([(q[0] + a * .25, q[1] - b * .55, .42), (q[0] + a * .25, q[1] + b * .55, .42)], .16)], 0, .1)
				elif kind < .22 and a > 2.9:
					p.fig.add(p.mat('dark'), 'root', [ring((*q, .42), (0, 0, 1), b * .55, .15), tube([(q[0] - b * .55, q[1], .42), (q[0] + b * .55, q[1], .42)], .13), tube([(q[0], q[1] - b * .55, .42), (q[0], q[1] + b * .55, .42)], .13)], 0, .1)
				elif kind > .8:
					p.fig.add(p.mat('moss'), 'root', [ball((q[0] + a * .8, q[1] - b * .8, .3), (1.1, .5, .3)), ball((q[0] + a * .3, q[1] - b * .95, .3), (.9, .3, .28))], .2, .16)
	pave(p, L)


def pave(p, L):
	n = 1024
	s = n / L / forge.DENSITY
	im = p.image(s, n / 4, n / 4, n / 4)
	a = im[..., 3:].astype(np.float32) / 255
	col = im[..., :3] * a + np.array([9, 9, 18]) * (1 - a)
	save(np.dstack([col, np.full((n, n), 255.)]).round().clip(0, 255).astype(np.uint8), 'floor')


kit.MATS.update(SAND)

if __name__ == '__main__':
	jobs = {'wall': wall, 'vault': vault, 'floor': floor}
	for name in sys.argv[1:] or jobs:
		jobs[name]()
