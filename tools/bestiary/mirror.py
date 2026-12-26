"""Baut assets/foes/doppel.tres: Elias' Säbelbilder als Gegnermodell für „Der andere Elias“.

Keine neuen Bilder, nur eine andere Reihenfolge der vorhandenen Bögen aus assets/elias.
Danach steht der Eintrag "doppel" in assets/foes/timing.json. Nach einem neuen Rendern von Elias erneut starten:
    python tools/bestiary/mirror.py
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'assets/elias/elias.tres'
FACES = ['S', 'SE', 'E', 'NE', 'N', 'NW', 'W', 'SW']


def cut(name, first, last):
    return [(name, i) for i in range(first, last + 1)]


# Je Clip: Bilder und das Bild, in dem der Angriff trifft (24 Bilder je Sekunde).
WIND = [('special', i // 2) for i in range(10)]
CALL = [('ultimate', i // 2) for i in range(12)]
CLIPS = {
    'idle': ([('idle', i // 2) for i in range(24)], 0),
    'walk': (cut('run', 0, 15), 0),
    'hit': (cut('hit', 0, 7), 0),
    'death': (cut('death', 0, 15), 0),
    'claws': (cut('slash', 0, 7) + cut('reverse', 0, 7) + cut('finish', 2, 15), 5),
    'smash': (WIND + cut('special', 6, 23), 10),
    'charge': (WIND + cut('dash', 0, 7) + cut('dash_attack', 0, 8), 10),
    'blink': (WIND + cut('dash_attack', 0, 8), 10),
    'fan': (WIND[:6] + cut('cast', 0, 11), 6),
    'spiral': (CALL + cut('ultimate', 6, 15) * 3, 12),
    'blasts': (CALL + cut('ultimate', 6, 15), 12),
    'swarm': (CALL + cut('ultimate', 6, 15), 12),
}


def main():
    text = SOURCE.read_text(encoding='utf-8')
    sheets = dict(re.findall(r'\[ext_resource type="Texture2D" path="([^"]+)" id="([^"]+)"\]', text))
    sheets = {key: path for path, key in sheets.items()}
    cells = {key: body for key, body in re.findall(r'\[sub_resource type="AtlasTexture" id="([^"]+)"\]\n(.*?)\n\n', text + '\n\n', re.S)}
    order = {}
    for line in text.splitlines():
        name = re.search(r'"name": &"([^"]+)"', line)
        if name:
            order[name.group(1)] = re.findall(r'SubResource\("([^"]+)"\)', line)
    used, animations = [], []
    for clip, (frames, _strike) in CLIPS.items():
        for face in FACES:
            ids = [order[f'{name}_{face}'][i] for name, i in frames]
            used += [i for i in ids if i not in used]
            shots = ', '.join(f'{{"duration": 1.0, "texture": SubResource("{i}")}}' for i in ids)
            loop = 'true' if clip in ('idle', 'walk') else 'false'
            animations.append(f'{{"name": &"{clip}_{face}", "speed": 24.0, "loop": {loop}, "frames": [{shots}]}}')
    needed = {re.search(r'ExtResource\("([^"]+)"\)', cells[i]).group(1) for i in used}
    out = ['[gd_resource type="SpriteFrames" format=3]', '']
    out += [f'[ext_resource type="Texture2D" path="{path}" id="{key}"]' for key, path in sheets.items() if key in needed]
    for i in used:
        out += ['', f'[sub_resource type="AtlasTexture" id="{i}"]', cells[i]]
    out += ['', '[resource]', 'animations = [' + ',\n'.join(animations) + ']', '']
    (ROOT / 'assets/foes/doppel.tres').write_text('\n'.join(out), encoding='utf-8', newline='\n')

    timing = ROOT / 'assets/foes/timing.json'
    data = json.loads(timing.read_text(encoding='utf-8'))
    # Fußpunkt und Dichte wie in HunterSprite (LIFT, DENSITY, HEAD).
    data['models']['doppel'] = {
        'head': 90, 'density': 1.5, 'fps': 24,
        'clips': {clip: {'frames': len(frames), 'strike': strike, 'foot': 61.5} for clip, (frames, strike) in CLIPS.items()},
    }
    timing.write_text(json.dumps(data, indent=1), encoding='utf-8', newline='\n')


if __name__ == '__main__':
    main()
