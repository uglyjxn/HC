class_name BuildManager
extends Node

signal changed
signal offer_ready

# True, während der letzte Gegner eines Raums fällt. Die Auswahl wartet dann, bis der Schlag gewirkt hat.
var savor := false

const TIERS := ["Gewöhnlich","Selten","Episch","Legendär"]
# Wirkung je Seltenheit. Die Karte nennt genau diese Prozente.
const SCALE := [1.0,1.4,1.9,2.6]
# Duos haben keine Seltenheit, sie wirken immer gleich stark.
const DUO_SCALE := 1.5
# So viel stärker wird eine Trophäe mit jedem weiteren Sieg über dieselbe Elite, ohne Grenze.
const TROPHY_STEP := 0.5
# Kleine Werte, bei denen die Stelle hinter dem Komma zählt.
const FINE: Array[String] = ["ledger","reforge","insatiable","conductor","year_rings","fatten"]
# Diese Werte würden mit voller Seltenheit das Spiel sprengen. So viel vom Aufschlag kommt an.
const SOFT: Dictionary[String,float] = {
	"execute":0.35, "gallows":0.5, "drum":0.5, "slipstream":0.6, "ice_lane":0.4, "gallop":0.6, "fate_bond":0.5,
	"armor_break":0.6, "slow_time":0.4, "sisters":0.7, "bear":0.6, "hairbreadth":0.4, "encase":0.4, "undead":0.6, "special_push":0.5
}
# Chancen auf Gewöhnlich, Selten, Episch und Legendär je Gebiet, in Prozent. Je tiefer, desto besser.
const ODDS: Array[Array] = [[60,28,10,2],[45,33,17,5],[30,36,24,10]]
# Was ein legendärer Segen zusätzlich schenkt: [Wert, Menge, Text].
const GIFTS: Dictionary[String,Array] = {
	"Wodan":["speed",8.0,"+8 % Lauftempo"],
	"Perun":["direct",10.0,"+10 % Schaden mit jedem direkten Treffer"],
	"Morrígan":["execute",5.0,"Direkte Treffer töten unter 5 % Leben"],
	"Perchta":["dash",1.0,"+1 Dash"],
	"Veles":["hp",25.0,"+25 maximale LP"],
	"Brigid":["kindle",4.0,"Jeder dritte Kill heilt 4 LP"],
}
# Was ein Stapel eines Status bewirkt: Grundwert und Text.
const STACK: Dictionary[String,Array] = {
	"burn":[6.0,"%s Schaden/s je Stapel"], "poison":[4.0,"%s Schaden/s je Stapel"],
	"frost":[12.0,"%s %% langsamer je Stapel"], "weak":[15.0,"%s %% weniger Schaden je Stapel"],
	"vulnerable":[15.0,"%s %% mehr erlittener Schaden je Stapel"], "rage":[10.0,"%s %% mehr Angriffstempo je Stapel"]
}
const SLOT_NAMES := {"Attack":"Angriff","Special":"Spezial","Cast":"Silberkette","Dash":"Dash","Ultimate":"Anrufung"}
# Welche Operation welchen Status setzt. Die Seltenheit verstärkt den Status, nicht seine Dauer.
const STATUS_OPS: Dictionary[String,String] = {
	"rage":"rage", "frost":"frost", "poison":"poison", "vulnerable":"vulnerable", "burn":"burn",
	"weak":"weak", "weaken":"weak", "field_frost":"frost", "field_poison":"poison", "field_burn":"burn",
	"poison_area":"poison", "spread_poison":"poison", "frost_burst":"frost",
	"thread":"frost", "shed":"poison", "lament":"weak", "finale_burn":"burn", "candle":"burn",
	"sparks":"burn", "burn_area":"burn"
}
# Operationen, die ohne passende Quelle nichts bewirken. Duos regeln das über requires.
const NEEDS: Dictionary[String,String] = {
	"weak_power":"weak", "lament":"weak", "extend":"rage", "freeze":"frost",
	"poison_cap":"poison", "conductor":"lightning", "armor_break":"lightning"
}
const LIGHTNING_OPS: Array[String] = ["chain","bolt","storm","bolt_area","bolt_delayed","field_orb","front","field_axes","blink","rumble","live_links","sky_ride","sky_hammer","field_rings","sparks_out","anchor","discharge","clap","wrath"]
# Setzen einen Status nur weiter oder höchstens einmal pro Raum, zählen also nicht als Quelle.
const WEAK_SOURCES: Array[String] = ["lament","spread_poison","shed"]
# So viele Karten einer Auswahl dürfen sich um Statuseffekte drehen.
const MAX_STATUS_CARDS := 1
# Bei diesen Operationen skaliert die Seltenheit die Dauer.
const TIMED: Array[String] = ["extend","slow_time","undead","graveyard","hairbreadth","encase"]
# Duos, die ohne Statuseffekte auskommen.
const DIRECT_DUOS: Array[String] = ["thunder_ride","twins","meteors","bowling","fate_bond","sky_ride"]
class Entry:
	var item: BuildItem
	var tier := 0
	var level := 1

	func factor() -> float:
		if item.slot == "Trophäe":
			return 1.0+(level-1)*TROPHY_STEP
		return (DUO_SCALE if item.slot == "Duo" else SCALE[tier]) * (1.0 + (level-1)*0.25)

	# Stärke einer einzelnen Operation, manche wachsen langsamer.
	func power(operation: String) -> float:
		return 1.0+(factor()-1.0)*SOFT.get(operation,1.0)

	# before: bisherige Fassung desselben Segens, dann steht der alte Wert neben dem neuen.
	func info(before: Entry = null) -> String:
		var text := item.description
		if item.slot == "Augment":
			return numbers(text)
		for key: String in ["{a}","{b}","{d}","{s}"]:
			var now := value(key)
			var old := before.value(key) if before else now
			if now != old:
				now = old+" → "+now
			if key == "{s}" and stack():
				now = stack()[1] % now
			text = text.replace(key,now)
		return text+(" Ab 25 % rufbar, voll am stärksten." if item.slot == "Ultimate" else "")

	# In Augment-Texten steht der Grundwert in Klammern: „{40} Schaden“ zeigt den Wert dieser Seltenheit.
	func numbers(text: String) -> String:
		for found: RegExMatch in RegEx.create_from_string("\\{([\\d,]+)\\}").search_all(text):
			text = text.replace(found.get_string(),amount_text(found.get_string(1).replace(",",".").to_float()*factor(),"," in found.get_string(1) or found.get_string(1).length() == 1))
		# „{+1}“ sind ganze Stücke wie Ladungen oder Schüsse.
		for found: RegExMatch in RegEx.create_from_string("\\{\\+(\\d+)\\}").search_all(text):
			text = text.replace(found.get_string(),str(roundi(found.get_string(1).to_float()*factor())))
		return text

	func value(key: String) -> String:
		var first := item.effects[0]
		var second := item.effects.back() as EffectRule
		var seconds := first.duration * (power(first.operation) if first.operation in TIMED else 1.0)
		match key:
			"{a}": return amount_text(first.amount*power(first.operation),first.operation in FINE)
			"{b}": return str(roundi(second.amount*power(second.operation)))
			"{d}": return seconds_text(seconds)
		return str(roundi(stack()[0]*factor())) if stack() else ""

	# Der Status, den dieser Segen gibt, aus STACK.
	func stack() -> Array:
		for rule: EffectRule in item.effects:
			if STATUS_OPS.has(rule.operation):
				return STACK[STATUS_OPS[rule.operation]]
		return []

	# Geschenk des Gottes, nur auf legendären Segen.
	func gift() -> String:
		return GIFTS[item.patron][2] if tier == 3 and GIFTS.has(item.patron) else ""

	# Von wem der Fund stammt: ein Gott, die Waffe oder niemand.
	func origin() -> String:
		if item.slot == "Augment":
			return GameState.weapon_named(item.weapon).title
		return "Trophäe" if item.slot == "Trophäe" else item.patron

	static func amount_text(amount: float, fine: bool) -> String:
		return seconds_text(amount) if fine else str(roundi(amount))

	static func seconds_text(seconds: float) -> String:
		if absf(seconds - roundf(seconds)) < 0.05:
			return str(roundi(seconds))
		return String.num(snappedf(seconds,0.1),1).replace(".",",")

	func label() -> String:
		if item.slot == "Augment":
			return "%s · %s%s" % [GameState.form_name(item.weapon,item.form),TIERS[tier]," · doppelt" if level > 1 else ""]
		if item.slot in ["Duo","Trophäe"]:
			return "%s · Stufe %d" % [item.slot,level]
		return "%s · %s · Stufe %d" % [SLOT_NAMES.get(item.slot,item.slot), TIERS[tier], level]

