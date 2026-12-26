"""Rendert Elias mit allen Waffen in acht Richtungen und packt Bildbögen samt SpriteFrames.

python tools/bestiary/hunter_build.py [satz ...]          alle Sätze oder nur die genannten
python tools/bestiary/hunter_build.py --look <bild.png> satz:clip:bild:richtung ...
Die Bewegungen liegen als Knochenmatrizen in tools/bestiary/elias/<satz>.npz (aus dem Blender-Skelett).
"""
import sys
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import hunter
import ink
from build import DIRS, quant, shelves
from forge import DENSITY

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / 'assets'
# Bildpunkte je Einheit, derselbe Wert steht in HunterSprite.DENSITY.
FINE = 1.5
HALF, TOP, BOTTOM = 204, 245, 163
# SpriteFrames -> Sätze: (Matrizen, Anfang der Bilddateien, Anfang der Clipnamen)
SUITS = {
	'elias/elias': [('saebel', 'elias/', ''), ('lanze', 'turns/hunter_lance_', 'lance_')],
	'elias/elias_gun': [('gun', 'turns/hunter_gun_', '')],
	'elias/elias_door': [('door', 'turns/hunter_door_', '')],
	'elias/elias_door_bare': [('door_bare', 'turns/hunter_door_bare_', '')],
	**{f'forms/{n}': [(n, f'forms/{n}_', '')] for n in ('saebelpaar', 'wetterhahn', 'pechdrache', 'drehtuer')},
}
MOVES = {}


def moves(name):
	if name not in MOVES:
		h = np.load(Path(__file__).parent / 'elias' / f'{name}.npz')
		f, P = hunter.body()
		hunter.lights(P)
		if hunter.ARMS[name]:
			hunter.ARMS[name](f, P)
		bones = [str(n) for n in h['names']]
		clips = {str(n): (int(i) - 1, int(l), int(fps), loop == '1') for n, i, l, fps, loop in h['clips']}
		MOVES[name] = f, P, bones, h['m'], h['show'], clips
	return MOVES[name]


def picture(name, frame, d):
	f, P, bones, m, show, _ = moves(name)
	pose = dict(zip(bones, m[frame].astype(float)))
	arms = [b for b in bones if b[0] == 'W']
	for b, on in zip(arms, show[frame]):
		if not on:		# weit unter dem Boden, außerhalb des Bildes
			pose[b] = np.eye(4) * [[0], [0], [0], [1]] + [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, -400], [0, 0, 0, 0]]
	im = ink.render(f, P, {'rot': {}, 'm': pose}, d * 45, HALF, TOP, BOTTOM).astype(np.float32)
	im[..., :3] *= im[..., 3:] / 255
	im = cv2.resize(im, None, fx=FINE / DENSITY, fy=FINE / DENSITY, interpolation=cv2.INTER_AREA)
	im[..., :3] *= 255 / np.maximum(im[..., 3:], 1)
	return np.clip(im + .5, 0, 255).astype(np.uint8)


