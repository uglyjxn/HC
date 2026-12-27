extends Node

var base_memories := 0
var remaining := 480.0
var expired := false
var settled := false
var run_seed := RNG.RUN_SEED
var rows: Array[Array] = []
# Karte des nächsten Gebiets. Sie entsteht, sobald Elias vor dessen Treppe steht.
var deeper: Array[Array] = []
var current: MapGenerator.Stop
var gold := 0
var receipt := ""
var cleared := false
# Der Raum ist geschafft, sein Lohn liegt aber noch da. So lange bleiben die Türen zu.
var waiting := false
var pending_seed := -1
# Gesicherte Nacht, die der nächste Raum fortsetzt.
var resumed: Dictionary = {}
# Kreide auf der Karte: freie Striche und markierte Ziele. Gilt für eine Nacht.
var chalk: Array[PackedVector2Array] = []
var marked: Array[MapGenerator.Stop] = []
const ECHO_MEMORIES := 15
# Folgen von Begegnungen, die über den Raum hinaus wirken.
# Kutsche: Die Türen führen am nächsten Raum vorbei.
var ride := false
# Koffer: Zwei Alben eröffnen den nächsten Kampfraum.
var ambush := false
# Brief: Im nächsten Kampfraum entfällt die erste Welle.
var foresight := false
# Engel: So viele Räume lang schlägt Elias noch schwächer zu, der aktuelle eingeschlossen.
var sorrow := 0
# Severin hat sein Wort gegeben, am Domtor keine Rüstung zu tragen.
var toast := false
# Heinzelmann: verliehene Segen mit Seltenheit, Stufe und Räumen bis zur Rückgabe.
var workshop: Array = []
# Kirchengrimm: "bone" hat ihn satt gemacht, "tail" wütend.
var hound := ""
# Fährmann: Lohn des nächsten Kampfraums.
var ferry := ""
# Der andere Elias kämpft im nächsten Kampfraum mit.
var twin := false
# Seele aus der Tasse: "free" zeigt die richtige Tasse, "keep" gibt Schaden je Gegner. souls zählt mit.
var soul := ""
var souls := 0
# Wer Elias zuletzt getroffen hat (Name der Gegnerdatei).
var slayer := ""
# Läuft gerade der Kampf gegen Severin? Danach steht hier sein letzter Satz der Nacht.
var feud: SeverinFeud
var parting := ""
# Segen dieser Nacht (Dateiname -> Seltenheit) für die Briefe der nächsten.
var finds: Dictionary[String,int] = {}

# Gott aus dem Brunnen: Der nächste Segen kommt von ihm.
var favor := ""
# Die Götter dieser Nacht in ihrer Reihenfolge. Oben sprechen nur die ersten vier, je Gebiet kommt einer dazu.
const CHOIR := 4
var pantheon: Array = []
# Kutsche: Gebiet, in dem die Nacht beginnt, und was die übersprungenen Räume hergeben.
var pending_area := 0
# Die Nacht beginnt im Kreuzgang. Der Hof setzt das, Testszenen springen gleich in den ersten Raum.
var pending_porch := false
var haul: Array[String] = []
# Maximale LP aus den Herzen, an denen die Kutsche vorbeikam.
var spoils := 0
# Elias wählt noch, was ihm die Fahrt gebracht hat. Bis zur ersten Welle ist jede Wahl gesichert.
var aboard := false
# Von Marta: wie oft Elias eine Ware trägt oder was davon noch übrig ist (Market). Gilt für eine Nacht.
var bag: Dictionary[String,int] = {}
# Gott, an den der Brief ging. Er wirkt, solange bag noch "letters" zählt.
var pen := ""
# Marta schuldet Elias etwas: Für den Rest der Nacht kostet alles bei ihr die Hälfte.
var favour := false

const GOLD := 40
# Sold je Kampf, doppelt bei Fluch, Elite und Zwischenboss. Und was ein Herz bringt.
const WAGE := 15
const HEART := 25
# Augments dieser Nacht. Jede Waffenform kennt 18. Bleiben keine drei mehr zur Wahl, führt der Amboss zu einem Segen.
const FORGE_LIMIT := 16
var forged := 0

