class_name BuildManager
extends Node

signal changed
signal offer_ready

# True, während der letzte Gegner eines Raums fällt. Die Auswahl wartet dann, bis der Schlag gewirkt hat.
var savor := false

const TIERS := ["Gewöhnlich","Selten","Episch","Legendär"]
const SCALE := [1.0,1.25,1.55,2.0]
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
	"poison_cap":"poison", "poison_extra":"poison", "armor_break":"lightning"
}
const LIGHTNING_OPS: Array[String] = ["chain","bolt","storm","bolt_area","bolt_delayed","field_orb","front","field_axes","blink","rumble","live_links","sky_ride"]
# Setzen einen Status nur weiter oder höchstens einmal pro Raum, zählen also nicht als Quelle.
const WEAK_SOURCES: Array[String] = ["lament","spread_poison","shed"]
# So viele Karten einer Auswahl dürfen sich um Statuseffekte drehen.
const MAX_STATUS_CARDS := 2
# Bei diesen Operationen skaliert die Seltenheit die Dauer.
const TIMED: Array[String] = ["extend","slow_time","undead","hairbreadth","encase"]
# Duos, die ohne Statuseffekte auskommen.
const DIRECT_DUOS: Array[String] = ["thunder_ride","twins","meteors","bowling","fate_bond","sky_ride"]
# Bis zu diesem Abstand gilt ein Gegner als nah.
const NEAR := 170.0

class Entry:
	var item: BuildItem
	var tier := 0
	var level := 1
	# Verbrauchbare Relikte zählen mit und verlieren am Ende ihre Wirkung.
	var used := 0
	var spent := false

	func factor() -> float:
		return SCALE[tier] * (1.0 + (level-1)*0.25)

	func info() -> String:
		if spent:
			return "Aufgebraucht."
		var first := item.effects[0]
		var second := item.effects.back() as EffectRule
		var seconds := first.duration * (factor() if first.operation in TIMED else 1.0)
		return item.description.replace("{a}",str(roundi(first.amount*factor()))).replace("{b}",str(roundi(second.amount*factor()))).replace("{d}",seconds_text(seconds)).replace("{f}",str(roundi(factor()*100)))

	# Von wem der Fund stammt: ein Gott, die Waffe oder niemand.
	func origin() -> String:
		if item.slot == "Augment":
			return GameState.weapon_named(item.weapon).title
		return item.patron if item.patron else "Fundstück"

	static func seconds_text(seconds: float) -> String:
		if absf(seconds - roundf(seconds)) < 0.05:
			return str(roundi(seconds))
		return String.num(snappedf(seconds,0.1),1).replace(".",",")

	func label() -> String:
		if item.slot == "Relikt":
			return "Relikt"
		if item.slot == "Augment":
			return GameState.form_name(item.weapon,item.form)
		return "%s · %s · St. %d" % [SLOT_NAMES.get(item.slot,item.slot), TIERS[tier], level]

var catalog: Array[BuildItem] = []
var active: Array[Entry] = []
var choices: Array[Entry] = []
var hero: Hunter
var town: OldTown
var executor: EffectExecutor
var powers := WildPowers.new()
var charge := 0.0
var kills := 0
var hits := 0
# Combo-Stufe des laufenden Treffers, 2 ist der Schlusshieb.
var combo_step := -1
var queue: Array[String] = []
# Vorbereitete Auswahl einer Begegnung, abgerufen mit offer("Bereit").
var prepared: Array[Entry] = []
var stats: Dictionary[String,float] = {}
var potencies: Dictionary[String,float] = {}

func setup(room: OldTown) -> void:
	town = room
	hero = room.hero
	hero.build = self
	for folder: String in ["res://data/blessings/", "res://data/relics/", "res://data/augments/"]:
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

func owned(item: BuildItem) -> Entry:
	for entry: Entry in active:
		if entry.item == item:
			return entry
	return null

func conflict(item: BuildItem) -> Entry:
	if item.slot in ["Passiv","Duo","Relikt","Augment"]:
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
	# Relikte und Augments gibt es nur einmal, Augments nur für die getragene Waffe und Form.
	return item.slot not in ["Relikt","Augment"] or (not owned(item) and item.fits(hero.attack.weapon))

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
	entry.tier = tier
	var old := owned(item)
	if old:
		entry.level = old.level+1
		entry.tier = old.tier
	return entry

