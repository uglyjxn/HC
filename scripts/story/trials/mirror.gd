class_name MirrorTrial
extends RoomTrial

# Der andere Elias: das Spiegelbild der letzten Nacht. Jeder Gott, dessen Segen er noch trägt, gibt ihm einen Angriff.
const LIFE := 1600
const ATTACKS: Dictionary[String,String] = {
	"Wodan": "fan", "Perun": "blasts", "Morrígan": "blink", "Perchta": "spiral", "Veles": "swarm", "Brigid": "smash",
}
const WON: Array[String] = [
	"Der andere Elias: „Die Kapuze sitzt wirklich gerade. Nimm dir etwas, du brauchst es noch.“",
	"Der andere Elias: „Gut. Dann mache ich heute die Wäsche.“",
]

# Angriffe aus den Segen der letzten Nacht, höchstens drei zusätzlich zum Säbel.
static func patterns(build: BuildManager) -> PackedStringArray:
	var found := PackedStringArray(["claws","charge"])
	for item: BuildItem in build.catalog:
		if GameState.past.has(BuildManager.key(item)):
			for god: String in item.patron.split(" + "):
				if ATTACKS.has(god) and ATTACKS[god] not in found and found.size() < 6:
					found.append(ATTACKS[god])
					if found.size() % 2 == 1:
						found.append("claws")
	return found

func begin(room: OldTown) -> void:
	super.begin(room)
	var data := EnemyData.new()
	data.title = "Der andere Elias"
	data.line = "Er kennt jeden deiner Tricks"
	data.life = LIFE
	data.speed = 185
	data.damage = 16
	data.reach = 250
	data.warning = 0.62
	data.armor = 100
	data.elite = true
	data.tint = Color("8fb8ff")
	data.patterns = patterns(town.build)
	var unit := body(data,marker("Station"))
	unit.id = "doppel"
	(unit.get_node("Sprite").material as ShaderMaterial).set_shader_parameter("mirror",1.0)
	town.boss = unit
	Ink.spawn(unit.get_parent(),unit.position,"ring",Color("8fb8ff"),210,.6)
	town.remark.emit("Der andere Elias: „Nach dir. Ach nein, ich bin ja schon da.“")

func status() -> String:
	return "Elias gegen Elias"

func fell(enemy: Revenant) -> void:
	if enemy.id == "doppel":
		town.build.prepared = Encounters.remembered(town.build)
		complete("Bereit","Aus dem Spiegel",WON.pick_random(),true)
