class_name TheatreTrial
extends RoomTrial

# Vorhang auf: Elias spielt seinen letzten Tod nach, gegen eine Elite der Art, die ihn besiegt hat.
# Bosse waren dem Puppenspieler zu teuer, für sie springt der Kleindarsteller ein.
const EXTRA := "grave_guard"
# Allein auf der Bühne hält der Hauptdarsteller mehr aus als eine Elite in der Gruppe.
const STAGE := 6

# Wer auf der Bühne steht (Name der Gegnerdatei).
static func actor() -> String:
	var id := GameState.nemesis
	return id if star(id) else EXTRA

static func star(id: String) -> bool:
	var file := "res://data/enemies/%s.tres" % id
	return id != "" and ResourceLoader.exists(file) and (load(file) as EnemyData).second.is_empty()

# Wen der Puppenspieler ankündigt. Ohne einen Tod in der letzten Nacht wird improvisiert.
static func villain() -> String:
	var id := GameState.nemesis
	if id == "doppel":
		return "Sie selbst, in einer Doppelrolle"
	var file := "res://data/enemies/%s.tres" % id
	if id == "" or not ResourceLoader.exists(file):
		return "ein sehr begabter Kleindarsteller"
	var data := load(file) as EnemyData
	return data.title if data.second.is_empty() else data.title+", vertreten durch den Kleindarsteller"

static func role(town: OldTown) -> String:
	return town.catalog[actor()].title

static func models(town: OldTown) -> Array[String]:
	var data := town.catalog[actor()].duplicate() as EnemyData
	data.elite = true
	var found: Array[String] = [EnemySprite.model_for(data)]
	if "summon" in data.patterns:
		found.append(EnemySprite.model_for(town.catalog[RunManager.region().minion]))
	return found

func begin(room: OldTown) -> void:
	super.begin(room)
	var unit := town.spawn(actor(),marker("Station"),true)
	unit.health.setup(unit.data.life*STAGE,unit.data.armor,true)
	Ink.spawn(unit.get_parent(),unit.position,"ring",Color("ff5566"),190,.6)
	town.remark.emit("Der Puppenspieler: „Erster Akt, letzte Szene. Bitte!“")

func status() -> String:
	return "Der Tod des Elias Dorn   ·   letzter Akt"

func fell(enemy: Revenant) -> void:
	if enemy.data.elite and not enemy.minion:
		complete(prize(),"Tosender Applaus","Der Puppenspieler: „So stand das nicht im Text! Zugabe! Nein, bitte keine Zugabe!“",true)

# Lohn eines Elite-Raums.
static func prize() -> String:
	return "Augment"
