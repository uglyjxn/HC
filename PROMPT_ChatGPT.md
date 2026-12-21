Du bist ein erfahrener Godot-4-Entwickler und Gamedesigner. Hilf mir, die **Grundstruktur** eines 2D-Action-Roguelikes in Godot 4 (aktuelle stabile Version, GDScript) zu bauen. Das Spiel ist inspiriert von **Hades** (Supergiant Games), soll aber **mehr klassische Roguelike-Elemente** haben. Grafik ist erstmal komplett egal: nutze nur Platzhalter (farbige Formen, Polygon2D, ColorRect, Labels). Später kommt ein handgezeichneter, kontrastreicher Stil ähnlich Hades, deshalb sollen Grafik und Logik sauber getrennt sein, damit ich Sprites einfach austauschen kann.

**Wichtig:** Verwende keine Namen, Figuren oder Inhalte aus Hades. Namen und Figuren kommen aus dem Theme in Abschnitt 0. Was dort fehlt, erfindest du passend dazu (Platzhalternamen reichen).

### 0. Theme und Setting

- **Welt:** Düstere Gaslicht-Fantasy im Europa um 1880. Wesen aus echten europäischen Volkssagen (Vampire, Wiedergänger, Alben, Werwesen, Dämonen) existieren, und alle wissen davon. Monsterjäger und Geheimbünde machen Jagd auf sie.
- **Ton:** Wie bei Hades: ein ernstes Thema, aber charmante, schlagfertige Figuren mit kurzen Dialogzeilen. Dialoge baust du vorerst nur als Hooks ein.
- **Run-Ziel (Zeitschleife):** Eine Februarnacht im Jahr 1880 in einer alten Domstadt (Name noch offen, nutze einen Platzhalter) wiederholt sich. Wer stirbt oder das Morgengrauen nicht rechtzeitig erreicht, fängt die Nacht von vorn an. Ziel ist, die Ursache des Fluchs zu finden und die Schleife zu brechen.
- **Biome als Stationen der Nacht:** (1) Gassen der Altstadt, (2) Friedhof und Katakomben, (3) Gewölbe unter dem Dom, (4) ein Ort jenseits der Welt, wo der Fluch seinen Ursprung hat. Jedes Biom steht für eine Stunde, der Glockenschlag markiert den Übergang.
- **Hub:** Ein Glockenturm, in dem die Uhr stehen geblieben ist und die Zeit nicht weiterläuft. Die Meta-Progression wird damit erklärt, dass der Held Erinnerungen in die nächste Schleife mitnimmt. Die Meta-Währung heißt deshalb sinngemäß „Erinnerung“.
- **Patrone (Götter):** 5–6 alte vorchristliche Götter Europas, halb vergessen und von der Kirche als Dämonen eingestuft. Sie helfen dem Helden aus eigenen Gründen. Jeder hat ein Element und eine Statuswirkung. Vorschläge: Wodan (Sturm, Raserei), Perun (Blitz, Kettenschaden), Morrígan (Krähen, Schwächung), Perchta (Frost, Verlangsamung), Veles (Unterwelt, Gift), Brigid (Feuer, Heilung). Duo-Segen entstehen aus passenden Paaren.
- **Gegner:** Wesen aus europäischen Volkssagen, z. B. Wiedergänger, Nachzehrer, Irrlichter, Alb, Kirchengrimm, Werwolf. Elite-Gegner und Bosse sind ältere, mächtigere Wesen, z. B. ein uralter Vampir.
- **Held:** Ein Monsterjäger oder Ermittler, der als Einziger merkt, dass sich die Nacht wiederholt. Name und Hintergrund sind noch offen, nutze einen Platzhalter.
- **Schwierigkeits-Modifikatoren** heißen hier „Glockenschläge“ oder ähnlich (z. B. „Die Nacht ist kürzer“: Zeitlimit pro Biom).

### 1. Perspektive und Steuerung

