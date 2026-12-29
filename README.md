# Die dreizehnte Stunde

Ein 2D-Action-Roguelike in Godot 4.8 und GDScript. Im Februar 1880 steht die Uhr einer namenlosen Domstadt still. Elias Dorn nimmt seine Erinnerungen aus jeder gescheiterten Nacht mit in die nächste.

## Start

Öffne project.godot in Godot 4.8 Standard und starte mit F5. Es sind keine zusätzlichen Plugins nötig. Im Glockenturm kannst du Stationen anklicken oder mit WASD und E benutzen. „Nacht beginnen“ führt in die Altstadt. Hinter dem Domtor geht es hinab in die Katakomben und unter der Gussgrube in die Siele, die Nacht ist erst mit dem Wassermann gewonnen. Grafik, Zeiten und Werte sind vorläufig.

| Aktion | Tastatur und Maus | Gamepad |
|---|---|---|
| Bewegen / Zielen | WASD / Maus | Linker / rechter Stick |
| Combo / Special | Linksklick halten / Rechtsklick | RB / RT |
| Dash / Silberkette | Leertaste / Q | LT / LB |
| Anrufung | F | Y |
| Benutzen | E | A |
| Karte / Build | Tab / B | View / X |

## Phase 6 · Die Altstadt

Die Altstadt hat zwölf Stationen plus Graf Severin. Die Türen zeigen, was der nächste Raum hergibt (siehe „Türen und Lohn“). In friedlichen Räumen gehst du zur goldenen oder grünen Markierung in der Mitte und drückst E oder A. Mit der Entscheidung oder dem Verlassen des Shops öffnen sich die Türen.

| Station | Ablauf |
|---|---|
| Kampf | Zwei Wellen, ab Station 5 drei, ab Station 9 zwei bis vier, mit Wiedergängern, Irrlichtern, Grabwächtern und Alben im wachsenden Gegnerpool |
| Elite in der Altstadt | Eine von vier benannten Eliten in der letzten Welle, doppelte Grundprämie. Wer sie besiegt, trägt ihre Trophäe bis zum Ende der Nacht |
| Elite in Katakomben und Sielen | Verstärkter Gegner pro Welle, Goldrand und Rüstung, doppelte Grundprämie und ein Augment |
| Kirchengrimm | Zwischenboss der Altstadt. Jeder Weg führt zu ihm. Lohn ist ein Segen ab Selten. Ansturm, Biss und Sprung, ab halben LP Doppelansturm und Schockwelle |
| Nachtmarkt | Sechs Waren: Nachtelixier und ein Segen, bei dem der Gott schon dransteht, drei wechselnde aus einem Topf von zwölf und eine teure Rarität. Die Rarität zeigt schon die Karte. Jede Ware höchstens einmal, nur Politur gibt es, solange das Gold reicht. Zum Abschließen „Weiterziehen“ wählen. |
| Begegnung | Gespräch mit Wahl, sieben verschiedene, siehe unten |
| Zuflucht | 50 % der maximalen LP heilen oder einer von bis zu drei eigenen Segen steigt eine Stufe |
| Schatz | Augment wählen oder 80 Gold nehmen |
| Fluch | Zusätzliche Gegnerwelle, doppelte Grundprämie und Augmentauswahl |
| Domtor | Graf Severin von Rabenau mit Teleport, dreifachen Klauenhieben und Projektilfächern. Ab 50 % LP kommen Schwarm, Beschwörungen, Projektilspiralen und Bodenexplosionen hinzu. |

Alb und Graf können zusammen maximal drei beschworene Gegner gleichzeitig im Raum halten. Auch diese müssen besiegt sein. Was die Glocken daran ändern, steht unter „Das Geläut“. Vor dem Domtor liegt immer eine Zuflucht.

Wie groß die Wellen sind, steht oben in `MapGenerator`: `BASE` ist die erste Welle, jede weitere hat einen Gegner mehr, und alle `GROWTH` Stationen kommt einer dazu, bis höchstens `CROWD`. Im Spiel verändert F2 die Mengen (siehe „Balance einstellen“). `MASS` macht jede Welle um ein Drittel größer, `CAMPS` verteilt sie auf Lager im Raum. Ab Stufe 8 wechselt `vary` den Ablauf: drei Wellen, zwei große oder vier kleine. In den Katakomben und Sielen zählt `swell` als zusätzliche Stationen. Höchstens vier Schützen (`SHOOTERS`, Regler `shooters` in Tuning) stehen in einer Welle. Ab Stufe 4 wächst auch die Zwischenwelle (`MIDDLE_GROWTH`). Wo die Gegner aufsteigen, sucht `OldTown.scatter` für jede Welle neu: eine Gruppe 380 bis 600 px von Elias entfernt (`NEAR`), die übrigen über den Raum verteilt (`NEXT`, `FAR`), je Lager etwa zwei Gegner (`SQUAD`). Der Zufall dafür hängt am Startwert der Nacht. Bosse und ruhige Räume benutzen weiter die Marker Spawn0 bis Spawn5. Ab welcher Entfernung eine Gruppe aufwacht, sagt der Regler `notice` (1000 px).

### Kampfräume

Altstadt und Katakomben haben je zehn Kampfräume, die Siele vier. `MapGenerator.assign_layouts` gibt jedem Kampf, jeder Elite und jedem Fluch den Grundriss, den man auf den Wegen dorthin am seltensten gesehen hat, und nie zweimal denselben in einer Reihe.

Altstadt: Domplatz, Eingestürzte Gasse, Einsturzmarkt, Friedhofsgasse, Brunnenplatz, Richtplatz, Brauhof, Zimmerplatz, Alte Brücke und Gauklerhof.

Neuer Raum: Bauplan in `tools/atelier/plan.py` (Umriss, Tore, Startpunkt, Laterne, Spawnpunkte, Lichtfarben, Requisiten), dann `python tools/atelier/room.py <gebiet>/<name>`. Das prüft den Grundriss, rendert ihn in Blender, zeichnet das Tuschebild nach art/raeume und schreibt die Szene nach scenes/rooms. Danach den Namen in `MapGenerator.AREAS` und die Datei in `OldTown.LAYOUTS`, `BELOW` oder `SEWERS` an derselben Stelle eintragen. tests/content/rooms.tscn prüft alle Räume, tools/capture_atelier.tscn macht Screenshots und Filme.

Regel für Räume (Jans Wahl „Freie Mitte“): Requisiten stehen an Wänden und Rändern, in der Mitte bleiben ein bis zwei als Deckung, Durchgänge sind mindestens 4 Einheiten breit. `python tools/atelier/laufwege.py` misst je Raum, wie viele gerade Läufe von rund 2 Sekunden an einer Requisite enden; Kampfräume liegen zwischen 10 und 27 %. Was sperrt, steht als `body` in raum.json: der Grundriss minus 14 Weltpixel, Kleinkram wie Kerzen (`SOFT` in room.py) sperrt gar nicht. Figuren gleiten auch bei frontalem Anlauf zur Seite (`wall_min_slide_angle = 0`).

### Kreuzgang

Jede Nacht beginnt im Kreuzgang zwischen Hof und Stadt, auch nach einer Fahrt mit der Kutsche. Dort gibt es keine Gegner. Am Taufstein liegt ein zufälliger Segen, am Amboss ein zufälliges Augment, eins von beiden darf Elias umsonst nehmen. Danach geht das Tor zum ersten Raum auf. Die Münze aus dem Brunnen bestimmt den Gott des Segens, Geschenke des Geläuts und der Fund der Kutsche kommen davor. Der Gang zählt nicht als Raum, bringt keine Erinnerungen, und die Uhr der „Kurzen Nacht“ steht dort still.

Er steht als Typ `porch` außerhalb der Karte (`MapGenerator.porch`), sein Bild ist old_town/gang aus tools/atelier. Der Hof schaltet ihn mit `RunManager.pending_porch` ein, Testszenen ohne das beginnen gleich im ersten Raum. tests/content/porch.tscn prüft alles, tools/capture_porch.tscn filmt den Weg.

## Eliten und Trophäen

| Elite | Kampf | Trophäe |
| --- | --- | --- |
| Der Küster | Schlägt die Glocke, Ringe laufen durch den Raum | Totenglocke: Der Schlusshieb schickt bei einem Treffer einen Ring los |
| Die Laternenfrau | Drei Lichter kreisen um sie und schießen | Irrlaterne: Ein Licht kreist um Elias, jede besiegte Elite gibt ein weiteres |
| Der Sargträger | Wirft den Sargdeckel, der zu ihm zurückkehrt | Sargdeckel: Jeder vierte Treffer wirft einen Deckel, der von Gegner zu Gegner springt |
| Der Nachtmahr | Verschwindet und lässt Schatten zurück, die platzen | Nachtschatten: Jeder Dash lässt einen Schatten zurück, der platzt |

Unter halbem Leben verdoppelt jede Elite ihren Angriff. Eine zweite gleiche Trophäe hebt die Stufe um je 50 % der Wirkung, ohne Obergrenze. Wer in welchem Raum steht, verteilt `MapGenerator.assign_champions` reihum. Werte stehen in data/enemies (`alias`, `trophy`, `bulk`, `line`) und data/trophies, die Muster in scripts/enemies, die Kräfte in scripts/effects/trophy_powers.gd. Die Bilder zeichnet `python tools/props/trophies.py`. tests/builds/trophies.tscn prüft alles, tools/capture_elites.tscn filmt Eliten und Trophäen.

