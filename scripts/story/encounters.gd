class_name Encounters
extends RefCounted

# Alle Begegnungen: Texte, Wahlmöglichkeiten und ihre Wirkung.
# Die Reihenfolge ist die event_id im MapGenerator, neue Begegnungen also hinten anhängen.
# Zeilen sind [Sprecher, Text]. "E" ist Elias, alle anderen Kürzel stehen in speakers.
# first läuft beim ersten Treffen, danach der Reihe nach die Fassungen aus again:
# Die Zeitschleife wiederholt die Nacht, aber manche erinnern sich.
const HERO := "E"
const LIST: Array[Dictionary] = [
	{
		"id": "brunnen", "title": "Der Blutpfand", "portrait": "brunnen", "prop": "res://district/well.png", "tint": Color("ff6a70"),
		"speakers": {"B": "Stimme im Brunnen"},
		"first": [
			["B", "Pssst. Hier unten. Nein, tiefer. Noch tiefer. Genau, da, wo es dir unangenehm wird."],
			["E", "Brunnen reden nicht."],
			["B", "Und Tote laufen nicht. Schöner Abend für Prinzipien, was?"],
			["B", "Ein Schluck von dir, ein Geschenk von mir. Ich bin sehr durstig und sehr großzügig."],
		],
		"again": [
			[
				["B", "Du schon wieder! Ich habe deinen Eimer warm gehalten."],
				["E", "Das ist nicht mein Eimer."],
				["B", "Nach dem dritten Mal ist es dein Eimer. So sind die Regeln."],
			],
			[
				["E", "Lass mich raten. Du hast Durst."],
				["B", "Er merkt sich Dinge! Weißt du, wie selten das ist? Der Letzte hat sich nicht einmal den Rand gemerkt."],
			],
			[
				["B", "Ich habe über uns nachgedacht. Du blutest ohnehin die ganze Nacht, überall hin, völlig planlos."],
				["B", "Bei mir hätte das wenigstens System."],
			],
		],
		"after": {
			"blood": [["B", "Mmmh. Eisen, Ruß und ein Hauch schlechtes Gewissen. Ein guter Jahrgang."]],
			"leave": [["B", "Wie du willst. Ich laufe nicht weg. Das ist ja gerade mein Problem."]],
		},
	},
	{
		"id": "muenzerin", "title": "Die blinde Münzerin", "portrait": "muenzerin", "prop": "res://district/event.png", "tint": Color("ffc861"),
		"speakers": {"M": "Die blinde Münzerin"},
		"first": [
			["M", "Halt. Du trägst Silber links, Schulden rechts, und dein Hut ist nicht bezahlt."],
			["E", "Der Hut war ein Geschenk."],
			["M", "Das sagen sie alle, kurz bevor ich recht behalte. Komm, wir wechseln. Lebenszeit gegen Gold, der Kurs ist heute mild."],
		],
		"again": [
			[
				["M", "Diese Schritte kenne ich. Links ein wenig schwerer als gestern."],
				["E", "Es gab kein Gestern."],
				["M", "Mein Kassenbuch sieht das anders, Junge, und mein Kassenbuch irrt sich nie."],
			],
			[
				["M", "Ich habe die Münzen auf den Augen, damit sie keiner stiehlt. Und damit ich die Kunden nicht sehen muss."],
				["E", "Bin ich so schlimm?"],
				["M", "Du klingst jedenfalls so."],
			],
		],
		"after": {
			"bargain": [["M", "Gezählt, gewogen, für lebendig befunden. Den Rest behalte ich als Gebühr."]],
			"gift": [["M", "Das Wechselgeld? Nimm. Wer ehrlich fragt, bekommt es. Wer nicht fragt, bezahlt es."]],
		},
	},
	{
		"id": "kutsche", "title": "Die schwarze Kutsche", "portrait": "kutscher", "prop": "res://assets/hub/carriage.png", "width": 262.0, "tint": Color("ffb45e"),
		"speakers": {"K": "Der Kutscher"},
		"first": [
			["K", "Guten Abend, der Herr. Einmal Dom und zurück? Das Zurück ist leider seit Februar außer Betrieb."],
			["E", "Du hast kein Gesicht."],
			["K", "Und Sie haben Blut am Kragen. Sehen Sie, wir übersehen beide etwas, das nennt man Umgangsformen."],
			["K", "Steigen Sie ein. Die Polster sind frisch, die Pferde sind es nicht."],
			["E", "Welche Pferde?"],
			["K", "Eben."],
		],
		"again": [
			[
				["K", "Der Herr von gestern! Oder von morgen. Der Fahrplan ist da ein wenig ungenau."],
				["E", "Du erinnerst dich an mich?"],
				["K", "An jeden Fahrgast. Vor allem an die, die aussteigen, ohne zu zahlen."],
			],
			[
				["K", "Man lobt meine Pünktlichkeit. Es ist aber auch nicht schwer. Es ist ja immer zwei Uhr."],
				["E", "Und wohin fährst du, wenn niemand einsteigt?"],
				["K", "Im Kreis. Ganz wie Sie, wenn ich das bemerken darf."],
			],
		],
		"after": {
			"ride": [["K", "Sehr wohl. Bitte nicht aus dem Fenster lehnen. Es lehnt sonst jemand zurück."]],
			"trunk": [
				["K", "Ach, der Koffer. Zwei Herrschaften haben ihn hier vergessen. Sie werden Sie darauf ansprechen."],
				["E", "Wann?"],
				["K", "Beim nächsten Handgemenge, nehme ich an."],
			],
			"leave": [["K", "Er grüßt! Das macht heute sonst niemand mehr. Gute Nacht, der Herr, und viel Erfolg beim Sterben."]],
		},
	},
	{
		"id": "engel", "title": "Der weinende Engel", "portrait": "engel", "prop": "res://assets/hub/fountain.png", "width": 226.0, "tint": Color("7fe9e4"),
		"speakers": {"W": "Der weinende Engel"},
		"first": [
			["W", "Beachte mich nicht. Ich weine nur. Ich mache das seit 1614 und bin inzwischen recht gut."],
			["E", "Das Wasser ist warm. Im Februar."],
			["W", "Frisch geweint. Es schließt jede Wunde, aber es macht schwermütig. Man haut danach nicht mehr so gern zu."],
			["W", "Eine Münze heitert mich übrigens auf. Kurz. Dann denke ich an die Münze und wie allein sie da unten liegt."],
		],
		"again": [
			[
				["W", "Du lebst! Oh. Oh nein, jetzt weine ich vor Freude. Das ist so viel anstrengender."],
				["E", "Soll ich später wiederkommen?"],
				["W", "Es gibt kein Später. Das ist ja das Traurige."],
			],
			[
				["W", "Vorhin saß eine Taube auf mir. Sie ist weitergeflogen."],
				["E", "Tauben tun das."],
				["W", "Ja. Alle tun das."],
			],
		],
		"after": {
			"drink": [["E", "Schmeckt nach Salz. Und nach Montag."], ["W", "Danke. Das hat noch nie jemand so schön gesagt."]],
			"coin": [["W", "Für mich? Ach, du. Warte, ich weine dir etwas Schönes hinein."]],
			"leave": [["W", "Er hat nichts angefasst. So rücksichtsvoll. Ich brauche einen Moment."]],
		},
	},
	{
		"id": "briefe", "title": "Briefe an niemanden", "portrait": "briefe", "prop": "res://district/books.png", "tint": Color("ffcf8a"),
		"speakers": {"N": "Drei Briefe"},
		"first": [
			["N", "Drei Umschläge liegen auf dem Pult. Der Lack ist noch weich."],
			["E", "Das ist meine Handschrift."],
			["N", "Auf jedem steht: „An mich, falls ich wieder so dumm bin.“"],
			["E", "Und mein Ton ist es auch."],
			["N", "Die Kerze reicht für genau einen Brief."],
		],
		"again": [
			[
				["N", "Wieder drei Briefe. Auf dem obersten klebt ein Zettel: „Diesmal mit Interpunktion.“"],
				["E", "Ich bin nachts offenbar sehr streng mit mir."],
			],
			[
				["N", "Der Tisch, die Kerze, die Umschläge. Neben dem Tintenfass liegt ein halb gegessener Apfel."],
				["E", "Winterapfel. Ich mag keine Winteräpfel."],
				["N", "Auf der Rückseite des Umschlags steht: „Doch.“"],
			],
		],
		"after": {
			"trust": [["N", "„Vertrau ihr. Du hast es schon einmal getan, und es war das einzig Kluge an dieser Nacht.“"]],
			"path": [["N", "„Merk dir den Weg. Sie warten hinter dem zweiten Bogen. Geh außen herum, und tu überrascht.“"]],
			"forget": [["N", "„Vergiss mich.“ Mehr steht da nicht."], ["E", "Das merke ich mir."]],
		},
	},
	{
		"id": "gericht", "title": "Das Gericht der Gebeine", "portrait": "schaedel", "prop": "res://district/ossuary.png", "tint": Color("7df0bd"),
		"speakers": {"V": "Der Vorsitzende", "L": "Der linke Beisitzer", "R": "Der rechte Beisitzer"},
		"first": [
			["V", "Ruhe im Saal! Verhandelt wird die Sache Elias Dorn gegen den guten Geschmack."],
			["E", "Ich bin nur auf der Durchreise."],
			["L", "Schuldig."],
			["R", "Einspruch! Er hat doch noch gar nichts getan."],
			["L", "Eben. Schuldig der Trägheit."],
			["V", "Das Gericht ist gnädig. Der Angeklagte darf sich von etwas trennen und wird dafür entschädigt."],
		],
		"again": [
			[
				["V", "Die Sache Dorn, zum wievielten Mal?"],
				["R", "Ich habe keine Finger zum Zählen, Herr Vorsitzender."],
				["L", "Schuldig."],
				["E", "Euch auch einen guten Abend."],
			],
			[
				["R", "Er hat sich gebessert! Seht, wie gerade er steht."],
				["L", "Das ist Angst."],
				["V", "Das Gericht nimmt beides zu Protokoll."],
			],
		],
		"after": {
			"blessing": [["V", "Das Gericht sichtet die Beweisstücke. Welches davon gibt der Angeklagte her?"]],
			"relic": [["V", "Fundsachen! Das Gericht liebt Fundsachen. Welche bleibt hier?"]],
			"give_blessing": [["R", "Eingezogen!"], ["V", "Und ersetzt. Ein anderer Gott hat sich bereits beschwert, dass er nie gefragt wird."]],
			"give_relic": [["L", "Hübsch. Kommt in mein Fach."], ["V", "Der Angeklagte wird um eine Last leichter und schlägt fortan härter zu. So lautet das Urteil."]],
			"leave": [["V", "Berufung! Das Gericht zieht sich zur Beratung zurück."], ["R", "Wir können uns nicht zurückziehen, Herr Vorsitzender."], ["V", "Dann beraten wir eben hier. Wie seit 1614."]],
		},
	},
	{
		"id": "severin", "title": "Severins Einladung", "portrait": "severin", "prop": "res://district/feast.png", "tint": Color("ff6d86"), "from": 4,
		"speakers": {"S": "Graf Severin von Rabenau"},
		"first": [
			["S", "Herr Dorn. Setzen Sie sich, der Braten wird kalt. Er war es allerdings schon, als ich ihn bestellte."],
			["E", "Du bist der Graf."],
			["S", "Und Sie sind der Mann, der mir seit Wochen die Fenster einwirft. Nach Ihrer Rechnung heute zum ersten Mal, ich weiß."],
			["S", "Ein Glas unter Feinden? Es bindet uns beide. Oder wir überspringen den Anstand, dann aber bitte rasch. Ich habe um drei einen Termin."],
		],
		"again": [
			[
				["S", "Derselbe Tisch, derselbe Wein, derselbe Gast. Man könnte es Tradition nennen."],
				["E", "Oder einen Fluch."],
				["S", "Das ist bei alten Familien dasselbe."],
			],
			[
				["S", "Sie sehen müde aus. Schlafen Sie genug zwischen den Toden?"],
				["E", "Du könntest die Uhr einfach weiterlaufen lassen."],
				["S", "Und die beste Gesellschaft verlieren, die ich seit hundert Jahren hatte? Setzen Sie sich."],
			],
		],
		"after": {
			"toast": [["S", "Auf die Gesundheit. Ihre lässt nach, wie ich sehe."], ["S", "Mein Wort darauf: Am Domtor empfange ich Sie ohne Rüstung. Unter Tischgenossen gehört sich das."]],
			"decline": [["S", "Schade. Hier, für Ihre Umstände. Ich lasse mir nicht nachsagen, ein Gast ginge bei mir leer aus."]],
			"attack": [["E", "Ich esse nicht mit Leuten, die ich noch umbringen muss."], ["S", "Endlich! Eine halbe Minute, Herr Dorn. Beeindrucken Sie mich."]],
		},
	},
]
# Zeilen am unteren Bildrand während und nach dem Duell mit Severin.
const DUEL_WON := "Severin: „Touché. Behalten Sie das Andenken, ich habe noch mehr davon.“"
const DUEL_LOST := "Severin: „Die Zeit ist um. Nett war es trotzdem. Bis drei Uhr, Herr Dorn.“"

