# UI-Schmiede

Malt alle UI-Grafiken unter `assets/ui/` per Skript (Tuschekontur, Zellschattierung, Körnung, Schein).
Gerendert in doppelter Größe; `UiStyle` zeichnet sie auf halber Größe.

    pip install skia-python
    python tools/ui_forge/forge.py assets/ui

- `paint.py`: Malwerkzeuge (Pfade, Tusche, Schattierung, Rauschen, Schein)
- `icons.py`: eigene Symbole (Götterzeichen, Belohnungen, Relikte), nichts aus Hades
- `forge.py`: Rauten, Tafeln, Lebensbalken, Türkugeln, Banner, Medaillen

Danach Godot einmal öffnen, damit die Bilder neu importiert werden.
