# Kulissenschmiede

Baut Requisiten, Wände, Klippen und Böden im selben Stil wie die Figuren aus `tools/bestiary`: große ebene Flächen, wenige Farbstufen, Tuschelinie außen, helle Grate, harter Schlagschatten.

```
pip install numpy numba scipy opencv-python-headless scikit-image pillow manifold3d imagequant
python tools/scenery/build.py      # Requisiten, einzeln z. B. market assets/siele/rest
python tools/scenery/walls.py      # Wände, Mauerkrone, Klippen (town crypt siele, wall crown vault)
python tools/scenery/ground.py     # Böden, Domplatz, Teppiche, Pfützen, Schnee, Lichtfleck, Steg, Untertasse
```

Jedes Skript schreibt direkt an den Platz im Spiel und braucht unter einer halben Minute.

| Datei | Inhalt |
| --- | --- |
| `chisel.py` | Körper aus ebenen Flächen (`hull`, `box`, `rock`, `prism`, `lathe`, `sweep` ...) und der Renderer |
| `kit.py` | Farbrampen und wiederkehrende Teile: Laterne, Kerze, Schädel, Kette, Efeu, Schnee |
| `town.py`, `quarters.py`, `under.py`, `sewer.py` | Modelle der Altstadt, der Sonderräume, der Katakomben und der Siele |

- Requisiten: Kamera `GAME`. Wände und Klippen: `FRONT`. Böden sind flach gemalt.
- Der Boden wird im Spiel um 45 Grad gedreht. Er bleibt dunkler und kontrastärmer als die Figuren.
- `build.py` trägt `height` und `foot` in `scenes/hub/modules/*.tscn` ein und meldet Bilder, die am Rand abgeschnitten sind.
- Was der Raum selbst zeichnet (Randsteine, Bodenkreise, Splitter), nutzt `district/carve.gd`. Die Tiefe unter den Räumen zeichnet `district/depths.gd`, Nebel und Mondlicht `art/night.gdshader`, Schnee und Tropfen `art/winter.gd`, `art/crypt_air.gd`, `art/siel_air.gd`.
