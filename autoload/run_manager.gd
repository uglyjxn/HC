extends Node

var run_seed := RNG.RUN_SEED
var rows: Array[Array] = []
var current: MapGenerator.Stop
var gold := 0
var cleared := false
var pending_seed := -1

func begin() -> void:
	run_seed = pending_seed if pending_seed >= 0 else RNG.seeds.randi()
	pending_seed = -1
	RNG.reset(run_seed)
	rows = MapGenerator.generate()
	current = rows[0][0]
	current.visited = true
	cleared = false
	gold = 0

func advance(destination: MapGenerator.Stop) -> bool:
	if not cleared or destination not in current.exits:
		return false
	current = destination
	current.visited = true
	cleared = false
	return true

func claim(hero: Hunter) -> void:
	if cleared:
		return
	cleared = true
	match current.reward:
		0:
			gold += 40
		1:
			hero.health.maximum += 15
			hero.health.current += 15
		2:
			hero.stats.power += 0.1