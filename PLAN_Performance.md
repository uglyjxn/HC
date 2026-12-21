# Plan: Performance

Stand: 21.12.2026. Schritt 1 und 2 sind umgesetzt, Schritt 3 und 4 sind offen. Die Messwerte unter „Ergebnis“ stammen von vor der Änderung (Commit c2c13d3).

## Nach Schritt 1 und 2

Gemessen mit einem simulierten Lauf durch 10 Räume bis zum Domtor, 2560×1440:

| | Vorher | Nachher |
|---|---|---|
| Längstes Bild nach dem Raumwechsel | 700 bis 800 ms, dazu ein zweiter Hänger mit rund 170 ms | 10 bis 20 ms, beim Kirchengrimm 38 ms |
| Welle oder Boss erscheint | 90 bis 1900 ms | höchstens 21 ms |
| Grafikspeicher bei Graf Severin | rund 1500 MB | rund 640 MB |

Das Aufbauen eines Raums selbst dauert einmalig 13 bis 54 ms. Der Start der Altstadt-Szene braucht beim ersten Mal weiter rund 2,3 s. Alle 6 Testszenen melden PASS.

Gemessen auf Jans PC (Ryzen 7 5700X, RX 9060 XT, 2560×1440, 165 Hz) mit Godot 4.8, VSync aus, mit einem Testskript außerhalb des Projekts. Für 165 FPS darf ein Bild höchstens 6,1 ms brauchen.

## Ergebnis

Das Hauptproblem sind Hänger. Die Grafikkarte ist nicht am Limit (2 bis 5 ms pro Bild).

| Was | Gemessen | Wann |
|---|---|---|
| Shader wird neu übersetzt | 0,85 bis 1,0 s Standbild | bei jedem Raumwechsel |
| Gegnerbilder werden geladen | Wiedergänger 0,09 s, Grabwächter 0,27 s, Kirchengrimm 0,7 bis 0,8 s, Graf Severin 1,5 bis 1,9 s | beim Erscheinen, auch wieder in der nächsten Welle |
| Treffereffekte | rund 0,9 ms pro Hieb, 1,3 ms pro Ring | im Kampf |
| HUD | 1,2 bis 1,7 ms | in jedem Bild |
| Bodendeko (`district/dress.gd`) | 1,1 bis 1,2 ms, Friedhof 2,8 ms | in jedem Bild |
| Schnee | 0,5 bis 1,2 ms | in jedem Bild |
| Feuer auf dem Domplatz | 0,8 ms | in jedem Bild |

Ein Bild dauert in leeren Räumen im Mittel 4,5 bis 6,5 ms und mit 6 Gegnern 5,6 bis 6,9 ms. Mit 6 Gegnern und 8 gleichzeitigen Effekten sind es 15 ms, also etwa 65 FPS (dieser Wert im 1280×720-Fenster).

Kaum messbar sind der Nacht-Shader, die Bodenreflexe und die PointLight2D der Effekte. Dort lohnt sich nichts.

## Schritt 1: Hänger beim Raumwechsel

**Ursache:** Jeder `CourtGlow` erzeugt ein eigenes `CanvasItemMaterial` mit additivem Blending. `layout.free()` löscht beim Raumwechsel alle davon. Godot wirft dann auch den zugehörigen Shader weg und übersetzt ihn im nächsten Raum neu.

**Änderung:** Ein gemeinsames Material als `static var` in `scripts/hub/court_glow.gd`, so wie es `falloff` für die Textur schon macht. `district/ink.gd` benutzt dasselbe Material für seinen Lichtfleck.

**Geprüft:** Mit einem dauerhaft gehaltenen Material fiel das erste Bild nach dem Wechsel von rund 720 ms auf 6 bis 19 ms, der zweite Hänger (rund 170 ms) verschwand.

**Offen:** Beim allerersten Raum bleibt der Hänger einmal. Er gehört hinter eine Schwarzblende oder in den Spielstart.

## Schritt 2: Hänger beim Erscheinen von Gegnern

**Ursache:** `enemy_sprite.gd` lädt die SpriteFrames erst in `_ready()`. Stirbt der letzte Gegner eines Typs, gibt Godot die Bilder frei und lädt sie bei der nächsten Welle neu. Außerdem sind die Blätter in `assets/turns` verlustfrei importiert und müssen erst entpackt werden.

