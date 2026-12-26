# Räume rendern

Für eine frische Cloud-Maschine ohne Grafikkarte. Branch `atelier`, die Grundrisse stehen fertig in `plan.py`.

## Einrichten

```bash
git fetch origin atelier && git checkout atelier
pip install bpy==5.3.1 OpenEXR numpy numba scipy opencv-python-headless shapely
python3 tools/atelier/room.py pruefen
```

`pruefen` muss "43 Grundrisse geprüft" ohne weitere Zeilen melden.

## Rendern

Immer nur ein Raum gleichzeitig. Ein großer Raum braucht bis zu 9 GB Speicher und rund 10 Minuten, bei zweien bricht das System einen ab (Fehlercode 137).

```bash
setsid nohup tools/atelier/reihe.sh /tmp/reihe.log old_town/alley old_town/market > /dev/null 2>&1 &
```

Fertig, wenn hinter dem Raum in `/tmp/reihe.log` eine 0 steht. Jeder Raum schreibt `art/raeume/<gebiet>/<raum>/` und `scenes/rooms/<gebiet>/<raum>.tscn`.

## Aufteilung

Domplatz, Gebeinkammer und Schleusenkammer sind schon fertig und werden nicht neu gerendert.

- Altstadt: `old_town/{alley,market,churchyard,fountain,gallows,brewery,timber,bridge,stage,graveyard,cathedral_gate,hof,rest,treasure,shop,event}`
- Katakomben: `catacombs/{candles,cistern,canons,mill,cellar,roots,belfry,archive,chasm,nest,foundry,rest,treasure,shop,event}`
- Siele: `sewers/{ferry,pipes,china,hookyard,basin,rest,treasure,shop,event}`

## Ansehen

`raum.webp` ist der Boden mit den Wänden, `v_*.webp` sind die Requisiten davor. Zu prüfen: schwarze oder fehlende Flächen, Requisiten in Mauern, Tore ohne Licht, unlesbar dunkler Boden. Die Zeile "Boden unter 90" in der Logdatei sagt, wie viel Boden dunkel ist.

Einen Fehler im Raum selbst in `plan.py` beheben und den Raum neu rendern. `room.py`, `stage.py`, `ink.py`, `walls.py`, `props.py` und `pieces.py` gelten für alle Gebiete und bleiben beim Rendern unverändert.

## Abgeben

Jedes Gebiet hat einen eigenen Branch von `atelier`: `atelier-altstadt`, `atelier-katakomben`, `atelier-siele`. Nach jedem Raum nur dessen Ordner und Szene committen und pushen, dazu `plan.py`, falls geändert. Godot, Tests und das Zusammenführen auf `atelier` folgen danach an einer Stelle.