### Katakomben

Nach Severin steht die Treppe in die Tiefe offen, davor liegt ein Augment. Das zweite Gebiet hat eine eigene Karte mit neun Stationen plus Endkampf (`MapGenerator.AREAS`). Kreide und Markierungen beginnen neu, Werte und Funde bleiben. Mit „Kurze Nacht“ läuft unten eine neue Frist.

| Was | Inhalt |
|---|---|
| Räume | Gebeinkammer, Kerzengang, Versunkene Zisterne, Gruft der Domherren, Knochenmühle, Weinkeller, Wurzelkammer, Glockengrab, Totenarchiv und Klagespalt, dazu Kapelle, Rattennest und Gussgrube unter scenes/rooms/catacombs |
| Gegner | Aufhocker, Nachzehrer, Basilisk, Weiße Frau, Pestmaid und Lehmgolem. Sie kommen nur hier vor, von Pestmaid und Lehmgolem höchstens je einer pro Welle. |
| Rattenkönig | Zwischenboss hinter dem Grundwasser, jeder Weg führt zu ihm |
| Gussgrube | Meister Veit, der Glockengießer: Hammerschlag mit Schallring, Geläut, Bahnen aus flüssiger Bronze und Ansturm. Ab 50 % LP fallen Glocken, der Ansturm hinterlässt Bronze und Aufhocker kommen dazu. Durch Schallringe kann man hindurchspringen. |

Kutsche und Severins Einladung kommen unten nicht vor. Ein Echo merkt sich die Tiefe über alle Gebiete. Veits Angriffe stehen in scripts/enemies/founder_pattern.gd, eigene Muster hängt man über `brain` an die EnemyData. F1, „Katakomben“ springt direkt hinab, danach führen „Zwischenboss“ und „Boss“ zu Rattenkönig und Veit. tests/content/catacombs.tscn prüft das Gebiet, tools/capture_catacombs.tscn macht Screenshots.

### Die Siele

Veit lässt ein Augment zurück, dahinter führt eine Treppe weiter hinab. Was dort liegt, verrät die Karte vorher nicht. Das dritte Gebiet ist aufgebaut wie das zweite: neun Stationen plus Endkampf.

| Was | Inhalt |
|---|---|
| Räume | Schleusenkammer, Kahnfahrt, Rohrgewirr und Porzellankabinett, dazu Pumpenhaus, Hakenhof und Strudelbecken unter scenes/rooms/sewers |
| Flut | Quer durch jeden Kampfraum läuft eine Rinne (`SluiceChannel`). Es grollt, dann reißt das Wasser alles mit, was nicht auf einem Steg steht. In der Schleusenkammer holt ein Hieb auf das Rad die Flut sofort. |
| Gegner | Ertrunkener (wird fortgespült), Unke, Tatzelwurm, Nixe und Wasserross (sammeln sich in der Rinne, liegen nach der Flut gestrandet da und nehmen doppelten Schaden) und Kettenkrebs (steht fest, sein Panzer hält von vorn und ist hinten offen) |
| Hakenmann | Zwischenboss, jeder Weg führt zu ihm. Sein Bootshaken zieht Elias heran. Geht der Wurf daneben, steckt er fest. Ab 50 % LP ruft er die Flut, sie wirft auch ihn um. |
| Strudelbecken | Der Wassermann in drei Akten: Kreiswellen mit Lücke, das Spiel mit den Seelentassen (unter der richtigen steigen Blasen auf) und die geflutete Halle, in der nur Untertassen trocken bleiben |

Flut und Wasser stehen in scripts/rooms/sluice_channel.gd und saucer_field.gd, die Bossmuster in scripts/enemies/hook_pattern.gd und host_pattern.gd. In der EnemyData steuern `swims`, `firm` und `shell` das Verhalten im Wasser. F1, „Die Siele“ springt direkt hinab. tests/content/sewers.tscn prüft das Gebiet, tools/capture_sewers.tscn macht Screenshots.

### Begegnungen

E, Enter, A oder Linksklick blättern weiter, Esc oder B springt zur Wahl. Jede Begegnung kommt pro Nacht erst wieder vor, wenn alle anderen auf der Karte liegen. Beim Wiedersehen sagt das Gegenüber etwas anderes (`met` im Spielstand).

| Begegnung | Wahl |
|---|---|
| Der Blutpfand | −20 LP für eine Segenswahl · weitergehen |
| Die blinde Münzerin | −10 maximale LP für 100 Gold · 15 Gold |
| Die schwarze Kutsche | Nächsten Raum samt Belohnung überspringen und 30 % heilen · 80 Gold, aber zwei Alben im nächsten Kampf · weitergehen |
| Der weinende Engel | Volle Heilung, drei Räume −20 % Schaden · 30 Gold, ein Segen steigt um eine Seltenheit · weitergehen |
| Briefe an niemanden | Segen aus der letzten Nacht · im nächsten Kampf entfällt die erste Welle · 25 Erinnerungen |
| Das Gericht der Gebeine | Segen gegen einen von einem anderen Gott, eine Seltenheit höher · Augment gegen 25 % Schaden · weitergehen |
| Severins Einladung (ab Raum 5) | −25 maximale LP, am Domtor hat er keine Rüstung · 40 Gold · Duell: 300 LP in 30 s für ein Augment |

Texte, Wahl und Wirkung stehen in scripts/story/encounters.gd, das Gesprächsfenster in ui/encounter_talk.gd. Den unscharfen Hintergrund von Gesprächen und Karten zeichnet ui/backdrop.gd, die Anzeige des Spiels ist solange aus. Neue Begegnungen kommen ans Ende von `LIST`. Die Porträts in assets/portraits rendert `python tools/props/portraits.py <name>`. F1 öffnet jede Begegnung direkt, tests/content/talks.tscn prüft jede Wahl, tools/capture_talk.tscn macht Screenshots.

## Neue Figurenblätter

Neue Blätter in assets/turns, assets/elias und assets/foes im Import-Dock auf „VRAM Compressed“ mit „High Quality“ stellen. Breite und Höhe müssen durch 4 teilbar sein. Verlustfrei importierte Blätter laden 10- bis 30-mal langsamer und brauchen viermal so viel Grafikspeicher.

## Waffenformen und Augments

| Form | Waffe | Linksklick | Rechtsklick |
|---|---|---|---|
| Säbelpaar | Jägersäbel | Schnelle Hiebe, Treffer füllen den Takt | Totentanz: gibt den Takt aus und springt von Gegner zu Gegner |
| Wetterhahn | Silberlanze | Stiche | Halten zielt, Loslassen springt über Gegner und Abgründe |
| Pechdrache | Bockbüchse | Feuerstrahl, überhitzt bei zu langem Halten | Pech, das bremst und am Feuer in Flammen aufgeht |
| Drehtür | Domschild | Schläge | Halten dreht Gegner und Geschosse mit, Loslassen wirft sie hinaus |

Der Domschild (Code-Schlüssel weiter `door`, Logik in scripts/player/cathedral_door.gd): Klick stößt zu. Halten deckt nach vorn, dort kommt kein Schaden durch. Loslassen stürmt an, 70 % des gefangenen Schadens kommen dazu. Spezial wirft den Schild (scripts/combat/thrown_shield.gd), er springt auf bis zu vier Gegner und kehrt zurück. Bis dahin hat Elias leere Hände (assets/elias/elias_door_bare.tres). Schaden ohne Richtung, etwa Gift, Fallen und Pfützen, geht durch die Deckung.

Augments gibt es hinter Türen mit dem Amboss, bei Eliten in Katakomben und Sielen, bei Flüchen, bei Bossen, im Schatz und auf dem Nachtmarkt. Angeboten wird nur, was zur getragenen Waffe und Form passt, je Form achtzehn Stück. Am Ende der Nacht sind sie weg. Kein Augment hat einen Nachteil.

Jedes Augment verändert die Waffe. Ein **Umbau** (`rebuild`) ändert, was eine Taste tut: Hiebe fliegen als Klingen davon, die Lanze sticht dreifach, die Büchse schießt auch nach hinten. Ein **Verstärker** legt drauf: mehr Ladungen, mehr Reichweite, Geschosse, die sich teilen oder zurückkommen. Combos entstehen, weil sich alles stapelt. Die Karte zeigt, was sich ändert (`part`), und womit es sich gut stapelt (`partners`, gilt in beide Richtungen). Trägt Elias schon ein Augment, passt mindestens eine der drei Karten dazu, solange es noch Partner gibt, und mindestens eine ist ein Umbau. Verstärker für Geschosse kommen erst, wenn etwas fliegt (`requires`, mehrere Möglichkeiten mit „|“ getrennt). Eine Nacht bringt rund neun Augments, die Ambosse verteilt `RunManager.place_anvils`.

