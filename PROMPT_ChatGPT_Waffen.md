# Prompt für ChatGPT: Neue Waffen

Stand: 21.12.2026. Vorlage zum Ansehen: Design „Neue Waffen: 10 Vorschläge“ (Waffenständer und Set W1–W10).

**Vor dem Einfügen:** Trag unten bei „Umsetzen“ die gewählten Kennungen ein (z. B. `W1, W7, W9`) und lösch die Beschreibungen der Waffen, die du nicht willst. Dann alles ab der Linie in den ChatGPT-Chat kopieren, der am Projekt arbeitet.

---

Du arbeitest weiter an „Die dreizehnte Stunde“ (Godot 4.8, GDScript, Compatibility-Renderer). Diesmal geht es um **neue Waffen**. Bestehendes Kampfgefühl, Segen und Tests sollen unverändert bleiben.

**Umsetzen:** W__, W__, W__

## Feste Regeln (gelten weiter)

- Komponenten sind nur Skripte mit `class_name`. Keine neuen Szenen-Komponenten.
- In `.tscn`-Dateien keine erfundenen `uid`-Einträge.
- Rüstung ist eine eigene Leiste. Kein fester Abzug pro Treffer.
- Die Welt wird mit 0,65 vertikal projiziert (`WorldView`). Alles, was du in der Welt zeichnest (Kegel, Ringe, Gruben, Strahlen), muss das ausgleichen, so wie `door.gd` und die bestehenden Effekte es tun. Kreise in Spiellogik sind echte Kreise, sie werden nur gestaucht dargestellt.
- Blickrichtung kommt nur von Maus oder rechtem Stick (`controls.aim`), nie von WASD. Alle Waffen zielen über `actor.facing`.
- Nach jeder Phase `powershell -ExecutionPolicy Bypass -File tests\run_all.ps1 -Godot "<Pfad zu Godot>"` ausführen. Alle Tests müssen grün bleiben. Dann committen und anhalten, damit Jan testen kann.
- Keine Figuren, Namen oder Motive aus anderen Spielen. Nichts aus dem Liber Umbrarum.

## Wie der Kampf heute funktioniert (bitte lesen, bevor du anfängst)

- `WeaponData` (`resources/definitions/weapon_data.gd`) hat fünf Einträge je Array: drei Combo-Hiebe, Special (Index 3), Dash-Angriff (Index 4). `damage`, `reach`, `arc`, `recovery`, `push`, dazu `returning` für die Lanze.
- `AttackController` (`scripts/player/attack_controller.gd`) puffert Eingaben, zählt die Combo, startet das Special mit 0,24 s Ausholen und erzeugt Treffer mit `HitboxComponent.create(actor, facing, reach, arc, damage, push)`. `box.kind` ist `"attack"` oder `"special"`. Davon hängen die Segen ab.
- Beim Special ruft er `actor.build.executor.special()` auf (Feld-Segen). Der Dash ruft `executor.fire("dash", actor)`. Treffer laufen über `build.strike(target, amount, impulse, kind)`, wenn ein Build da ist.
- `haste`-Multiplikator und Raserei (`rage`) verkürzen die Erholung nur bei Combo-Hieben.
- Status: `rage`, `frost`, `poison`, `burn`, `weak`, `vulnerable`, `mark` (`StatusEffectComponent`). Wandaufprall über `Fighter.travel`, Abgründe über `AbyssPit` (Ebene 32, `AbyssPit.swallows`).
- Referenz für die Stärke: Der Säbel macht mit der vollen Combo etwa 80 Schaden pro Sekunde. Neue Waffen liegen bei 70–95, schwerere eher mit weniger Grund-DPS und mehr Kontrolle.

Wichtig: **Dieser Prompt betrifft nur die Waffen. Das Spezial fasst du nicht an.** Jede Waffe hat genau zwei eigene Angriffe: **Linksklick / RB** und **Rechtsklick / RT**, dazu ihren Dash-Angriff. Beide Klicks richten selbst Schaden an. Wie das Spezial künftig belegt wird und funktioniert, entscheidet Jan separat. Falls Rechtsklick heute noch auf `special` liegt: neue Eingabe-Aktion `attack_alt` anlegen, `special` und alles, was daran hängt (`executor.special()`, Special-Segen), unverändert lassen und Jan im Commit sagen, dass die Tastenbelegung noch geklärt werden muss.

