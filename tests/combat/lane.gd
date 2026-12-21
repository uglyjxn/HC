extends Node

# Die Silberlanze trifft auch Gegner etwas neben der Blickrichtung,
# und gezielt wird von Brusthöhe aus.
func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	var room: Node = main.get_node("Room")
	var hero: Hunter = room.hero
	var foe: Revenant = room.foe
	hero.stats.crit = 0
	hero.attack.weapon = load("res://data/weapons/silver_spear.tres")
	await frames(2)
	assert(PlayerInput.CHEST.y < -60)
	# 26° neben der Blickrichtung: der alte 36°-Kegel hätte verfehlt.
	foe.position = hero.position + Vector2(100, -48)
	foe.health.setup(200)
	hero.attack.strike(hero, 0)
	await frames(3)
	assert(foe.health.current < 200)
	var before := foe.health.current
	# Hinter dem Jäger trifft der Stoß nicht.
	foe.position = hero.position + Vector2(-90, 0)
	hero.attack.strike(hero, 1)
	await frames(3)
	assert(foe.health.current == before)
	print("PASS: lance lane chest aim")
	get_tree().quit()
