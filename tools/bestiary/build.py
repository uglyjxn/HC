"""Rendert ein Modell in 8 Richtungen und schreibt Blätter, SpriteFrames und Zeiten.

python build.py <modell> [...]      Blätter und .tres nach assets/foes
python build.py --data              timing.json zusammenführen, data/enemies/*.tres der neuen Gegner schreiben
"""
import json, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image
import catalog

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets' / 'foes'
DIRS = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW']
WIDE = 4096
# Höher darf kein Blatt werden, bei 16384 ist für viele Grafikkarten Schluss.
TALL = 12000
# Bosse haben viel mehr Bilder, darum etwas gröber: 1,5 statt 2 Bildpunkte je Einheit reichen bis 1440p.
BOSS_DENSITY = 1.5


def schedule(clip, frames, strike):
	"""Welche Bilder wirklich gezeichnet werden: [(Zeit für die Bewegung, Startbild)]."""
	if clip == 'idle':
		return [(i / 12, i * 2) for i in range(12)]
	if clip == 'walk':
		return [(i / frames, i) for i in range(frames)]
	if clip == 'hit':
		return [(i / 20, i) for i in ((0, 1, 2, 4) if frames < 8 else range(frames))]
	if clip == 'death':
		return [(i / 20, i) for i in (0, 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12)]
	n = 7
	wind = sorted({round(strike * (i / n) ** .85) for i in range(n)})
	rest = frames - strike
	if clip in ('claws', 'charge', 'spiral', 'song'):	# Bewegung geht nach dem Auslösen weiter
		post = [0, 1, 2, 4, 6, 7, 8, 10, 12, 13, 15, 17, 19, 21, 24, 28, 32]
	else:
		post = [0, 1, 2, 4, 7, 9, 11, 14, 17, 20]
	return [(-1 + f / strike, f) for f in wind if f < strike] + [(f / 20 + (.02 if f == 0 else 0), strike + f) for f in post if f < rest]


def quant(img):
	try:
		import imagequant
		return imagequant.quantize_pil_image(img, dithering_level=.4, max_colors=256, min_quality=0, max_quality=95)
	except ImportError:
		return img


def frame(job):
	import book
	from ink import render
	model, pose, yaw, half, top, bottom = job
	a, P = book.build(model)
	return render(a.fig, P, pose, yaw, half, top, bottom)


def still(fig, poses):
	"""Welche Bilder sich lohnen: Wo sich kaum etwas bewegt, steht ein Bild zwei Takte lang."""
	from forge import DENSITY
	kept, last = [0], None
	for i, pose in enumerate(poses):
		v = fig.posed(pose, 0)[0]
		if i == 0:
			last = v
			continue
		moved = np.percentile(np.linalg.norm(v - last, axis=1), 97) * fig.scale * DENSITY if len(v) == len(last) else 99
		if moved > 3.0 or i - kept[-1] >= 2:
			kept.append(i)
			last = v
	return kept


