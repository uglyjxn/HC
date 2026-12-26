"""Kleine Bilder für Auftragsbuch und Kutsche: Wesen aus ihren Bilderbögen, Stationen aus dem Hof, Ziele aus den Räumen."""
import re
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
FOES = ROOT / "assets/foes"
OUT = ROOT / "assets/unlock"
HOF = ROOT / "art/raeume/old_town/hof"
ROOMS = {1: "catacombs/ossuary", 2: "sewers/lock"}


def small(picture: Image.Image, size: int, file: Path) -> None:
    picture = picture.convert("RGBA")
    picture = picture.crop(picture.getbbox())
    picture.thumbnail((size, size), Image.LANCZOS)
    picture.save(file)


(OUT / "wesen").mkdir(exist_ok=True)
source = (ROOT / "scripts/visuals/enemy_sprite.gd").read_text()
for model in re.findall(r'": "([a-z_]+)"', source.split("const MODELS := {")[1].split("}")[0]):
    text = (FOES / f"{model}.tres").read_text()
    first = re.search(r'&"idle_SW".*?SubResource\("(\w+)"\)', text).group(1)
    x, y, w, h = map(float, re.search(rf'id="{first}"\]\natlas = [^\n]*\nregion = Rect2\(([^)]*)\)', text).group(1).split(","))
    small(Image.open(FOES / f"{model}_idle.png").crop((int(x), int(y), int(x + w), int(y + h))), 300, OUT / f"wesen/{model}.png")
for name, file in {"well": HOF / "v_fountain10.webp", "coach": HOF / "v_carriage9.webp", "book": HOF / "v_books14.webp",
                   "clock": HOF / "s_clock.webp", "bells": ROOT / "assets/hub/bell.png"}.items():
    small(Image.open(file), 260, OUT / f"{name}.png")
for i, room in ROOMS.items():
    plate = Image.open(ROOT / "art/raeume" / room / "raum.webp").convert("RGB")
    w = int(plate.width * 0.42)
    h = int(w * 0.62)
    x, y = (plate.width - w) // 2, max(0, int(plate.height * 0.36) - h // 2)
    plate.crop((x, y, x + w, y + h)).resize((600, 372), Image.LANCZOS).save(OUT / f"fahrt_{i}.webp", quality=88)
