"""Titelbild aus dem Atelier der Räume, mit Fluchtpunkt statt Schrägsicht.

python tools/title/build.py dom <ordner> [faktor]      dom.webp und front.webp, doppelte Auflösung, rund 10 Minuten
python tools/title/build.py elias <ordner> [faktor]    elias.webp, Leerlauf in zwölf Bildern
Die ausgegebenen Punkte (Uhr, Tor, Laternen) stehen in scripts/title/title_view.gd.
"""
import math
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).parent
sys.path[:0] = [str(HERE.parent / 'atelier')]
import bpy  # noqa: E402
import ink  # noqa: E402
import pieces as P  # noqa: E402
import plan  # noqa: E402
import props  # noqa: E402
import stage  # noqa: E402
from mathutils import Vector  # noqa: E402
from mesh import TAU, Shape, arch  # noqa: E402
from room import Ctx  # noqa: E402
from shapely.geometry import box  # noqa: E402


class Lens(stage.View):
	def __init__(self, eye, aim, w, h, mm=32, shift=(0, 0)):
		self.eye, self.aim, self.w, self.h, self.mm, self.shift = eye, aim, w, h, mm, shift

	def camera(self):
		c = bpy.data.cameras.get('cam') or bpy.data.cameras.new('cam')
		o = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', c)
		if o.name not in bpy.context.collection.objects:
			bpy.context.collection.objects.link(o)
		c.type, c.lens, c.clip_end = 'PERSP', self.mm, 300
		c.shift_x, c.shift_y = self.shift
		o.location = self.eye
		o.rotation_euler = (Vector(self.aim) - Vector(self.eye)).to_track_quat('-Z', 'Y').to_euler()
		bpy.context.scene.camera = o
		return bpy.context.scene

	def point(self, p):
		"""Bildpunkt und Größe einer Einheit dort."""
		from bpy_extras.object_utils import world_to_camera_view as w2c
		s = self.camera()
		s.render.resolution_x, s.render.resolution_y = self.w, self.h
		bpy.context.view_layer.update()
		a, b = (w2c(s, s.camera, Vector(q)) for q in (p, (p[0], p[1], p[2] + 1)))
		return a.x * self.w, (1 - a.y) * self.h, (b.y - a.y) * self.h


def dim(g, n, k=.3):
	"""Steinfarben der leuchtenden Uhr dunkel, nur das Glas bleibt hell."""
	for i in range(n, len(g.c)):
		if g.c[i].max() - g.c[i].min() < .16:
			g.c[i] = g.c[i] * k


class Set:
	"""Sammelt Bauteile und Lichter einer Szene."""
	def __init__(self, hue, style='kirche', region='old_town'):
		stage.reset()
		self.hue = hue
		self.r = {'hue': hue, 'region': region, '_style': plan.STYLE[style], 'key': 'titel'}
		self.parts, self.n = [], 7
		Ctx.lights, Ctx.flames, Ctx.halos = [], [], []

	def shapes(self):
		self.n += 3
		s = Shape(self.n), Shape(self.n + 1), Shape(self.n + 2)
		self.parts.append(s)
		return s

	def prop(self, name, x, y, yaw=0, z=0, scale=1, **kw):
		q, l, g = self.shapes()
		n = len(Ctx.flames)
		for s in (q, l, g):
			s.push((x, y, z), 0, s=scale)
		c = Ctx(self.r, q, l, g, 0, 0, yaw)
		lights = len(Ctx.lights)
		getattr(props, name)(c, **kw)
		for f in Ctx.flames[n:]:
			g.at = g.at[:2]
			P.flame(g, f[0], -f[1], f[2], .2 * f[4], col=c.core(f[3], .95))
		Ctx.lights[lights:] = [(k, a * scale + x, -(-b * scale + y), h * scale + z, e * scale ** 2) for k, a, b, h, e in Ctx.lights[lights:]]

	def build(self):
		for i, trio in enumerate(self.parts):
			for s, flag in zip(trio, (1, 3, 2)):
				if s.f:
					o = s.build(f's{i}{flag}', (i % 300 + 1) * 10 + flag)
					o.data.materials.append(stage.material())
					o.visible_shadow = flag != 2
		for grp, a, b, z, e in Ctx.lights:
			stage.lamp('POINT', grp, e, (a, -b, z), size=.12)

	def shoot(self, lens, power, tag, **kw):
		L = stage_layers(lens, tag)
		img, cov, ex = ink.draw(L, {k: (self.hue[k], power[k]) for k in L['light']}, **kw)
		return ink.grade(img), np.clip(cov, 0, 1), L['z'][::2, ::2], ink.grade(ex['light'] * .5)