var catalog: Array[BuildItem] = []
var active: Array[Entry] = []
var choices: Array[Entry] = []
var hero: Hunter
var town: OldTown
var executor: EffectExecutor
var powers := WildPowers.new()
var combos := WeaponCombos.new()
var divine := DivinePowers.new()
var trophies := TrophyPowers.new()
var charge := 0.0
# Was „ohne Grenze“ wächst und die ganze Nacht bleibt: Name -> bisher gesammelte Prozente.
var hoard: Dictionary[String,float] = {}
var kills := 0
var hits := 0
# Combo-Stufe des laufenden Treffers, 2 ist der Schlusshieb.
var combo_step := -1
var queue: Array[String] = []
# Vorbereitete Auswahl einer Begegnung, abgerufen mit offer("Bereit").
var prepared: Array[Entry] = []
# Was gerade zur Wahl steht: [Art, nur dieser Gott, Mindestseltenheit].
# Der Würfelbecher zieht damit neu. Leer bei vorbereiteten Karten.
var asked: Array = []
var stats: Dictionary[String,float] = {}
var potencies: Dictionary[String,float] = {}

func setup(room: OldTown) -> void:
	town = room
	hero = room.hero
	hero.build = self
	for folder: String in ["res://data/blessings/", "res://data/augments/", "res://data/trophies/"]:
		var files := ResourceLoader.list_directory(folder)
		files.sort()
		for file: String in files:
			if file.ends_with(".tres"):
				catalog.append(load(folder+file) as BuildItem)
	executor = EffectExecutor.new()
	add_child(executor)
	executor.build = self
	executor.powers = powers
	add_child(powers)
	powers.setup(self)
	add_child(divine)
	divine.setup(self)
	add_child(trophies)
	trophies.setup(self)
	add_child(combos)
	combos.setup(self)