Zwei Regeln in scripts/player/weapon_mods.gd tragen das Stapeln: Jeder Hieb, Stoß und Schuss läuft durch `multiply()`, dort kommen Seiten, Rückseite und Wiederholung dazu. Alles, was fliegt, startet in `fly()`, dort lernt es Teilen, Abspringen und Zurückkehren. Zusätzliche Hiebe lösen Segen aus, Geschosse nicht. Mehr als 70 Geschosse fliegen nie zugleich.

Augments haben dieselben Seltenheiten wie Segen. Zahlen in geschweiften Klammern im Text ({40}) wachsen mit, mit Plus ({+1}) in ganzen Stücken, im Code liest sie `forge.n("<name>", Grundwert)`. Einige geben dem Spezial zusätzliche Ladungen (dritte Punktreihe im HUD, alle 4 s kommt eine zurück), andere setzen es bei Kill oder Schlusshieb zurück. Boni ohne Obergrenze sammeln Kills, Räume oder Treffer für den Rest der Nacht, `hoard` in build_manager.gd zählt sie, die Übersicht zeigt den Stand und die gespeicherte Nacht behält ihn.

| Waffe | Form | Augment | Verändert | |
|---|---|---|---|---|
| Säbel | alle | [Fliegende Klinge](data/augments/air_cut.tres) | Angriff | Umbau |
| Säbel | alle | [Doppelschneide](data/augments/double_edge.tres) | Angriff | Umbau |
| Säbel | alle | [Rückhand](data/augments/backhand.tres) | Angriff | Umbau |
| Säbel | alle | [Klingenkreuz](data/augments/throwing_sabre.tres) | Spezial | Umbau |
| Säbel | alle | [Klingendash](data/augments/dash_cut.tres) | Dash | Umbau |
| Säbel | alle | [Geisterklingen](data/augments/ghost_blades.tres) | Schlusshieb | Umbau |
| Säbel | alle | [Offene Wunden](data/augments/open_wounds.tres) | Schlusshieb | Umbau |
| Säbel | alle | [Klingensturm](data/augments/flurry.tres) | Spezial | Umbau |
| Säbel | alle | [Parierkorb](data/augments/basket.tres) | Angriff | Umbau |
| Säbel | alle | [Überlange Klinge](data/augments/long_blade.tres) | Reichweite | Verstärker |
| Säbel | alle | [Heimkehrer](data/augments/homecoming.tres) | Geschosse | Verstärker |
| Säbel | alle | [Splitterstahl](data/augments/splinter.tres) | Geschosse | Verstärker |
| Säbel | alle | [Rausch](data/augments/bloodrush.tres) | Tempo | Verstärker |
| Säbel | alle | [Da capo](data/augments/da_capo.tres) | Ladung | Verstärker |
| Säbel | alle | [Schlussapplaus](data/augments/ovation.tres) | Spezial | Verstärker |
| Säbel | alle | [Kerben im Griff](data/augments/notches.tres) | Ohne Grenze | Verstärker |
| Säbel | Grundform | [Henkershieb](data/augments/headsman.tres) | Angriff | Umbau |
| Säbel | Grundform | [Kreiselschritt](data/augments/gyre.tres) | Spezial | Umbau |
| Säbel | Säbelpaar | [Letzter Walzer](data/augments/last_waltz.tres) | Spezial | Umbau |
| Säbel | Säbelpaar | [Vorgetanzt](data/augments/upbeat.tres) | Tempo | Verstärker |
| Lanze | alle | [Dreizack](data/augments/trident.tres) | Angriff | Umbau |
| Lanze | alle | [Wurfspieß](data/augments/javelin.tres) | Angriff | Umbau |
| Lanze | alle | [Lanzenritt](data/augments/lance_ride.tres) | Dash | Umbau |
| Lanze | alle | [Dreifachstich](data/augments/triple.tres) | Dash-Angriff | Umbau |
| Lanze | alle | [Schattenlanze](data/augments/phantom.tres) | Dash | Umbau |
| Lanze | alle | [Windmühle](data/augments/windmill.tres) | Schlusshieb | Umbau |
| Lanze | alle | [Spießgeselle](data/augments/skewer.tres) | Angriff | Umbau |
| Lanze | alle | [Blitzableiter](data/augments/rod.tres) | Spezial | Umbau |
| Lanze | alle | [Lanzenregen](data/augments/rain.tres) | Spezial | Umbau |
| Lanze | alle | [Langer Schaft](data/augments/long_shaft.tres) | Reichweite | Verstärker |
| Lanze | alle | [Am Faden](data/augments/recalled.tres) | Geschosse | Verstärker |
| Lanze | alle | [Gabelung](data/augments/fork.tres) | Geschosse | Verstärker |
| Lanze | alle | [Ersatzlanze](data/augments/spare_lance.tres) | Ladung | Verstärker |
| Lanze | alle | [Nochmal von vorn](data/augments/second_wind.tres) | Dash-Angriff | Verstärker |
| Lanze | alle | [Nähmaschine](data/augments/sewing.tres) | Tempo | Verstärker |
| Lanze | alle | [Nachgespitzt](data/augments/whetted_tip.tres) | Ohne Grenze | Verstärker |
| Lanze | Grundform | [Widerhaken](data/augments/barb.tres) | Spezial | Umbau |
| Lanze | Grundform | [Seilwurf](data/augments/rope.tres) | Spezial | Umbau |
| Lanze | Wetterhahn | [Sturzflug](data/augments/plunge.tres) | Spezial | Umbau |
| Lanze | Wetterhahn | [Dreisprung](data/augments/skip_jump.tres) | Spezial | Umbau |
| Büchse | alle | [Drehlauf](data/augments/autofire.tres) | Angriff | Umbau |
| Büchse | alle | [Hinterlader](data/augments/breech.tres) | Angriff | Umbau |
| Büchse | alle | [Silberkugeln](data/augments/silver_slugs.tres) | Angriff | Umbau |
| Büchse | alle | [Querschläger](data/augments/ricochet.tres) | Angriff | Umbau |
| Büchse | alle | [Bajonett](data/augments/bayonet.tres) | Dash-Angriff | Umbau |
| Büchse | alle | [Raketensprung](data/augments/rocket_jump.tres) | Dash-Angriff | Umbau |
| Büchse | alle | [Tretmine](data/augments/trip_mine.tres) | Dash | Umbau |
| Büchse | alle | [Zielwasser](data/augments/tracer.tres) | Spezial | Umbau |
| Büchse | alle | [Heiße Hülsen](data/augments/hot_shells.tres) | Nachladen | Umbau |
| Büchse | alle | [Pulverfass](data/augments/powder_keg.tres) | Kill | Umbau |
| Büchse | alle | [Grobschrot](data/augments/buckshot.tres) | Angriff | Verstärker |
| Büchse | alle | [Schrapnell](data/augments/shrapnel.tres) | Geschosse | Verstärker |
| Büchse | alle | [Doppelt geladen](data/augments/double_load.tres) | Ladung | Verstärker |
| Büchse | alle | [Schneller Zug](data/augments/fast_hands.tres) | Dash | Verstärker |
| Büchse | alle | [Glückspatrone](data/augments/lucky_round.tres) | Kill | Verstärker |
| Büchse | alle | [Abschussliste](data/augments/bounty_list.tres) | Ohne Grenze | Verstärker |
| Büchse | Grundform | [Handgriff](data/augments/knack.tres) | Nachladen | Umbau |
| Büchse | Grundform | [Dritter Lauf](data/augments/third_barrel.tres) | Nachladen | Verstärker |
| Büchse | Pechdrache | [Pechspur](data/augments/pitch_trail.tres) | Dash | Umbau |
| Büchse | Pechdrache | [Überdruck](data/augments/overpressure.tres) | Angriff | Umbau |
| Domschild | alle | [Bebenstoß](data/augments/quake.tres) | Angriff | Umbau |
| Domschild | alle | [Zweimal klopfen](data/augments/double_knock.tres) | Angriff | Umbau |
| Domschild | alle | [Drei Schilde](data/augments/three_shields.tres) | Spezial | Umbau |
| Domschild | alle | [Rammbock](data/augments/battering_ram.tres) | Dash | Umbau |
| Domschild | alle | [Grundstein](data/augments/foundation.tres) | Dash | Umbau |
| Domschild | alle | [Buntglas](data/augments/stained_glass.tres) | Spezial | Umbau |
| Domschild | alle | [Geistertür](data/augments/ghost_door.tres) | Schlusshieb | Umbau |
| Domschild | alle | [Abrissbirne](data/augments/wrecking.tres) | Wucht | Umbau |
| Domschild | alle | [Squash](data/augments/squash.tres) | Wand | Umbau |
| Domschild | alle | [Mauerbrecher](data/augments/wallbreaker.tres) | Wand | Umbau |
| Domschild | alle | [Großes Portal](data/augments/great_portal.tres) | Reichweite | Verstärker |
| Domschild | alle | [Hallraum](data/augments/echo_chamber.tres) | Geschosse | Verstärker |
| Domschild | alle | [Zweiter Flügel](data/augments/second_wing.tres) | Ladung | Verstärker |
| Domschild | alle | [Tag der offenen Tür](data/augments/open_house.tres) | Wand | Verstärker |
| Domschild | alle | [Kirchensteuer](data/augments/tithe.tres) | Wand | Verstärker |
| Domschild | alle | [Stein auf Stein](data/augments/brick_by_brick.tres) | Ohne Grenze | Verstärker |
| Domschild | Grundform | [Kirchenglas](data/augments/church_glass.tres) | Ansturm | Umbau |
| Domschild | Grundform | [Sicherer Riegel](data/augments/latch.tres) | Ansturm | Verstärker |
| Domschild | Drehtür | [Freie Fahrt](data/augments/free_ride.tres) | Spezial | Umbau |
| Domschild | Drehtür | [Karussell](data/augments/carousel.tres) | Spezial | Umbau |

