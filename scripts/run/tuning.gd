class_name Tuning
extends RefCounted

# Stellschrauben für die Balance, im Spiel mit F2 einstellbar (ui/balance_menu.gd).
# Gespeichert wird nur, was vom Standard abweicht, neben dem Fortschritt. Testszenen ohne Profil und das exportierte Spiel
# laufen immer mit den Standardwerten. Soll ein Wert für alle gelten, gehört er hier in DEFAULTS oder nach data/enemies.
#
# Je Regler: Name, Standard, kleinster und größter Wert, Schritt, Einheit, Erklärung.
const ROWS: Dictionary[String,Array] = {
	"foes": ["Gegner je Welle",1.0,0.25,4.0,0.05,"%","Mehr oder weniger Gegner in normalen Kämpfen, bei Eliten und Flüchen"],
	"waves": ["Zusätzliche Wellen",0,0,4,1,"","So viele Wellen mehr hat jeder Kampf"],
	"crowd": ["Höchstens je Welle",24,4,40,1,"","Obergrenze, egal was der Regler darüber sagt"],
	"shooters": ["Schützen je Welle",4,0,12,1,"","Irrlichter, Basilisken und Nixen. Die Karte selbst ändert sich ab der nächsten Nacht"],
	"notice": ["Gruppen wachen auf ab",1000,200,2400,20,"px","Höher heißt: Mehr Gruppen greifen gleichzeitig an. Ein Bild ist rund 1700 breit"],
	"patience": ["Ruhe bis zum Angriff",4.0,0.5,15.0,0.5,"s","Kämpft gerade niemand, kommt nach dieser Zeit die nächste Gruppe"],
	"plated": ["Gepanzerte je Welle",1,0,8,1,"","Ab Raum 5 der Altstadt, je Gebiet darunter einer mehr. 0 schaltet sie ab"],
	"rest": ["Nächste Welle bei",2,1,12,1,"übrig","So viele Gegner dürfen noch stehen, wenn die nächste Welle kommt. Nach Wellen unter fünf Gegnern ist es immer einer"],
	"gap": ["Vorlauf der Welle",1.15,0.4,4.0,0.05,"s","Zeit zwischen den Rissen im Boden und den Gegnern"],

	"life0": ["Leben Altstadt",1.0,0.1,5.0,0.05,"%","Normale Gegner im ersten Gebiet"],
	"life1": ["Leben Katakomben",1.0,0.1,5.0,0.05,"%","Normale Gegner im zweiten Gebiet"],
	"life2": ["Leben Siele",1.0,0.1,5.0,0.05,"%","Normale Gegner im dritten Gebiet"],
	"life_elite": ["Leben Eliten",1.0,0.1,5.0,0.05,"%","Alle Eliten, mit und ohne Namen"],
	"life_boss": ["Leben Bosse",1.0,0.1,5.0,0.05,"%","Zwischenbosse und Bosse"],
	"damage": ["Schaden Gegner",1.0,0.0,5.0,0.05,"%","Normale Gegner und Eliten"],
	"damage_boss": ["Schaden Bosse",1.0,0.0,5.0,0.05,"%","Zwischenbosse und Bosse"],
	"speed": ["Lauftempo",1.0,0.3,3.0,0.05,"%","Alle Gegner und Bosse"],
	"warning": ["Warnzeit",1.0,0.3,2.0,0.05,"%","Zeit zum Ausweichen vor jedem Angriff. Niedriger ist schwerer"],
	"commit": ["Schlag nicht zu stoppen",0.7,0.0,1.0,0.05,"%","Letzter Teil des Ausholens, in dem leichte Treffer den Angriff nicht mehr abbrechen"],
	"plate": ["Rüstung der Gepanzerten",1.0,0.1,5.0,0.05,"%","Anteil am eigenen Leben, je Gebiet darunter die Hälfte mehr. Solange sie hält, stoppen leichte Treffer den Gegner nicht"],
	"shots": ["Tempo der Geschosse",1.0,0.3,3.0,0.05,"%","Geschosse normaler Gegner und Bosse"],

	"power": ["Schaden von Elias",1.0,0.1,5.0,0.05,"%","Alles, was Gegner an Schaden abbekommen"],
	"walk": ["Lauftempo",1.0,0.5,2.0,0.05,"%","Nur das Laufen, nicht der Dash"],
	"grace": ["Schutz nach Treffer",0.6,0.0,2.0,0.05,"s","So lange trifft Elias danach nichts"],
	"dash": ["Dash lädt nach in",1.1,0.2,4.0,0.05,"s","Zeit je Ladung"],
	"chain": ["Silberkette lädt nach in",3.0,0.5,10.0,0.1,"s","Zeit je Wurf"],
	"start": ["Leben am Anfang",100,10,400,5,"LP","Gilt ab der nächsten Nacht, Talente kommen dazu"],

	"gold": ["Gold je Raum",1.0,0.0,5.0,0.05,"%","Lohn für geschaffte Räume"],
	"prices": ["Preise bei Marta",1.0,0.1,5.0,0.05,"%","Nachtmarkt und der Stand in der Zuflucht"],
	"luck": ["Glück bei Seltenheiten",0,-50,100,1,"","Höher bringt öfter seltene, epische und legendäre Funde"],
}
const TABS: Array[Array] = [
	["Menge",["foes","waves","crowd","shooters","plated","notice","patience","rest","gap"]],
	["Gegner",["life0","life1","life2","life_elite","life_boss","damage","damage_boss","speed","warning","commit","plate","shots"]],
	["Elias & Nacht",["power","walk","grace","dash","chain","start","gold","prices","luck"]],
]
# Werte eines einzelnen Gegners aus data/enemies.
const TRAITS: Dictionary[String,String] = {"life":"Leben","armor":"Rüstung","damage":"Schaden","speed":"Lauftempo","warning":"Warnzeit"}
const LOG := 9