def tile(job):
	"""Ein Bild, auf den sichtbaren Teil beschnitten: (x, y, Bild, angeschnitten)."""
	cv2.setNumThreads(1)
	im = picture(*job)
	al = im[..., 3] > 14
	im[..., 3][~al] = 0
	H, W = al.shape
	ys, xs = np.where(al.any(1))[0], np.where(al.any(0))[0]
	cut = bool(xs[0] == 0 or ys[0] == 0 or xs[-1] == W - 1 or ys[-1] == H - 1)
	x, y = max(0, xs[0] - 1), max(0, ys[0] - 1)
	w, h = -(-(xs[-1] + 2 - x) // 4) * 4, -(-(ys[-1] + 2 - y) // 4) * 4
	x, y = max(0, min(x, W - w)), max(0, min(y, H - h))
	return x, y, im[y:y + h, x:x + w].copy(), cut


def suit(tres, pool):
	ext, subs, anims, area = [], [], [], 0
	W, H = round(2 * HALF * FINE), round((TOP + BOTTOM) * FINE)
	for name, files, prefix in SUITS[tres]:
		for clip, (start, n, fps, loop) in moves(name)[5].items():
			tiles = pool.map(tile, [(name, start + i, d) for d in range(8) for i in range(n)], 4)
			if any(t[3] for t in tiles):
				print('ACHTUNG angeschnitten', name, clip)
			spots, w, h = shelves(tiles, 2048)
			if h > 4096:
				spots, w, h = shelves(tiles, 4096)
			sheet = np.zeros((h, w, 4), np.uint8)
			area += w * h
			key, path = prefix + clip, f'{files}{clip}.png'
			for i, (mx, my, im, _) in enumerate(tiles):
				x, y = spots[i]
				th, tw = im.shape[:2]
				sheet[y:y + th, x:x + tw] = im
				# margin setzt das beschnittene Bild wieder an seinen Platz im vollen Rahmen.
				subs.append(f'[sub_resource type="AtlasTexture" id="{key}{i}"]\natlas = ExtResource("{key}")\nregion = Rect2({x}, {y}, {tw}, {th})\nmargin = Rect2({mx}, {my}, {W - tw}, {H - th})\nfilter_clip = true\n')
			quant(Image.fromarray(sheet)).save(ASSETS / path)
			ext.append(f'[ext_resource type="Texture2D" path="res://assets/{path}" id="{key}"]')
			for d in range(8):
				seq = ', '.join(f'{{"duration": 1.0, "texture": SubResource("{key}{d * n + i}")}}' for i in range(n))
				anims.append(f'{{"name": &"{key}_{DIRS[d]}", "speed": {fps}.0, "loop": {str(loop).lower()}, "frames": [{seq}]}}')
			print(name, clip, n, (w, h), flush=True)
	text = '[gd_resource type="SpriteFrames" format=3]\n\n' + '\n'.join(ext) + '\n\n' + '\n'.join(subs) + '\n[resource]\nanimations = [' + ',\n'.join(anims) + ']\n'
	(ASSETS / f'{tres}.tres').write_text(text, encoding='utf-8', newline='\n')
	print(tres, round(area / 1e6), 'MPix', flush=True)


def spin(pool):
	"""Der fliegende Schild (scripts/combat/thrown_shield.gd): sechs quadratische Bilder nebeneinander, Schildmitte im Mittelpunkt."""
	side = round(72 * FINE)
	ims = pool.starmap(picture, [('spin', i, 0) for i in range(6)])
	# Der Schild dreht sich 9,5 Einheiten über dem Boden.
	f = moves('spin')[0]
	x, y = round(HALF * FINE), round((TOP - 9.5 * ink.UP * f.scale) * FINE)
	sheet = np.concatenate([im[y - side // 2:y + side // 2, x - side // 2:x + side // 2] for im in ims], 1)
	Image.fromarray(sheet).save(ASSETS / 'turns/shield_spin.png')
	print('shield_spin', sheet.shape)


def look(out, jobs):
	ims = []
	for j in jobs:
		name, clip, i, d = j.split(':')
		ims.append((name, moves(name)[5][clip][0] + int(i), int(d)))
	with Pool(4) as pool:
		ims = pool.starmap(picture, ims)
	n = min(6, len(ims))
	h, w = ims[0].shape[:2]
	S = Image.new('RGB', (n * w // 2, -(-len(ims) // n) * h // 2 + 1), (52, 50, 84))
	for k, im in enumerate(ims):
		im = Image.fromarray(im).crop((w // 4, h // 4, w * 3 // 4, h * 3 // 4))
		S.paste(im, (k % n * w // 2, k // n * h // 2), im)
	S.save(out)


if __name__ == '__main__':
	args = sys.argv[1:]
	if args and args[0] == '--look':
		look(args[1], args[2:])
	else:
		with Pool(4) as pool:
			for tres in args or [*SUITS, 'spin']:
				spin(pool) if tres == 'spin' else suit(tres, pool)
