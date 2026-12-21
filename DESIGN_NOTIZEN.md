# Hades-Roguelike in Godot – Design-Notizen

Stand: 20.12.2026, Version 2

## So benutzt du den Prompt

Kopier den kompletten Inhalt von `PROMPT_ChatGPT.md` in einen neuen ChatGPT-Chat. ChatGPT arbeitet in 6 Phasen und hält nach jeder an, damit du in Godot testen kannst. Wenn etwas nicht läuft: Fehlermeldung aus der Godot-Konsole zurück an ChatGPT geben.

Tipp: Lass ChatGPTs Code direkt in diesen Ordner speichern (Godot-Projekt hier anlegen), dann kann ich später mitlesen und helfen.

## Theme (Kurzfassung)

- Düstere Gaslicht-Fantasy, Europa um 1880, Wesen aus europäischen Volkssagen
- Ton charmant und schlagfertig wie Hades
- Zeitschleife: eine Februarnacht in einer alten Domstadt wiederholt sich, Fluch brechen
- Biome = Stunden der Nacht: Altstadt, Friedhof/Katakomben, Domgewölbe, Ursprung des Fluchs
- Hub: Glockenturm mit stehengebliebener Uhr, Meta-Währung „Erinnerung“
- Patrone: vergessene vorchristliche Götter (Wodan, Perun, Morrígan, Perchta, Veles, Brigid)

## Was aus Hades übernommen wird

| Hades | In unserem Spiel |
|---|---|
| Attack, Special, Cast, Dash (mit Unverwundbarkeit), Dash-Strike | Gleiche vier Grundaktionen plus Dash-Attack |
| Cast-Projektil bleibt im Gegner stecken, muss aufgesammelt werden | Übernommen |
| Boons von Olympiern, ein Boon pro Aktions-Slot, Duo-Boons | Vergessene Götter, gleiches Slot-System, Duo-Segen |
| Belohnung des nächsten Raums wird über der Tür angezeigt | Übernommen, plus verzweigte Karte (mehr Roguelike) |
| Run-Belohnungen vs. Meta-Belohnungen | Übernommen |
| 4 Biome, je ca. 10–14 Kammern, Miniboss, Boss am Ende | 4 Biome als Stunden der Nacht |
| Shop, Brunnen, Ruheräume | Shop, Event-Räume, Ruheraum |
| Haus des Hades + Spiegel der Nacht | Glockenturm-Hub + Talentsystem mit „Erinnerung“ |
| Wände für Knockback-Schaden, Biome mit eigenen Fallen | Wall-Slam + Fallen pro Biom |
| Heat / Pakt der Bestrafung | „Glockenschläge“ als Schwierigkeits-Modifikatoren |

## Offene Punkte für später

- Artstyle: Hades-ähnlicher Look (handgezeichnet, dicke Konturen, starke Farbkontraste pro Biom) – eigener Prompt, wenn der Kern läuft
- Name der Stadt, Name und Geschichte des Helden, was den Fluch auslöst
- Story/Dialoge im Hub, NPC-Beziehungen
- Sound, Musik, Juice-Feinschliff
- Balancing: Zahlenwerte für Schaden, Leben, Seltenheiten