# Welcher Art von Auswahl ein Fund angehört.
static func shelf(item: BuildItem) -> String:
	return item.slot if item.slot in ["Relikt","Augment"] else "Segen"

# Steht am Amboss noch etwas an? Höchstens zwei Augments je Nacht.
func can_forge() -> bool:
	return RunManager.forged < RunManager.FORGE_LIMIT and catalog.filter(func(item: BuildItem) -> bool: return item.slot == "Augment" and eligible(item)).size() >= 3

func offer(kind: String) -> void:
	if kind == "Bereit":
		if prepared.is_empty():
			offer("Segen")
			return
		choices.assign(prepared)
		prepared.clear()
		offer_ready.emit()
		return
	if kind == "Augment" and not can_forge():
		offer("Segen")
		return
	var pool: Array[BuildItem] = []
	var priority: Array[BuildItem] = []
	for item: BuildItem in catalog:
		if shelf(item) != (kind if kind in ["Relikt","Augment"] else "Segen") or not eligible(item) or not useful(item):
			continue
		pool.append(item)
		if (kind == "Stufe" and owned(item)) or (item.slot == "Duo" and not owned(item)):
			priority.append(item)
	if pool.size() < 3:
		if kind in ["Relikt","Augment"]:
			offer("Segen")
		else:
			push_error("Mindestens drei verfügbare Segen erforderlich.")
		return
	choices.clear()
	var status_cards := 0
	var new_duos := 0
	for i: int in 3:
		if new_duos > 0:
			# Ein neues Duo hat Vorrang, aber nicht auf allen drei Karten.
			priority = priority.filter(func(item: BuildItem) -> bool: return item.slot != "Duo" or owned(item) != null)
		if status_cards >= MAX_STATUS_CARDS:
			# Verbesserungen eigener Segen in der „Stufe“-Auswahl bleiben erlaubt.
			var fits := func(item: BuildItem) -> bool:
				return not about_status(item) or (kind == "Stufe" and owned(item) != null)
			priority = priority.filter(fits)
			pool = pool.filter(fits)
		var candidates := priority if not priority.is_empty() else pool
		var pick := candidates[RNG.builds.randi_range(0,candidates.size()-1)]
		pool.erase(pick)
		priority.erase(pick)
		if pick.slot == "Duo" and not owned(pick):
			new_duos += 1
		if about_status(pick):
			status_cards += 1
		var roll := RNG.builds.randi_range(1,100)
		var tier := 0 if roll <= 60 - 3*GameState.level("lore") else (1 if roll <= 87 else (2 if roll <= 97 else 3))
		var entry := make_entry(pick,0 if kind in ["Relikt","Augment"] else tier)
		if kind == "Siegel":
			entry.tier = maxi(entry.tier,2)
		choices.append(entry)
	offer_ready.emit()

# Mehrere Auswahlen nacheinander, die nächste folgt auf equip().
func offer_all(kinds: Array[String]) -> void:
	queue = kinds
	if not queue.is_empty():
		offer(queue.pop_front())

func equip(entry: Entry, confirmed := false) -> bool:
	if not eligible(entry.item):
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

# Merkt sich die Segen dieser Nacht für die Briefe der nächsten.
func note_finds() -> void:
	RunManager.finds.clear()
	RunManager.forged = 0
	for entry: Entry in active:
		if entry.item.slot == "Augment":
			RunManager.forged += 1
		elif entry.item.slot != "Relikt":
			RunManager.finds[entry.item.resource_path.get_file().get_basename()] = entry.tier