Linksklick-, Rechtsklick- und Dash-Treffer laufen mit `kind = "attack"` über `build.strike`, damit die Angriffssegen greifen. Wenn ein Angriff kein klassischer Hieb ist (Strahl, Projektil, Grube), meldet er seine Treffer trotzdem so.

## Phase WA0: Waffen datengetrieben machen

Ziel: Neue Waffen sind eine `.tres` plus ein Verhaltensskript. Säbel und Lanze verhalten sich danach exakt wie vorher (gleiche Zahlen, gleiche Tests). Das Spezial bleibt, wie es ist.

1. `WeaponData` bekommt eigene Arrays bzw. Felder für den Rechtsklick (`alt_damage`, `alt_reach`, `alt_arc`, `alt_recovery`, `alt_push`). Außerdem: `id: String`, `blurb: String` (eine Zeile für den Waffenständer), `flavor: String`, `unlock_cost: int` (0 = sofort verfügbar), `behavior: GDScript`. Die bestehenden Arrays bleiben, dürfen aber mehr Combo-Stufen haben. Säbel und Lanze behalten ihre heutigen Werte und ihr heutiges Verhalten.
2. Neue Basisklasse `scripts/player/weapons/weapon_behavior.gd`, `class_name WeaponBehavior`, `extends RefCounted`. Virtuelle Methoden:
   - `attack(actor: Hunter, index: int)` für Combo-Hiebe
   - `alt_pressed(actor)`, `alt_held(actor, dt)`, `alt_released(actor)` für den Rechtsklick (auch zum Halten oder Aufladen)
   - `dash_attack(actor)`
   - `physics(actor, dt)` für laufende Dinge (Strahl, Nachladen, Parade-Fenster)
   - `blocks_hit(actor, from: Vector2) -> bool` für Waffen, die Treffer abwehren (Standard `false`)
   - `move_scale(actor) -> float` (Standard 1.0, z. B. langsamer beim Laternenstrahl)
3. `SabreBehavior` und `SpearBehavior` übernehmen den heutigen Code aus `AttackController.strike` 1:1. `AttackController` behält Eingabepuffer, Combo-Zähler, Cooldown und Haste-Rechnung und ruft nur noch das Verhalten auf.
4. `HealthComponent.hurt` bzw. `Fighter.receive`: Wenn der Held getroffen wird und `attack.behavior.blocks_hit(...)` `true` liefert, wird der Treffer verworfen. Nur so weit wie nötig umbauen.
5. `GameState`: `weapon_data()` lädt alle Dateien aus `res://data/weapons/` (wie Talente). `select_weapon` prüft gegen die geladenen IDs und gegen `unlocked`. Neues gespeichertes Feld `unlocked: Array[String]`, Altstände ohne das Feld bekommen `["sabre","spear"]`. Speicherversion bleibt kompatibel.
6. Waffenständer im Glockenturm (`clock_tower.gd`, Station 1): Liste aus den Daten statt fest „sabre“/„spear“. Gesperrte Waffen zeigen „Freischalten · N Erinnerungen“. Aufbau wie im Mockup: links Liste mit Rautenplätzen, rechts Name, Zeile, Werte, Linksklick/Rechtsklick/Dash. Wenn zu diesem Zeitpunkt `UiStyle` aus dem UI-Umbau schon auf `main` ist, benutze dessen Helfer und Tafel. Sonst reicht die heutige Liste mit den neuen Texten.
7. Test `tests/combat/weapons.gd` (+ Prüfung: jede Waffe trifft mit Linksklick, Rechtsklick und Dash-Angriff einen Testgegner; das Spezial verhält sich unverändert) (+ `.tscn`, in `run_all.ps1` eintragen): Jede Waffe in `data/weapons/` lässt sich laden, hat gültige Arrays und ein Verhalten. Säbel und Lanze treffen im Duell gleich wie vorher.

