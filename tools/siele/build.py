"""Rendert Wände, Unterbau, Boden, Steg und Untertasse der Siele nach assets/siele/.

python tools/siele/build.py [wall vault floor bridge saucer]     ohne Namen alle, rund eine Minute
Kamera, Kacheln und Speichern kommen aus tools/crypt/build.py, die Bauteile aus tools/props/sewers.py.
"""
import importlib.util
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('crypt_build', ROOT / 'tools/crypt/build.py')
crypt = importlib.util.module_from_spec(spec)
sys.modules['crypt_build'] = crypt
spec.loader.exec_module(crypt)

import numpy as np  # noqa: E402
import kit  # noqa: E402
from kit import TAU, Prop, V, ball, box, cyl, math, ring, tube  # noqa: E402
from sewers import SIEL, TIDE, cup, gaslamp, grating, voussoirs, waterfall  # noqa: E402

crypt.OUT = ROOT / 'assets/siele'
kit.MATS.update(SIEL)
W, H = 24.0, 24.0


# ------------------------------------------------------------------ Wand: drei Felder je 24 x 24 Einheiten
def frame(p, skip):
	"""Klinker, halbe Pfeiler an beiden Rändern, Sockel, Gesims und ein Kupferrohr. Die Felder stoßen nahtlos aneinander."""
	p.each('void', [box((0, 6, H / 2), (W / 2 + 1, .5, H / 2 + 1), bevel=.05)], .4)
	p.wall(-11.4, 11.4, 2.4, 1.8, lambda x: H - 2.6, 'klinker', 1.24, 2.7, z0=1.4, skip=skip, alt='klinkerd')
	for s in (-1, 1):
		p.each('sims', [box((s * W / 2, .9, 1 + i * 1.95), (1.5 - .14 * (i % 2), 1.6, .9), bevel=.18) for i in range(12)], .18)
	p.each('sims', [box((-10.5 + i * 3, .8, .65), (1.46, 1.5, .7), bevel=.18) for i in range(8)], .17)
	p.each('sims', [box((-10 + i * 4, .6, H - 2.2), (1.96, 1.9, .6), bevel=.18) for i in range(6)], .17)
	p.each('klinkerd', [box((-10.8 + i * 2.4, 1.2, H - .9), (1.12, 1.4, .7), bevel=.12) for i in range(10)], .16)
	p.fuse('rohr', [tube([(-12.6, .1, H - 4.0), (12.6, .1, H - 4.0)], .5)], 0, .15)
	p.each('rohr', [ring((x, .1, H - 4.0), (1, 0, 0), .62, .2) for x in (-9, -3, 3, 9)], .1)


def weeds(p, n=5):
	for _ in range(n):
		x = p.u(-11, 11)
		p.ivy([(x, -.9, H - 2.6), (x + p.u(-.5, .5), -.9, H - 5.4), (x + p.u(-.7, .7), .1, p.u(13, 16.5))], 15, 'algae', .6, .4)
	for _ in range(9):
		p.each('algae', [ball((p.u(-12, 12), -.7, p.u(.1, .9)), (p.u(.5, 1.3), .5, p.u(.25, .5)))], .13)


def gate():
	"""Schleusentor: gemauerter Bogen, eiserne Flügel mit Rädern, Gaslampen."""
	p = Prop(60, rim=TIDE, height=60)
	frame(p, lambda x, z: abs(x) < 7.0 and z < 9.4 or math.hypot(x, max(0, z - 9.2)) < 7.6)
	voussoirs(p, 'sims', 0, 9.2, 8.2, .9, 1.3, 17, 1.9)
	p.each('sims', [box((s * 8.2, .9, 1 + i * 1.72), (1.15, 1.3, .8), bevel=.16) for s in (-1, 1) for i in range(5)], .16)
	voussoirs(p, 'klinkerd', 0, 9.2, 6.6, 2.6, .5, 15, 1.0)
	p.each('tief', [box((0, 5.2, 8), (7, .2, 8.4), bevel=.05)], .3)
	inside = lambda x: math.sqrt(max(.2, 6.4 ** 2 - x * x))
	p.each('iron', [box((x, 3.9, (9.2 + inside(x)) / 2), (.72, .4, (9.2 + inside(x)) / 2 - .1), bevel=.1) for x in np.arange(-5.6, 5.7, 1.6)], .19)
	for z in (2.4, 7.4, 11.6):
		p.each('rohr', [box((s * 3.2, 3.3, z), (2.95 if z < 11 else 2.3, .3, .4), bevel=.1) for s in (-1, 1)], .14)
		p.each('gold', [ball((x, 2.9, z), .24) for x in np.arange(-5.2 if z < 11 else -4, 5.3 if z < 11 else 4.1, 1.3)], .1)
	p.each('void', [box((0, 3.4, 7.6), (.1, .3, 7.4), bevel=.02)], .1)
	for s in (-1, 1):
		p.wheel(s * 3.1, 2.5, 5.0, 1.55, spokes=6, wood='red', rim='red', thick=.26)
		gaslamp(p, s * 10.2, -.4, 10.6, 1.3)
	cup(p, 0, -.6, 18.2, 1.25)
	weeds(p)
	return p