Neue Form: Skript nach scripts/forms (erbt von `WeaponForm`), Werte nach data/weapons/forms, Bilder nach assets/forms, Eintrag in `GameState.FORMS`. Neues Augment: Datei nach data/augments mit `forge_<name>`, Bild nach assets/augments. Was jeden Schlag oder jedes Geschoss verändert, ist eine Zeile in den Tabellen von weapon_mods.gd. Alles andere, was für alle Formen einer Waffe gilt, steht in scripts/player/weapon_combos.gd (Klingen, Fässer, Minen und Türen zeichnet forge_prop.gd), Eigenheiten einer Form stehen in der Form, abgefragt über `forge.has("<name>")`. Der Dateiname darf keinem Segen gleichen. Die Bilder zeichnen tools/props/augments.py, arsenal.py und rebuilds.py. tests/combat/combos.tscn prüft Umbauten einzeln, gestapelt und alle zugleich, tests/combat/forms.tscn die Formen und tests/builds/augments.tscn die Angebote. tools/capture_combos.tscn macht Bilder gestapelter Umbauten, tools/capture_cards.tscn macht Bilder der Karten.

## Flüssiges Spielgefühl

- **Bewegung in jedem Bild:** Die Physik rechnet weiter 60-mal je Sekunde. Elias, Gegner und Geschosse werden dazwischen interpoliert. Der Wurzelknoten hat das ausgeschaltet (autoload/frame_rate.gd), wer es braucht, schaltet es an sich selbst ein. Wer in `_process` die sichtbare Lage einer Figur braucht, nimmt `Fighter.seen()`. Nach einem Ortswechsel per `position` setzt `settle()` sie sofort um, Sprünge über 48 Punkte erkennt sie selbst.
- **Trefferpause:** Leichte Treffer halten nur den Getroffenen und Elias an (`Fighter.hold`), schwere und tödliche kurz das ganze Bild. Warnung und Schlag eines Gegners laufen in seiner Trefferpause weiter, damit die roten Flächen stimmen.
- **Elias:** Anlauf 0,07 s, Ausrollen 0,09 s, der Dash wird am Ende langsamer. Ein Dash bricht jede Animation und die Trefferpause ab. Angriff, Spezial, Dash, Kette und Anrufung gelten 0,2 s nach einem zu frühen Druck noch.
- **Bilder:** Übergänge blenden 0,07 s (scripts/visuals/crossfade.gd), Schläge beginnen sofort. Figuren drehen über die Zwischenrichtungen, die Schritte folgen dem echten Tempo.
- **Kamera und Türen:** Die Kamera hängt Elias beim Loslaufen etwas nach und schwingt weich hinterher (`STIFFNESS` und `SWAY` in world_view.gd, `lead` in main.gd). Elias geht durch die Tür hinaus und im nächsten Raum herein, dazwischen wird es kurz dunkel.
- Test: tests/combat/smooth.tscn.

## Gegner mit Rüstung

Ab Raum 5 der Altstadt trägt in jeder Welle ein Gegner eine Rüstung über seinem Leben, in den Katakomben zwei, in den Sielen drei, nie mehr als die halbe Welle. Zu erkennen am goldenen Rand und an der goldenen Leiste. Die Rüstung ist in der Altstadt so stark wie sein Leben, in den Katakomben anderthalbmal, in den Sielen doppelt so stark. Leben und Zahl der Gegner bleiben dabei gleich. In der Messung mit dem Bot greifen Gepanzerte rund doppelt so oft an wie andere Nahkämpfer.

- Solange die Rüstung hält, steckt er leichte Treffer weg, läuft weiter und greift an (`Revenant.guarded`). Schlusshieb, Spezial und Wandstoß unterbrechen ihn trotzdem.
- Zerbricht sie, taumelt er 0,6 s (`Fighter.SHATTER`). Das gilt auch für Eliten.
- Wer sie trägt, bestimmt `OldTown.plated`. Anzahl und Stärke stehen mit F2 unter „Gepanzerte je Welle“ und „Rüstung der Gepanzerten“.
- Test: tests/combat/armor.tscn, Bilder: tools/capture_armor.tscn.

## Balance einstellen

F2 öffnet in der Nacht und im Hof das Balance-Fenster (nur im Entwicklungsbuild, nachts auch über F1 erreichbar), das Spiel pausiert so lange. Am Übungsskelett im Hof lassen sich Schaden, Lauftempo, Dash und Silberkette von Elias gleich ausprobieren. Unter „Menge“, „Gegner“ und „Elias & Nacht“ stehen Regler für alle, unter „Einzelne Gegner“ Leben, Rüstung, Schaden, Lauftempo und Warnzeit je Gegner und Boss. Zahlen lassen sich auch eintippen, geänderte sind golden. „Messung“ zeigt die letzten Kämpfe mit Zahl der Gegner, Dauer und verlorenen LP.

- Mengen gelten ab dem nächsten Raum, Werte der Gegner für jeden, der danach erscheint. „Raum neu starten“ spielt denselben Raum mit den neuen Werten, Leben, Funde und Gold kommen vom Eingang zurück.
- Die Werte bleiben in user://meta_save_balance.json erhalten. „Kopieren“ und „Einfügen“ geben sie als Text weiter.
- Die Standardwerte stehen in `Tuning.ROWS` (scripts/run/tuning.gd) und data/enemies. Eine neue Schraube ist eine Zeile in `ROWS`, ein Eintrag in `TABS` und `Tuning.value("...")` an der passenden Stelle. tests/meta/balance.tscn prüft das Werkzeug.
- Testszenen und das exportierte Spiel laufen immer mit den Standardwerten.

## Schnelltests

F1 öffnet in der Altstadt die Entwicklungswerkzeuge. „+100 Gold“ und „Shop“ ermöglichen einen schnellen Handelstest. „Zwischenboss“ und „Boss“ springen direkt in die jeweilige Arena. Debug-Sprünge umgehen Zwischenräume. Siege und Erinnerungen zählen bei einem über den Hub gestarteten Lauf auch mit Debug-Hilfen. Zum Testen ohne dauerhafte Änderung am Profil starte scenes/main/old_town.tscn separat mit F6.

Die Testszenen können einzeln per F6 gestartet werden. Erfolgreiche Tests melden PASS in der Ausgabe. tests/content/encounters.tscn prüft die neuen Gegner, Angriffsmuster, Stationspreise und beide Bossphasen. tests/generation/old_town.tscn vergleicht 100 Seeds und spielt einen Pfad mit simulierten Kills. Die vollständigen Projektdateien dieses Stands stehen in QUELLTEXT_6.md.

## Grafik-Einbau

Die Welt wird über `WorldView` (scripts/main/world_view.gd) mit `PROJECTION = 0.65` in Y gestaucht. Das Artwork ist für diesen Wert gerendert. Kampfräume und Glockenturm nutzen denselben Helfer. Die Kamera folgt dem Jäger kritisch gedämpft, bleibt in `world_bounds` des Raums und zentriert Räume, die kleiner als der Bildschirm sind. Der Screenshake wird in dieselbe Transformation eingerechnet. HUD und Menüs liegen auf CanvasLayern und bleiben pixelgenau.