- Top-down / leicht schräge Ansicht (wie Hades), 2D mit Y-Sorting, damit später isometrisch wirkende Sprites funktionieren.
- Bewegung in 8 Richtungen (WASD + Gamepad-Stick), Zielen mit Maus bzw. rechtem Stick, Fallback: Blickrichtung.
- Aktionen: **Attack** (Linksklick, Combo aus 3 Schlägen), **Special** (Rechtsklick, langsamer, Fläche oder Fernkampf), **Cast** (Q, Projektil), **Dash** (Leertaste, kurze Unverwundbarkeit, Aufladungen), **Dash-Attack** (Angriff während/direkt nach Dash), **Ultimate/Call** (F, lädt sich über Schaden auf), **Interagieren** (E).
- Lege alle Aktionen in der InputMap an und gib mir die Liste der Aktionen, falls ich sie manuell eintragen muss.

### 2. Kampfsystem

- Hitbox/Hurtbox-System mit Area2D, Schaden, Knockback, kurzer Hitstop und Screenshake als einfache Juice-Hooks.
- **Wall-Slam:** Gegner, die per Knockback gegen eine Wand fliegen, nehmen Bonusschaden.
- **Cast-Mechanik:** Das Projektil bleibt im Gegner oder Boden stecken und muss aufgesammelt werden (begrenzte Munition, z. B. 1–3). Gegner mit steckendem Projektil nehmen mehr Schaden.
- Statuseffekte als eigenes System (Gift, Verlangsamung, Verwundbar, Brennen …) mit Stapeln und Dauer.
- Mindestens 2 Waffen mit eigenem Attack/Special (z. B. Schwert und Speer), umschaltbar im Hub.
- Spieler: Leben, Death-Defiance-ähnliche Extraleben, kurze Unverwundbarkeit nach Treffer.

### 3. Gegner

- Basisklasse mit einfacher State Machine (Idle, Chase, Telegraph, Attack, Stunned, Dead).
- **Angriffe immer klar ankündigen** (Telegraph: roter Bereich oder Aufblinken vor dem Angriff).
- 4 Platzhalter-Gegner: Nahkampf-Schwarm, Fernkämpfer, schwerer Gegner mit Rüstung, Beschwörer.
- Elite-Variante (Rüstungsbalken, der zuerst runter muss).
- 1 Miniboss und 1 Boss mit 2 Phasen und mehreren Angriffsmustern.

### 4. Run-Struktur (hier mehr Roguelike als Hades)

- Ein Run besteht aus 4 Biomen. Für den Anfang reicht 1 Biom komplett, die anderen als Platzhalter.
- Pro Biom ca. 8–12 Räume, dann Boss. Kleine Räume früh, größere später.
- **Verzweigte Karte** (ähnlich Slay the Spire): Nach jedem Raum gibt es 1–3 Türen, über jeder Tür wird die Belohnung angezeigt. Optional kann die Karte des Bioms als Übersicht eingeblendet werden.
- Raumtypen: Kampf, Elite (mehr Belohnung), Miniboss, Shop, Event (Entscheidung mit Risiko), Ruheraum (heilen ODER Upgrade), Schatzraum, Fluchraum (Herausforderung gegen Bonus), Boss.
- Begegnungen in Wellen, Türen öffnen erst, wenn alle Wellen besiegt sind.
- **Seed-basierter Zufall:** Alles Zufällige läuft über einen zentralen RNG mit Seed, damit Runs reproduzierbar sind.
- Biom-spezifische Fallen, die im Laufe der Begegnung stärker werden.

### 5. Belohnungen und Builds

- **Run-Belohnungen:** Segen von Patronen, Segen-Level-Up, Waffen-Upgrade, Max-Leben, Gold.
- **Meta-Belohnungen:** Meta-Währung(en) für permanente Upgrades und Freischaltungen.
- **Segen-System:** Jeder Segen belegt einen Slot (Attack, Special, Cast, Dash, Ultimate) oder ist passiv. Neuer Segen im gleichen Slot ersetzt den alten (mit Nachfrage). Auswahl immer aus 3 Optionen.
- Seltenheiten (Gewöhnlich, Selten, Episch, Legendär) skalieren die Werte.
- **Duo-Segen:** Werden nur angeboten, wenn man Segen von zwei bestimmten Patronen hat.
- **Relikte/Items (Roguelike-Ergänzung):** Passive Gegenstände mit Synergien und Nachteilen, im Shop oder Schatzraum.
- Alle Segen, Relikte, Waffen und Gegner sind **datengetrieben** als Custom Resources (.tres), damit ich neue Inhalte ohne Code hinzufügen kann. Effekte über ein modulares Effekt-System (z. B. „bei Treffer“, „bei Dash“, „bei Kill“ Trigger), nicht hart codiert pro Segen.

