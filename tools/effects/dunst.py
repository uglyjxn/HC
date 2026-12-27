# Kachelbares Rauschen für Nebel und Dunst: assets/effects/dunst.png
# R große Schwaden, G feine Fetzen, B ganz grobe Wolken für Böen und Lücken. Aufruf: python tools/effects/dunst.py
from pathlib import Path
import numpy as np
import cv2

SIZE = 512

def octave(rng, cells):
    # Zufallsgitter, das am Rand umläuft, weich vergrößert.
    grid = np.pad(rng.random((cells, cells), np.float32), 4, mode="wrap")
    step = SIZE // cells
    big = cv2.resize(grid, None, fx=step, fy=step, interpolation=cv2.INTER_CUBIC)
    return big[4 * step:4 * step + SIZE, 4 * step:4 * step + SIZE]

def cloud(rng, first, count, ridged=False):
    total = np.zeros((SIZE, SIZE), np.float32)
    for i in range(count):
        layer = octave(rng, first * 2 ** i)
        if ridged:
            layer = 1 - np.abs(layer * 2 - 1)
        total += layer * 0.5 ** i
    # Gleichmäßig verteilte Werte, damit Schwellen im Shader Flächenanteile sind.
    rank = total.ravel().argsort().argsort().reshape(total.shape) / (SIZE * SIZE - 1)
    return cv2.GaussianBlur(np.pad(rank.astype(np.float32), 8, mode="wrap"), (0, 0), 1.0)[8:-8, 8:-8]

rng = np.random.default_rng(13)
red, green, blue = cloud(rng, 4, 6), cloud(rng, 4, 5, True), cloud(rng, 2, 3)
out = Path(__file__).resolve().parents[2] / "assets/effects/dunst.png"
cv2.imwrite(str(out), (np.dstack([blue, green, red]) * 255).round().astype(np.uint8))