const DRINK_ROOMS := 3
const DRINK_FACTOR := 0.8
const COIN_PRICE := 30
const TOAST_HP := 25

static func at(event_id: int) -> Dictionary:
	return LIST[clampi(event_id,0,LIST.size()-1)]

static func by_id(id: String) -> Dictionary:
	for entry: Dictionary in LIST:
		if entry.id == id:
			return entry
	return {}

static func portrait(file: String) -> Texture2D:
	return load("res://assets/portraits/%s.png" % file)

# Zählt das Treffen und liefert die passende Fassung des Gesprächs.
static func greet(entry: Dictionary) -> Array:
	var met: int = GameState.met.get(entry.id,0)
	GameState.met[entry.id] = met+1
	# Nach einem Kampf am Domtor kommt Severin zuerst darauf zu sprechen.
	if entry.id == "severin":
		var news := SeverinFeud.table_talk()
		if not news.is_empty():
			return news
	return entry.first if met == 0 else entry.again[(met-1) % entry.again.size()]

static func choice(id: String, title: String, note: String, enabled := true, reason := "") -> Dictionary:
	return {"id": id, "title": title, "note": note if enabled else reason, "enabled": enabled}

static func choices(entry: Dictionary, town: OldTown) -> Array[Dictionary]:
	var hp := town.hero.health
	match entry.id:
		"brunnen":
			return [
				choice("blood","Bluten","−20 LP, dafür wählst du einen Segen",hp.current > 20,"Dafür fehlt dir das Blut"),
				choice("leave","Den Brunnen umgehen","Nichts geschieht")]
		"muenzerin":
			return [
				choice("bargain","Lebenszeit eintauschen","−10 maximale LP, +100 Gold",hp.maximum > 10,"So viel Zeit hast du nicht"),
				choice("gift","Nach dem Wechselgeld fragen","+15 Gold")]
		"kutsche":
			return [
				choice("ride","Einsteigen","Die Kutsche fährt am nächsten Raum vorbei, samt Belohnung. +%d LP" % ride_heal(town)),
				choice("trunk","Den Koffer öffnen","+80 Gold, aber zwei Alben eröffnen den nächsten Kampf"),
				choice("leave","Freundlich grüßen","Zu Fuß weiter")]
		"engel":
			return [
				choice("drink","Trinken","Volle Heilung, aber −20 %% Schaden in den nächsten %d Räumen" % DRINK_ROOMS),
				choice("coin","%d Gold hineinwerfen" % COIN_PRICE,"Ein zufälliger Segen steigt um eine Seltenheit",
					RunManager.gold >= COIN_PRICE and not upgradable(town.build).is_empty(),
					"Dir fehlt das Gold" if RunManager.gold < COIN_PRICE else "Kein Segen, der noch steigen kann"),
				choice("leave","Nichts anfassen","Zu Fuß weiter")]
		"briefe":
			return [
				choice("trust","„Vertrau ihr.“","Wähle einen Segen aus deiner letzten Nacht",not remembered(town.build).is_empty(),"Es gibt keine letzte Nacht, die dir hier hilft"),
				choice("path","„Merk dir den Weg.“","Im nächsten Kampfraum entfällt die erste Welle"),
				choice("forget","„Vergiss mich.“","+25 Erinnerungen")]
		"gericht":
			return [
				choice("blessing","Einen Segen abgeben","Du wählst dafür einen von einem anderen Gott, eine Seltenheit höher",not evidence(town.build,false).is_empty(),"Du trägst keinen Segen"),
				choice("relic","Ein Relikt abgeben","+25 % Schaden",not evidence(town.build,true).is_empty(),"Du trägst kein Relikt"),
				choice("leave","Berufung einlegen","Das Gericht berät. Es wird dauern")]
		"severin":
			return [
				choice("toast","Mit ihm trinken","−%d maximale LP, am Domtor trägt er keine Rüstung" % TOAST_HP,hp.maximum > TOAST_HP,"Das würdest du nicht überleben"),
				choice("decline","Ablehnen","+40 Gold für die Umstände"),
				choice("attack","Angreifen","Nimm ihm in %d s %d LP ab, dann lässt er ein Relikt fallen" % [roundi(OldTown.DUEL_TIME),OldTown.DUEL_LIFE])]
	return []

