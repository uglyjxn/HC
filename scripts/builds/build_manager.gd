class_name BuildManager
extends Node

signal changed
signal offer_ready

const TIERS := ["Gewöhnlich","Selten","Episch","Legendär"]
const SCALE := [1.0,1.25,1.55,2.0]
const SLOT_NAMES := {"Attack":"Angriff","Special":"Spezial","Cast":"Silberkeil","Dash":"Dash","Ultimate":"Anrufung"}
# Welche Operation welchen Status setzt. Die Seltenheit verstärkt den Status, nicht seine Dauer.
const STATUS_OPS: Dictionary[String,String] = {
	"rage":"rage", "frost":"frost", "poison":"poison", "vulnerable":"vulnerable", "burn":"burn",
	"weak":"weak", "weaken":"weak", "field_frost":"frost", "field_poison":"poison", "field_burn":"burn",
	"poison_area":"poison", "spread_poison":"poison", "frost_burst":"frost"
}

class Entry:
	var item: BuildItem
	var tier := 0
	var level := 1

	func factor() -> float:
		return SCALE[tier] * (1.0 + (level-1)*0.25)

	func info() -> String:
		var first := item.effects[0]
		var second := item.effects.back() as EffectRule
		var seconds := first.duration * (factor() if first.operation == "extend" else 1.0)
		return item.description.replace("{a}",str(roundi(first.amount*factor()))).replace("{b}",str(roundi(second.amount*factor()))).replace("{d}",seconds_text(seconds)).replace("{f}",str(roundi(factor()*100)))

	static func seconds_text(seconds: float) -> String:
		if absf(seconds - roundf(seconds)) < 0.05:
			return str(roundi(seconds))
		return String.num(snappedf(seconds,0.1),1).replace(".",",")

	func label() -> String:
		if item.slot == "Relikt":
			return "Relikt"
		return "%s · %s · St. %d" % [SLOT_NAMES.get(item.slot,item.slot), TIERS[tier], level]

var catalog: Array[BuildItem] = []
var active: Array[Entry] = []
var choices: Array[Entry] = []
var hero: Hunter
var town: OldTown
var executor: EffectExecutor
var charge := 0.0
var kills := 0
var stats: Dictionary[String,float] = {}
var potencies: Dictionary[String,float] = {}

func setup(room: OldTown) -> void:
	town = room
	hero = room.hero
	hero.build = self
	for folder: String in ["res://data/blessings/", "res://data/relics/"]:
		var files := ResourceLoader.list_directory(folder)
		files.sort()
		for file: String in files:
			if file.ends_with(".tres"):
				catalog.append(load(folder+file) as BuildItem)
	executor = EffectExecutor.new()
	add_child(executor)
	executor.build = self

func owned(item: BuildItem) -> Entry:
	for entry: Entry in active:
		if entry.item == item:
			return entry
	return null

func conflict(item: BuildItem) -> Entry:
	if item.slot in ["Passiv","Duo","Relikt"]:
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
	return item.slot != "Relikt" or not owned(item)

func make_entry(item: BuildItem, tier := 0) -> Entry:
	var entry := Entry.new()
	entry.item = item
	entry.tier = tier
	var old := owned(item)
	if old:
		entry.level = old.level+1
		entry.tier = old.tier
	return entry

func offer(kind: String) -> void:
	var pool: Array[BuildItem] = []
	var priority: Array[BuildItem] = []
	for item: BuildItem in catalog:
		if (item.slot == "Relikt") != (kind == "Relikt") or not eligible(item):
			continue
		pool.append(item)
		if (kind == "Stufe" and owned(item)) or (item.slot == "Duo" and not owned(item)):
			priority.append(item)
	if pool.size() < 3:
		if kind == "Relikt":
			offer("Segen")
		else:
			push_error("Mindestens drei verfügbare Segen erforderlich.")
		return
	choices.clear()
	for i: int in 3:
		var candidates := priority if not priority.is_empty() else pool
		var pick := candidates[RNG.builds.randi_range(0,candidates.size()-1)]
		pool.erase(pick)
		priority.erase(pick)
		var roll := RNG.builds.randi_range(1,100)
		var tier := 0 if roll <= 60 - 3*GameState.level("lore") else (1 if roll <= 87 else (2 if roll <= 97 else 3))
		choices.append(make_entry(pick,0 if kind == "Relikt" else tier))
	offer_ready.emit()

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
	changed.emit()
	return true

func rebuild() -> void:
	var old_hp := roundi(stat("hp"))
	var old_ammo := hero.max_ammo
	var old_dash := hero.dash.maximum
	stats.clear()
	potencies.clear()
	for entry: Entry in active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "stat":
				stats[rule.operation] = stat(rule.operation) + rule.amount*entry.factor()
			elif STATUS_OPS.has(rule.operation):
				var kind := STATUS_OPS[rule.operation]
				potencies[kind] = maxf(potencies.get(kind,1.0),entry.factor())
	var extra := roundi(stat("hp"))-old_hp
	hero.health.maximum += extra
	hero.health.current = clampi(hero.health.current+extra,1,hero.health.maximum)
	hero.max_ammo = 3 + roundi(stat("ammo"))
	hero.ammo += hero.max_ammo-old_ammo
	hero.dash.maximum = 2 + GameState.level("shadow") + roundi(stat("dash"))
	hero.dash.charges += hero.dash.maximum-old_dash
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

func strike(target: Fighter, amount: int, impulse: Vector2, kind: String) -> void:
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
	target.receive(roundi(amount*scale), impulse)
	var health := target.health
	if not health.elite and health.current > 0 and health.current < health.maximum*stat("execute")*0.01:
		target.receive(health.current+health.armor,Vector2.ZERO,false,true)
	executor.fire(kind,target)

func call_power() -> void:
	if charge < 100:
		return
	charge = 0
	executor.pulse(hero.position,230,45,300)
	executor.fire("ultimate",hero)