# Nur Abweichungen vom Standard.
static var values: Dictionary[String,float] = {}
# Gegner -> Eigenschaft -> Wert.
static var foes: Dictionary = {}
# Die letzten Kämpfe dieser Sitzung, der neueste zuerst.
static var fights: Array[Dictionary] = []

static func value(key: String) -> float:
	return values.get(key,ROWS[key][1])

static func put(key: String, amount: float) -> void:
	amount = clampf(amount,ROWS[key][2],ROWS[key][3])
	if is_equal_approx(amount,ROWS[key][1]):
		values.erase(key)
	else:
		values[key] = amount

# Standard, kleinster und größter Wert, Schritt.
static func span(id: String, what: String) -> Array[float]:
	var base := float((load("res://data/enemies/%s.tres" % id) as EnemyData).get(what))
	match what:
		"life": return [base,1.0 if base < 500 else 10.0,base*5,1.0 if base < 500 else 10.0]
		"armor": return [base,0.0,maxf(200,base*4),1.0]
		"warning": return [base,0.2,2.5,0.01]
	return [base,1.0,base*4,1.0]

static func trait_of(id: String, what: String) -> float:
	return foes.get(id,{}).get(what,span(id,what)[0])

static func put_trait(id: String, what: String, amount: float) -> void:
	var limits := span(id,what)
	amount = clampf(amount,limits[1],limits[2])
	var own: Dictionary = foes.get_or_add(id,{})
	if is_equal_approx(amount,limits[0]):
		own.erase(what)
	else:
		own[what] = amount
	if own.is_empty():
		foes.erase(id)

static func changes() -> int:
	var count := values.size()
	for id: String in foes:
		count += foes[id].size()
	return count

static func reset() -> void:
	values.clear()
	foes.clear()

# Stellt einen Gegner beim Erscheinen ein. data ist schon seine eigene Kopie.
static func shape(id: String, data: EnemyData, area: int, elite := false) -> void:
	for what: String in foes.get(id,{}):
		data.set(what,foes[id][what])
	var boss := not data.second.is_empty()
	data.life = maxi(1,roundi(data.life*value("life_boss" if boss else ("life_elite" if elite or data.elite else "life%d" % area))))
	data.damage = roundi(data.damage*value("damage_boss" if boss else "damage"))
	data.speed *= value("speed")
	data.warning *= value("warning")

