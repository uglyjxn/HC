# Erzeugt aus den Gegner-Sheets je Gegner eine SpriteFrames-Ressource ohne uid.
# Quelle der Clips: art_preview/G12/bestiary/timing.js (Startbild, Bilder, Trefferbild, Ausholzeit).
# Aufruf aus dem Projektordner:  python tools/build_enemy_frames.py
# Layout laut pack.py: 256er-Zellen, 8 Bilder je Zeile, eine Ansicht, Fußpunkt (128,169).
from pathlib import Path
import json
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "art_preview" / "G12" / "bestiary" / "timing.js"
OUT = ROOT / "assets" / "enemies"
CELL = 256
PIVOT = (128, 169)
FPS = 20
LOOPED = {"idle", "walk"}

sequences = json.loads(SOURCE.read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
meta = {"pivot": PIVOT, "fps": FPS, "models": {}}
for model, clips in sequences.items():
	ext, subs, anims = [], [], []
	top = CELL
	for i, (clip, (start, count, at, warn)) in enumerate(clips.items()):
		sheet = OUT / f"{model}-{clip}.png"
		with Image.open(sheet) as im:
			assert im.size == (CELL * min(count, 8), CELL * ((count + 7) // 8)), (sheet, im.size)
			if clip == "idle":
				box = im.crop((0, 0, CELL, CELL)).getbbox()
				top = box[1] if box else top
		ext.append(f'[ext_resource type="Texture2D" path="res://assets/enemies/{model}-{clip}.png" id="{i + 1}"]')
		frames = []
		for j in range(count):
			name = f"{clip}{j}"
			subs.append(f'[sub_resource type="AtlasTexture" id="{name}"]\natlas = ExtResource("{i + 1}")\nregion = Rect2({CELL * (j % 8)}, {CELL * (j // 8)}, {CELL}, {CELL})\n')
			frames.append(f'{{"duration": 1.0, "texture": SubResource("{name}")}}')
		loop = "true" if clip in LOOPED else "false"
		anims.append(f'{{"name": &"{clip}", "speed": {FPS}.0, "loop": {loop}, "frames": [{",".join(frames)}]}}')
	steps = len(ext) + len(subs) + 1
	text = f'[gd_resource type="SpriteFrames" load_steps={steps} format=3]\n\n' + "\n".join(ext) + "\n\n" + "\n".join(subs) + "\n[resource]\nanimations = [" + ",\n".join(anims) + "]\n"
	(OUT / f"{model}.tres").write_text(text, encoding="utf-8", newline="\n")
	meta["models"][model] = {
		"head": PIVOT[1] - top,
		"clips": {clip: {"frames": count, "strike": at, "warning": round(warn, 3)} for clip, (start, count, at, warn) in clips.items()},
	}
(OUT / "timing.json").write_text(json.dumps(meta, indent=1), encoding="utf-8", newline="\n")
print(len(sequences), "Gegner geschrieben")
