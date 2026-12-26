class_name RoomTrial
extends Node2D

# Aufgabe einer Begegnung, bei der Elias zur Waffe greift. OldTown ruft tick() in jedem Bild und fell() bei jedem
# besiegten Gegner. Erst complete() öffnet die Türen. Ein gesicherter Raum beginnt wieder mit dem Gespräch.
const Ink := preload("res://district/ink.gd")
var town: OldTown
var over := false

func begin(room: OldTown) -> void:
	town = room

func tick(_dt: float) -> void:
	pass

func fell(_enemy: Revenant) -> void:
	pass

# Zeile oben links im HUD.
func status() -> String:
	return ""

# Bleibt die Figur der Begegnung im Raum stehen?
func stays() -> bool:
	return false

func hero() -> Hunter:
	return town.hero

func marker(id: String) -> Vector2:
	return town.layout.get_node(id).position

# Körper ohne Eintrag im Nachschlagewerk, für Kugel und Spiegelbild.
func body(data: EnemyData, at: Vector2) -> Revenant:
	# Erst hier geladen: als preload hinge die Szene im Kreis an den Skripten, die sie selbst braucht.
	var unit := (load("res://scenes/enemies/revenant.tscn") as PackedScene).instantiate() as Revenant
	unit.data = data
	unit.position = at
	unit.target = town.hero
	unit.paths = town.paths
	unit.collision_mask |= AbyssPit.LAYER
	town.get_node("Entities").add_child(unit)
	unit.build = town.build
	unit.health.setup(data.life,data.armor,data.elite)
	town.enemies.append(unit)
	unit.health.died.connect(town.on_kill.bind(unit))
	return unit

# offer: Auswahl danach ("" für keine), note: Quittung, line: Satz am unteren Bildrand.
func complete(offer: String, note: String, line: String, savor := false) -> void:
	if over:
		return
	over = true
	for unit: Revenant in town.enemies:
		unit.cancel_preview()
		Ink.spawn(unit.get_parent(),unit.position,"ring",Color("9fd8ff"),60,.4)
		unit.queue_free()
	town.enemies.clear()
	town.foe = null
	town.boss = null
	town.service_result = note
	if line:
		town.remark.emit(line)
	town.build.savor = savor
	town.finish_room(offer)
	town.build.savor = false
