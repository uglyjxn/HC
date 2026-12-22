"""Übernimmt Jans Auswahl (choice.json) aus den Fassungen ins Spiel.

J = bisheriger Klang bleibt. A, B, C kommen aus choices.py und music_choices.py.
Neue Dateien werden so laut wie die ersetzten, die Mischung in sound.gd bleibt gültig.
Aufruf: python3 tools/sound/install.py <Geräusche> <Musik> (Zielordner der beiden Skripte)
"""
import json
import re
import shutil
import sys
from pathlib import Path
import numpy as np
import pyloudnorm
import soundfile as sf

HERE = Path(__file__).resolve().parent
ASSETS = HERE.parents[1] / "assets"
SOUND, MUSIC = ASSETS / "sound", ASSETS / "music"
SR = 44100
TOP = .9


def loud(x):
    """Lauteste 80 ms, nach Gehör gewichtet."""
    x = np.concatenate([x if x.ndim == 2 else x[:, None], np.zeros((SR // 5, x.shape[1] if x.ndim == 2 else 1))])
    for stage in pyloudnorm.Meter(SR)._filters.values():
        x = np.stack([stage.apply_filter(x[:, c]) for c in range(x.shape[1])], 1)
    total = np.cumsum(np.mean(x ** 2, axis=1))
    k = int(.08 * SR)
    return np.sqrt(np.max(total[k:] - total[:-k]) / k)


def limit(x):
    """Nur Spitzen über 0,6 weich stauchen."""
    return np.where(np.abs(x) > .6, np.sign(x) * (.6 + (TOP - .6) * np.tanh((np.abs(x) - .6) / (TOP - .6))), x)


def takes(name):
    return sorted(p for p in SOUND.iterdir() if re.fullmatch(re.escape(name) + r"(_\d+)?\.(wav|ogg)", p.name))


def write(path, x):
    if path.suffix == ".wav":
        sf.write(path, x, SR, subtype="PCM_16")
        return
    with sf.SoundFile(path, "w", SR, x.shape[1], format="OGG", subtype="VORBIS") as f:
        for i in range(0, len(x), SR): f.write(x[i:i + SR])


def main():
    sounds, music = map(Path, sys.argv[1:3])
    for name, pick in json.loads((HERE / "choice.json").read_text()).items():
        if pick == "J": continue
        if name in ("court", "night", "severin"):
            for layer in "ab": shutil.copy(music / pick / f"{name}_{layer}.ogg", MUSIC)
            continue
        if name.startswith("amb_"):
            shutil.copy(music / pick / f"{name}.ogg", SOUND)
            continue
        new = [sf.read(p)[0] for p in sorted(sounds.glob(f"{name}.{pick}.*.wav"))]
        old = takes(name)
        assert new and old, name
        aim = max(loud(sf.read(p)[0]) for p in old)
        gain = aim / max(map(loud, new))
        new = [limit(x * gain) for x in new]
        miss = 20 * np.log10(aim / max(map(loud, new)))
        for p in old:
            p.unlink()
            p.with_name(p.name + ".import").unlink(missing_ok=True)
        for i, x in enumerate(new):
            write(SOUND / f"{name}{'' if len(new) == 1 else f'_{i + 1}'}.{'wav' if x.ndim == 1 else 'ogg'}", x)
        print(f"{name:14s} {pick} {len(old)}>{len(new)} {20 * np.log10(gain):+5.1f} dB, max {max(len(x) for x in new) / SR:.1f} s" + (f", fehlen {miss:.1f} dB" if miss > .7 else ""))


if __name__ == "__main__":
    main()