## Phase WA1 und folgende: je gewählte Waffe eine Phase

Pro Waffe: `data/weapons/<id>.tres`, `scripts/player/weapons/<id>_behavior.gd`, Testfälle in `tests/combat/weapons.gd`, Platzhalter-Optik mit `_draw()` (Waffenform an der Hand, Hiebbogen, Effekte). Gemalte Sprites kommen später über einen eigenen Art-Prompt. Elias spielt dafür die vorhandene Schlaganimation ab. Die Zahlen unten sind Startwerte, gern nachjustieren, aber im Commit kurz begründen.

### W1 Glockenklöppel (`bell_clapper`, 40 Erinnerungen)
Schwer, langsam, viel Rückstoß. „Der Klöppel der gesprungenen Domglocke.“
- Linksklick (Angriff), Combo 2 Schwünge: Schaden 30/48, Reichweite 110/120, Bogen 140/170, Erholung 0,46/0,7, Rückstoß 300/520. Der zweite Schwung erzeugt zusätzlich einen Ring (Radius 90, 12 Schaden, `kind="attack"`).
- Rechtsklick halten: Aufladen bis 0,8 s (sichtbarer Ring wächst, Elias bewegt sich mit 50 %). Loslassen: Ringwelle Radius 120–200 je Ladung, Schaden 35–70, Rückstoß 500–900 nach außen. Unter 0,2 s Ladung: kleiner Stoß.
- Dash-Angriff: Rundumschlag 360°, Reichweite 120, 30 Schaden, Rückstoß 450.
- Test: Voll geladener Glockenschlag stößt einen Gegner an der Wand in einen Wandaufprall.

### W2 Weihrauchfass (`censer`, 50 Erinnerungen)
Kette und Fläche. „Aus der Sakristei entliehen. Der Küster sucht es noch.“
- Linksklick (Angriff) halten: Das Fass kreist um Elias (Radius 70, eine Umdrehung pro 0,6 s). Jeder Gegner wird höchstens alle 0,3 s getroffen, 14 Schaden, Rückstoß 80 tangential. Treffer hinterlassen eine Weihrauchwolke (Radius 46, 3 s): Gegner darin bekommen 1 Stapel `weak`. Maximal 4 Wolken gleichzeitig.
- Rechtsklick: Kette in Blickrichtung (Reichweite 300). Der erste Gegner nimmt 30 Schaden und wird bis vor Elias gezogen (Elite mit Rüstung nur halb so weit, Bosse gar nicht).
- Dash-Angriff: Schlag hinter Elias, Radius 80, 26 Schaden, Wolke am Aufprallort.
- Test: Gezogener Gegner endet näher als 90 px am Helden.

### W3 Bockbüchse (`shotgun`, 70 Erinnerungen)
Nahschuss mit Nachladen. „Zwei Läufe, Silberschrot, kein Geduldsfaden.“
- Linksklick (Angriff): Kegel 50°, Reichweite 210. 7 Schrotkugeln je 7 Schaden, auf kurze Distanz treffen mehr. Zwei Schuss, Pause 0,22 s. Danach Nachladen 1,0 s. Während des Nachladens erscheint ein Takt-Fenster (0,45–0,6 s): Erneut drücken lädt sofort fertig, zu früh drücken verlängert um 0,3 s. Eigene Ladeanzeige an Elias (zwei kleine Patronen).
- Rechtsklick: Rückstoßschuss. Schmaler Kegel 20°, Reichweite 120, 45 Schaden, Rückstoß 600 nach vorne, Elias rutscht 140 px nach hinten (immun wie beim Dash nur während der ersten 0,08 s). Verbraucht einen Schuss.
- Dash-Angriff: Kolbenstoß, Bogen 90, Reichweite 100, 22 Schaden, Rückstoß 350. Lädt nebenbei einen Lauf nach.
- Haste/Raserei wirken auf die Nachladezeit.
- Test: Nach zwei Schüssen kommt ein dritter erst nach dem Nachladen.