# Führt eine Wahl aus. Rückgabe:
# offer: Auswahl nach dem Gespräch, duel: Severin greift an, ask: Rückfrage mit neuen Möglichkeiten,
# say: Schlüssel in after, falls er von der Wahl abweicht.
static func resolve(id: String, town: OldTown) -> Dictionary:
	var hp := town.hero.health
	var build := town.build
	if id.begins_with("give:"):
		var given := build.active[int(id.get_slice(":",1))]
		build.active.erase(given)
		build.rebuild()
		if given.item.slot == "Relikt":
			town.hero.stats.power += 0.25
			return {"say": "give_relic"}
		build.prepared = replacements(build,given)
		return {"say": "give_blessing", "offer": "Bereit"}
	match id:
		"blood":
			hp.current -= 20
			return {"offer": "Segen"}
		"bargain":
			hp.maximum -= 10
			hp.current = mini(hp.current,hp.maximum)
			RunManager.gold += 100
		"gift": RunManager.gold += 15
		"ride":
			hp.current = mini(hp.maximum,hp.current+ride_heal(town))
			RunManager.ride = true
			town.place_doors()
		"trunk":
			RunManager.gold += 80
			RunManager.ambush = true
		"drink":
			hp.current = hp.maximum
			# Der Raum mit dem Engel zählt nicht mit.
			RunManager.sorrow = DRINK_ROOMS+1
			town.hero.stats.burden = DRINK_FACTOR
		"coin":
			RunManager.gold -= COIN_PRICE
			var pool := upgradable(build)
			var lucky := pool[RNG.builds.randi_range(0,pool.size()-1)]
			lucky.tier += 1
			build.rebuild()
			town.remark.emit("%s ist jetzt %s." % [lucky.item.title,BuildManager.TIERS[lucky.tier]])
		"trust":
			build.prepared = remembered(build)
			return {"offer": "Bereit"}
		"path": RunManager.foresight = true
		"forget": RunManager.base_memories += 25
		"blessing","relic":
			var asked: Array[Dictionary] = []
			for entry: BuildManager.Entry in evidence(build,id == "relic"):
				asked.append(choice("give:%d" % build.active.find(entry),entry.item.title,entry.label()+"   ·   "+entry.info()))
			return {"ask": asked}
		"toast":
			hp.maximum -= TOAST_HP
			hp.current = mini(hp.current,hp.maximum)
			RunManager.toast = true
		"decline": RunManager.gold += 40
		"attack": return {"duel": true}
	return {}

