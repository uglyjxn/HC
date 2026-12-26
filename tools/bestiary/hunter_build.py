"""Rendert Elias in acht Richtungen aus den Knochenmatrizen (.npz) und packt Bildbögen samt SpriteFrames.

python tools/bestiary/hunter_build.py <matrizen.npz> <zielordner im Projekt> <name.tres> [clip ...]
"""
import math
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

import hunter
import ink

D = 'S SE E NE N NW W SW'.split()
SPEED = {'idle': (12, True), 'run': (24, True), 'slash': (24, False), 'reverse': (24, False), 'finish': (24, False), 'dash': (50, False), 'dash_attack': (31, False), 'special': (25, False), 'cast': (30, False), 'ultimate': (24, False), 'hit': (30, False), 'death': (20, False)}
F = None


def start(src):
	global F
	h = np.load(src)
	f, P = hunter.body(float(os.environ.get('KOPF', 1.24)))
	hunter.sabre(f, P)
	F = f, P, [str(n) for n in h['names']], h['m']


def one(job):
	fr, d = job
	f, P, names, m = F
	im = ink.render(f, P, {'rot': {}, 'm': dict(zip(names, m[fr]))}, d * 45, 192, 233, 151)
	return im


if __name__ == '__main__':
	src, out, tres = sys.argv[1:4]
	h = np.load(src)
	marks = [(str(n), int(i)) for n, i in h['marks']]
	ends = [i for _, i in marks[1:]] + [len(h['m']) + 1]
	want = sys.argv[4:]
	root = Path(__file__).resolve().parents[2]
	ext, sub, an = [], [], []
	with Pool(4, start, (src,)) as pool:
		for (clip, a), b in zip(marks, ends):
			if clip not in SPEED or want and clip not in want:
				continue
			n = b - a
			ims = pool.map(one, [(a - 1 + i, d) for i in range(n) for d in range(8)], 4)
			A = np.max([im[..., 3] for im in ims], 0) > 8
			ys, xs = np.nonzero(A)
			w = min(384, max(384 - xs.min(), xs.max() + 1 - 384) + 2)
			t = min(384, max(384 - ys.min(), ys.max() + 1 - 384) + 2)
			cols = max(8, min(16, 4096 // (2 * w)))
			rows = math.ceil(len(ims) / cols)
			S = np.zeros((rows * 2 * t, cols * 2 * w, 4), np.uint8)
			for k, im in enumerate(ims):
				y, x = k // cols * 2 * t, k % cols * 2 * w
				S[y:y + 2 * t, x:x + 2 * w] = im[384 - t:384 + t, 384 - w:384 + w]
			Image.fromarray(S).save(root / out / f'{clip}.png')
			ext.append(f'[ext_resource type="Texture2D" path="res://{out}/{clip}.png" id="{clip}"]')
			fps, loop = SPEED[clip]
			for d, dn in enumerate(D):
				fs = []
				for i in range(n):
					k = i * 8 + d
					sub.append(f'[sub_resource type="AtlasTexture" id="{clip}{dn}{i}"]\natlas = ExtResource("{clip}")\nregion = Rect2({k % cols * 2 * w}, {k // cols * 2 * t}, {2 * w}, {2 * t})\nfilter_clip = true\n')
					fs.append(f'{{"duration":1.0,"texture":SubResource("{clip}{dn}{i}")}}')
				an.append(f'{{"name":&"{clip}_{dn}","speed":{fps}.0,"loop":{str(loop).lower()},"frames":[{",".join(fs)}]}}')
			print(clip, n, S.shape, flush=True)
	(root / out / tres).write_text('[gd_resource type="SpriteFrames" format=3]\n' + '\n'.join(ext) + '\n\n' + '\n'.join(sub) + '\n[resource]\nanimations = [' + ',\n'.join(an) + ']\n')