### W4 Kutscherpeitsche (`whip`, 50 Erinnerungen)
Reichweite und Präzision. „Gehörte einem Leichenkutscher, der nie anhielt.“
- Linksklick (Angriff), Combo 3: schmale Linien, Reichweite 230/240/260, Bogen 12, Schaden 16/18/26, Erholung 0,3/0,32/0,48. Nur das äußere Viertel („Spitze“) trifft immer kritisch, innen nur 60 % Schaden.
- Rechtsklick: Schlinge (Reichweite 260). Packt den ersten Gegner, zieht ihn um Elias herum und schleudert ihn in Blickrichtung (Rückstoß 900, 20 Schaden). Elite mit Rüstung: nur Treffer, kein Wurf.
- Dash-Angriff: Knall im Halbkreis vor Elias, Reichweite 180, 24 Schaden.
- Test: Spitzentreffer ist immer kritisch, Innentreffer nie.

### W5 Blendlaterne (`lantern`, 60 Erinnerungen)
Strahl und Brand. „Nachtwesen hassen zwei Dinge: Silber und ehrliches Licht.“
- Linksklick (Angriff) halten: Lichtkegel 24°, Reichweite 330, 6 Schaden alle 0,1 s (`kind="attack"`, löst Angriffssegen höchstens 4× pro Sekunde aus). Elias geht mit 55 % Tempo. Wer 1,2 s ununterbrochen im Licht steht, bekommt 1 Stapel `burn`.
- Rechtsklick: Blitzlicht, Kegel 90°, Reichweite 180, 20 Schaden, Gegner taumeln 0,6 s und bekommen 2 Stapel `vulnerable`. Abklingzeit 1,2 s.
- Dash-Angriff: Lichtspur auf der Dash-Strecke, 1 s lang, 18 Schaden einmal pro Gegner.
- Irrlichter nehmen 25 % mehr Schaden vom Licht.
- Test: Gegner im Strahl erhält nach 1,2 s Brand.

### W6 Stockdegen (`cane_sword`, 40 Erinnerungen)
Tempo und Parade. „Ein Herr geht nie ohne Stock aus. Dieser hier hat eine Klinge.“
- Linksklick (Angriff), Combo 4 Stiche: Schaden 12/12/14/24, Reichweite 150/150/155/175, Bogen 18, Erholung 0,16/0,16/0,18/0,36, Rückstoß klein (60).
- Rechtsklick: Parade mit Stich. Er sticht sofort (Reichweite 170, Bogen 20, 20 Schaden) und blockt dabei 0,25 s lang `blocks_hit` Treffer und Geschosse von vorne (120°). Wird in dem Fenster etwas geblockt: Gegenstich auf den Angreifer, 3× Grundschaden (36), garantiert kritisch, plus `mark`. Ohne Block bleibt es beim normalen Stich, danach 0,35 s Erholung.
- Dash-Angriff: Ausfallschritt durch den Gegner, Linie 200 px, 28 Schaden.
- Test: Treffer im Parade-Fenster richtet am Helden keinen Schaden an und löst den Gegenstich aus.

### W7 Mähersense (`scythe`, 30 Erinnerungen)
Weite Bögen, Hinrichtung. „Auf dem Friedhof wächst das Gras schneller als anderswo.“
- Linksklick (Angriff), Combo 3: Bogen 200/200/240, Reichweite 140/140/150, Schaden 20/22/34, Erholung 0,34/0,36/0,52. Rückstoß ist **negativ** (Gegner werden 120 px zu Elias gezogen), der dritte Hieb normal nach außen (400).
- Rechtsklick: Ernte. Rundumschnitt Reichweite 160, 30 Schaden. Gegner, die danach unter 20 % Leben haben, fallen sofort. Nicht bei Bossen, bei Elite nur ohne Rüstung.
- Dash-Angriff: flacher Streich, Bogen 120, Reichweite 150, 28 Schaden.
- Test: Gegner mit 15 % Leben stirbt durch die Ernte, Boss nicht.

