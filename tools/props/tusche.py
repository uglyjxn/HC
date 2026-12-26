"""Zeichnet Symbole wie die neuen Räume: tiefe Farbstufen, Licht von der Seite, dicke Tusche, doppelte Auflösung.

Wird von relics.py geladen und ersetzt dort den Zeichner von kit.py.
"""
import numpy as np

import forge
import ink
import kit

K = 2
SIDE = forge.unit((-.86, -.30, .62)).astype(np.float32)
_disk = ink.disk


def deep(pal):
	"""Sechs Stufen des alten Zeichners auf dunklere Flächen verteilen."""
	if getattr(pal, 'deep', False):
		return
	pal.deep = True
	out = []
	for r, prop in zip(pal.ramps, pal.props):
		r = np.array(r, float)
		if prop[4] > .5:		# leuchtet selbst
			q = [r[0] * .8, r[0], r[1], r[2], r[3] * .75 + r[2] * .25, r[4]]
		else:
			q = [r[0], r[1] * .9, r[1], r[2] * .35 + r[3] * .65, r[4], r[5]]
		out.append([list(np.clip(x, 0, 1)) for x in q])
	pal.ramps = out


def render(fig, pal, pose, yaw, half, top, bottom):
	deep(pal)
	light, scale, height = ink.LIGHT, fig.scale, fig.height
	ink.LIGHT, ink.disk = SIDE, lambda d: _disk(int(d * 1.7) | 1)
	fig.scale, fig.height = scale * K, -80
	im = ink.render(fig, pal, pose, yaw, half * K, top * K, bottom * K)
	fig.scale, fig.height, ink.LIGHT, ink.disk = scale, height, light, _disk
	return im


kit.render = render