func begin() -> void:
	run_seed = pending_seed if pending_seed >= 0 else RNG.seeds.randi()
	pending_seed = -1
	RNG.reset(run_seed)
	clear_omens()
	favor = GameState.patron
	gather()
	rows = MapGenerator.generate()
	deeper.clear()
	chalk.clear()
	marked.clear()
	place_echo(rows)
	base_memories = 0
	remaining = hours()
	expired = false
	settled = false
	strike_up(rows)
	current = rows[0][0]
	current.visited = true
	cleared = false
	waiting = false
	gold = GameState.level("pocket")*15
	receipt = ""
	GameState.patron = ""
	if favor:
		# Sonst läge die Münze nach einem Neustart mitten in der Nacht wieder im Brunnen.
		GameState.persist()
	haul.clear()
	spoils = 0
	var goal := pending_area
	pending_area = 0
	while current.area < goal:
		ride_through()
	if pending_porch:
		pending_porch = false
		current.visited = false
		current = MapGenerator.porch(current)
	elif favor:
		current.patron = favor

# Welche Götter in dieser Nacht sprechen. Der aus dem Brunnen ist immer dabei. Rührt keinen Run-Zufall an.
func gather() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([run_seed,"Götter"])
	var open: Array = UiStyle.Seal.NAMES.duplicate()
	pantheon = []
	if favor:
		open.erase(favor)
		pantheon.append(favor)
	while not open.is_empty():
		pantheon.append(open.pop_at(dice.randi_range(0,open.size()-1)))

func gods(area: int) -> Array:
	if pantheon.is_empty():
		gather()
	return pantheon.slice(0,CHOIR+area)

# Die Kutsche fährt einen Weg bis zum Boss ab und nimmt mit, was in den Räumen läge. Erinnerungen und Echo bleiben liegen.
func ride_through() -> void:
	aboard = true
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([run_seed,current.area,"Kutsche"])
	while true:
		current.visited = true
		var offer := "Segen" if current.kind == "treasure" else current.order()
		if favor and offer.begins_with("Segen"):
			offer = "Segen:"+favor
			favor = ""
		if current.champion() and not current.dance:
			offer = current.roster[-1][0]
		if offer:
			haul.append(offer)
		if current.dance:
			haul.append(current.roster[-1][0] if current.champion() else "Augment")
		gold += current.wage()
		match current.lure():
			"Gold": gold += hoard()
			"Herz": spoils += HEART
		if current.exits.is_empty():
			break
		# Der Kutscher nimmt Straßen, in denen etwas zu holen ist.
		var ways := current.exits.filter(func(stop: MapGenerator.Stop) -> bool: return stop.order() != "" or stop.champion() != null)
		if ways.is_empty():
			ways = current.exits
		current = ways[dice.randi_range(0,ways.size()-1)]
	cleared = true
	advance(below())

# Setzt die gesicherte Nacht fort. False, wenn es keine brauchbare gibt.
func resume() -> bool:
	var saved := SaveManager.load_night()
	if saved.is_empty() or not NightSave.restore(saved):
		return false
	resumed = saved
	return true

# Glocke „Unruhige Gräber“: eine kleine Welle mehr in jedem dritten, zweiten oder in jedem Kampf dieser Nacht.
func unrest() -> void:
	var strokes := GameState.rung("restless")
	if strokes == 0 or current.peaceful():
		return
	add("unrest",1)
	if count("unrest") % (4-strokes) != 0:
		return
	var pool: Array = MapGenerator.AREAS[current.area].pool
	current.waves.push_front(PackedInt32Array([1,2]))
	current.roster.push_front(PackedStringArray([pool[0],pool[1]]))

# Glocke „Totentanz“: In jedem vierten, dritten oder zweiten normalen Kampf der Karte wartet am Ende eine Elite.
# In der Altstadt reihum eine mit Namen, unten ein verstärkter Gegner. Rührt keinen Run-Zufall an.
func strike_up(plan: Array[Array]) -> void:
	var strokes := GameState.rung("dance")
	if strokes == 0:
		return
	var fights: Array[MapGenerator.Stop] = []
	for row: Array in plan:
		for stop: MapGenerator.Stop in row:
			if stop.kind == "fight" and stop.depth > 1:
				fights.append(stop)
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([run_seed,plan[0][0].area,"Totentanz"])
	var masks: Array[String] = []
	# Je Block aus vier, drei oder zwei Kämpfen einer. Der Reihe nach verteilt, damit jeder Weg welche hat.
	for first: int in range(0,fights.size(),5-strokes):
		var pick := first+dice.randi_range(0,4-strokes)
		if pick >= fights.size():
			break
		var stop := fights[pick]
		stop.dance = true
		if masks.is_empty():
			for id: String in MapGenerator.AREAS[stop.area].pool:
				if MapGenerator.CHAMPIONS.has(id):
					masks.append(MapGenerator.CHAMPIONS[id])
		if not masks.is_empty():
			stop.roster[-1][0] = masks.pop_at(dice.randi_range(0,masks.size()-1))

