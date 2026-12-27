extends Node

# Reihenfolge wie in der Rüstkammer.
const WEAPONS: Dictionary[String,String] = {
	"sabre":"res://data/weapons/hunter_sabre.tres",
	"spear":"res://data/weapons/silver_spear.tres",
	"gun":"res://data/weapons/double_gun.tres",
	"door":"res://data/weapons/cathedral_door.tres"
}
# Zweite Formen, je Waffe eine. Die Waffe selbst ist die Grundform "base".
const FORMS: Dictionary[String,String] = {
	"pair":"res://data/weapons/forms/twin_sabres.tres",
	"vane":"res://data/weapons/forms/weathercock.tres",
	"dragon":"res://data/weapons/forms/pitch_dragon.tres",
	"turnstile":"res://data/weapons/forms/revolving_door.tres"
}
var talents: Dictionary[String,MetaOption] = {}
var modifiers: Dictionary[String,MetaOption] = {}
var ranks: Dictionary[String,int] = {}
# Geläutete Glocken und wie oft jede schlägt (1 bis 3).
var bells: Dictionary[String,int] = {}
# Meiste Schläge einer gewonnenen Nacht je Waffenform (Schlüssel aus WEAPONS und FORMS).
var records: Dictionary[String,int] = {}
# Hat die letzte Nacht einen Rekord gebracht? Dann steht hier, mit wie vielen Schlägen.
var topped := 0
# Ab so vielen Schlägen gibt es ein Siegel: Zinn, Silber, Gold.
const SEALS: Array[int] = [4,12,20]
var weapon := "sabre"
# Getragene Form: "base" oder Schlüssel aus FORMS.
var form := "base"
# Auftragsbuch (Ledger): gekaufte Stücke, davon noch nicht im Hof gezeigte, Nacht des letzten Kaufs, Ereignisse, Nachschlagewerk.
var pieces: Array[String] = []
var fresh: Array[String] = []
var bought := -1
var deeds: Dictionary[String,int] = {}
var codex: Dictionary[String,int] = {}
# Gott, für den eine Münze im Brunnen liegt. Gilt für die nächste Nacht.
var patron := ""
var memories := 0
var runs := 0
var wins := 0
var best := 0
# Raumtiefe der letzten Niederlage, 0 = kein Echo.
var echo := 0
# Segen der letzten Nacht (Dateiname -> Seltenheit) und wie oft Elias jemanden getroffen hat.
var past: Dictionary[String,int] = {}
var met: Dictionary[String,int] = {}
# Wer Elias zuletzt besiegt hat (Name der Gegnerdatei), für das Puppentheater.
var nemesis := ""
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
	Tuning.restore()
	memories = int(data.get("memories",0))
	runs = int(data.get("runs",0))
	wins = int(data.get("wins",0))
	best = int(data.get("best",0))
	var trace: Variant = data.get("echo",0)
	echo = clampi(int(trace),0,MapGenerator.offset(MapGenerator.AREAS.size())-1) if typeof(trace) in [TYPE_INT,TYPE_FLOAT] else 0
	past = counts(data.get("past"),BuildManager.TIERS.size()-1)
	met = counts(data.get("met"),9999)
	nemesis = data.nemesis if data.get("nemesis") is String else ""
	pieces.assign(names(data.get("pieces")))
	fresh.assign(names(data.get("fresh")).filter(func(id: String) -> bool: return id in pieces))
	bought = int(data.get("bought",-1))
	deeds = counts(data.get("deeds"),9999)
	codex = counts(data.get("codex"),9999)
	patron = data.patron if data.get("patron") in UiStyle.Seal.NAMES else ""
	weapon = data.get("weapon","sabre")
	if not carries(weapon):
		weapon = "sabre"
	var worn: Variant = data.get("form","base")
	form = worn if worn is String and worn in FORMS and worn in pieces and form_data(worn).family == weapon else "base"
	ranks.clear()
	bells.clear()
	var saved: Dictionary = data.get("talents",{})
	for key: String in talents:
		if typeof(saved.get(key)) in [TYPE_INT,TYPE_FLOAT]:
			ranks[key] = clampi(int(saved[key]),0,talents[key].limit)
	for id: Variant in data.get("bells",[]):
		# Vor dem Geläut waren Glocken nur an oder aus, das zählt als ein Schlag.
		if id is String and can_ring(id):
			bells[id] = clampi(counts(data.get("strokes"),9).get(id,1),1,most(id))
	records = counts(data.get("records"),99)
	topped = 0
	loaded = true

# Liest Stücke des Auftragsbuchs, jedes höchstens einmal.
static func names(saved: Variant) -> Array[String]:
	var result: Array[String] = []
	if saved is Array:
		for id: Variant in saved:
			if id is String and Ledger.PIECES.has(id) and id not in result:
				result.append(id)
	return result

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
		SaveManager.save({"version":SaveManager.VERSION,"memories":memories,"runs":runs,"wins":wins,
			"best":best,"weapon":weapon,"form":form,"pieces":pieces,"fresh":fresh,"bought":bought,"deeds":deeds,"codex":codex,"patron":patron,"talents":ranks,"bells":bells.keys(),"strokes":bells,"records":records,"echo":echo,"past":past,"met":met,"nemesis":nemesis})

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
	return "bells" in pieces and key in modifiers and most(key) > 0

# So oft kann eine Glocke höchstens schlagen. Gebrochener Morgen nimmt nur Leben, die Elias hat.
func most(key: String) -> int:
	return mini(modifiers[key].limit,level("breath")) if key == "broken" else modifiers[key].limit

func rung(key: String) -> int:
	return bells.get(key,0)

func ring(key: String, strokes: int) -> void:
	if not can_ring(key):
		return
	bells[key] = clampi(strokes,0,most(key))
	if bells[key] == 0:
		bells.erase(key)
	persist()

# Ein Schlag mehr, nach dem letzten schweigt die Glocke wieder.
func toggle(key: String) -> void:
	if can_ring(key):
		ring(key,(rung(key)+1) % (most(key)+1))

func points() -> int:
	var total := 0
	for key: String in bells:
		total += modifiers[key].points*bells[key]
	return total

# Getragene Form als ein Schlüssel.
func worn() -> String:
	return form if form in FORMS else weapon

# 0 = kein Siegel, 1 Zinn, 2 Silber, 3 Gold.
static func seal(strokes: int) -> int:
	return SEALS.filter(func(least: int) -> bool: return strokes >= least).size()

# Den Säbel hat Elias immer, alles andere kommt aus dem Auftragsbuch.
func carries(id: String) -> bool:
	return id == "sabre" or id in pieces

# Waffe in ihrer Grundform.
func select_weapon(id: String) -> void:
	if id in WEAPONS and carries(id):
		weapon = id
		form = "base"
		persist()

func form_data(id: String) -> WeaponData:
	return arm(FORMS[id])

func select_form(id: String) -> void:
	if id in FORMS and carries(id):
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
	hero.health.setup(int(Tuning.value("start"))+10*level("blood"))
	hero.health.lives = maxi(0,level("breath")-rung("broken"))
	hero.dash.maximum = 2+level("shadow")
	hero.dash.charges = hero.dash.maximum
	hero.stats.crit = 0.05+0.02*level("aim")

func settle(earned: int, victory: bool) -> void:
	memories += earned
	runs += 1
	topped = 0
	if victory:
		wins += 1
		best = maxi(best,points())
		if points() > records.get(worn(),0):
			records[worn()] = points()
			topped = points()
	Ledger.settle()
	persist()