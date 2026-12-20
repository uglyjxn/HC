# Die dreizehnte Stunde

Godot 4.8 · Phase 3 · Gassen der Altstadt

Öffne project.godot und starte mit F5. Die Startszene ist scenes/main/old_town.tscn. Der bisherige Übungshof bleibt unter scenes/main/main.tscn mit F6 spielbar.

## Altstadt testen

1. Drücke Tab oder View für die pausierte Karte. Ein Doppelring markiert deinen Standort. Türkis zeigt den besuchten Weg, Gold die nächsten Ziele. Der Seed steht rechts oben.
2. Besiege zwei Wellen pro Station. Orange Ringe kündigen die Spawnpunkte an. Weiche dem roten Kreis der Gaslaterne aus. Ihr Intervall verkürzt sich während des Kampfes.
3. Der Lohn für den aktuellen Raum wird einmalig nach der letzten Welle gutgeschrieben. Türen im Norden zeigen den Lohn des **nächsten** Raums. Gehe nach der Freigabe zur gewünschten Tür und drücke E oder A am Gamepad.
4. Leben, Boni, Gold und Dash-Ladungen bleiben beim Wechsel erhalten. Silberkeile kommen zurück. Gold hat bis zur Shop-Phase noch keinen Verwendungszweck.
5. Am Domtor endet der Testlauf nach drei Wellen. Der eigentliche Boss folgt in Phase 6. Enter oder A startet nach Tod oder Abschluss eine neue Nacht.

F1 öffnet die Entwicklungswerkzeuge. Gib 18800217 ein und wähle „Mit diesem Seed neu starten“ für einen Weg mit neun regulären Räumen und dem Domtor. „Raum abschließen“ vergibt die Belohnung und schaltet die Ausgänge frei. F5 startet regulär mit einem neuen Seed.

## Aufbau

RunManager verwaltet den aktuellen Knoten und die Belohnungen. MapGenerator erzeugt aus getrennten RNG-Strömen die Verbindungen, Raumlayouts, Belohnungen und Spawnfolgen. Die drei Layouts unter scenes/rooms/old_town/ enthalten Marker für Spielerstart, Türen, Gegner, Lampe und Hindernisse. Zur Laufzeit werden die Wände, Angriffsbereiche und Gegner hinzugefügt. Die Spielfigur bleibt beim Austausch der Rauminstanz bestehen.

Starte tests/generation/old_town.tscn mit F6 für den Kartentest. Er vergleicht 100 Seeds und prüft einen kompletten Lauf mit simulierten Kills und Türinteraktionen. Erwartet wird PASS in der Ausgabe. QUELLTEXT_3.md enthält die vollständigen Dateien dieser Phase.

## Frühere Testszene · Phase 2b

Die schräg projizierte Spielfläche entsteht über den Canvas-Transform in scripts/main/main.gd. Figuren und Mauerfronten sind Platzhalter. Die Physik bleibt auf der unverzerrten 2D-Ebene.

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