**2a. Import umstellen:** Für `assets/turns` „VRAM Compressed“ mit „High Quality“ (BPTC). `assets/elias` und `assets/enemies` waren schon so importiert.
- Test mit zwei Blättern: `count_spiral` 269 ms auf 8 ms, `guard_smash` 99 ms auf 7 ms.
- Der Grafikspeicher pro Blatt sinkt auf ein Viertel. Alle Blätter in `assets/turns` zusammen: 1,8 GB auf 0,45 GB.
- Alle Blattgrößen sind durch 4 teilbar, das Format passt also.
- Die Bildqualität muss Jan ansehen, vor allem weiche Kanten und dunkle Verläufe. Die PNG-Dateien bleiben unverändert, der Schritt ist umkehrbar.

**2b. Vorladen und halten:** `OldTown.enter()` kennt über `RunManager.current.roster` alle Gegner des Raums. Es fordert deren SpriteFrames (auch die Elite-Variante und beschworene Wiedergänger) mit `ResourceLoader.load_threaded_request` an und hält sie bis zum nächsten Raumwechsel in einem Dictionary.
- Geprüft: Mit gehaltenen Bildern dauert das Erscheinen unter 0,5 ms, auch bei Graf Severin.

## Schritt 3: Treffereffekte billiger zeichnen

**Ursache:** `district/ink.gd` baut in jedem Bild viele Polygone neu. Ein Hieb besteht aus 10 Pinselstrichen mit je 82 Punkten, dazu 13 Splitter. `pts.insert(0, …)` verschiebt dabei jedes Mal das ganze Array, und Godot zerlegt jedes Polygon neu in Dreiecke.

**Änderung, in dieser Reihenfolge:**
1. `stroke()` füllt ein Array fester Größe und zeichnet Dreiecke mit fertiger Indexliste statt `draw_colored_polygon`.
2. Weniger Stützpunkte (etwa 20 statt 41) und weniger Nebenstriche.
3. Obergrenze für gleichzeitige Effekte (Vorschlag: 8), der älteste verschwindet zuerst.

**Ziel:** höchstens 0,3 ms pro Effekt. Das ist ein Zielwert, noch nicht getestet.

## Schritt 4: Nur neu zeichnen, was sich ändert

1. **HUD** (`ui/hud.gd`): Rahmen und feste Texte in einen eigenen Knoten, der nur bei Änderungen neu zeichnet. Nur Balken und Hinweise laufen weiter mit.
2. **Bodendeko** (`district/dress.gd`): einmal pro Raum in eine Textur rendern (SubViewport, `UPDATE_ONCE`) und als ein Sprite anzeigen. Am meisten bringt das im Friedhof (dort 1385 Draw Calls).
3. **Schnee** (`art/winter.gd`): die 590 Linien pro Bild durch CPUParticles2D oder einen kleinen Shader ersetzen.
4. **Feuer** (`art/ember.gd`): nur 20- bis 30-mal pro Sekunde neu zeichnen.

Zusammen sind das bis zu 4 bis 5 ms pro Bild. Der echte Gewinn wird kleiner sein, weil ein Teil der Kosten bleibt.

## Reihenfolge und Abnahme

| Schritt | Aufwand | Wirkung | Fertig, wenn |
|---|---|---|---|
| 1 | sehr klein | sehr groß | kein Bild über 30 ms beim Raumwechsel (außer dem ersten Raum) |
| 2a + 2b | klein bis mittel | sehr groß | kein Bild über 30 ms beim Erscheinen einer Welle oder des Bosses |
| 3 | mittel | groß im Kampf | 6 Gegner + 8 Effekte unter 8 ms |
| 4 | mittel | mittel | leere Räume unter 4 ms |

Nach jedem Schritt wird mit demselben Test neu gemessen. Nach Schritt 2 selbst spielen und dann entscheiden, ob 3 und 4 noch nötig sind.

## Nicht ändern

Spiellogik, Trefferzeitpunkte, Projektion (65 %), Aussehen von Nacht-Shader und Licht. Keine Bilder verkleinern, solange Schritt 2 reicht.