- Elias (Glutkapuze, Modell in tools/bestiary/hunter_looks.py): assets/elias, gesteuert von scripts/visuals/hunter_sprite.gd. 8 Richtungen, Clips nach Zustand. Die Hitbox-Zeiten sind unverändert, timing.json bestimmt nur das Abspieltempo.
- Gegner: assets/foes. Die Modelle stehen in tools/bestiary (Python mit numpy, numba, Pillow, scikit-image, imagequant). `python tools/bestiary/build.py <modell>` rendert Blätter und SpriteFrames, `--data` schreibt danach timing.json, Importeinstellungen und die Werte neuer Gegner. tools/capture_foes.tscn fotografiert alle im Spiel. Von den 15 neuen Gegnern sind sieben in den Katakomben eingebaut. Die übrigen acht sind nur als Modelle in tools/bestiary enthalten, ihre fertigen Blätter und Werte liegen auf dem Branch gegner-neu. scripts/visuals/enemy_sprite.gd streckt das Ausholen auf die echte Warnzeit und spielt danach mit 20 fps, wie die Bewegungsstudie im Bestiarium. Den kantigen Zeichenstil rechnet ink.py, der Bausatz für die Formen ist carve.py. Die sichtbaren Modelle stehen in hades_town.py, hades_crypt.py, hades_sewer.py und hades_bosses.py, sie übernehmen Skelett und Bewegung aus den älteren Modelldateien. tools/capture_style.tscn macht Fotos und Filme je Gebiet. Die Posen der sechs Bosse stehen in tools/bestiary/bosses.py, ihre Bewegung rechnet motion.py (versetzte Kanäle, Stoff an Federn) mit 30 fps. Ihre Blätter sind je Bild beschnitten und dicht gepackt, tools/capture_bosses.tscn fotografiert sie.
- Warnungen: `DangerGround` (scripts/visuals/danger_ground.gd) zeichnet alle Angriffswarnungen der Gegner gemeinsam auf den Boden, unter Figuren und Requisiten. Neue Angriffe melden ihre Fläche mit `DangerGround.add(actor,node)` an, `area()` und `ray()` tun das schon. Flächen verschmelzen, hell ist nur, was Elias gerade trifft. tools/capture_warnings.tscn nimmt einen dichten Kampf im Weinkeller auf, Test: tests/combat/warnings.tscn.
- Räume und Hof: Alle 43 Räume (mit dem Hof des Glockenturms) sind fertige Tuschebilder aus Blender. Quellen in tools/atelier: plan.py (Baupläne), walls.py und props.py (Bausatz), stage.py (Kamera und Lichtgruppen), ink.py (Tusche), sprites.py (Laternen, Stationen, Begegnungen). Gebraucht werden `pip install bpy OpenEXR numpy numba scipy opencv-python shapely`. `room.py <raum> rendern` braucht etwa zwei Minuten, `malen` zeichnet aus dem Zwischenstand neu.
- `PaintedRoom` (district/painted_room.gd, erbt von `RoomLayout`) zeigt so einen Raum: Bild, Verdecker vor den Figuren, Flackern je Lichtgruppe, Torlicht erst bei offenem Tor, Lichtfarbe und Schlagschatten der Figuren, Nebel. Wetter: `PaintedAir` (district/painted_air.gd) legt `air.gdshader` über das ganze Bild, mit Nebel, Mondstrahlen, Schnee oder Staub in fünf Tiefen, gefärbt vom Licht am Boden. Stärke und Farbe je Gebiet stehen in `LOOKS`, das Rauschen dafür macht `tools/effects/dunst.py`. Das Wetter ist absichtlich weich und nicht im Tusche-Stil. Kanten in `wall_edges` sind Mauern, alle anderen Bruchkanten. Abgründe sind `AbyssPit`-Knoten (Kollisionsebene 6, Wert 32): Sie sperren Elias auch im Dash und laufende Gegner. Weggeschleuderte Gegner fliegen darüber und stürzen ab, Bosse nicht. Raum, Requisiten und Figuren werden zusammen y-sortiert, die Kamera bekommt beim Raumwechsel die neuen Grenzen.
- Kanal der Siele: scripts/rooms/sluice_channel.gd zeichnet nur das Wasser (art/siel_water.gdshader), Sohle, Ufer und Stege stecken im Raumbild.
- Die Sprite-Sheets werden als VRAM-komprimierte Texturen (BPTC) importiert, die Hof-Bilder verlustfrei.
- Screenshots aus dem laufenden Spiel: `<godot> --path . res://tools/capture.tscn` (mit Fenster) schreibt nach art_preview_ingame/.

## Ton und Musik

- autoload/sound.gd macht allen Ton. Der Knoten beobachtet das Spiel über Signale und Zustände, nur effect_executor.gd ruft ihn direkt. Neues Geräusch: Datei nach assets/sound (Varianten als name_1, name_2), Pegel in `LEVEL`. Neue Gegnerangriffe bekommen ihren Klang in `ATTACKS`, neue Waffen in `SWINGS`.
- Die Klänge hat Jan aus je vier Fassungen gewählt (tools/sound/choice.json). J ist die berechnete aus effects.py und music.py, A, B und C kommen aus choices.py und music_choices.py. `python tools/sound/install.py` setzt die Auswahl ins Spiel. Wer effects.py oder music.py ohne Namen startet, überschreibt sie. Quellen der Aufnahmen: assets/sound/LICENSES.txt (gehört ins fertige Spiel).
- Geräusche: `python tools/sound/effects.py [name]` berechnet sie (numpy, scipy, soundfile).
- Musik: `python tools/sound/music.py [court|night|severin|stings]` komponiert und rendert sie mit fluidsynth und dem Soundfont MuseScore General (S. Christian Collins, Frank Wen u. a., MIT-Lizenz). Jedes Stück hat zwei gleich lange Spuren: a läuft immer, b kommt im Hof, im Kampf und mit Severins Akten dazu.
- Regler für Gesamt, Musik und Geräusche stehen in den Einstellungen. tests/audio/sound.tscn prüft den Ton, tools/capture_sound.tscn spielt eine Runde zum Aufnehmen vor.

## Frühere Entwicklungsstände

Die folgenden Einträge beschreiben den jeweiligen historischen Stand. Die Angaben zu Shop, Bossen und Raumfolge oben haben Vorrang.

## Godot 4.8 · Phase 5 · Der stille Glockenturm

Öffne project.godot und starte mit F5. Die Startszene ist scenes/hub/clock_tower.tscn. Gehe mit WASD oder dem linken Stick zu einer Station und drücke E oder A. Alternativ kannst du die Station anklicken. Esc oder B am Controller schließt das Menü.

Beim ersten Start steht nur das Stadttor offen, alles andere bringt das Auftragsbuch nach und nach (nächster Abschnitt).

- Die Domuhr verwaltet sieben Talente. Der Preis steigt je Stufe um die Grundkosten. Zweimaliges Bestätigen des Zurücksetzens erstattet die gesamten Kosten.
- Am Waffenständer hängt der Jägersäbel und jede Waffe und Form, die du schon freigeschaltet hast. Die Lanze sticht in schmalen Winkeln. Rechtsklick oder RT wirft sie und trifft jedes Ziel einmal pro Flugrichtung.
- Im Brunnen liegt höchstens eine Münze für einen Gott. Der erste Segen der nächsten Nacht kommt von ihm, und er meldet sich in dieser Nacht doppelt so oft.
- Die Kutsche beginnt die Nacht in einem Gebiet, das du schon erreicht hast, in die Katakomben immer. Unterwegs wählst du Segen und Augments der übersprungenen Räume, Gold und LP kommen dazu, Erinnerungen nicht.
- An den Glockenseilen hängen acht Glocken mit je drei Schlägen, siehe „Das Geläut“.
- Am Stadttor beginnt eine neue Nacht. Pro abgeschlossenem Raum gibt es fünf Erinnerungen, am Domtor zusätzlich 25. Jeder Schwierigkeitspunkt erhöht den Gesamtbetrag um zehn Prozent. Tod, Zeitablauf und Sieg rechnen einmalig ab. Enter oder A führt zurück in den Turm. Die Zahlen sind Testwerte.

## Das Geläut

Jede Glocke schlägt bis zu dreimal. Jeder Schlag bringt 5 % mehr Erinnerungen.

| Glocke | 1 Schlag | 2 Schläge | 3 Schläge |
|---|---|---|---|
| Kaltes Blut | −25 % Heilung | −50 % | −75 % |
| Hunger der Toten | Gegner +15 % Schaden | +30 % | +45 % |
| Eiserne Haut | Gegner +20 Rüstung | +40 | +60 |
| Unruhige Gräber | Vorwelle in jedem 3. Kampf | jedem 2. | jedem |
| Totentanz | Elite mit ihrem Lohn in jedem 4. normalen Kampf | jedem 3. | jedem 2. |
| Kurze Nacht | 9 Minuten je Gebiet | 8 | 7 |
| Zorn der Alten | Bosse und Zwischenbosse holen schneller aus | Zwischenbosse bekommen einen Angriff dazu | Bosse spielen bei 20 % Leben eine Zugabe |
| Gebrochener Morgen | 1 Extraleben weniger | 2 | 3, höchstens so viele wie Letzter Atemzug gibt |

Die Summe der Schläge schenkt zum Start der Nacht: ab 4 ein Augment, ab 8 einen Segen ab Selten, ab 12 eine Ladung mehr für Spezial und Silberkette, ab 16 einen Segen ab Episch, ab 20 ein Duo ohne Voraussetzung (`RunManager.GIFTS`). Jede Waffenform merkt sich ihren schwersten Sieg. Ihr Siegel in der Rüstkammer ist ab 4 Schlägen aus Zinn, ab 12 aus Silber, ab 20 aus Gold. Alte Spielstände behalten ihre Glocken mit je einem Schlag.

Die Zugabe steht als `encore` in den Bossdaten, die neuen Angriffe der Zwischenbosse in `OldTown.TRICKS`. tests/meta/peal.tscn prüft alles, tools/capture_peal.tscn fotografiert Menüs, Tür und Karte, tools/capture_elites.tscn filmt mit `boss=0` bis `boss=2` die Zugaben.

## Auftragsbuch und Freischaltungen

Alle Stücke, Ereignisse, Preise und Aufträge stehen in scripts/hub/ledger.gd. Erst geschieht ein Ereignis, dann steht das Stück im Buch und kostet Erinnerungen. Je Rückkehr geht ein bezahltes Stück.