static func ride_heal(town: OldTown) -> int:
	var hp := town.hero.health
	return mini(hp.maximum-hp.current,ceili(hp.maximum*0.3*town.build.multiplier("mending")))

static func upgradable(build: BuildManager) -> Array[BuildManager.Entry]:
	return build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == "Segen" and e.tier < BuildManager.TIERS.size()-1)

# Bis zu drei Funde, die das Gericht sehen will. Aufgebrauchte Relikte nimmt es nicht.
static func evidence(build: BuildManager, relics: bool) -> Array[BuildManager.Entry]:
	var found := build.active.filter(func(e: BuildManager.Entry) -> bool: return BuildManager.shelf(e.item) == ("Relikt" if relics else "Segen") and not e.spent)
	return draw(found)

# Zieht bis zu drei Einträge. Fragt die Oberfläche mehrmals, bleibt der Zufall pro Raum gleich.
static func draw(pool: Array[BuildManager.Entry]) -> Array[BuildManager.Entry]:
	var dice := RandomNumberGenerator.new()
	dice.seed = RunManager.run_seed+RunManager.current.depth*31+RunManager.current.lane
	var picked: Array[BuildManager.Entry] = []
	while picked.size() < 3 and not pool.is_empty():
		picked.append(pool.pop_at(dice.randi_range(0,pool.size()-1)))
	return picked

# Segen der letzten Nacht, die jetzt passen, in ihrer damaligen Seltenheit.
static func remembered(build: BuildManager) -> Array[BuildManager.Entry]:
	var pool: Array[BuildManager.Entry] = []
	for item: BuildItem in build.catalog:
		var file := item.resource_path.get_file().get_basename()
		if GameState.past.has(file) and BuildManager.shelf(item) == "Segen" and not build.owned(item) and build.eligible(item) and build.useful(item):
			pool.append(build.make_entry(item,GameState.past[file]))
	return draw(pool)

static func replacements(build: BuildManager, given: BuildManager.Entry) -> Array[BuildManager.Entry]:
	var gods := given.item.patron.split(" + ")
	var pool: Array[BuildManager.Entry] = []
	for item: BuildItem in build.catalog:
		if item.slot in ["Relikt","Augment","Duo"] or item == given.item or item.patron in gods or build.owned(item) or not build.eligible(item) or not build.useful(item):
			continue
		pool.append(build.make_entry(item,mini(given.tier+1,BuildManager.TIERS.size()-1)))
	return draw(pool)