def boss_frame(job):
	"""Ein Bild eines Bosses, auf den sichtbaren Teil beschnitten: (x, y, Bild, angeschnitten)."""
	import book, bosses, cv2
	from forge import DENSITY
	from ink import render
	cv2.setNumThreads(1)
	model, clip, k, yaw = job
	a, P = book.build(model)
	im = render(a.fig, P, a.bake(clip)[k], yaw, *bosses.frame(model, clip)).astype(np.float32)
	im[..., :3] *= im[..., 3:] / 255
	im = cv2.resize(im, None, fx=BOSS_DENSITY / DENSITY, fy=BOSS_DENSITY / DENSITY, interpolation=cv2.INTER_AREA)
	im[..., :3] *= 255 / np.maximum(im[..., 3:], 1)
	im = np.clip(im + .5, 0, 255).astype(np.uint8)
	al = im[..., 3] > 14
	im[..., 3][~al] = 0
	H, W = al.shape
	ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
	if not len(ys):
		return 0, 0, im[:4, :4].copy(), False
	cut = bool(xs[0] == 0 or ys[0] == 0 or xs[-1] == W - 1 or ys[-1] == H - 1)
	x, y = max(0, xs[0] - 1), max(0, ys[0] - 1)
	w, h = -(-(xs[-1] + 2 - x) // 4) * 4, -(-(ys[-1] + 2 - y) // 4) * 4
	x, y = max(0, min(x, W - w)), max(0, min(y, H - h))
	return x, y, im[y:y + h, x:x + w].copy(), cut


def shelves(tiles, wide):
	"""Packt verschieden große Bilder in Reihen, hohe zuerst: (Plätze, Breite, Höhe)."""
	spots, x, y, row, right = {}, 0, 0, 0, 0
	for i in sorted(range(len(tiles)), key=lambda i: -tiles[i][2].shape[0]):
		h, w = tiles[i][2].shape[:2]
		if x + w > wide:
			x, y, row = 0, y + row, 0
		spots[i] = (x, y)
		x, row = x + w, max(row, h)
		right = max(right, x)
	return spots, right, y + row


def build_boss(model, pool):
	"""Bosse: 30 Bilder je Sekunde, jedes Bild einzeln beschnitten und dicht gepackt."""
	import book, bosses
	from motion import FPS
	t0, (a, P) = time.time(), book.build(model)
	head, info, ext, subs, anims, area = 0, {}, [], [], [], 0
	for clip in ['idle', 'walk', 'hit', 'death', *a.clips]:
		half, top, bottom = bosses.frame(model, clip)
		W, H = round(2 * half * BOSS_DENSITY), round((top + bottom) * BOSS_DENSITY)
		poses = a.bake(clip)
		frames, strike = len(poses), round(-a.span(clip)[0] * FPS)
		kept = still(a.fig, poses)
		tiles = pool.map(boss_frame, [(model, clip, k, d * 45) for d in range(8) for k in kept], 2)
		if any(t[3] for t in tiles):
			print('ACHTUNG angeschnitten', model, clip)
		if clip == 'idle':
			x, y, im, _ = tiles[0]
			head = top * BOSS_DENSITY - y - np.where((im[..., 3] > 200).any(1))[0][0]
		wide = WIDE
		spots, w, h = shelves(tiles, wide)
		while h > TALL:
			wide *= 2
			spots, w, h = shelves(tiles, wide)
		sheet = np.zeros((h, w, 4), np.uint8)
		area += w * h
		for i, (mx, my, im, _) in enumerate(tiles):
			x, y = spots[i]
			th, tw = im.shape[:2]
			sheet[y:y + th, x:x + tw] = im
			# margin setzt das beschnittene Bild wieder an seinen Platz im vollen Rahmen.
			subs.append(f'[sub_resource type="AtlasTexture" id="{clip}{i}"]\natlas = ExtResource("{clip}")\nregion = Rect2({x}, {y}, {tw}, {th})\nmargin = Rect2({mx}, {my}, {W - tw}, {H - th})\nfilter_clip = true\n')
		quant(Image.fromarray(sheet)).save(OUT / f'{model}_{clip}.png')
		ext.append(f'[ext_resource type="Texture2D" path="res://assets/foes/{model}_{clip}.png" id="{clip}"]')
		slot = [max(i for i, k in enumerate(kept) if k <= f) for f in range(frames)]
		for name in [clip] + [k for k, v in catalog.ALIAS.get(model, {}).items() if v == clip]:
			for d in range(8):
				seq = ', '.join(f'{{"duration": 1.0, "texture": SubResource("{clip}{d * len(kept) + s}")}}' for s in slot)
				anims.append(f'{{"name": &"{name}_{DIRS[d]}", "speed": {FPS}.0, "loop": {"true" if a.loop(clip) else "false"}, "frames": [{seq}]}}')
			info[name] = {'frames': frames, 'strike': strike, 'foot': top * BOSS_DENSITY - H / 2}
		print(model, clip, f'{len(kept)}/{frames} Bilder', (w, h), round(time.time() - t0), 's', flush=True)
	write(model, ext, subs, anims, {'head': round(head / BOSS_DENSITY), 'density': BOSS_DENSITY, 'fps': FPS, 'clips': info})
	print(model, round(area / 1e6), 'MPix', sum(f.stat().st_size for f in OUT.glob(f'{model}_*.png')) // 1024, 'KB', flush=True)


def write(model, ext, subs, anims, entry):
	text = f'[gd_resource type="SpriteFrames" load_steps={len(ext) + len(subs) + 1} format=3]\n\n' + '\n'.join(ext) + '\n\n' + '\n'.join(subs) + '\n[resource]\nanimations = [' + ',\n'.join(anims) + ']\n'
	(OUT / f'{model}.tres').write_text(text, encoding='utf-8', newline='\n')
	(OUT / f'{model}.json').write_text(json.dumps(entry), encoding='utf-8')


def build(model, pool=None):
	import book
	from forge import DENSITY
	t0 = time.time()
	a, P = book.build(model)
	half, top, bottom = 170, 190, 120
	OUT.mkdir(exist_ok=True)
	specs = {c: (n, 0) for c, n in catalog.STILL.get(model, catalog.BASIC).items()}
	specs.update(catalog.clips(model))
	head, info, ext, subs, anims = 0, {}, [], [], []
	for clip, (frames, strike) in specs.items():
		plan = schedule(clip, frames, strike)
		play = {'idle': a.idle, 'walk': a.walk, 'hit': a.hit, 'death': a.die}.get(clip) or (lambda t: a.attack(clip, t))
		tiles, box = [], [10 ** 6, 10 ** 6, 0, 0]
		jobs = [(model, a.out(play(t)), d * 45, half, top, bottom) for d in range(8) for t, _ in plan]
		for n, im in enumerate(pool.imap(frame, jobs, 4) if pool else map(frame, jobs)):
			d = n // len(plan)
			al = im[..., 3] > 14
			im[..., 3][~al] = 0
			ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
			if len(ys):
				box = [min(box[0], xs[0]), min(box[1], ys[0]), max(box[2], xs[-1] + 1), max(box[3], ys[-1] + 1)]
				if clip == 'idle' and d == 0:
					solid = np.where((im[..., 3] > 200).any(1))[0]
					head = max(head, top * DENSITY - solid[0])
			tiles.append(im)
		H, W = tiles[0].shape[:2]
		if box[0] == 0 or box[1] == 0 or box[2] == W or box[3] == H:
			print('ACHTUNG angeschnitten', model, clip, box, (W, H))
		cx, fy = W // 2, top * DENSITY
		hw = min(cx, -(-(max(cx - box[0], box[2] - cx) + 2) // 4) * 4)
		y0, y1 = max(0, box[1] - 2), min(H, box[3] + 2)
		h = -(-(y1 - y0) // 4) * 4
		if y0 + h > H:
			y0 = H - h
		w = hw * 2
		cols = max(1, WIDE // w)
		if -(-len(tiles) // cols) * h > TALL:
			cols *= 2
		rows = -(-len(tiles) // cols)
		sheet = np.zeros((rows * h, min(cols, len(tiles)) * w, 4), np.uint8)
		for i, im in enumerate(tiles):
			r, c = divmod(i, cols)
			sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = im[y0:y0 + h, cx - hw:cx + hw]
		quant(Image.fromarray(sheet)).save(OUT / f'{model}_{clip}.png')
		ext.append(f'[ext_resource type="Texture2D" path="res://assets/foes/{model}_{clip}.png" id="{clip}"]')
		for i in range(len(tiles)):
			r, c = divmod(i, cols)
			subs.append(f'[sub_resource type="AtlasTexture" id="{clip}{i}"]\natlas = ExtResource("{clip}")\nregion = Rect2({c * w}, {r * h}, {w}, {h})\nfilter_clip = true\n')
		starts = [s for _, s in plan]
		names = [clip] + [k for k, v in catalog.ALIAS.get(model, {}).items() if v == clip]
		for name in names:
			for d in range(8):
				seq = []
				for f in range(frames):
					k = max(i for i, s in enumerate(starts) if s <= f)
					seq.append(f'{{"duration": 1.0, "texture": SubResource("{clip}{d * len(plan) + k}")}}')
				anims.append(f'{{"name": &"{name}_{DIRS[d]}", "speed": 20.0, "loop": {"true" if clip in ("idle", "walk") else "false"}, "frames": [{", ".join(seq)}]}}')
			# foot: Abstand Bildmitte -> Fußpunkt in Blattpixeln
			info[name] = {'frames': frames, 'strike': strike, 'foot': fy - (y0 + h / 2)}
	write(model, ext, subs, anims, {'head': round(head / DENSITY), 'density': DENSITY, 'clips': info})
	print(model, round(time.time() - t0), 's', sum(f.stat().st_size for f in OUT.glob(f'{model}_*.png')) // 1024, 'KB', flush=True)


def data():
	timing = OUT / 'timing.json'
	# Eingebaute Modelle bleiben stehen, neu gerenderte kommen dazu.
	models = json.loads(timing.read_text(encoding='utf-8'))['models'] if timing.exists() else {}
	models |= {f.stem: json.loads(f.read_text()) for f in sorted(OUT.glob('*.json')) if f.stem != 'timing'}
	timing.write_text(json.dumps({'fps': 20, 'models': models}, indent=1), encoding='utf-8', newline='\n')
	for f in OUT.glob('*.json'):
		if f.stem != 'timing':
			f.unlink()
	# Importeinstellungen wie bei den Elias-Blättern: VRAM-komprimiert, hohe Qualität, keine Mipmaps.
	for f in OUT.glob('*.png'):
		target = f.with_name(f.name + '.import')
		old = target.read_text() if target.exists() else '[remap]\n\nimporter="texture"\n\n[params]\n\ncompress/mode=0\ncompress/high_quality=false\n'
		target.write_text(old.replace('compress/mode=0', 'compress/mode=2').replace('compress/high_quality=false', 'compress/high_quality=true'))
	for id_, (title, life, speed, damage, reach, warn, armor, tint, patterns) in catalog.NEW.items():
		# Nur Gegner, deren Blätter eingebaut sind. Vorhandene Werte sind ausbalanciert und bleiben stehen.
		if not (OUT / f'{id_}.tres').exists() or (ROOT / 'data' / 'enemies' / f'{id_}.tres').exists():
			continue
		c = [int(tint[i:i + 2], 16) / 255 for i in (0, 2, 4)]
		(ROOT / 'data' / 'enemies' / f'{id_}.tres').write_text(f'''[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "{title}"
life = {life}
speed = {float(speed)}
damage = {damage}
reach = {float(reach)}
warning = {warn}
armor = {armor}
elite = false
tint = Color({c[0]:.4f},{c[1]:.4f},{c[2]:.4f},1)
patterns = PackedStringArray({",".join(f'"{p}"' for p in patterns)})
second = PackedStringArray()
{"".join(f"{k} = {v}" + chr(10) for k, v in catalog.MORE.get(id_, {}).items())}''', encoding='utf-8', newline='\n')


if __name__ == '__main__':
	if sys.argv[1] == '--data':
		data()
	else:
		import bosses
		for m in sys.argv[1:]:
			with Pool(4) as pool:
				(build_boss if m in bosses.NEW else build)(m, pool)