| Stück | Preis | Ereignis | Spätestens |
|---|---|---|---|
| Domuhr | frei | erste Rückkehr | |
| Übungsskelett | frei | erste Rückkehr | |
| Bücherschrank | frei | zweite Rückkehr | |
| Silberlanze und Waffenständer | 20 | Kirchengrimm erreicht | 3 Nächte |
| Brunnen | 20 | vier Nächte gespielt | |
| Bockbüchse | 30 | Kirchengrimm besiegt | 6 Nächte |
| Domschild | 40 | Severin erreicht | 8 Nächte |
| Kutsche | 40 | Severin besiegt | 10 Nächte |
| Glockenseile | 30 | Severin besiegt | 12 Nächte |
| Säbelpaar, Wetterhahn | je 60 | Kirchengrimm mit der Waffe besiegt | 3 Nächte mit der Waffe |
| Pechdrache, Drehtür | je 60 | mit der Waffe bis zu Severin | 3 Nächte mit der Waffe |

Vier weitere Aufträge bringen nur Erinnerungen, einmalig und sofort. Das Buch (ui/order_book.gd) führt außerdem Segen, Augments und Wesen, denen Elias begegnet ist.

Im Hof kämpft Elias mit denselben Tasten wie in der Nacht. Am Übungsskelett (scripts/hub/training_dummy.gd) lässt sich jede Waffe ausprobieren, die am Waffenständer hängt. Es steht fest, stirbt nicht, schlägt nicht zurück und zeigt über dem Kopf den Schaden der laufenden Trefferserie samt Schaden je Sekunde. Drei Sekunden ohne Treffer beenden die Serie. Offene Menüs nehmen Elias die Waffe aus der Hand. Das Modell steht in tools/bestiary/hades_court.py, `python tools/bestiary/build.py dummy` rendert es neu. tests/meta/dummy.tscn prüft alle acht Waffenformen, tools/capture_dummy.tscn filmt sie.

Der Hof (scripts/hub/hof_room.gd) ist ein leerer Raum, über dem jede Station als eigenes Stück liegt. `python3 tools/atelier/hof_stufen.py <leerer Hof>` schneidet die Stücke aus zwei Renderings, `buch_bilder.py` erzeugt die kleinen Bilder für Buch und Kutsche. Neue Stücke zeigt der Hof bei der Rückkehr einzeln mit Licht und Glockenschlag. Zum Testen schaltet Esc, „Hof freischalten“ alles auf einmal frei (nur im Editor). tools/capture_ledger.tscn fotografiert alles.

## Schnelltest

Öffne im Hof mit Esc das Menü und wähle „Hof freischalten“. Wähle die Lanze und starte eine Nacht. Teste den Wurf. F1 bietet „+100 Erinnerungen für diesen Lauf“ und „Nacht beenden und abrechnen“. Das schreibt den Bonus dauerhaft auf denselben Spielstand. Kaufe im Turm ein Talent und starte das Projekt erneut. Waffe, Talente und Erinnerungen sollten erhalten sein. Für den ersten Sieg kannst du über F1 Räume abschließen, jeweils eine Karte wählen und die nächste Tür benutzen.

## Spielstand

Das Profil liegt unter user://meta_save.json. Im Godot-Editor öffnet „Projekt → Benutzerdatenordner öffnen“ den Speicherort. Beim Speichern wird eine temporäre Datei geprüft und eine Sicherung unter meta_save.json.bak geführt. Gespeichert werden Erinnerungen, Talente, Waffenwahl, Glockenschläge, Rekorde je Waffenform, Freischaltungen, Nachschlagewerk, abgeschlossene Nächte, Siege und höchste gewonnene Schwierigkeit. Stände aus der Zeit vor dem Auftragsbuch (Version 1) werden beim ersten Start als meta_save_vor_auftragsbuch.json beiseitegelegt, das Spiel beginnt dann bei null. Die laufende Nacht liegt daneben in meta_save_nacht.json. Sie wird am Eingang jedes Raums, nach jedem geschafften Raum und nach jedem Einkauf gesichert, ein angefangener Kampf beginnt beim Fortsetzen von vorn. Mit dem Ergebnis der Nacht verschwindet die Datei. Der direkte F5-Neustart beginnt eine neue Nacht. Die Abrechnung erfolgt erst am Ergebnisbildschirm. Der Turm ist der Einstieg für das Profil. Die Altstadt allein per F6 bleibt eine isolierte Testszene.

Der Integrationstest tests/meta/profile.tscn verwendet eine separate temporäre Datei im Godot-Cache. Mit F6 starten und auf PASS achten. QUELLTEXT_5.md enthält alle vollständigen Projektdateien für diesen Stand. Die früheren Abschnitte dokumentieren den jeweiligen Entwicklungsstand.

## Türen und Lohn

Jeder Kampfraum gibt genau einen Hauptlohn, und das Medaillon über der Tür zeigt ihn:

| Zeichen | Lohn |
|---|---|
| Zeichen eines Gottes, Torlicht in seiner Farbe | Segen, alle drei Karten von diesem Gott |
| Amboss | Augment für die getragene Waffe |
| Stufe | Einer von bis zu drei eigenen Segen steigt eine Stufe. Ohne eigenen Segen wird daraus eine normale Segenswahl |
| Herz | +25 maximale LP |
| Gold | 80 Gold |

- In einer Reihe der Karte gibt es keinen Lohn doppelt, also stehen nie zwei gleiche Kampftüren nebeneinander. Verteilt wird in `MapGenerator.assign_loot`, die Häufigkeit steht in `LOOT`.
- Elite, Fluch und Zwischenboss behalten Trophäe, Augment oder Segen ab Selten. Läge ein Augment schon nebenan, wird daraus ein Segen ab Selten.
- Jeder Kampf bringt dazu 15 Gold Sold, bei Elite, Fluch und Zwischenboss 30 (`RunManager.WAGE`).
- In der Altstadt sprechen vier der sechs Götter, je Gebiet darunter kommt einer dazu (`RunManager.gods`).
- Münze, Brief und Fährmann lenken die nächsten Türen (`RunManager.steer`). Gibt es dort keinen normalen Kampf, warten sie auf die übernächsten.
- Der Lohn liegt nach dem letzten Gegner als leuchtendes Zeichen im Raum (`RoomReward`). Elias nimmt ihn mit E, erst dann gehen die Türen auf. `OldTown.reward_spot` sucht dafür den freien Platz nahe der Mitte, den er erreichen kann. Solange der Lohn liegt, steht `RunManager.waiting` auf wahr, auch im Spielstand. Sold gibt es sofort.
- Gleich am Anfang der Altstadt (Stationen 1 bis `EARLY`) steht immer mindestens ein Amboss, damit die Waffe bald umgebaut ist. Zusammen mit Eliten, Flüchen und Bossen sind es rund neun Augments je Nacht.
- Solange Angriff oder Spezial leer ist, gelten zwei der drei Karten einem aktiven Platz. Ein Segen, der einen anderen verdrängt, ist eine Seltenheit besser als dieser.
- tools/capture_doors.tscn filmt den Ablauf, tools/capture_reward.tscn fotografiert den liegenden Lohn, tools/capture_signs.tscn fotografiert die Schilder.

## Phase 4 · Segen und Anrufung

Gold verfällt am Run-Ende und wird ab Phase 6 im Shop einsetzbar.

**Anrufung in Vierteln:** Der Ring unten rechts hat vier Kerben. F verbraucht alle vollen Viertel, der angefangene Rest bleibt. Bei 25, 50, 75 und 100 % wirken 20, 42, 66 und 100 % der Kraft (`EffectExecutor.PART`), eine volle ist also ein Viertel stärker als vier kleine. Je nach Anrufung heißt das weniger Schläge (`SALVOS`), kürzere Dauer (`SPELLS`) oder weniger Schaden. „Zurückgedreht“ springt je Viertel eine Sekunde zurück. Ihr eigener Schaden füllt den Ring nicht wieder auf (`EffectExecutor.muted`). Die Werte auf den Karten gelten für die volle Anrufung. Test: tests/builds/calls.tscn, Bilder: tools/capture_calls.tscn.

## Builds testen

1. Gewinne die erste Begegnung oder verwende F1 und „Raum abschließen“. Wähle eine von drei Karten. Bei einem bereits besetzten Aktionsslot kannst du den Tausch bestätigen oder zur Auswahl zurückkehren. Nach der Debug-Abkürzung schließt F1 die Entwicklungstools.
2. B oder X öffnet die Übersicht. Angriffe, Special, Cast, Dash und Anrufung haben je einen Slot. Passive Segen, Duos und Augments lassen sich kombinieren.
3. Räume mit „Stufe“ und die Zuflucht bieten nur eigene Segen an. Eine erneute Wahl desselben Segens steigert seine Stufe. Ist die neue Karte seltener, steigt auch die Seltenheit.
4. Verursache oder erleide Schaden. Ab 25 Prozent löst F oder Y die Anrufung aus. F1 bietet „Anrufung aufladen“.
5. Mit F1 kannst du über die Auswahlliste gezielt Inhalte geben. Teste Schlangenzahn und Glutkreis, danach Alchemistenbrand. Vergifte ein Ziel mit Linksklick und aktiviere im Nahbereich den Rundumschlag. Der Gegner muss den direkten Treffer überleben. Nutze dafür die Rüstungsoption. Als Alternative teste Frostklinge und Donnerstahl nacheinander für den Slotvergleich.

