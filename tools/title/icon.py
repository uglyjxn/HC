"""Programmsymbol, Startbild und Kartenkopf aus dem Porträt von Elias.

python tools/title/icon.py     schreibt assets/title/icon.png, assets/title/splash.png und assets/map/elias.png
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
FACE = Image.open(ROOT / 'assets/portraits/elias.png').convert('RGBA')
HEAD = (330, 130, 810, 610)		# Kapuze mit Schal im Porträt


def disk(size, inset=0.0):
	big = Image.new('L', (size * 4, size * 4))
	ImageDraw.Draw(big).ellipse([inset * 4, inset * 4, (size - inset) * 4 - 1, (size - inset) * 4 - 1], fill=255)
	return big.resize((size, size), Image.LANCZOS)


def medal(size, box=HEAD, rim=.045, tint=((22, 70, 84), (9, 16, 34))):
	"""Kopf vor dunklem Grund im Messingring."""
	ground = Image.new('RGBA', (size, size))
	for y in range(size):
		k = y / size
		ground.paste(tuple(round(a + (b - a) * k) for a, b in zip(*tint)) + (255,), (0, y, size, y + 1))
	head = FACE.crop(box).resize((size, size), Image.LANCZOS)
	glow = Image.new('RGBA', (size, size), (99, 227, 207, 0))
	glow.putalpha(head.getchannel('A').filter(ImageFilter.GaussianBlur(size * .03)).point(lambda a: a * .45))
	ground.alpha_composite(glow)
	ground.alpha_composite(head)
	out = Image.new('RGBA', (size, size))
	for inset, colour in ((0, (16, 15, 24)), (.012, (120, 74, 30)), (.020, (223, 169, 99)), (.020 + rim * .55, (255, 231, 170)), (.020 + rim * .75, (150, 96, 44)), (.020 + rim, (16, 15, 24))):
		out.paste(colour + (255,), (0, 0), disk(size, inset * size))
	inner = Image.new('RGBA', (size, size))
	inner.paste(ground, (0, 0), disk(size, (.032 + rim) * size))
	out.alpha_composite(inner)
	return out


if __name__ == '__main__':
	medal(512).save(ROOT / 'assets/title/icon.png')
	medal(420).save(ROOT / 'assets/title/splash.png')
	medal(160, rim=.05).save(ROOT / 'assets/map/elias.png')
