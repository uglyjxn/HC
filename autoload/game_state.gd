extends Node

# Reihenfolge wie in der Rüstkammer.
const WEAPONS: Dictionary[String,String] = {
	"sabre":"res://data/weapons/hunter_sabre.tres",
	"spear":"res://data/weapons/silver_spear.tres",
	"gun":"res://data/weapons/double_gun.tres",
	"door":"res://data/weapons/cathedral_door.tres"
}
var talents: Dictionary[String,MetaOption] = {}
var modifiers: Dictionary[String,MetaOption] = {}
var ranks: Dictionary[String,int] = {}
var bells: Array[String] = []
var weapon := "sabre"
var memories := 0
var runs := 0
var wins := 0
var best := 0
# Raumtiefe der letzten Niederlage, 0 = kein Echo.
var echo := 0
# Segen der letzten Nacht (Dateiname -> Seltenheit) und wie oft Elias jemanden getroffen hat.
var past: Dictionary[String,int] = {}
var met: Dictionary[String,int] = {}
var loaded := false

func _ready() -> void:
	for folder: String in ["talents","modifiers"]:
		var base := "res://data/"+folder+"/"
		var files := ResourceLoader.list_directory(base)
		files.sort()
		for file: String in files:
			if file.ends_with(".tres"):
				var option := load(base+file) as MetaOption
				if option.points:
					modifiers[file.get_basename()] = option
				else:
					talents[file.get_basename()] = option

func load_profile() -> void:
	var data := SaveManager.load_meta()
	memories = int(data.get("memories",0))
	runs = int(data.get("runs",0))
	wins = int(data.get("wins",0))
	best = int(data.get("best",0))
	var trace: Variant = data.get("echo",0)
	echo = clampi(int(trace),0,MapGenerator.offset(MapGenerator.AREAS.size())-1) if typeof(trace) in [TYPE_INT,TYPE_FLOAT] else 0
	past = counts(data.get("past"),BuildManager.TIERS.size()-1)
	met = counts(data.get("met"),9999)
	weapon = data.get("weapon","sabre")
	ranks.clear()
	bells.clear()
	var saved: Dictionary = data.get("talents",{})
	for key: String in talents:
		if typeof(saved.get(key)) in [TYPE_INT,TYPE_FLOAT]:
			ranks[key] = clampi(int(saved[key]),0,talents[key].limit)
	for id: Variant in data.get("bells",[]):
		if id is String and can_ring(id) and id not in bells:
			bells.append(id)
	loaded = true

# Liest ein Verzeichnis Name -> Zahl aus dem Spielstand, Unbrauchbares fällt weg.
static func counts(saved: Variant, limit: int) -> Dictionary[String,int]:
	var result: Dictionary[String,int] = {}
	if saved is Dictionary:
		for key: Variant in saved:
			if key is String and typeof(saved[key]) in [TYPE_INT,TYPE_FLOAT]:
				result[key] = clampi(int(saved[key]),0,limit)
	return result

# Neues Spiel: alter Stand wird beiseitegelegt, alles beginnt bei null.
func start_over() -> bool:
	if not SaveManager.archive():
		return false
	load_profile()
	persist()
	return true

func persist() -> void:
	if loaded:
		SaveManager.save({"version":1,"memories":memories,"runs":runs,"wins":wins,
			"best":best,"weapon":weapon,"talents":ranks,"bells":bells,"echo":echo,"past":past,"met":met})

func level(key: String) -> int:
	return ranks.get(key,0)

func price(key: String) -> int:
	return talents[key].cost*(level(key)+1)

func buy(key: String) -> void:
	if level(key) >= talents[key].limit or memories < price(key):
		return
	memories -= price(key)
	ranks[key] = level(key)+1
	persist()

func refund_value() -> int:
	var total := 0
	for key: String in ranks:
		for i: int in ranks[key]:
			total += talents[key].cost*(i+1)
	return total

func refund() -> void:
	memories += refund_value()
	ranks.clear()
	bells.erase("broken")
	persist()

func can_ring(key: String) -> bool:
	return wins > 0 and key in modifiers and (key != "broken" or level("breath") > 0)

func toggle(key: String) -> void:
	if not can_ring(key):
		return
	if key in bells:
		bells.erase(key)
	else:
		bells.append(key)
	persist()

func points() -> int:
	var total := 0
	for key: String in bells:
		total += modifiers[key].points
	return total

func select_weapon(id: String) -> void:
	if id in WEAPONS:
		weapon = id
		persist()

func weapon_data() -> WeaponData:
	return load(WEAPONS[weapon]) as WeaponData

func apply_to(hero: Hunter) -> void:
	hero.attack.weapon = weapon_data()
	hero.health.setup(100+10*level("blood"))
	hero.health.lives = maxi(0,level("breath")-int("broken" in bells))
	hero.dash.maximum = 2+level("shadow")
	hero.dash.charges = hero.dash.maximum
	hero.stats.crit = 0.05+0.02*level("aim")

func settle(earned: int, victory: bool) -> void:
	memories += earned
	runs += 1
	if victory:
		wins += 1
		best = maxi(best,points())
	persist()