func owned(item: BuildItem) -> Entry:
	for entry: Entry in active:
		if entry.item == item:
			return entry
	return null

func conflict(item: BuildItem) -> Entry:
	if item.slot in ["Passiv","Duo","Augment","Trophäe"]:
		return null
	for entry: Entry in active:
		if entry.item.slot == item.slot and entry.item != item:
			return entry
	return null

func eligible(item: BuildItem) -> bool:
	for requirement: String in item.requires:
		var options := requirement.split("|")
		var found := false
		for entry: Entry in active:
			if entry.item.title in options or entry.item.patron in options:
				found = true
		if not found:
			return false
	# Augments gibt es nur einmal und nur für die getragene Waffe und Form.
	return item.slot != "Augment" or (not owned(item) and item.fits(hero.attack.weapon))

# Kann der aktuelle Build diesen Status (oder Blitze) zuverlässig auslösen?
func applies(kind: String) -> bool:
	for entry: Entry in active:
		# Ein Duo ohne seine Partner liefert nichts mehr.
		if entry.item.slot == "Duo" and not eligible(entry.item):
			continue
		for rule: EffectRule in entry.item.effects:
			if kind == "lightning" and rule.operation in LIGHTNING_OPS:
				return true
			if STATUS_OPS.get(rule.operation,"") == kind and rule.operation not in WEAK_SOURCES:
				return true
	return false

# Nur anbieten, was mit dem aktuellen Build auch etwas bewirkt.
func useful(item: BuildItem) -> bool:
	for rule: EffectRule in item.effects:
		if NEEDS.has(rule.operation) and not applies(NEEDS[rule.operation]):
			return false
	return true