def outfall():
	"""Zwei Rohrmündungen: Aus der einen stürzt Wasser, die andere ist vergittert."""
	p = Prop(61, rim=TIDE, height=60)
	frame(p, lambda x, z: any(math.hypot(x - c, z - 8.4) < 4.1 for c in (-5.6, 5.6)))
	for c in (-5.6, 5.6):
		p.fuse('rohr', [ring((c, 1.6, 8.4), (0, 1, 0), 4.0, .72)], 0, .16)
		p.each('gold', [ball((c + math.cos(a) * 4.0, .9, 8.4 + math.sin(a) * 4.0), .3) for a in np.arange(10) * TAU / 10], .1)
		p.each('tief', [cyl((c, 4.0, 8.4), (c, 4.3, 8.4), 4.0)], .2)
		voussoirs(p, 'sims', c, 8.4, 5.4, 1.5, .8, 11, 1.2, .1, math.pi - .1)
	waterfall(p, -5.6, 6.4, .2, 2.4, .6)
	grating(p, 5.6, 2.2, 4.8, 3.6, 3.6, .95, False)
	p.each('gas', [ball((5.6, 3.9, 7.4), (2.6, .2, 1.6))], .16)
	p.fuse('rohr', [tube([(0, .2, H - 4), (0, .1, 14.4), (0, .1, .3)], .62)], 0, .16)
	p.each('rohr', [ring((0, .1, z), (0, 0, 1), .76, .24) for z in (2.4, 6.0, 15.6)], .1)
	p.wheel(0, -1.0, 9.8, 1.8, spokes=6, wood='red', rim='red', thick=.3)
	for s in (-1, 1):
		gaslamp(p, s * 2.6, -.4, 16.4, 1.1)
	weeds(p, 6)
	return p


def station():
	"""Wärterkammer: Bohlentür, Steigleiter, Fensterschlitz mit Gaslicht."""
	p = Prop(62, rim=TIDE, height=60)
	frame(p, lambda x, z: abs(x) < 3.6 and z < 9 or math.hypot(x, max(0, z - 9)) < 3.6 or abs(abs(x) - 7.4) < 1.9 and 8 < z < 13.6)
	voussoirs(p, 'sims', 0, 9, 4.3, .9, 1.1, 11, 1.4)
	p.each('sims', [box((s * 4.3, .9, 1 + i * 1.7), (1.0, 1.1, .8), bevel=.16) for s in (-1, 1) for i in range(5)], .16)
	p.each('plank', [box((-2.7 + i * 1.08, 3.2, 5.6), (.5, .35, 5.6), bevel=.1) for i in range(6)], .14)
	p.each('rohr', [box((0, 2.7, z), (3.1, .22, .36), bevel=.08) for z in (2.2, 8.4)], .1)
	p.each('gas', [ball((0, 3.0, 11.2), (1.6, .3, .8))], .12)
	for s in (-1, 1):
		x = s * 7.4
		p.each('gas', [box((x, 4.2, 10.6), (1.9, .2, 2.8), bevel=.05)], .2)
		p.fuse('iron', [tube([(x + q, 2.6, 8), (x + q, 2.6, 13.6)], .17) for q in (-1.2, 0, 1.2)] + [tube([(x - 1.9, 2.6, z), (x + 1.9, 2.6, z)], .15) for z in (9.8, 11.8)], 0, .1)
		p.each('sims', [box((x, 1.2, z), (2.5, 1.2, .4), bevel=.14) for z in (7.7, 14.0)], .14)
		for i in range(3):
			cup(p, x - 1.6 + i * 1.6, .4, 8.1, .52, i == 1)
	p.fuse('iron', [tube([(x, -.2, .1), (x, -.2, H - 3)], .2) for x in (9.6, 11.0)] + [tube([(9.6, -.2, z), (11.0, -.2, z)], .15) for z in np.arange(1, H - 3, 1.35)], 0, .1)
	gaslamp(p, 0, -.6, 17.2, 1.3)
	weeds(p)
	return p


def flank():
	"""Unterbau: tiefe Bögen, aus denen das Wasser stürzt."""
	p = Prop(101, rim=TIDE, height=60)
	arches = (-9, 0, 9)
	p.each('void', [box((0, 7, 12), (14, .5, 14), bevel=.05)], .4)
	p.wall(-13.5, 13.5, 1.8, 2, lambda x: 20.6, 'klinkerd', 1.3, 2.7, z0=3, skip=lambda x, z: any(math.hypot(x - c, max(0, z - 12)) < 3.2 for c in arches), alt='klinker')
	p.each('sims', [box((-10.1 + i * 6.75, 1.4, 21.3), (3.32, 2.0, .8), bevel=.22) for i in range(4)], .2)
	for i, c in enumerate(arches):
		voussoirs(p, 'sims', c, 12, 3.8, 1.2, .8, 11, 1.3)
		p.each('tief', [box((c, 5, 9), (3.1, .2, 8), bevel=.05)], .3)
		p.each('sims', [box((c, 1.4, 9.4), (3.1, 1.0, .42), bevel=.12)], .14)
		waterfall(p, c, 10.4, 1, 1.5 if i == 1 else 2.3, .6)
	for _ in range(8):
		x = p.u(-13, 13)
		p.ivy([(x, -.8, 21.4), (x + p.u(-.6, .6), -.3, 18), (x + p.u(-1, 1), .4, p.u(12, 16))], 20, 'algae', .7, .5)
	return p


