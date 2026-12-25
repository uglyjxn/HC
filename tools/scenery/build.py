"""Rendert die Requisiten im kantigen Stil an ihren Platz im Spiel.

python tools/scenery/build.py [name ...]     z. B. market carriage assets/siele/rest, ohne Namen alle
Braucht: numpy numba scipy opencv-python-headless scikit-image pillow manifold3d imagequant
"""
import re
import sys
import traceback
from multiprocessing import Pool
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

import under
import quarters
import sewer
import town

CATALOG = {**town.CATALOG, **under.CATALOG, **quarters.CATALOG, **sewer.CATALOG}
ROOT = Path(__file__).resolve().parents[2]


def save(img, path):
	im = Image.fromarray(img)
	try:
		import imagequant
		im = imagequant.quantize_pil_image(im, dithering_level=.3, max_colors=256, min_quality=0, max_quality=97)
	except ImportError:
		pass
	path.parent.mkdir(parents=True, exist_ok=True)
	im.save(path)


def build(key):
	make, scale, half, top, bottom, yaw = CATALOG[key]
	try:
		p = make()
		if key.startswith('assets/') and (ROOT / f"scenes/hub/modules/{key.split('/')[-1]}.tscn").exists():
			p.cast = 0	# Freistehendes wirft seinen Schatten im Spiel (court_prop.gd).
		elif key.startswith('assets/hub/'):
			p.cast = .45
		if top < 60 or key.endswith('treasure'):
			p.foot = 0
		im = p.image(scale, half, top, bottom, yaw)
	except Exception:
		return key + ' FEHLER\n' + traceback.format_exc(limit=-4)
	name = key.split('/')[-1]
	scene = ROOT / f'scenes/hub/modules/{name}.tscn'
	note = ''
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
	else:
		for side, strip in (('oben', im[0]), ('links', im[:, 0]), ('rechts', im[:, -1]), ('unten', im[-1])):
			if strip[:, 3].max() > 60:
				note += ' angeschnitten:' + side
	save(im, ROOT / f'{key}.png')
	return key + note


if __name__ == '__main__':
	cv2.setNumThreads(1)
	wanted = [k for k in CATALOG if not sys.argv[1:] or k in sys.argv[1:] or k.split('/')[-1] in sys.argv[1:]]
	with Pool(4) as pool:
		for done in pool.imap_unordered(build, wanted, 1):
			print(done, flush=True)