# Zeit je Gebiet. Sie läuft nur, wenn „Kurze Nacht“ läutet.
func hours() -> float:
	return 600.0-60.0*maxi(1,GameState.rung("short"))

# Was es zu Beginn der Nacht geschenkt gibt: ab so vielen Schlägen, Auswahl für BuildManager.offer, Aufschrift.
const GIFTS: Array[Array] = [
	[4,"Augment","Augment"],
	[8,"Selten","Segen ab Selten"],
	[12,"","+1 Spezial, +1 Kette"],
	[16,"Episch","Segen ab Episch"],
	[20,"Duo","Freies Duo"],
]

# Legt die Geschenke des Geläuts bereit und nennt die Auswahlen, die Elias dafür bekommt.
func unwrap() -> Array[String]:
	var offers: Array[String] = []
	for gift: Array in GIFTS:
		if GameState.points() < gift[0]:
			break
		if gift[1]:
			offers.append(gift[1])
		else:
			add("fuse",1)
			add("hook",1)
	return offers

# Gebiet, in dem Elias gerade steht, und seine Beschreibung.
func area() -> int:
	return current.area if current else 0

func region() -> Dictionary:
	return MapGenerator.AREAS[area()]

# Wie viele Räume tief Elias in dieser Nacht ist, über alle Gebiete gezählt.
func reached() -> int:
	return MapGenerator.offset(current.area)+maxi(0,current.depth)

# Erster Raum des nächsten Gebiets. Beim ersten Aufruf wird es ausgelost.
func below() -> MapGenerator.Stop:
	if deeper.is_empty():
		deeper = MapGenerator.generate(current.area+1)
		strike_up(deeper)
		place_echo(deeper)
	return deeper[0][0]

# Elias hat in dieser Nacht schon eine Flut erlebt (Hinweis nur beim ersten Mal).
var soaked := false

func final_boss() -> bool:
	return current.kind == "boss" and current.area == MapGenerator.AREAS.size()-1

func clear_omens() -> void:
	soaked = false
	ride = false
	ambush = false
	foresight = false
	sorrow = 0
	toast = false
	workshop = []
	hound = ""
	ferry = ""
	twin = false
	soul = ""
	souls = 0
	slayer = ""
	feud = null
	parting = ""
	favor = ""
	aboard = false
	bag.clear()
	pen = ""
	favour = false
	finds.clear()
	forged = 0

func price(base: int) -> int:
	return ceili(base*Tuning.value("prices")*(0.5 if favour else 1.0))

func purse() -> int:
	return roundi(GOLD*Tuning.value("gold"))

func wage() -> int:
	return roundi(WAGE*Tuning.value("gold"))

# Gold als Hauptlohn eines Raums.
func hoard() -> int:
	return 2*purse()

func count(what: String) -> int:
	return bag.get(what,0)

func add(what: String, amount: int) -> void:
	bag[what] = maxi(0,count(what)+amount)

# Goldzahn: 5 % mehr Schaden je 100 Gold in der Tasche.
func greed() -> float:
	return 1.0+gold*0.0005*count("tooth")

