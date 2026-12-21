Du arbeitest im Godot-4.8-Projekt „Die dreizehnte Stunde“ in diesem Ordner. Das Spiel ist ein Action-Roguelike, inspiriert von Hades: düstere Gaslicht-Fantasy, eine Domstadt im Februar 1880, eine Nacht in der Zeitschleife, Sagenwesen aus europäischen Volkssagen und vergessene vorchristliche Götter als Patrone. Phase 6 ist fast abgeschlossen. Bisher ist alles Platzhaltergrafik.

**Deine Aufgabe:** Entwirf vier unterschiedliche Grafikstile für das Spiel und zeig sie in einer HTML-Vorschau, damit ich mich für einen entscheiden kann. Du änderst dabei **keine Spieldateien**. Du legst nur den neuen Ordner `art_preview/` an.

## 1. Zuerst das Projekt lesen

Bevor du entwirfst, schau dir an, was es gibt und wie es aktuell gezeichnet wird:

- `README.md` und `DESIGN_NOTIZEN.md` für Theme, Inhalte und Steuerung.
- `scripts/visuals/fighter_visual.gd`: Alle Figuren (Held und Gegner) werden hier per `_draw()` gezeichnet, inklusive Lebensbalken und Statusanzeigen.
- `scripts/main/main.gd`, Zeile mit `canvas_transform`: Die Spielfläche wird vertikal auf 78 % gestaucht, damit sie schräg von oben wirkt. Die Physik läuft auf der unverzerrten Ebene. **Das ist wichtig für den Grafikstil:** Figuren, die einfach mitgestaucht werden, sehen platt aus.
- `scripts/rooms/arena.gd`, `scripts/rooms/old_town.gd` und `scenes/rooms/old_town/`: Boden, Wände und die Raumlayouts der Altstadt (Gasse, Hof, Markt, Domtor, Friedhof, Shop, Rast, Schatz, Event).
- `scripts/traps/gas_lamp.gd`, `scripts/hub/clock_tower.gd` und die UI in `ui/`.
- `data/enemies/`, `data/weapons/` und `data/blessings/` für alle Gegner, Waffen und Patrone.
- `project.godot`: 1280 × 720, Compatibility-Renderer.

Fasse am Anfang deiner Antwort in 5–8 Stichpunkten zusammen, was du gefunden hast und was das für die Grafik bedeutet.

## 2. Die vier Stile

**Stil A – Nah an Hades.** Handgemalter, illustrativer Look: kräftige schwarze Konturen, kantige Formen, satte Farben vor sehr dunklen Hintergründen, starkes Rim-Light, Farbe als Lichtquelle (Feuer, Magie) und eine leicht schräge Draufsicht. Übernimm nur die Stilprinzipien. Keine Figuren, Motive, Symbole oder Designs aus Hades nachbauen.

**Stil B – Hochwertige Pixel Art wie Dead Cells.** Detaillierte Pixel Art mit flüssigen Animationen, dynamischem Licht auf Pixeln, Glow-Effekten, starkem Kontrast zwischen Figur und Hintergrund und atmosphärischem Nebel und Partikeln. Bedenke, dass Dead Cells ein Sidescroller ist: Übertrage den Stil auf unsere schräge Draufsicht. Auch hier nur Stilprinzipien, keine Inhalte aus Dead Cells.

**Stil C – Wie Castlevania: Belmont's Curse (2026).** Gemalt wirkende 2,5D-Optik: 3D-Szenen, die wie flache 2D-Illustration aussehen, schwarze Comic-Konturen auf Vordergrundelementen, mehrere Tiefenebenen mit atmosphärischem Hintergrund, gotische Architektur, viel Farbe trotz düsterem Thema und eine filmische, an Anime angelehnte Bildsprache. Übertrage das auf unsere schräge Draufsicht und zeig, wie die Tiefenebenen dort funktionieren (z. B. Vordergrund-Silhouetten, Hintergrund unter dem Spielfeld). Auch hier nur Stilprinzipien, keine Figuren, Motive oder Designs aus Castlevania.

**Stil D – Dein eigener Vorschlag.** Ein Stil, den du für dieses Spiel am besten findest. Begründe, warum er zu Gaslicht, Zeitschleife und Sagenwesen passt und warum er in der Draufsicht gut lesbar ist. Er soll sich deutlich von A, B und C unterscheiden.

## 3. Was jede Stilvorschau zeigen muss

