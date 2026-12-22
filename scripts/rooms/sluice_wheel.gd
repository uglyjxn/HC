class_name SluiceWheel
extends Node

# Schleusenrad: Ein Hieb darauf (oder Benutzen) holt die Flut, wann Elias sie braucht.
const REACH := 135.0
var prop: CourtProp
var town: OldTown
var spin := 0.0

static func attach(room: OldTown, wheel: CourtProp) -> SluiceWheel:
	var node := SluiceWheel.new()
	node.prop = wheel
	node.town = room
	wheel.add_child(node)
	room.hero.attack.struck.connect(node.struck)
	return node

func near() -> bool:
	return town.hero.position.distance_to(prop.position) < REACH

func struck(_index: int) -> void:
	if near() and town.hero.facing.dot(town.hero.position.direction_to(prop.position)) > 0.1:
		turn()

func turn() -> void:
	if RunManager.cleared or town.wave == 0 or not town.layout.channel.call_flood():
		return
	spin = 0.5
	preload("res://district/ink.gd").spawn(town.get_node("Entities"),prop.position,"ring",Color("7ff0d0"),130,.5)

func _process(dt: float) -> void:
	if near() and Input.is_action_just_pressed("interact"):
		turn()
	spin = maxf(0,spin-dt)
	prop.sprite.rotation = sin(spin*42)*spin*0.09