# Setzt oder verändert der Fund einen Statuseffekt? Das tun fast alle Duos.
func about_status(item: BuildItem) -> bool:
	if item.slot == "Duo":
		return item.effects[0].operation not in DIRECT_DUOS
	for rule: EffectRule in item.effects:
		if STATUS_OPS.has(rule.operation) or NEEDS.has(rule.operation):
			return true
	return false

func make_entry(item: BuildItem, tier := 0) -> Entry:
	var entry := Entry.new()
	entry.item = item
	entry.tier = 0 if item.slot == "Duo" else tier
	var old := owned(item)
	if old:
		# Eine Verbesserung hebt immer die Stufe und nie die Seltenheit herab.
		entry.level = old.level+1
		entry.tier = maxi(entry.tier,old.tier)
	return entry

# Getragene Augments, mit denen dieses eine Combo ergibt.
func partners(item: BuildItem) -> Array[BuildItem]:
	var found: Array[BuildItem] = []
	for entry: Entry in active:
		if entry.item != item and entry.item.slot == "Augment" and (key(entry.item) in item.partners or key(item) in entry.item.partners):
			found.append(entry.item)
	return found

static func key(item: BuildItem) -> String:
	return item.resource_path.get_file().get_basename()

func roll_tier() -> int:
	var odds: Array = ODDS[RunManager.area()]
	var roll := RNG.builds.randi_range(1,100)+3*GameState.level("lore")+int(Tuning.value("luck"))
	var tier := 0
	while tier < 3 and roll > odds[tier]:
		roll -= odds[tier]
		tier += 1
	return tier

# Welcher Art von Auswahl ein Fund angehört.
static func shelf(item: BuildItem) -> String:
	return item.slot if item.slot in ["Augment","Trophäe"] else "Segen"

# Gibt es noch genug Augments für eine Auswahl?
func can_forge() -> bool:
	return catalog.filter(func(item: BuildItem) -> bool: return item.slot == "Augment" and eligible(item)).size() >= 3

# Segen, die Elias trägt und noch eine Stufe steigen lassen kann.
func improvable() -> Array[BuildItem]:
	return catalog.filter(func(item: BuildItem) -> bool: return shelf(item) == "Segen" and owned(item) != null and eligible(item))

# patron: alle Karten von diesem Gott, geht auch als „Segen:Perun“. least: mindestens diese Seltenheit.
func offer(kind: String, patron := "", least := 0) -> void:
	if ":" in kind:
		patron = kind.get_slice(":",1)
		kind = kind.get_slice(":",0)
	if kind == "Bereit":
		if prepared.is_empty():
			offer("Segen")
			return
		choices.assign(prepared)
		asked = []
		prepared.clear()
		offer_ready.emit()
		return
	if kind == "Augment" and not can_forge() or kind == "Stufe" and improvable().is_empty():
		offer("Segen")
		return
	if kind == "Duo":
		offer_duos(true)
		return
	# Zwischenbosse lassen einen Segen ab Selten zurück, das Geläut schenkt auch einen ab Episch.
	if kind in ["Selten","Episch"]:
		least = maxi(least,TIERS.find(kind))
		kind = "Segen"
	# Die Münze im Brunnen lenkt die erste Segensauswahl der Nacht.
	var god := patron
	if kind == "Segen" and not god:
		god = RunManager.favor
		RunManager.favor = ""
	asked = [kind,god,least]
	draw()

# Neue Karten für dieselbe Auswahl, ohne die abgelegten. Kostet einen Wurf aus dem Becher.
func reroll() -> void:
	if not can_reroll():
		return
	RunManager.add("dice",-1)
	draw(choices.map(func(entry: Entry) -> BuildItem: return entry.item))
	town.checkpoint()

func can_reroll() -> bool:
	return RunManager.count("dice") > 0 and not asked.is_empty() and not choices.is_empty() and (asked[0] != "Stufe" or improvable().size() > choices.size())