### W8 Pflockarmbrust (`stake_crossbow`, 70 Erinnerungen)
Fernkampf mit Pflöcken. „Für Hälse, die nachts nicht in Ruhe liegen.“
- Linksklick (Angriff): Pflock als Projektil (Tempo 900, Reichweite 600), 22 Schaden, Erholung 0,42. Der Pflock bleibt im Gegner stecken (max. 5 je Gegner, eigener Status `stake`). Rückstoß 260. Trifft der Gegner dadurch eine Wand: 1,2 s angenagelt (betäubt), Wandaufprallschaden gilt.
- Rechtsklick: Hammerschlag um Elias, Radius 170. Jeder steckende Pflock im Radius macht 14 Schaden und verschwindet. Abklingzeit 0,8 s.
- Dash-Angriff: Pflock in Blickrichtung aus der Bewegung, 22 Schaden.
- Nicht mit dem Silberkeil (Cast) vermischen: eigene Klasse, eigener Status.
- Test: 3 Pflöcke + Hammerschlag = 3 × 14 Zusatzschaden.

### W9 Totengräberschaufel (`shovel`, 50 Erinnerungen)
Gelände und Gruben. „Wer gräbt, weiß, wohin mit dem Rest.“
- Linksklick (Angriff), Combo 3: Bogen 120/120/60, Reichweite 120/125/220, Schaden 20/22/18, Erholung 0,3/0,32/0,5. Der dritte Hieb wirft Erde (Kegel 60°): Gegner taumeln 0,5 s.
- Rechtsklick: Spatenstoß nach vorn (Bogen 70, Reichweite 150, 30 Schaden, Rückstoß 450). Dabei öffnet sich eine Grube 140 px vor Elias, Größe 110 × 80, 5 s lang. Sie ist ein temporärer `AbyssPit`: Gegner mit Rückstoß fallen hinein, laufende Gegner gehen außen herum, der Held kann sie nicht betreten. Eine Grube gleichzeitig. Nicht in Bossarenen unter dem Boss öffnen.
- Dash-Angriff: Rutschhieb, Linie 160 px, 22 Schaden, Rückstoß 300.
- `AbyssPit` muss dafür zur Laufzeit erzeugt und entfernt werden können. Navigation und Kollision danach prüfen.
- Test: Gegner mit Rückstoß 500 Richtung Grube wird verschlungen.

### W10 Silberschirm (`umbrella`, 60 Erinnerungen)
Abwehr und Gegenstoß. „Englisch, wasserdicht, geweiht. In dieser Reihenfolge.“
- Linksklick (Angriff), Combo 3 Stöße: Reichweite 160/170/190, Bogen 22, Schaden 16/18/30, Erholung 0,26/0,28/0,44.
- Rechtsklick: Antippen = Schirmstoß (Kegel 60°, Reichweite 150, 24 Schaden, Rückstoß 550). Halten = Schirm aufgespannt. `blocks_hit` blockt Treffer von vorne (140°), Elias geht mit 45 % Tempo. Gegnerische Geschosse (`enemy_projectile.gd`) prallen zurück und treffen Gegner für ihren Schaden + 50 %. Loslassen: Windstoß-Kegel 70°, Reichweite 170, 18 Schaden, Rückstoß 650. Maximal 2,5 s halten, danach 1 s Pause.
- Dash-Angriff: Schirm schnappt zu, Kegel 60°, Reichweite 130, 26 Schaden, Rückstoß 500.
- Test: Gegnerisches Geschoss auf den offenen Schirm macht keinen Schaden und fliegt zurück.

## Abschlussphase WA-Ende

- „Silberschliff“ (gilt für Links- und Rechtsklick) im Nachtmarkt (heute +Schaden auf die Waffe) muss für jede Waffe funktionieren. Prüfen, dass er über `damage` und bei Strahl/Projektil/Grube greift.
- Debug-Menü (F1): Waffe für den aktuellen Run wechseln, damit Jan schnell testen kann. Schreibt nichts ins Profil.
- README: Steuerung und kurze Beschreibung je Waffe ergänzen.
- Alle Tests grün, committen, anhalten.