Für **jeden** der vier Stile:

1. **Eine Spielszene als Mockup** in 1280 × 720, so wie man sie im Spiel sehen würde: ein Altstadtraum mit Kopfsteinpflaster, Mauern, Gaslaterne und Tür mit Belohnungssymbol. Dazu Elias Dorn mit Jägersäbel mitten im Kampf gegen Wiedergänger, ein Irrlicht und einen Grabwächter, ein roter Angriffs-Telegraph, ein Silberkeil im Gegner, ein Segen-Effekt (z. B. Perun-Kettenblitz oder Perchta-Frost) und das HUD (Leben, Dash, Silberkeile, Anrufung, Gold, Erinnerungen).
2. **Figurenblatt:** Elias Dorn, alle sechs Gegner (Wiedergänger, Irrlicht, Grabwächter, Alb, Kirchengrimm, der alte Vampirgraf) und eine kleine Idle- oder Angriffsanimation für den Helden.
3. **Farbpalette** mit Hex-Codes für jedes der vier Biome: Gassen der Altstadt, Friedhof und Katakomben, Gewölbe unter dem Dom, Hinter dem Schleier. Dazu je eine kleine Farbstimmungs-Kachel und die Akzentfarben der sechs Patrone (Wodan, Perun, Morrígan, Perchta, Veles, Brigid).
4. **Ein UI-Beispiel:** eine Segenskarte mit Seltenheit und ein Stück HUD.
5. **Lesbarkeitstest:** dieselbe Kampfszene einmal in Graustufen. Held, Gegner, Telegraphs und Projektile müssen klar unterscheidbar bleiben.
6. **Umsetzung in Godot**, kurz und konkret:
   - Empfohlene Sprite-Größen und Auflösung.
   - Texturfilter und Pixel-Snapping.
   - Wie der Stil mit der 78-%-Stauchung umgeht, z. B. Figuren unverzerrt auf einer eigenen Ebene zeichnen.
   - Licht und Shader, die mit dem Compatibility-Renderer gehen, oder ob ein Wechsel auf Forward+ nötig wäre.
   - Wie viele Animationsframes pro Figur realistisch sind.
   - Wie sich das Ganze sauber an `fighter_visual.gd` anschließen lässt, ohne Spiellogik anzufassen.
7. **Aufwand und Risiko** für ein Ein-Personen-Hobbyprojekt: Wie gut lässt sich der Stil selbst zeichnen oder mit Tools erzeugen? Was ist schwer zu halten, wenn das Spiel wächst?

## 4. Technische Vorgaben für die HTML-Vorschau

- Lege `art_preview/index.html` an, **eine einzige, eigenständige Datei**, die offline im Browser funktioniert. Keine externen Bilder, CDNs oder Webfonts.
- Zeichne alle Grafiken selbst mit SVG und/oder Canvas. Für Stil B zeichne echte Pixel Art (Canvas mit Pixelraster, `image-rendering: pixelated`), nicht nur verpixelte Vektoren.
- Aufbau: oben die vier Stile nebeneinander als kleine Vorschau zum Vergleichen, darunter je ein Abschnitt pro Stil mit allen Punkten aus Abschnitt 3. Mit Tabs oder einer Sprungnavigation zwischen A, B, C und D.
- Animationen dezent mit CSS oder `requestAnimationFrame`: Laternenflackern, Idle-Atmen, ein Säbelhieb, Partikel. Mit einem Schalter zum Pausieren.
- Ein Schalter „Graustufen“ pro Szene für den Lesbarkeitstest.
- Texte auf Deutsch.
- Prüfe die Datei, bevor du fertig bist: Öffne sie, achte auf Konsolenfehler und schau dir alle vier Szenen an. Wenn du Screenshots machen kannst, lege sie zusätzlich unter `art_preview/screenshots/` ab.

## 5. Abschluss

Schreib am Ende deiner Antwort:

- Eine Tabelle, die die vier Stile vergleicht: Stimmung, Lesbarkeit, Aufwand, Skalierbarkeit, Passung zum Theme.
- Deine Empfehlung mit kurzer Begründung.
- Was du als Nächstes machen würdest, wenn ich mich für einen Stil entscheide (z. B. Prototyp mit echten Sprites für Elias und den Wiedergänger).

Ändere nichts außerhalb von `art_preview/`. Wenn du etwas im Projekt nicht verstehst, frag nach, statt zu raten.
