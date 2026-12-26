"""Zerlegt den gemalten Hof in einen leeren Grund und ein Stück je Station, die einzeln dazukommen.

Aufruf: python3 tools/atelier/hof_stufen.py <Ordner mit dem leer gerenderten Hof>

Der volle Hof kommt aus room.py (old_town/hof). Für den leeren Hof denselben Plan ohne carriage, fountain, books und das
Zifferblatt rendern und den Ausgabeordner angeben. Geschrieben werden leer.webp, s_<Station>.webp, die Verdecker und das
Licht des leeren Hofs (leer_*) sowie stufen.json. scripts/hub/hof_room.gd setzt alles zusammen.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FULL = Path(__file__).resolve().parents[2] / "art/raeume/old_town/hof"
# Umriss in halben Bildpunkten des Raumbilds, dahinter der weiche Rand.
SHAPES = {
    "clock": ("ellipse", [(576, 494), (826, 656)], 5),
    "well": ("polygon", [(0, 400), (560, 120), (672, 60), (668, 260), (640, 400), (560, 455), (525, 480), (530, 600), (520, 690), (420, 770), (330, 830), (0, 650)], 24),
    "coach": ("polygon", [(1000, 330), (1165, 360), (1215, 520), (1215, 640), (1130, 690), (1000, 640), (975, 540)], 18),
    "book": ("polygon", [(822, 620), (850, 575), (935, 550), (990, 575), (1050, 615), (1040, 680), (992, 765), (930, 790), (870, 765), (828, 745)], 9),
}
# Requisiten der Station selbst und alles, was von ihrem Licht getroffen wird.
OWN = {"well": "fountain", "coach": "carriage", "book": "books"}
LIT = {"well": ["statue7", "statue8", "urns", "crates"]}
GLOWS = {"A": "well", "B": "coach"}


def main(source: Path) -> None:
    full = Image.open(FULL / "raum.webp").convert("RGB")
    bare = Image.open(source / "raum.webp").convert("RGB")
    known = json.loads((FULL / "raum.json").read_text())
    other = json.loads((source / "raum.json").read_text())
    masks = {}
    union = np.zeros((full.height, full.width), np.uint8)
    for name, (kind, points, soft) in SHAPES.items():
        mask = Image.new("L", (full.width // 2, full.height // 2), 0)
        draw = ImageDraw.Draw(mask)
        if kind == "ellipse":
            draw.ellipse(points[0] + points[1], fill=255)
        else:
            draw.polygon(points, fill=255)
        masks[name] = mask.filter(ImageFilter.GaussianBlur(soft)).resize(full.size, Image.BILINEAR)
        union = np.maximum(union, np.asarray(masks[name]))
    Image.composite(bare, full, Image.fromarray(union)).save(FULL / "leer.webp", quality=92, method=6)
    result = {"stages": {}, "props": [], "glows": []}
    for name, mask in masks.items():
        box = mask.getbbox()
        piece = full.convert("RGBA")
        piece.putalpha(mask)
        piece.crop(box).save(FULL / f"s_{name}.webp", quality=92, method=6)
        own = [p["name"] for p in known["props"] if p["name"].startswith(OWN.get(name, "-"))]
        lit = [p["name"] for p in known["props"] if any(p["name"].startswith(k) for k in LIT.get(name, []))]
        result["stages"][name] = {"at": box[:2], "size": [box[2] - box[0], box[3] - box[1]], "props": own + lit}
        for prop in other["props"]:
            if any(prop["name"].startswith(k) for k in LIT.get(name, [])):
                shutil.copy(source / f"v_{prop['name']}.webp", FULL / f"v_leer_{prop['name']}.webp")
                result["props"].append({**prop, "name": "leer_" + prop["name"], "solid": False, "until": name})
    for glow in other["glows"]:
        if glow["name"] in GLOWS:
            shutil.copy(source / f"licht_{glow['name']}.webp", FULL / f"licht_leer_{glow['name']}.webp")
            result["glows"].append({"name": "leer_" + glow["name"], "like": glow["name"], "at": glow["at"], "until": GLOWS[glow["name"]]})
    shutil.copy(source / "lichtkarte.png", FULL / "lichtkarte_leer.png")
    (FULL / "stufen.json").write_text(json.dumps(result, separators=(",", ":")))


main(Path(sys.argv[1]))