# Wellen eines Kampfraums nach den Reglern. Gerechnet wird immer von den ursprünglichen Wellen aus (Stop.plain).
static func muster(stop: MapGenerator.Stop) -> void:
	if stop.kind not in ["fight","elite","curse"]:
		return
	if not stop.plain.is_empty():
		stop.waves.assign(stop.plain[0])
		stop.roster.assign(stop.plain[1])
	if not (values.has("foes") or values.has("waves") or values.has("crowd") or values.has("shooters")):
		return
	stop.plain = [stop.waves.duplicate(),stop.roster.duplicate()]
	var dice := RandomNumberGenerator.new()
	dice.seed = hash([RunManager.run_seed,stop.area,stop.depth,stop.lane,"Menge"])
	# Neue Wellen kommen vor die alten, die letzte mit der Elite bleibt die letzte. Die Alben aus dem Koffer bleiben vorn.
	for i: int in int(value("waves")):
		var at := int(stop.ambush)
		var twin := dice.randi_range(at,stop.plain[1].size()-1)
		stop.waves.insert(at,stop.plain[0][twin])
		stop.roster.insert(at,PackedStringArray(Array(stop.plain[1][twin]).map(func(id: String) -> String: return id if id not in MapGenerator.CHAMPIONS.values() else MapGenerator.AREAS[stop.area].pool[0])))
	for turn: int in stop.waves.size():
		var types := PackedStringArray()
		var source := stop.roster[turn]
		var count := clampi(roundi(source.size()*value("foes")),1,int(value("crowd")))
		var shooters := 0
		for i: int in count:
			var id := source[i] if i < source.size() else source[dice.randi_range(0,source.size()-1)]
			if i >= source.size() and (id in MapGenerator.SOLO or id in MapGenerator.CHAMPIONS.values()):
				id = MapGenerator.AREAS[stop.area].minion
			if id in MapGenerator.SHOOTERS:
				shooters += 1
				if shooters > int(value("shooters")):
					id = MapGenerator.AREAS[stop.area].minion
			types.append(id)
		if count != source.size():
			stop.waves[turn] = MapGenerator.spread(count,dice)
		stop.roster[turn] = types

static func note(fight: Dictionary) -> void:
	fights.push_front(fight)
	fights.resize(mini(fights.size(),LOG))

# ---------- Speichern und weitergeben ----------

static func path() -> String:
	return SaveManager.path.get_basename()+"_balance.json"

static func store() -> void:
	if not GameState.loaded:
		return
	var file := FileAccess.open(path(),FileAccess.WRITE)
	if file:
		file.store_string(write())

static func restore() -> void:
	reset()
	if OS.is_debug_build() and FileAccess.file_exists(path()):
		read(FileAccess.get_file_as_string(path()))

static func write() -> String:
	return JSON.stringify({"werte":values,"gegner":foes},"  ")

# Übernimmt einen Text aus write(). Unbekanntes fällt weg. False, wenn es keiner ist, dann ändert sich nichts.
static func read(text: String) -> bool:
	var json := JSON.new()
	if json.parse(text) != OK or not json.data is Dictionary or not json.data.get("werte") is Dictionary or not json.data.get("gegner") is Dictionary:
		return false
	reset()
	for key: String in json.data.werte:
		if ROWS.has(key) and json.data.werte[key] is float:
			put(key,json.data.werte[key])
	for id: String in json.data.gegner:
		if json.data.gegner[id] is Dictionary and ResourceLoader.exists("res://data/enemies/%s.tres" % id):
			for what: String in json.data.gegner[id]:
				if TRAITS.has(what) and json.data.gegner[id][what] is float:
					put_trait(id,what,json.data.gegner[id][what])
	return true
