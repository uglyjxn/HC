extends Node

# Reihenfolge wie in der Rüstkammer.
const WEAPONS: Dictionary[String,String] = {
	"sabre":"res://data/weapons/hunter_sabre.tres",
	"spear":"res://data/weapons/silver_spear.tres",
	"gun":"res://data/weapons/double_gun.tres",
	"door":"res://data/weapons/cathedral_door.tres"
}
# Freischaltbare Formen, je Waffe eine. Die Waffe selbst ist die Grundform "base".
const FORMS: Dictionary[String,String] = {
	"pair":"res://data/weapons/forms/twin_sabres.tres",
	"vane":"res://data/weapons/forms/weathercock.tres",
	"dragon":"res://data/weapons/forms/pitch_dragon.tres",
	"turnstile":"res://data/weapons/forms/revolving_door.tres"
}
var talents: Dictionary[String,MetaOption] = {}
var modifiers: Dictionary[String,MetaOption] = {}
var ranks: Dictionary[String,int] = {}
var bells: Array[String] = []
var weapon := "sabre"
# Getragene Form ("base" oder Schlüssel aus FORMS) und alle schon bezahlten.
var form := "base"
var forms: Array[String] = []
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
# Gelesene Waffen bleiben im Speicher, sie sind ohne ihre Clips klein.
var arms: Dictionary[String,WeaponData] = {}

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
	forms.clear()
	# Ältere Spielstände kennen keine Formen.
	var bought: Variant = data.get("forms",[])
	if bought is Array:
		for id: Variant in bought:
			if id is String and FORMS.has(id) and id not in forms:
				forms.append(id)
	var worn: Variant = data.get("form","base")
	form = worn if worn is String and worn in forms and form_data(worn).family == weapon else "base"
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
			"best":best,"weapon":weapon,"form":form,"forms":forms,"talents":ranks,"bells":bells,"echo":echo,"past":past,"met":met})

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

# Waffe in ihrer Grundform.
func select_weapon(id: String) -> void:
	if id in WEAPONS:
		weapon = id
		form = "base"
		persist()

func form_data(id: String) -> WeaponData:
	return arm(FORMS[id])

func can_buy_form(id: String) -> bool:
	return id in FORMS and id not in forms and memories >= form_data(id).price

# Bezahlt eine Form und legt sie gleich an.
func buy_form(id: String) -> void:
	if can_buy_form(id):
		memories -= form_data(id).price
		forms.append(id)
		select_form(id)

func select_form(id: String) -> void:
	if id in forms:
		weapon = form_data(id).family
		form = id
		persist()

func weapon_data() -> WeaponData:
	return form_data(form) if form in FORMS else weapon_named(weapon)

func weapon_named(id: String) -> WeaponData:
	return arm(WEAPONS[id])

func arm(path: String) -> WeaponData:
	if not arms.has(path):
		arms[path] = load(path)
	return arms[path]

# Für Karten: zu welcher Form ein Augment gehört.
func form_name(family: String, id: String) -> String:
	if id == "":
		return "Alle Formen"
	return form_data(id).title if id in FORMS else "Nur "+weapon_named(family).title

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