func draw(skip := []) -> void:
	var kind: String = asked[0]
	var god: String = asked[1]
	if kind == "Stufe":
		draw_steps(skip)
		return
	var pool: Array[BuildItem] = []
	var priority: Array[BuildItem] = []
	for item: BuildItem in catalog:
		if shelf(item) != ("Augment" if kind == "Augment" else "Segen") or not eligible(item) or not useful(item):
			continue
		if god and god not in item.patron.split(" + "):
			continue
		pool.append(item)
		if kind == "Augment" and not partners(item).is_empty():
			priority.append(item)
		if item.slot == "Duo" and not owned(item):
			priority.append(item)
	# Abgelegte Karten bleiben weg, solange genug andere da sind.
	var fresh := func(item: BuildItem) -> bool: return item not in skip
	if pool.filter(fresh).size() >= 3:
		pool = pool.filter(fresh)
		priority = priority.filter(fresh)
	if pool.size() < 3:
		push_error("Mindestens drei verfügbare Segen erforderlich.")
		return
	choices.clear()
	# Ohne Segen auf Angriff oder Spezial gelten zwei der drei Karten einem aktiven Platz, erst diesen beiden.
	var main_slots := ["Attack","Special"].filter(func(slot: String) -> bool: return not filled(slot))
	var free_slots := SLOT_NAMES.keys().filter(func(slot: String) -> bool: return not filled(slot))
	var slotted := pool.duplicate()
	var due := 2 if kind == "Segen" and not main_slots.is_empty() else 0
	var status_cards := 0
	var new_duos := 0
	for i: int in 3:
		if new_duos > 0:
			# Ein neues Duo hat Vorrang, aber nicht auf allen drei Karten.
			var single := func(item: BuildItem) -> bool: return item.slot != "Duo" or owned(item) != null
			priority = priority.filter(single)
			pool = pool.filter(single)
		if status_cards >= MAX_STATUS_CARDS:
			var fits := func(item: BuildItem) -> bool: return not about_status(item)
			priority = priority.filter(fits)
			# Ein Gott allein hat vielleicht nicht genug anderes.
			var rest := pool.filter(fits)
			if not god or not rest.is_empty():
				pool = rest
		if kind == "Augment" and i == 1:
			# Eine Karte passt sicher zu dem, was Elias schon trägt, die anderen sind frei.
			priority.clear()
		var candidates := priority if not priority.is_empty() else pool
		if priority.is_empty() and due > 0:
			candidates = for_slots(pool,slotted,main_slots if due == 2 else free_slots)
			due -= 1
		if kind == "Augment" and i == 2 and choices.all(func(entry: Entry) -> bool: return not entry.item.rebuild):
			# Mindestens eine der drei Karten baut die Waffe um.
			var rebuilds := pool.filter(func(item: BuildItem) -> bool: return item.rebuild)
			if not rebuilds.is_empty():
				candidates = rebuilds
		var pick := candidates[RNG.builds.randi_range(0,candidates.size()-1)]
		pool.erase(pick)
		slotted.erase(pick)
		priority.erase(pick)
		if pick.slot == "Duo" and not owned(pick):
			new_duos += 1
		if about_status(pick):
			status_cards += 1
		choices.append(make_entry(pick,maxi(maxi(int(asked[2]),roll_tier()),trade_tier(pick))))
	offer_ready.emit()

func filled(slot: String) -> bool:
	return active.any(func(entry: Entry) -> bool: return entry.item.slot == slot)

# Karten für diese Plätze. Der Platz geht vor der Grenze für Statuseffekte, wenn der Gott nichts anderes hat.
func for_slots(pool: Array[BuildItem], all: Array[BuildItem], slots: Array) -> Array[BuildItem]:
	var fits := func(item: BuildItem) -> bool: return item.slot in slots
	for source: Array[BuildItem] in [pool,all]:
		var found := source.filter(fits)
		if not found.is_empty():
			return found
	return pool

# Ein Segen, der einen anderen vom selben Platz verdrängt, ist eine Seltenheit besser als dieser.
func trade_tier(item: BuildItem) -> int:
	var old := conflict(item)
	return mini(old.tier+1,TIERS.size()-1) if old else 0

# „Stufe“: bis zu drei eigene Segen, von denen einer steigt.
func draw_steps(skip: Array) -> void:
	var pool := improvable()
	var fresh := pool.filter(func(item: BuildItem) -> bool: return item not in skip)
	choices.clear()
	while choices.size() < 3 and not pool.is_empty():
		var source := fresh if not fresh.is_empty() else pool
		var pick: BuildItem = source[RNG.builds.randi_range(0,source.size()-1)]
		fresh.erase(pick)
		pool.erase(pick)
		choices.append(make_entry(pick,maxi(int(asked[2]),roll_tier())))
	offer_ready.emit()