Duos benötigen beim Erwerb bestimmte aktive Segen beider Seiten, zum Beispiel einen Gift- und einen Brandsegen für Alchemistenbrand. Die Bedingungen stehen im Feld requires der Ressource, „|“ trennt Alternativen. Nach dem Erwerb bleiben sie auch bei einem späteren Slotwechsel erhalten. Die zugehörigen Kampfbedingungen gelten weiterhin. Berechtigte neue Duos werden bei der Auswahl bevorzugt, aber höchstens eines je Angebot. Segen, die einen Status nur verstärken oder verbrauchen, erscheinen erst, wenn ein aktiver Segen diesen Status setzt (Liste NEEDS in build_manager.gd, für die Gespaltene Eiche gilt das mit Blitzen). Höchstens eine der drei Karten dreht sich um Statuseffekte, außer der Gott hat für einen freien Platz nichts anderes. Weitere Angebote hängen von Seed und bisherigen Entscheidungen ab.

## Inhalte

| Quelle | Name | Slot |
|---|---|---|
| Wodan | [Sturmhand](data/blessings/storm_hand.tres) | Attack |
| Wodan | [Windritt](data/blessings/wind_ride.tres) | Dash |
| Wodan | [Wilde Jagd](data/blessings/wild_hunt.tres) | Passiv |
| Wodan | [Sturmböe](data/blessings/gust.tres) | Special |
| Wodan | [Jagdhorn](data/blessings/horn.tres) | Cast |
| Wodan | [Geisterheer](data/blessings/ghost_host.tres) | Ultimate |
| Wodan | [Einauge](data/blessings/one_eye.tres) | Passiv |
| Wodan | [Speerrune](data/blessings/spear_rune.tres) | Cast |
| Wodan | [Acht Hufe](data/blessings/eight_hooves.tres) | Passiv |
| Wodan | [Sturmlauf](data/blessings/stampede.tres) | Dash |
| Wodan | [Rückruf](data/blessings/recall.tres) | Cast |
| Wodan | [Sogwind](data/blessings/slipstream.tres) | Passiv |
| Perun | [Donnerstahl](data/blessings/thunder.tres) | Attack |
| Perun | [Himmelszorn](data/blessings/sky.tres) | Special |
| Perun | [Gewitterruf](data/blessings/tempest.tres) | Ultimate |
| Perun | [Donnerkeil](data/blessings/thunderbolt.tres) | Cast |
| Perun | [Wetterleuchten](data/blessings/sheet_lightning.tres) | Dash |
| Perun | [Gespaltene Eiche](data/blessings/oak.tres) | Passiv |
| Perun | [Kugelblitz](data/blessings/ball_lightning.tres) | Special |
| Perun | [Gewitterfront](data/blessings/storm_front.tres) | Passiv |
| Perun | [Blitzschritt](data/blessings/blink.tres) | Dash |
| Perun | [Kreisende Äxte](data/blessings/circling_axes.tres) | Special |
| Perun | [Donnergrollen](data/blessings/rumble.tres) | Attack |
| Perun | [Geladene Glieder](data/blessings/live_links.tres) | Passiv |
| Morrígan | [Rabenmal](data/blessings/raven.tres) | Cast |
| Morrígan | [Schwarze Schwingen](data/blessings/wings.tres) | Dash |
| Morrígan | [Aaslächeln](data/blessings/carrion.tres) | Passiv |
| Morrígan | [Krähenschnabel](data/blessings/beak.tres) | Attack |
| Morrígan | [Unheilsruf](data/blessings/doom_call.tres) | Special |
| Morrígan | [Totenvogel](data/blessings/death_bird.tres) | Passiv |
| Morrígan | [Klagelied](data/blessings/lament.tres) | Passiv |
| Morrígan | [Dreigestalt](data/blessings/sisters.tres) | Ultimate |
| Morrígan | [Blutklinge](data/blessings/blood_edge.tres) | Attack |
| Morrígan | [Kriegstrommel](data/blessings/war_drum.tres) | Passiv |
| Morrígan | [Krähenschwarm](data/blessings/murder.tres) | Passiv |
| Morrígan | [Galgenstrick](data/blessings/gallows.tres) | Passiv |
| Perchta | [Frostklinge](data/blessings/frost.tres) | Attack |
| Perchta | [Winteratem](data/blessings/winter.tres) | Special |
| Perchta | [Eisige Stille](data/blessings/ice.tres) | Cast |
| Perchta | [Zwischen den Jahren](data/blessings/between_years.tres) | Ultimate |
| Perchta | [Starre](data/blessings/rigor.tres) | Passiv |
| Perchta | [Spinnstube](data/blessings/spinning_room.tres) | Dash |
| Perchta | [Glatteis](data/blessings/black_ice.tres) | Dash |
| Perchta | [Zurückgedreht](data/blessings/rewind.tres) | Ultimate |
| Perchta | [Eisblüte](data/blessings/ice_bloom.tres) | Special |
| Perchta | [Um Haaresbreite](data/blessings/hairbreadth.tres) | Passiv |
| Perchta | [Eiskette](data/blessings/ice_links.tres) | Passiv |
| Veles | [Schlangenzahn](data/blessings/fang.tres) | Attack |
| Veles | [Totenhauch](data/blessings/miasma.tres) | Dash |
| Veles | [Tiefe Wurzeln](data/blessings/roots.tres) | Passiv |
| Veles | [Natternbiss](data/blessings/adder.tres) | Special |
| Veles | [Sumpflicht](data/blessings/marsh_light.tres) | Cast |
| Veles | [Häutung](data/blessings/shedding.tres) | Passiv |
| Veles | [Hirte der Toten](data/blessings/shepherd.tres) | Ultimate |
| Veles | [Schlingen](data/blessings/serpent_grasp.tres) | Special |
| Veles | [Bärenhaut](data/blessings/bear_skin.tres) | Ultimate |
| Veles | [Hinterhalt](data/blessings/ambush.tres) | Passiv |
| Veles | [Natternbrut](data/blessings/brood.tres) | Passiv |
| Brigid | [Glutkreis](data/blessings/embers.tres) | Special |
| Brigid | [Herdfeuer](data/blessings/hearth.tres) | Passiv |
| Brigid | [Sonnenbrand](data/blessings/sun.tres) | Ultimate |
| Brigid | [Kerzenweihe](data/blessings/candle_rite.tres) | Cast |
| Brigid | [Funkenschlag](data/blessings/spark_strike.tres) | Dash |
| Brigid | [Dritte Flamme](data/blessings/third_flame.tres) | Attack |
| Brigid | [Glutkette](data/blessings/ember_wedge.tres) | Cast |
| Brigid | [Überhitzt](data/blessings/white_heat.tres) | Attack |
| Brigid | [Feuerrad](data/blessings/fire_wheel.tres) | Special |
| Brigid | [Ausgeglüht](data/blessings/annealed.tres) | Passiv |
| Perun + Perchta | [Gewitterfrost](data/blessings/sleet.tres) | Duo |
| Brigid + Veles | [Alchemistenbrand](data/blessings/alchemy.tres) | Duo |
| Wodan + Morrígan | [Wilde Krähenjagd](data/blessings/hunt.tres) | Duo |
| Perchta + Brigid | [Tauwasser](data/blessings/thaw.tres) | Duo |
| Perun + Veles | [Ewige Fehde](data/blessings/feud.tres) | Duo |
| Wodan + Perchta | [Raunachtzug](data/blessings/rough_nights.tres) | Duo |
| Morrígan + Brigid | [Scheiterhaufen](data/blessings/pyre.tres) | Duo |
| Wodan + Perun | [Sturmnacht](data/blessings/storm_night.tres) | Duo |
| Perchta + Veles | [Moorfrost](data/blessings/moor_frost.tres) | Duo |
| Morrígan + Veles | [Seelenzoll](data/blessings/soul_toll.tres) | Duo |
| Perun + Brigid | [Elmsfeuer](data/blessings/elmo_fire.tres) | Duo |
| Perun + Morrígan | [Schlachtgewitter](data/blessings/battle_storm.tres) | Duo |
| Morrígan + Perchta | [Totenstille](data/blessings/dead_silence.tres) | Duo |
| Wodan + Brigid | [Schmiedesturm](data/blessings/forge_storm.tres) | Duo |
| Wodan + Veles | [Seelengeleit](data/blessings/soul_escort.tres) | Duo |
| Wodan + Perun | [Donnerritt](data/blessings/thunder_ride.tres) | Duo |
| Wodan + Morrígan | [Hugin und Munin](data/blessings/twin_ravens.tres) | Duo |
| Perun + Brigid | [Himmelsschmiede](data/blessings/sky_forge.tres) | Duo |
| Wodan + Veles | [Kegelbahn](data/blessings/skittles.tres) | Duo |
| Morrígan + Veles | [Schicksalsband](data/blessings/fate_bond.tres) | Duo |
| Wodan + Perun | [Himmelfahrt](data/blessings/sky_ride.tres) | Duo |

## Aufbau und Tests

BuildItem und EffectRule sind Custom Resources. Neue .tres-Dateien in data/blessings oder data/augments werden nach Dateinamen sortiert geladen. Bestehende Operationen können über Trigger, Stärke, Dauer, Radius und Statusbedingungen kombiniert werden. Neue Operationen brauchen eine Implementierung. Die Ressourcen bleiben unverändert, Stufen und Seltenheiten gehören zur laufenden Partie.