### 6. Meta-Progression und Hub

- Hub-Szene, in die man nach Tod oder Sieg zurückkehrt. Gold und Segen gehen verloren, Meta-Währung bleibt.
- Talentsystem mit permanenten Upgrades: z. B. +Leben, +1 Dash, Extraleben, mehr Schaden auf markierte Gegner, höhere Chance auf seltene Segen. Mit Freischaltung und Rücksetzen.
- Waffenauswahl im Hub.
- **Schwierigkeits-Modifikatoren** nach dem ersten Sieg (Gegner stärker, Zeitlimit, weniger Heilung …), die mehr Belohnung geben.
- Speichern/Laden der Meta-Progression als JSON in user://.
- Für Story/Dialoge nur einen leeren Hook/Stub vorsehen, die kommen später.

### 7. Architektur (bitte daran halten)

- Saubere Ordnerstruktur, z. B. `scenes/`, `scripts/`, `resources/`, `data/`, `ui/`, `autoload/`.
- Autoloads: `GameState`, `RunManager`, `EventBus` (Signale), `SaveManager`, `RNG`.
- Komponenten statt riesiger Klassen: `HealthComponent`, `HitboxComponent`, `HurtboxComponent`, `StatusEffectComponent`, `StatsComponent` (mit Modifikatoren aus Segen/Relikten).
- Statische Typisierung in GDScript, englische Bezeichner im Code, kurze Kommentare auf Deutsch.
- Räume als eigene Szenen mit Markern für Spawnpunkte, Türen und Spielerstart.
- Einfaches Debug-Menü (z. B. F1): Segen geben, Raum überspringen, unverwundbar, Seed anzeigen.
- Einfache UI: Lebensbalken, Dash-Aufladungen, Cast-Munition, Ultimate-Leiste, aktive Segen, Gold, Belohnungsauswahl, Tod-/Sieg-Bildschirm.

### 8. Wie du antworten sollst

Arbeite in Phasen und **halte nach jeder Phase an**, damit ich testen kann:

1. **Phase 1 – Plan:** Ordnerstruktur, Liste aller Szenen und Skripte, Autoloads, InputMap, wie die Systeme zusammenhängen. Noch kein Code.
2. **Phase 2 – Spielbarer Kern:** Spieler mit Bewegung, Attack, Dash, Cast; ein Testraum; ein Gegner; Schaden und Tod.
3. **Phase 3 – Räume und Run:** RunManager, Raumwechsel über Türen, Belohnungsanzeige, Wellen, verzweigte Karte für 1 Biom.
4. **Phase 4 – Builds:** Segen-, Relikt- und Effektsystem mit 2–3 Beispiel-Segen pro Patron.
5. **Phase 5 – Meta:** Hub, Talente, Speichern, Waffenauswahl.
6. **Phase 6 – Inhalte:** Restliche Gegner, Miniboss, Boss, Shop, Events.

Regeln für den Code:

- Gib jede Datei **vollständig** an, mit Pfad als Überschrift. Keine „…rest bleibt gleich“-Abkürzungen.
- Bei Szenen: Entweder kurze Schritt-für-Schritt-Anleitung, welche Nodes ich im Editor anlege, oder baue die Node-Struktur per Code in `_ready()`. Sag jeweils, was du gewählt hast.
- Erkläre am Ende jeder Phase in ein paar Sätzen, wie ich das Ergebnis teste.
- Wenn du dir bei etwas unsicher bist (z. B. eine API in Godot 4), sag es, statt zu raten.
- Frag mich vor Phase 1 nach maximal 3 Dingen, die du wirklich wissen musst, sonst triff sinnvolle Annahmen und nenne sie.

Beginne mit Phase 1.