# Duos, die Elias jetzt tragen könnte und noch nicht hat.
func duos() -> Array[BuildItem]:
	return catalog.filter(func(item: BuildItem) -> bool: return item.slot == "Duo" and not owned(item) and eligible(item) and useful(item))

# Bis zu drei Duos zur Wahl. free: ohne die Segen, die sie sonst brauchen.
func offer_duos(free := false) -> void:
	var pool := catalog.filter(func(item: BuildItem) -> bool: return item.slot == "Duo" and not owned(item)) if free else duos()
	prepared.clear()
	while prepared.size() < 3 and not pool.is_empty():
		prepared.append(make_entry(pool.pop_at(RNG.builds.randi_range(0,pool.size()-1))))
	offer("Bereit")

# Gabe im Kreuzgang: ein einziger zufälliger Fund, abgerufen mit offer("Bereit"). Die Münze im Brunnen lenkt auch ihn.
func prepare_gift(kind: String) -> void:
	var god := RunManager.favor if kind == "Segen" else ""
	var pool := catalog.filter(func(item: BuildItem) -> bool:
		return shelf(item) == kind and item.slot != "Duo" and (not god or item.patron == god) and eligible(item) and useful(item) and not owned(item) and not conflict(item))
	prepared.clear()
	if pool.is_empty():
		return
	if god:
		RunManager.favor = ""
	prepared.append(make_entry(pool[RNG.builds.randi_range(0,pool.size()-1)],roll_tier()))

# Politur: eine Seltenheit höher.
func shine(entry: Entry) -> void:
	entry.tier = mini(entry.tier+1,TIERS.size()-1)
	settle_change()

# Spiegelscherbe: Das Augment wirkt doppelt.
func double(entry: Entry) -> void:
	entry.level = Market.DOUBLE
	settle_change()

func settle_change() -> void:
	rebuild()
	note_finds()
	changed.emit()

# Mehrere Auswahlen nacheinander, die nächste folgt auf equip().
func offer_all(kinds: Array[String]) -> void:
	queue = kinds
	if not queue.is_empty():
		offer(queue.pop_front())

func equip(entry: Entry, confirmed := false) -> bool:
	# Ein geschenktes Duo liegt auch ohne seine Bedingungen zur Wahl.
	if not eligible(entry.item) and not (entry.item.slot == "Duo" and entry in choices):
		return false
	var old := conflict(entry.item)
	if old and not confirmed:
		return false
	if old:
		active.erase(old)
	var same := owned(entry.item)
	if same:
		active.erase(same)
	active.append(entry)
	choices.clear()
	rebuild()
	note_finds()
	changed.emit()
	if not queue.is_empty():
		offer(queue.pop_front())
	return true

# Die Kraft einer besiegten Elite. Wer dieselbe noch einmal besiegt, macht sie stärker.
func claim_trophy(item: BuildItem) -> void:
	var entry := make_entry(item)
	active.erase(owned(item))
	active.append(entry)
	rebuild()
	note_finds()
	changed.emit()

# Merkt sich die Segen dieser Nacht für die Briefe der nächsten.
func note_finds() -> void:
	RunManager.finds.clear()
	RunManager.forged = 0
	for entry: Entry in active:
		if entry.item.slot == "Augment":
			RunManager.forged += 1
		elif shelf(entry.item) == "Segen":
			RunManager.finds[key(entry.item)] = entry.tier
	if GameState.loaded:
		Ledger.carry(active.map(func(entry: Entry) -> BuildItem: return entry.item))