# Kurze Hinweise fürs HUD, solange eine Begegnung nachwirkt.
func omens() -> Array[String]:
	var found: Array[String] = []
	if sorrow > 0:
		found.append("Engelstränen   ·   −20 % Schaden   ·   " + ("nur noch hier" if sorrow == 1 else "noch %d Räume" % mini(sorrow,Encounters.DRINK_ROOMS)))
	if ambush:
		found.append("Zwei Alben warten im nächsten Kampf")
	if foresight:
		found.append("Im nächsten Kampf entfällt Welle 1")
	if ride and blocked():
		found.append("Der Kutscher fährt erst hinter dem %s weiter" % region().mini_title)
	if toast:
		found.append("Severin kommt ohne Rüstung")
	for job: Dictionary in workshop:
		var left := int(job.rooms)-1
		found.append("%s ist beim Heinzelmann   ·   %s" % [load(job.item).title,"noch %d %s" % [left,"Raum" if left == 1 else "Räume"] if left > 0 else "nächster Raum"])
	if hound:
		found.append("Der Kirchengrimm ist satt   ·   halbes Leben" if hound == "bone" else "Der Kirchengrimm ist wütend   ·   doppelter Lohn")
	if ferry:
		found.append("Fährmann   ·   hinter einer der nächsten Türen: "+ferry)
	if twin and (current == null or current.peaceful() or cleared):
		found.append("Der andere Elias hilft im nächsten Kampf")
	if soul == "free":
		found.append("Die Seele kennt die richtige Tasse")
	elif soul == "keep":
		found.append("Flüsternde Tasse   ·   +%d %% Schaden" % souls)
	if favour:
		found.append("Marta   ·   alles zum halben Preis")
	if count("crackers") > 0:
		var fights := count("crackers")
		found.append("Knallfrösche   ·   Knall in %d Kills   ·   noch %s" % [Market.BANG_EVERY-count("pops") % Market.BANG_EVERY,"1 Kampf" if fights == 1 else "%d Kämpfe" % fights])
	if count("letters") > 0:
		found.append("Post von %s   ·   noch %s" % [pen,"1 Tür" if count("letters") == 1 else "%d Türen" % count("letters")])
	if count("tooth") > 0:
		found.append("Goldzahn   ·   +%d %% Schaden" % roundi((greed()-1)*100))
	return found

# Am Zwischenboss kommt auch die Kutsche nicht vorbei.
func blocked() -> bool:
	return current.exits.any(func(stop: MapGenerator.Stop) -> bool: return stop.kind == "mini")

# Räume, in die man von hier aus gehen kann. Die Kutsche überspringt eine Reihe.
func routes() -> Array[MapGenerator.Stop]:
	if current.kind == "boss" and not final_boss():
		return [below()]
	if not ride or blocked():
		return current.exits
	var far: Array[MapGenerator.Stop] = []
	for near: MapGenerator.Stop in current.exits:
		for stop: MapGenerator.Stop in near.exits:
			if stop not in far:
				far.append(stop)
	far.sort_custom(func(a: MapGenerator.Stop, b: MapGenerator.Stop) -> bool: return a.lane < b.lane)
	# Höchstens drei Türen: links, Mitte, rechts.
	while far.size() > 3:
		far.remove_at(1 if far.size() % 2 == 0 else far.size()-2)
	return far

# Was hinter einer der nächsten Türen liegen muss, als [Lohn, Gott]: Ware des Fährmanns, Münze im Brunnen, Brief.
# Liegt es schon in diesem Raum, wartet keine weitere Tür damit.
func wishes() -> Array[Array]:
	var here := current.patron if (not cleared or waiting) and current.order().begins_with("Segen") else ""
	var found: Array[Array] = []
	if ferry:
		found.append([ferry,""])
	if favor and favor != here:
		found.append(["Segen",favor])
	if count("letters") > int(pen == here) and pen != favor:
		found.append(["Segen",pen])
	return found

# Erfüllt die Wünsche an den Türen vor Elias. Ohne normalen Kampf dahinter warten sie auf die nächsten Türen.
func steer(exits: Array[MapGenerator.Stop]) -> void:
	var kept: Array[MapGenerator.Stop] = []
	for wish: Array in wishes():
		var door: MapGenerator.Stop = null
		var ready := exits.filter(func(stop: MapGenerator.Stop) -> bool: return stop.kind in ["fight","elite","curse"] and stop.bonus == wish[0] and wish[1] in ["",stop.patron])
		if not ready.is_empty():
			kept.append(ready[0])
			continue
		for stop: MapGenerator.Stop in exits:
			if stop.kind == "fight" and stop not in kept and (door == null or stop.bonus == wish[0] and door.bonus != wish[0]):
				door = stop
		if door == null:
			continue
		door.bonus = wish[0]
		door.patron = ""
		if door.bonus == "Segen":
			var others := exits.map(func(stop: MapGenerator.Stop) -> String: return stop.patron)
			var open := gods(door.area).filter(func(god: String) -> bool: return god not in others)
			door.patron = wish[1] if wish[1] else open[0]
		kept.append(door)