func rebuild() -> void:
	var old_hp := roundi(stat("hp"))
	var old_ammo := hero.max_ammo
	var old_dash := hero.dash.maximum
	stats.clear()
	potencies.clear()
	for entry: Entry in active:
		if entry.spent:
			continue
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "stat":
				stats[rule.operation] = stat(rule.operation) + rule.amount*entry.factor()
			elif STATUS_OPS.has(rule.operation):
				var kind := STATUS_OPS[rule.operation]
				potencies[kind] = maxf(potencies.get(kind,1.0),entry.factor())
	var extra := roundi(stat("hp"))-old_hp
	hero.health.maximum += extra
	hero.health.current = clampi(hero.health.current+extra,1,hero.health.maximum)
	hero.max_ammo = maxi(1,2 + roundi(stat("ammo")))
	hero.ammo += hero.max_ammo-old_ammo
	hero.dash.maximum = 2 + GameState.level("shadow") + roundi(stat("dash"))
	hero.dash.charges = clampi(hero.dash.charges+hero.dash.maximum-old_dash,0,hero.dash.maximum)
	hero.stats.speed = 260 * multiplier("speed")
	RunManager.gold_bonus = stat("gold")
	for door: TownDoor in town.doors:
		door.queue_redraw()

func stat(key: String) -> float:
	return stats.get(key,0.0)

func potency(kind: StringName) -> float:
	return potencies.get(String(kind),1.0)

func multiplier(key: String) -> float:
	return 1.0 + stat(key)*0.01

func strike(target: Fighter, amount: int, impulse: Vector2, kind: String, step := -1, critical := false) -> void:
	combo_step = step
	var scale := multiplier("direct")
	if kind == "special":
		scale *= multiplier("special")
		impulse *= multiplier("special_push")
	if hero.health.current < hero.health.maximum*0.35:
		scale *= multiplier("low")
	if target.status.count(&"weak"):
		scale *= multiplier("weak_power")
		if hero.status.count(&"rage"):
			scale *= multiplier("rage_weak")
	if target.health.current == target.health.maximum and target.health.armor == target.health.max_armor:
		scale *= multiplier("first_blood")
	scale *= multiplier("near" if hero.position.distance_to(target.position) <= NEAR else "far")
	scale *= multiplier("opening" if executor.fight_time < 15 else "late")
	scale *= 1.0 + stat("hoard")*0.01*mini(5,floori(RunManager.gold/50.0))
	if critical:
		scale *= multiplier("crit_power")
	scale *= powers.weigh(target,kind)
	target.receive(roundi(amount*scale), powers.shove(target,impulse,kind))
	powers.landed(target,kind,step)
	powers.share(target,roundi(amount*scale))
	var health := target.health
	if not health.elite and health.current > 0 and health.current < health.maximum*stat("execute")*0.01:
		target.receive(health.current+health.armor,Vector2.ZERO,false,true)
	if stat("front") > 0 and kind in ["attack","special"]:
		hits += 1
		if hits % 8 == 0:
			executor.front(target,roundi(stat("front")))
	if critical and stat("shards") > 0:
		executor.shards(target,roundi(stat("shards")))
	executor.fire(kind,target)

func call_power() -> void:
	if charge < 100:
		return
	charge = 0
	executor.pulse(hero.position,230,45,300)
	executor.fire("ultimate",hero)

# Aktiver Eintrag mit dieser Operation oder null.
func find(operation: String) -> Entry:
	for entry: Entry in active:
		if entry.spent:
			continue
		for rule: EffectRule in entry.item.effects:
			if rule.operation == operation:
				return entry
	return null

func gain(amount: float) -> void:
	charge = minf(100,charge+amount*multiplier("charge"))

func heal(amount: float) -> void:
	if hero.health.current > 0:
		var scale := multiplier("healing")*multiplier("mending")*(0.75 if "cold" in GameState.bells else 1.0)
		hero.health.current = mini(hero.health.maximum,hero.health.current+roundi(amount*scale))

# Radkreuz: Gegner starb durch Wand oder Abgrund.
func hurled() -> void:
	charge = minf(100,charge+stat("wheel"))

# Winteräpfel: beim Betreten eines Raums unter halbem Leben.
func room_entered() -> void:
	var entry := find("apples")
	if entry and hero.health.current > 0 and hero.health.current*2 < hero.health.maximum:
		heal(25)
		use(entry,3)

# Versiegelter Brief: true, sobald das Siegel nach dem dritten Kampfraum bricht.
func letter_opened() -> bool:
	var entry := find("letter")
	if entry == null or RunManager.current.peaceful():
		return false
	use(entry,3)
	return entry.spent

func use(entry: Entry, limit: int) -> void:
	entry.used += 1
	entry.spent = entry.used >= limit
	if entry.spent:
		rebuild()