func rebuild() -> void:
	var old_hp := roundi(stat("hp"))
	var old_dash := hero.dash.maximum
	var old_crit := stat("crit")
	stats.clear()
	potencies.clear()
	for entry: Entry in active:
		if entry.gift():
			var gift: Array = GIFTS[entry.item.patron]
			stats[gift[0]] = stat(gift[0])+gift[1]
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "stat":
				stats[rule.operation] = stat(rule.operation) + rule.amount*entry.power(rule.operation)
			elif STATUS_OPS.has(rule.operation):
				var kind := STATUS_OPS[rule.operation]
				potencies[kind] = maxf(potencies.get(kind,1.0),entry.factor())
	var extra := roundi(stat("hp"))-old_hp
	hero.health.maximum += extra
	hero.health.current = clampi(hero.health.current+extra,1,hero.health.maximum)
	hero.stats.crit += (stat("crit")-old_crit)*0.01
	hero.dash.maximum = 2 + GameState.level("shadow") + roundi(stat("dash")) + RunManager.count("heel")
	hero.dash.charges = clampi(hero.dash.charges+hero.dash.maximum-old_dash,0,hero.dash.maximum)
	hero.stats.speed = 260 * multiplier("speed")
	for door: TownDoor in town.doors:
		door.queue_redraw()

func stat(key: String) -> float:
	return stats.get(key,0.0)

func potency(kind: StringName) -> float:
	return potencies.get(String(kind),1.0)

func multiplier(key: String) -> float:
	return 1.0 + stat(key)*0.01

func strike(target: Fighter, amount: int, impulse: Vector2, kind: String, step := -1) -> void:
	combo_step = step
	var scale := multiplier("direct")
	if kind == "special":
		impulse *= multiplier("special_push")
	if target.status.count(&"weak"):
		scale *= multiplier("weak_power")
		if hero.status.count(&"rage"):
			scale *= multiplier("rage_weak")
	if target.health.current == target.health.maximum and target.health.armor == target.health.max_armor:
		scale *= multiplier("first_blood")
	scale *= powers.weigh(target,kind)
	scale *= combos.weigh(target,kind,step)
	target.receive(roundi(amount*scale), powers.shove(target,impulse,kind))
	if kind == "special" and target is Revenant:
		target.rattle()
	powers.landed(target,kind)
	combos.landed(target,kind,step)
	trophies.landed(target,kind,step)
	powers.share(target,roundi(amount*scale))
	var health := target.health
	if not health.elite and health.current > 0 and health.current < health.maximum*stat("execute")*0.01:
		target.receive(health.current+health.armor,Vector2.ZERO,false,true)
	if stat("front") > 0 and kind in ["attack","special"]:
		hits += 1
		if hits % 8 == 0:
			executor.front(target,roundi(stat("front")))
	executor.fire(kind,target)

# Volle Viertel der Anrufung. Ab einem lässt sie sich rufen, vier zusammen sind stärker als vier einzelne.
func quarters() -> int:
	return clampi(floori(charge/25.0),0,4)

func call_power() -> void:
	var held := quarters()
	if held == 0:
		return
	charge -= held*25
	executor.muted = EffectExecutor.MUTE
	executor.pulse(hero.position,130+25*held,roundi(45*EffectExecutor.PART[held-1]),300)
	executor.quarters = held
	executor.fire("ultimate",hero)
	executor.quarters = 4

# Aktiver Eintrag mit dieser Operation oder null.
func find(operation: String) -> Entry:
	for entry: Entry in active:
		for rule: EffectRule in entry.item.effects:
			if rule.operation == operation:
				return entry
	return null

# Wächst ohne Obergrenze und bleibt bis zum Ende der Nacht.
func collect(what: String, amount: float) -> void:
	hoard[what] = hoard.get(what,0.0)+amount

# Was ein Fund bisher gesammelt hat, für die Übersicht.
func collected(item: BuildItem) -> String:
	for rule: EffectRule in item.effects:
		if rule.operation == "lantern":
			return "Lichter: %d" % trophies.lights()
		var name := rule.operation.trim_prefix("forge_")
		if hoard.get(name,0.0) > 0:
			return "Bisher gesammelt: +%s %s" % [Entry.seconds_text(hoard[name]),"LP" if name == "fatten" else "%"]
	return ""

func gain(amount: float) -> void:
	charge = minf(100,charge+amount)

func heal(amount: float) -> void:
	if hero.health.current > 0:
		var scale := 1.0-0.25*GameState.rung("cold")
		hero.health.current = mini(hero.health.maximum,hero.health.current+roundi(amount*scale))
