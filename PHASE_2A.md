# Die dreizehnte Stunde · Phase 2a

Öffne project.godot in Godot 4.8 und starte mit F5. Der Übungshof bleibt für 2a offen. Hindernisse folgen mit dem Wandaufprall in 2b.

WASD oder linker Stick bewegt Elias. Maus oder rechter Stick zielt. Linksklick oder RB löst die dreiteilige Combo aus, auch bei gehaltenem Knopf. Rechtsklick oder RT startet den verzögerten Rundumschlag. Leertaste oder LT verbraucht eine von zwei Dash-Ladungen. Für einen Dash-Hieb den Angriff während oder bis 0,18 Sekunden nach dem Dash neu drücken. Ein besiegter Wiedergänger wird nach 1,4 Sekunden ersetzt. Nach dem Tod starten Enter, E oder A neu. Im Spielfenster startet auch F5 neu.

## 10.3 Schadensberechnung · ersetzt den Abschnitt im ersten Plan

Nach Angriffswert, Boni und kritischem Treffer nimmt zuerst der separate goldene Rüstungsbalken Schaden. Der Überhang trifft das Leben. Bei 30 Rüstung und 45 Schaden sinkt die Rüstung auf null und das Leben um 15. Der nächste Treffer wirkt vollständig auf das Leben. Solange nach dem Treffer Rüstung übrig bleibt, widerstehen Elites Unterbrechungen und erhalten nur 20 % Rückstoß. Der brechende Treffer kann bereits unterbrechen.

| Gegner | Leben | Rüstungspunkte |
|---|---:|---:|
| Wiedergänger | 45 | 0 |
| Irrlicht | 30 | 0 |
| Grabwächter | 90 | 50 |
| Alb | 65 | 0 |
| Kirchengrimm | 650 | 100 |
| Graf Severin | 1800 | 200 |

Nur der Wiedergänger ist in 2a spielbar. Die übrigen Werte sind Planwerte. Zum Prüfen des goldenen Balkens in data/enemies/revenant.tres Armor auf 50 und Elite auf Ein setzen, anschließend auf 0 und Aus zurückstellen.

## Szenen

Die Szenendateien enthalten die festen Nodes. Beim Start erzeugt der Raum die vier Wände und setzt die Figuren an die Marker. Die Hurtbox erstellt ihren Kreis in _ready(). Die Hitbox erzeugt beim Angriff ihr Polygon. Komponenten sind Skripte mit class_name. Keine manuellen Editor-Schritte erforderlich.

## Test

tests/combat/duel.tscn mit F6 starten. Der Test simuliert den Kampf bis zum Neustart und beendet sich mit PASS im Ausgabefenster. Für das Spiel F5 verwenden.

## Grenze

2b umfasst Silberkeile, Wall-Slam, Hitstop, Screenshake, HUD und Debug-Menü. Eingaben für spätere Aktionen sind reserviert.