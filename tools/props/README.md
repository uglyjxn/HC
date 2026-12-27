# Requisiten

Alle Requisiten entstehen mit der Figurenschmiede der Gegner (`tools/bestiary/forge.py`), also mit derselben Tusche, denselben Farbstufen und demselben Licht.

- `kit.py`: Materialien und Bauteile (Mauer, Laterne, Kerze, Rad, Schnee …)
- `models.py`: die 25 Requisiten und `CATALOG` mit Maßstab und Bildausschnitt
- `quarters.py`: Deckung der später dazugekommenen Kampfräume (Galgen, Fässer, Holzstapel, Bühne, Knochenmühle, Wurzelstock, Archivregal)
- `build.py`: rendert die PNG-Dateien an ihren Platz und trägt Höhe und Fuß in `scenes/hub/modules/` ein
- `relics.py`: gemeinsame Werkzeuge für Symbole (176 × 176), von signs.py, augments.py und unlocks.py benutzt. Die Relikte selbst gibt es im Spiel nicht mehr.
- `unlocks.py`: Bilder des Freischalt-Menüs in `assets/unlock` (Talente, Glockenschläge, Sockel) sowie Säbel und Lanze in `assets/weapons`
- `gods.py`: Zeichen der sechs Götter (`assets/gods`), Zustände über Gegnern (`assets/states`), Ladungen und Anrufung im HUD (`assets/hud`)

Programmsymbol, Startbild und Kartenkopf schneidet `tools/title/icon.py` aus dem Porträt von Elias.

Neu rendern: `python tools/props/build.py market carriage` (ohne Namen alle, rund eine Minute).
Im Spiel ansehen: `<godot> --path . res://tools/capture_props.tscn`, Bilder in `art_preview_ingame/props/`.