def stage_layers(v, tag, samples=20):
	g = v.shoot(tag, False)
	vec = lambda n, ks: g[n][..., :3] if n in g else np.dstack([g[f'{n}.{k}'] for k in ks])
	z = g['Depth.Z']
	# Tiefe stauchen: weit hinten bedeutet derselbe Sprung weniger, sonst wird die Ferne schwarz
	flat = np.where(z < 1e4, 14 * np.log(np.maximum(z, 1)) , 200)
	r = {'z': flat, 'n': vec('Normal', 'XYZ').astype(np.float16), 'p': vec('Position', 'XYZ'), 'id': np.rint(g['Object Index.X']).astype(np.int16), 'col': vec('Diffuse Color', 'RGB').astype(np.float16), 'light': {}}
	for lg in [x.name for x in bpy.context.view_layer.lightgroups]:
		l = v.shoot(tag, True, samples, lg)
		c = l['Combined'] if 'Combined' in l else np.dstack([l['Combined.' + k] for k in 'RGB'])
		r['light'][lg] = np.maximum(c[..., :3].mean(-1), 0) / .8
	return r


def sky(w, h, top, low, moon=None, seed=3, tint='b8c8ff'):
	r = np.random.default_rng(seed)
	hx = lambda c: np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
	y = np.linspace(0, 1, h)[:, None, None]
	im = hx(top) * (1 - y) + hx(low) * y
	im = np.repeat(im, w, 1)
	n = sum(k * cv2.resize(r.random((a, a * 2), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) for a, k in ((4, .5), (9, .28), (26, .14), (70, .08)))
	for t, k in ((.50, .16), (.58, .2), (.66, .25)):		# Wolken in Stufen wie Lasuren
		im += hx(tint)[None, None] * (cv2.GaussianBlur((n > t).astype(np.float32), (0, 0), 1.2) * k * .5)[..., None]
	if moon:
		x, q, rad = moon
		m = np.zeros((h, w), np.float32)
		cv2.circle(m, (int(x * w), int(q * h)), int(rad * h), 1, -1, cv2.LINE_AA)
		halo = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (w // 8, h // 8), interpolation=cv2.INTER_AREA), (0, 0), h / 8 * .09), (w, h))
		im += hx(tint) * (halo * .8)[..., None]
		im = im * (1 - m[..., None]) + (np.array([236, 240, 255]) - 46 * (n > .52)[..., None]) * m[..., None]
	return im.clip(0, 255)


def hero(px, clip='idle', yaw=180, cam=.17, frame=0, src='/tmp/w/h2.npz', mood=1.0):
	"""Elias aus dem Spielmodell, px = Bildpunkte je Meter."""
	sys.path.insert(0, str(HERE.parent / 'bestiary'))
	bib = sys.modules.pop('ink')
	import forge
	import hunter
	import ink as fig
	sys.modules['ink'] = bib
	forge.GROUND, forge.UP = cam, math.sqrt(1 - cam * cam)
	forge.VIEW = forge.V(0, -forge.UP, cam).astype(np.float32)
	fig.GROUND, fig.UP, fig.VIEW = forge.GROUND, forge.UP, forge.VIEW
	k = max(1, px / 160)
	o = fig.disk
	fig.disk = lambda d: o(int(d * k) | 1)
	f, pal = hunter.body()
	# Gegenlicht aus dem Tor: Rücken im Schatten, violetter Saum
	for n, c in dict(coat='01060c 06222a 10626a 3cb8ae', coal='030309 0a0b18 1c2040 4c5488', shirt='12122a 45466c a9a6c8 f2ecff', red='1c0208 6e0a18 d81f2a ff6a48').items():
		pal.tone(n, *c.split())
	pal.rim = hunter.Tones(rim='e0a0ff').rim
	fig.LIGHT = forge.unit((-.60, .02, .80)).astype(np.float32)
	hunter.sabre(f, pal)
	f.scale, f.height = px / 20, -80
	h = np.load(src)
	m = dict(zip(h['names'], h['m'][frame]))
	half, top, low = px * 1.0, px * 1.25, px * .22
	im = fig.render(f, pal, {'rot': {}, 'm': m}, yaw, half, top, low)
	return im, (im.shape[1] / 2, top * 2)


def lay(im, fig, foot, at, shade=1.0, tint=(1, 1, 1)):
	h, w = fig.shape[:2]
	x, y = int(at[0] - foot[0]), int(at[1] - foot[1])
	x0, y0, x1, y1 = max(0, x), max(0, y), min(im.shape[1], x + w), min(im.shape[0], y + h)
	c = fig[y0 - y:y1 - y, x0 - x:x1 - x].astype(np.float32)
	a = c[..., 3:] / 255
	im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + c[..., :3] * shade * np.array(tint, np.float32) * a


def bloom(im, k=.5):
	h, w = im.shape[:2]
	s = cv2.resize(np.maximum(im - 120, 0), (w // 8, h // 8), interpolation=cv2.INTER_AREA)
	b = cv2.GaussianBlur(s, (0, 0), h / 8 * .012) * .6 + cv2.GaussianBlur(s, (0, 0), h / 8 * .05) * .8
	return im + cv2.resize(b, (w, h)) * k


def punch(im, k=.75):
	"""Tiefen ganz ins Schwarz, Lichter satter: große, klare Hell-Dunkel-Flächen."""
	c = im / 255
	l = (c @ np.array([.3, .59, .11], np.float32))[..., None]
	t = np.clip(l / .62, 0, 1)
	g = (1 - k) + k * t * t * (3 - 2 * t) * 1.35
	c = l * g + (c - l) * g * 1.18
	return (c * 255).clip(0, 255)


def finish(im, dark=.55):
	"""Links ruhig und dunkel fürs Menü, Ränder fallen ab."""
	h, w = im.shape[:2]
	x, y = np.linspace(0, 1, w)[None], np.linspace(0, 1, h)[:, None]
	k = 1 - dark * np.clip(1 - x / .48, 0, 1) ** .8
	k = k * (1 - .45 * np.clip(np.hypot((x - .6) / .75, (y - .5) / .8) - .55, 0, 1))
	return (im * k[..., None]).clip(0, 255).astype(np.uint8)


WIN, MARGIN = (1280, 720), 40


def portal():
	"""Elias steht vor dem Domportal, darüber die Rose mit dreizehn Blättern."""
	S = Set(dict(mond='6a90ff', A='34f0b4', B='ffa848', fuell='4a50a8', tor='b45cff', rose='ff9a50'))
	q, l, g = S.shapes()
	big, side = (0, 1.75, 2.7, 0), [(x, .85, 5.4, 2.2) for x in (-6.6, 6.6)]
	P.masonry(q, -12, 12, 0, 15, holes=[big, *side], row=(.42, .75))
	q2, l2, g2 = S.shapes()
	with q2.push(s=1.5), l2.push(s=1.5):
		P.portal(q2, l2, 0, 1.0, 2.0)
	g2.prism([(a, b) for a, b in arch(1.6, 3.1)], .6, .7, '7a3ce0')
	for i, (x, w, h, b) in enumerate(side):
		P.glass(g, l, l2, x, w, h, b, hue=['teal', 'violet'][i], seed=i)
		P.frame(q, x, w, h, b, r=.2)
	# Die Rose: das Zifferblatt des Doms, aufrecht in der Wand
	q3, l3, g3 = S.shapes()
	with g3.push((0, -.35, 11.0), pitch=90):
		# Das rote Blatt, die dreizehnte Stunde, steht oben. Die Zeiger zeichnet das Spiel.
		with g3.push((0, 0, 0), 90 + 360 / 13):
			P.dial(g3, 0, 0, 2.6, hands=False)
	dim(g3, 0)
	for r, t in ((2.8, .22), (3.15, .14)):
		q3.ring((0, -.3, 11.0), r, t, '98a4a6', 'y', 52)
	for x in (-9.4, -4.0, 4.0, 9.4):
		q4, l4, g4 = S.shapes()
		q4.stone((x - .7, -1.1, 0), (x + .7, .2, 7.0), '66727a', .08)
		q4.stone((x - .5, -.75, 7.0), (x + .5, .2, 13.0), '76848a', .08)
		P.column(q4, x, -1.35, 0, 7.4, .3, ribs=6)
		l4.lathe([(.5, 7.0), (.62, 7.25), (.3, 7.6), (.03, 9.4)], '6c7a7a', sq=4) if False else None
		q4.prism([(x - .8, 7.0), (x + .8, 7.0), (x, 8.9)], -1.3, -.6, '8c989a')
	for z in (7.4, 14.2):
		P.molding(q3, -12, 12, z, .35, .32)
	q5, _, _ = S.shapes()
	P.pave(q5, box(-14, -19, 14, 0), P.FLOOR, (.7, 1.3), .7)
	P.pave(q5, box(-1.9, -19, 1.9, -1.6), P.PATH, (.6, 1.0), .55, z=.05)
	for x, yaw in ((-3.6, 12), (3.6, -12)):
		S.prop('statue', x, -3.6, yaw, who='mourner', s=1.5, base=1.0)
		S.prop('candles', x * .85, -5.4, 0)
	S.prop('statue', 7.4, -5.4, -30, who='bearer', s=1.35, base=.8)
	first = len(S.parts)
	S.prop('lamppost', 3.9, -8.4, 10, h=2.7)
	S.prop('lamppost', -4.2, -8.0, 0, h=2.7)
	S.prop('graves', 7.2, -8.4, -14, n=3)
	S.prop('graves', -7.4, -7.2, 14, n=3)
	S.prop('graves', -5.6, -10.6, 8, n=3)
	S.prop('tree', 9.6, -7.0, 0, h=6.5)
	S.prop('tree', -9.4, -9, 40, h=6.5)
	S.prop('graves', 5.3, -11.4, -10, n=2)
	S.near = set(range(first, len(S.parts)))
	S.build()
	stage.lamp('SUN', 'mond', 1.9, (-7, -8, 11), (0, 0, 3), size=.03)
	stage.lamp('AREA', 'fuell', 900, (8, -16, 9), (0, 0, 3), size=9)
	for z in (1.4, 3.0):
		stage.lamp('POINT', 'tor', 520, (0, -1.3, z), size=.4)
	stage.lamp('AREA', 'tor', 500, (0, -.8, 2.4), (0, -9, 0), size=2.4)
	stage.lamp('POINT', 'rose', 900, (0, -2.3, 10.6), size=.8)
	return S


def camera_sees(objs, seen):
	for o in objs:
		o.visible_camera = seen


def layers():
	"""Zwei Ebenen aus einer Szene, damit die Schatten des Vordergrunds liegen bleiben, dazu Elias im Leerlauf."""
	S = portal()
	W, H = round((WIN[0] + 2 * MARGIN) * 2 * K), round((WIN[1] + 2 * MARGIN) * 2 * K)
	cam = Lens((-4.6, -20.5, 1.6), (-4.2, 0, 6.3), W, H, 27 * WIN[0] / (WIN[0] + 2 * MARGIN))
	power = dict(mond=.5, A=.6, B=.6, fuell=.55, tor=.75, rose=.5)
	look = dict(snow=.5, weight=1.0 * H / 1080 + .15, exposure=1.2)
	mesh = [o for o in bpy.data.objects if o.type == 'MESH']
	near = [o for o in mesh if int(o.name[1:-1]) in S.near]
	far = [o for o in mesh if o not in near]
	camera_sees(near, False)
	im, cov, _, _ = S.shoot(cam, power, 'titel', **look)
	im = im * cov[..., None] + sky(W, H, '0a0c22', '2a2a6a') * (1 - cov[..., None])
	# Tor: das Licht wird zur Mitte hin weiß, statt einer glatten Fläche
	x, y, u = cam.point((0, .6, 1.5))
	yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
	d = np.exp(-((xx - x) / (u * .8)) ** 2 - ((yy - y) / (u * 1.5)) ** 2)[..., None]
	im = finish(bloom(punch(im + np.array([150, 170, 110], np.float32) * d * .8).astype(np.float32), .6), .55)
	save('dom', im)
	camera_sees(near, True)
	camera_sees(far, False)
	im, cov, _, _ = S.shoot(cam, power, 'titel', **look)
	save('front', np.dstack([finish(punch(im.astype(np.float32)), .55), (cov * 255).round().astype(np.uint8)]))
	win = lambda p: [round(q / (2 * K) - MARGIN, 1) for q in cam.point(p)[:2]]
	for n, q in dict(uhr=(0, -.55, 11), rechts=(1, -.55, 11), oben=(0, -.55, 12), tor=(0, .6, 1.8), lampe=(-4.2, -8, 2.45), laterne=(3.9, -8.4, 2.45), fenster=(-6.6, 0, 3.6)).items():
		print(n, win(q))


def elias():
	"""Leerlauf von hinten, zwölf Bilder in einem Bogen."""
	fr = [hero(WIN[1] * .235 * 2 * K, yaw=184, frame=i) for i in range(12)]
	A = np.max([f[..., 3] for f, _ in fr], 0) > 8
	ys, xs = np.nonzero(A)
	x0, x1, y0, y1 = xs.min() - 2, xs.max() + 3, ys.min() - 2, ys.max() + 3
	S = np.vstack([np.hstack([fr[r * 4 + c][0][y0:y1, x0:x1] for c in range(4)]) for r in range(3)]).astype(np.float32)
	S[..., :3] *= .9 * np.array([.92, .9, 1.05], np.float32)
	save('elias', S.clip(0, 255).astype(np.uint8))
	print('elias: Zelle', (x1 - x0, y1 - y0), 'Fuß', (fr[0][1][0] - x0, fr[0][1][1] - y0))


def save(name, im):
	from PIL import Image
	Image.fromarray(im).save(OUT / f'{name}.webp', quality=93, method=6, exact=False)


if __name__ == '__main__':
	OUT = Path(sys.argv[2])
	K = float(sys.argv[3]) if len(sys.argv) > 3 else 1
	{'dom': layers, 'elias': elias}[sys.argv[1]]()
