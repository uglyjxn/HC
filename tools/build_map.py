# Schneidet das runde Porträt von Elias für die Run-Karte zu (assets/map/elias.png).
# Aufruf aus dem Projektordner:  python tools/build_map.py   (braucht pillow)
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent


def portrait(size=160):
	# Elias als runde Standortmarke.
	# Ausschnitt um Hut und Gesicht aus dem Porträt (tools/props/faces.py)
	im = Image.open(ROOT / "assets/portraits/elias.png").convert("RGBA").crop((215, 25, 835, 645))
	back = Image.new("RGBA", (size, size), (28, 72, 84, 255))
	back.alpha_composite(im.resize((size, size), Image.LANCZOS))
	mask = Image.new("L", (size * 4, size * 4))
	ImageDraw.Draw(mask).ellipse((6, 6, size * 4 - 6, size * 4 - 6), fill=255)
	back.putalpha(mask.resize((size, size), Image.LANCZOS))
	return back


portrait().save(ROOT / "assets/map/elias.png")
