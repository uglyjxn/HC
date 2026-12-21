# Schneidet das runde Porträt von Elias für die Run-Karte zu (assets/map/elias.png).
# Aufruf aus dem Projektordner:  python tools/build_map.py   (braucht pillow)
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def portrait(size=160):
	# Elias als runde Standortmarke.
	im = Image.open(ROOT / "ui_preview/elias_kopf.png").convert("RGBA")
	back = Image.new("RGBA", (size, size), (20, 48, 57, 255))
	k = int(size * 1.2)
	back.alpha_composite(im.resize((k, k), Image.LANCZOS).crop((k // 2 - size // 2, int(k * .08), k // 2 + size // 2, int(k * .08) + size)))
	mask = Image.new("L", (size * 4, size * 4))
	ImageDraw.Draw(mask).ellipse((6, 6, size * 4 - 6, size * 4 - 6), fill=255)
	back.putalpha(mask.resize((size, size), Image.LANCZOS))
	return back


portrait().save(ROOT / "assets/map/elias.png")
