extends "res://scripts/rooms/arena.gd"

func _ready() -> void:
	RNG.reset()
	build_walls(self, [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,54,570),Rect2(1226,80,54,570),Rect2(564,175,152,56),Rect2(564,499,152,56)])
	hero = PLAYER.instantiate()
	hero.position = $PlayerStart.position
	$Entities.add_child(hero)
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func respawn() -> void:
	await get_tree().create_timer(1.4, false).timeout
	if not is_inside_tree() or hero.health.current <= 0:
		return
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position if hero.position.x < 640 else $PlayerStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)