"""Rendert die Requisiten in doppelter Auflösung und schreibt sie an ihren Platz im Spiel.

python tools/props/build.py [name ...]     z. B. market carriage assets/siele/rest, ohne Namen alle
Braucht: numpy numba scikit-image opencv-python-headless pillow imagequant
"""
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image

import catacombs
import models
import quarters
import sewers

CATALOG = {**models.CATALOG, **catacombs.CATALOG, **quarters.CATALOG, **sewers.CATALOG}
ROOT = Path(__file__).resolve().parents[2]


def save(img, path):
	im = Image.fromarray(img)
	try:
		import imagequant
		im = imagequant.quantize_pil_image(im, dithering_level=.4, max_colors=256, min_quality=0, max_quality=97)
	except ImportError:
		pass
	path.parent.mkdir(parents=True, exist_ok=True)
	im.save(path)


def build(key):
	make, scale, half, top, bottom, yaw = CATALOG[key]
	im = make().image(scale, half, top, bottom, yaw)
	name = key.split('/')[-1]
	scene = ROOT / f'scenes/hub/modules/{name}.tscn'
	if key.startswith(('assets/hub/', 'assets/crypt/', 'assets/siele/')) and scene.exists():
		# Knapp beschneiden, waagerecht um den Fußpunkt zentriert. Höhe und Fuß stehen in der Szene.
		solid = im[..., 3] > 60
		ys, xs = np.where(solid.any(1))[0], np.where(solid.any(0))[0]
		c = im.shape[1] // 2
		w = min(c, max(c - xs[0], xs[-1] + 1 - c) + 4)
		y0, y1 = max(0, ys[0] - 4), min(im.shape[0], ys[-1] + 5)
		im = im[y0:y1, c - w:c + w]
		text = scene.read_text(encoding='utf-8')
		for field, value in (('height', (y1 - y0) / 2), ('foot', y1 / 2 - top)):
			line = f'{field} = {value:.1f}'
			if re.search(rf'^{field} = .*$', text, re.M):
				text = re.sub(rf'^{field} = .*$', line, text, flags=re.M)
			else:
				text = re.sub(r'^(height = .*)$', rf'\1\n{line}', text, flags=re.M)
		scene.write_text(text, encoding='utf-8', newline='\n')
	elif im[0, :, 3].max() > 60 or im[:, 0, 3].max() > 60 or im[:, -1, 3].max() > 60:
		print('ACHTUNG angeschnitten', key)
	save(im, ROOT / f'{key}.png')
	return key


if __name__ == '__main__':
	wanted = [k for k in CATALOG if not sys.argv[1:] or k in sys.argv[1:] or k.split('/')[-1] in sys.argv[1:]]
	with Pool(3) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