# ------------------------------------------------------------------ Boden und alles, was flach darauf liegt
def floor():
	"""Hochkant verlegter Klinker, kachelbar."""
	crypt.camera(1.0, .0001)
	L = 48.0
	p = Prop(102, rim='2c7468', height=6)
	rnd = random.Random(7)
	add = lambda mat, prims, k, res: p.fig.add(p.mat(mat), 'root', prims, k, res)
	add('tief', [box((0, 0, -.5), (L / 2 + 1, L / 2 + 1, .4), bevel=.05)], 0, .5)
	n, per = 14, 11
	h, w = L / n, L / per
	for r in range(n):
		for i in range(per):
			x = -L / 2 + (w / 2 if r % 2 else 0) + i * w + w / 2
			mat = rnd.choice(('klinker', 'klinker', 'klinkerd', 'sims' if rnd.random() < .3 else 'klinkerd'))
			tilt = (rnd.uniform(-2.5, 2.5), rnd.uniform(-2.5, 2.5), 0)
			for off in (0,) if x + w / 2 <= L / 2 else (0, -L):
				add(mat, [box((x + off, (r + .5) * h - L / 2, 0), (w / 2 - .14, h / 2 - .14, .45), tilt, .28)], 0, .24)
	for _ in range(34):
		add('algae', [ball((rnd.uniform(-22, 22), rnd.uniform(-22, 22), .35), (rnd.uniform(.3, 1.1), rnd.uniform(.2, .6), .3), (0, 0, rnd.uniform(0, 90)))], 0, .16)
	crypt.pave(p, L)


def flat(p, name, wide, high, scale):
	"""Draufsicht mit durchsichtigem Rand, Maße in Modelleinheiten."""
	s = scale / crypt.forge.DENSITY
	im = p.image(s, wide / 2 * s, high / 2 * s, high / 2 * s)
	crypt.save(im, name)


def bridge():
	"""Eiserner Steg über die Rinne, von oben. Das Spiel streckt ihn auf seine Fläche."""
	crypt.camera(1.0, .0001)
	p = Prop(115, rim=TIDE, height=6)
	p.each('void', [box((0, 0, .2), (6.2, 9.4, .1), bevel=.05)], .3)
	p.each('iron', [box((0, -8.8 + i * 1.6, 1.0), (5.2, .62, .25), (p.u(-2, 2), 0, p.u(-.8, .8)), .1) for i in range(12)], .14)
	p.each('rohr', [box((s * 5.8, 0, 1.4), (.62, 9.6, .5), bevel=.14) for s in (-1, 1)], .15)
	p.each('gold', [ball((s * 5.8, y, 2.0), .34) for s in (-1, 1) for y in np.arange(-8.4, 8.5, 2.8)], .1)
	p.each('algae', [ball((s * p.u(4.6, 5.6), p.u(-9, 9), 1.5), (.5, .7, .3)) for s in (-1, 1) for _ in range(4)], .13)
	flat(p, 'bridge', 13.4, 20, 20)


def saucer():
	"""Untertasse, groß genug, um darauf zu stehen."""
	crypt.camera(1.0, .0001)
	p = Prop(116, rim=TIDE, height=6)
	p.fuse('cream', [cyl((0, 0, 0), (0, 0, .7), 8.2, 9.2, .3)], 0, .22)
	p.fuse('cream', [ring((0, 0, .9), (0, 0, 1), 9.0, .4), ring((0, 0, .9), (0, 0, 1), 4.4, .34)], 0, .17)
	p.fuse('teal', [ring((0, 0, 1.0), (0, 0, 1), 8.2, .2), ring((0, 0, .9), (0, 0, 1), 5.4, .16)], 0, .13)
	for i in range(13):
		a = i * TAU / 13
		c = V(math.sin(a) * 6.8, math.cos(a) * 6.8, .85)
		p.each('teal', [ball(c, (.75, .75, .16)), ball(c + V(math.sin(a + 1.2), math.cos(a + 1.2), 0) * 1.0, (.4, .4, .14))], .12)
	p.each('sims', [ball((0, 0, .5), (3.6, 3.6, .3))], .18)
	flat(p, 'saucer', 20, 20, 14)


if __name__ == '__main__':
	jobs = {'wall': lambda: crypt.wall((gate, outfall, station)), 'vault': lambda: crypt.vault(flank), 'floor': floor, 'bridge': bridge, 'saucer': saucer}
	for name in sys.argv[1:] or jobs:
		jobs[name]()