# Beim Betreten eines Kampfraums lösen sich Koffer und Brief ein.
func settle_omens() -> void:
	unrest()
	if current.kind not in ["fight","elite","curse"]:
		return
	if ferry and current.bonus == ferry:
		ferry = ""
	if foresight and current.waves.size() > 1:
		foresight = false
		current.waves.remove_at(0)
		current.roster.remove_at(0)
	if ambush:
		ambush = false
		current.ambush = true
		current.waves.push_front(PackedInt32Array([1,2]))
		current.roster.push_front(PackedStringArray(["nightmare","nightmare"]))

# Wo Elias zuletzt fiel, wartet sein Echo. Rührt keinen Run-Zufall an.
func place_echo(plan: Array[Array]) -> void:
	var fallen := GameState.echo - MapGenerator.offset(plan[0][0].area)
	if fallen < 0 or fallen > plan.size()-1 or GameState.echo == 0:
		return
	for depth: int in range(clampi(fallen,1,plan.size()-2),0,-1):
		var spots: Array = plan[depth].filter(func(n: MapGenerator.Stop) -> bool: return n.kind in ["fight","elite","curse"])
		if not spots.is_empty():
			spots[run_seed % spots.size()].echo = true
			return

func toggle_mark(stop: MapGenerator.Stop) -> void:
	if stop in marked:
		marked.erase(stop)
	else:
		marked.append(stop)

func advance(destination: MapGenerator.Stop) -> bool:
	if not cleared or waiting or destination not in routes():
		return false
	if ride and not blocked():
		ride = false
		for passed: MapGenerator.Stop in current.exits:
			if destination in passed.exits:
				passed.visited = true
				break
	parting = ""
	if destination.area != current.area:
		# Die Treppe hinab: neue Karte, die Kreide gehört zur alten.
		rows = deeper
		deeper = []
		chalk.clear()
		marked.clear()
		remaining = hours()
		hound = ""
	current = destination
	current.visited = true
	cleared = false
	waiting = false
	Ledger.arrive(current)
	return true

func claim(hero: Hunter) -> void:
	if cleared:
		return
	cleared = true
	if current.kind != "porch":
		base_memories += 5
	receipt = "+%d Gold" % current.wage() if current.wage() > 0 else ""
	if current.echo:
		current.echo = false
		base_memories += ECHO_MEMORIES
		GameState.echo = 0
		receipt += " · Echo +%d Erinnerungen" % ECHO_MEMORIES
		Ledger.work("echo")
	Ledger.clear(current)
	if current.kind in ["fight","elite","curse"]:
		add("crackers",-1)
	var factor := current.factor()
	if current.kind == "mini" and hound == "tail":
		factor *= 2
		receipt += " · doppelt"
	if not current.peaceful():
		twin = false
	gold += wage()*factor if current.wage() > 0 else 0

# Der Hauptlohn, soweit er nicht erst gewählt wird.
func collect(hero: Hunter) -> void:
	waiting = false
	match current.lure():
		"Gold":
			gold += hoard()
		"Herz":
			hero.health.maximum += HEART
			hero.health.current += HEART
		"Segen":
			if current.patron and current.patron == favor:
				favor = ""
			elif current.patron and current.patron == pen:
				add("letters",-1)

func payout() -> int:
	return roundi(base_memories*(1.0+GameState.points()*0.05))

func finish(victory: bool) -> void:
	if settled:
		return
	settled = true
	if not victory and is_instance_valid(feud):
		feud.lost()
	feud = null
	if not victory and slayer:
		GameState.nemesis = slayer
	if not finds.is_empty():
		GameState.past = finds.duplicate()
	if victory:
		base_memories += 25
		GameState.echo = 0
	elif current and reached() > 0:
		GameState.echo = reached()
	GameState.settle(payout(),victory)
	if GameState.loaded:
		SaveManager.drop_night()

func leave() -> void:
	resumed = {}
	current = null
	rows.clear()
	deeper.clear()
	chalk.clear()
	marked.clear()
	gold = 0
	base_memories = 0
	cleared = false
	waiting = false
	expired = false
	receipt = ""
	clear_omens()