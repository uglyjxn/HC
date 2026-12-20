# Die dreizehnte Stunde

Godot 4.8 · Phase 2b · Übungshof in Falkenbrück

Öffne project.godot und starte mit F5. Die schräg projizierte Spielfläche entsteht über den Canvas-Transform in scripts/main/main.gd. Figuren und Mauerfronten sind Platzhalter. Die Physik bleibt auf der unverzerrten 2D-Ebene.

| Eingabe | Aktion |
|---|---|
| WASD / linker Stick | Bewegung |
| Maus / rechter Stick | Zielen |
| Linksklick / RB | Säbel, halten für Combo |
| Rechtsklick / RT | Rundumschlag |
| Leertaste / LT | Dash, dann Angriff für Dash-Hieb |
| Q / LB | Silberkeil |
| F1 | Debug-Menü im Entwicklungsbuild |
| F5 | Neustart im Spielfenster |
| Enter / A | Nach dem Tod erneut starten |

## Phase 2b testen

- Schieße einen Silberkeil auf den Wiedergänger. Ein goldener Punkt markiert ihn. Jeder Keil erhöht Folgeschaden um 15 %. Nach fünf Sekunden oder beim Tod fällt er herunter. Laufe zum goldenen Kreis, um ihn zurückzuholen. Auch Fehlschüsse bleiben liegen.
- Wähle im F1-Menü „Wandaufprall vorbereiten“, schließe mit F1 und nutze sofort den Rundumschlag. Der Gegner erhält für diesen Test 100 Leben. Ein starker Aufprall verursacht einmalig 15 Basisschaden und kurzzeitige Betäubung.
- Vergleiche Treffer mit und ohne Hitstop und Kamerawackeln im F1-Menü. Das Menü pausiert den Kampf. Das HUD zeigt Leben, Dash-Ladungen und Silberkeile. Spätere Run- und Build-Werte folgen zusammen mit den jeweiligen Systemen.
- Starte tests/combat/duel.tscn und tests/combat/feedback.tscn einzeln mit F6. Erwartet wird jeweils PASS im Ausgabefenster.

Die Werte sind vorläufig. Das Balancing folgt nach Fertigstellung der Systeme. PHASE_2A.md und QUELLTEXT_2A.md dokumentieren den früheren Stand.