Gewöhnlich, Selten, Episch und Legendär wirken bei Segen und Augments mit 100, 140, 190 und 260 % (`SCALE` in build_manager.gd). Werte, die sonst das Spiel sprengen, wachsen langsamer (`SOFT`). Farbe, Rahmen und ein bis vier Rauten auf der Karte zeigen die Seltenheit, die Karte nennt immer den fertigen Wert, die vier Prozentwerte stehen nur in der Übersicht. Je tiefer das Gebiet, desto öfter fällt Besseres (`ODDS`). Legendäre Segen bringen zusätzlich ein Geschenk ihres Gottes (`GIFTS`). Duos haben keine Seltenheit, sie wirken immer mit 150 %. Bei Statuseffekten steigt die Stärke, die Dauer bleibt gleich, und es zählt der stärkste aktive Segen, der den Status setzt. Höchstens eine von drei Karten ist ein Status-Segen (`MAX_STATUS_CARDS`). Wilde Jagd, Zwischen den Jahren und Hirte der Toten skalieren stattdessen die Dauer (`TIMED`). Alle Werte bleiben vorläufig.

Die 53 Segen vom 26.12.2026 rechnet scripts/effects/divine_powers.gd: beschworene Körper, zusätzliche Ladungen für Dash, Kette und Spezial, Resets und Boni ohne Obergrenze. tests/builds/gods.tscn prüft jeden davon, tools/capture_gods.tscn filmt sie je Gott.

Funde, die das Spielgefühl ändern (Tempo, Wucht, Geschosse, eigene Körper auf dem Platz), rechnet scripts/effects/wild_powers.gd. Gezeichnet werden sie in power_body.gd und power_aura.gd. EffectExecutor gibt unbekannte Operationen dorthin weiter. Der Auslöser dodge feuert, wenn ein Dash einen Treffer vermeidet, höchstens einmal je Dash.

Starte tests/builds/builds.tscn mit F6 für die Build-Tests. tests/builds/finds.tscn prüft die Wirkung der 18 Funde vom 21.12.2026, tests/builds/powers.tscn die 23 vom 22.12.2026. tests/builds/chain.tscn prüft die Funde für die Silberkette. QUELLTEXT_4.md enthält alle vollständigen Projektdateien für diesen Stand.

## Phase 3 · Gassen der Altstadt

Öffne project.godot und starte mit F5. Die Startszene ist scenes/main/old_town.tscn. Der bisherige Übungshof bleibt unter scenes/main/main.tscn mit F6 spielbar.

## Altstadt testen

1. Drücke Tab oder View für die pausierte Karte. Der Plan zeigt die ganze Nacht auf einen Blick, vom Start unten bis zum Dom oben. Das Porträt von Elias markiert deinen Standort, Türkis den besuchten Weg. Wege, die du nicht mehr erreichst, sind abgedunkelt. Ein Linksklick kreuzt ein Ziel an, das Kreuz erscheint dann auch an der passenden Tür. Rechts ziehen zeichnet mit Kreide, C wischt sie weg. Fahre über die Legende, um eine Raumart hervorzuheben. Wo die letzte Nacht endete, liegt ein Echo mit 15 Erinnerungen.
2. Besiege zwei Wellen pro Station. Risse im Pflaster zeigen, wo gleich Gegner heraussteigen, bei Eliten in Gold. Die benannten Eliten der Altstadt kommen in der letzten Welle. Ab dem zweiten Raum rückt die nächste Welle nach, sobald nur noch ein Gegner steht, nach einer Welle ab fünf Gegnern schon bei zweien (nicht, solange eine Elite lebt). Gegner ziehen ihren Schlag nach dem ersten Drittel der Warnzeit durch, nur schwere Hiebe, Wandstöße und Betäubungen brechen ihn dann noch ab (`commit` in tuning.gd). Die Gaslaterne schlägt im markierten Ring zu und trifft Elias (10) wie Gegner (40). Ihr Intervall verkürzt sich während des Kampfes.
3. Der Lohn für den aktuellen Raum wird einmalig nach der letzten Welle gutgeschrieben. Türen im Norden zeigen den Lohn des **nächsten** Raums. Gehe nach der Freigabe zur gewünschten Tür und drücke E oder A am Gamepad.
4. Leben, Boni, Gold und Dash-Ladungen bleiben beim Wechsel erhalten. Die Silberkette ist wieder voll geladen. Gold hat bis zur Shop-Phase noch keinen Verwendungszweck.
5. Am Domtor endet der Testlauf nach drei Wellen. Der eigentliche Boss folgt in Phase 6. Enter oder A startet nach Tod oder Abschluss eine neue Nacht.

F1 öffnet die Entwicklungswerkzeuge. Gib 18800217 ein und wähle „Mit diesem Seed neu starten“ für eine wiederholbare Karte. „Raum abschließen“ vergibt die Belohnung und schaltet die Ausgänge frei. F5 startet regulär mit einem neuen Seed.

## Aufbau

RunManager verwaltet den aktuellen Knoten und die Belohnungen. MapGenerator erzeugt aus getrennten RNG-Strömen die Verbindungen, Raumlayouts, Belohnungen und Spawnfolgen. Die Layouts unter scenes/rooms/old_town/ enthalten Grundriss, Abgründe, Requisiten und Marker für Spielerstart, Türen, Gegner und Lampe. Zur Laufzeit werden die Wände, Angriffsbereiche und Gegner hinzugefügt. Die Spielfigur bleibt beim Austausch der Rauminstanz bestehen.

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
| Q / LB | Silberkette |
| F1 | Debug-Menü im Entwicklungsbuild |
| F5 | Neustart im Spielfenster |
| Enter / A | Nach dem Tod erneut starten |

## Phase 2b testen

- Wirf die Silberkette auf den Wiedergänger. Sie reißt ihn zu Elias heran, macht 25 Schaden und lässt ihn kurz benommen und vier Sekunden lang markiert zurück (goldener Punkt, +15 % Schaden). Gegner ab 300 Leben samt Rüstung, Eliten und Bosse sind zu schwer: Zu ihnen fliegt Elias selbst, auch über Abgründe. Liegt zwischen Elias und einem leichten Gegner ein Abgrund, stürzt der Gegner hinein. Zwei Würfe, jeder lädt in drei Sekunden nach. Werte oben in scripts/combat/silver_chain.gd.
- Wähle im F1-Menü „Wandaufprall vorbereiten“, schließe mit F1 und nutze sofort den Rundumschlag. Der Gegner erhält für diesen Test 100 Leben. Ein starker Aufprall verursacht einmalig 15 Basisschaden und kurzzeitige Betäubung.
- Vergleiche Treffer mit und ohne Hitstop und Kamerawackeln im F1-Menü. Das Menü pausiert den Kampf. Das HUD zeigt Leben, Dash-Ladungen und Kettenwürfe. Spätere Run- und Build-Werte folgen zusammen mit den jeweiligen Systemen.
- Starte tests/combat/duel.tscn und tests/combat/feedback.tscn einzeln mit F6. Erwartet wird jeweils PASS im Ausgabefenster.

Die Werte sind vorläufig. Das Balancing folgt nach Fertigstellung der Systeme. PHASE_2A.md und QUELLTEXT_2A.md dokumentieren den früheren Stand.

## Effekte und Geschosse

Alle Geschosse, Augment-Körper, Schweife, Blitze und Explosionen sind Blender-Modelle im Tusche-Stil. Die Modelle stehen in `tools/effects/models.py`, `python3 tools/effects/render.py [Name ...]` schreibt die Bilder nach `assets/effects/`.

- `FxSkin` (`scripts/effects/fx_skin.gd`) hängt das Bild an den Körper, der Bewegung und Treffer rechnet. Eine neue Art braucht einen Eintrag in `SHEETS`, bei Bedarf in `TAILS` und `TINTS`, und einen Zweig in `_process`.
- `FxSkin.blast` ist die Explosion am Boden, `FxSkin.hit` der zackige Aufschlag. `Ink.spawn` mit `ring` und `hit` ruft beide selbst auf.
- `FxZone` zeichnet Flächen, die liegen bleiben (Frost, Gift, Glut), und die Marke vor einem Einschlag.
- Reine Leuchteffekte sind Tonwerte in Grau. `fx_tone.gdshader` färbt sie in der Farbe des Gottes.
- `FxSkin.FLYING` ist die Größe von allem, was fliegt, `HOSTILE` die der Feindgeschosse.
- Damit volle Kämpfe lesbar bleiben: Die Explosion füllt nur `BLOOM` ihres Radius und höchstens `BLOOM_MOST`, den wahren Umkreis zeigt ein dünner Ring. Blühen schon `BLOOMS` Stück oder eine direkt daneben, kommt nur der Ring. Alle Lichter aus `Ink.kindle` teilen sich die Helligkeit (`share`).
- Die Bilder sind größer als die Trefferflächen, der Schaden richtet sich weiter nach den Radien in `WildPowers` und `WeaponCombos`.
- Film mit allen Effekten: `tools/capture_effects.tscn -- shots|bodies|calls`.
