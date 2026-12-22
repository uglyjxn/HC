"""Schnelle Ansicht: python look.py <modell> [pose ...]  -> /tmp/w/<modell>.png"""
import sys, time
import numpy as np
from PIL import Image
import book
from forge import render


def board(name, specs, bg=(52, 56, 74)):
	a, P = book.build(name)
	half, top, bottom = book.FRAME.get(name, (75, 120, 40))
	ims = []
	for clip, t, yaw in specs:
		p = a.idle(t) if clip == 'idle' else a.walk(t) if clip == 'walk' else a.hit(t) if clip == 'hit' else a.die(t) if clip == 'death' else a.attack(clip, t)
		im = Image.fromarray(render(a.fig, P, a.out(p), yaw, half, top, bottom))
		b = Image.new('RGBA', im.size, bg + (255,))
		b.alpha_composite(im)
		ims.append(b)
	return ims


def grid(ims, cols):
	w, h = ims[0].size
	W = Image.new('RGB', (w * cols, h * ((len(ims) + cols - 1) // cols)))
	for i, im in enumerate(ims):
		W.paste(im.convert('RGB'), (i % cols * w, i // cols * h))
	return W


if __name__ == '__main__':
	name = sys.argv[1]
	clips = list(book.build(name)[0].attacks)
	c = clips[0]
	specs = [('idle', 0, y) for y in (0, 45, 90, 180, 315)] + [('walk', .1, 45), ('walk', .6, 45), (c, -.2, 45), (c, .06, 45), ('death', .4, 45)]
	t = time.time()
	im = grid(board(name, specs), 5)
	print(name, im.size, round((time.time() - t) / 10, 2), 's je Bild')
	im.save(f'/tmp/w/{name}.png')
