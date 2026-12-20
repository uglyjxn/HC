extends Node

var base_memories := 0
var remaining := 480.0
var expired := false
var settled := false
var run_seed := RNG.RUN_SEED
var rows: Array[Array] = []
var current: MapGenerator.Stop
var gold := 0
var gold_bonus := 0.0
var receipt := ""
var cleared := false
var pending_seed := -1

func begin() -> void:
	run_seed = pending_seed if pending_seed >= 0 else RNG.seeds.randi()
	pending_seed = -1
	RNG.reset(run_seed)
	rows = MapGenerator.generate()
	base_memories = 0
	remaining = 480.0
	expired = false
	settled = false
	if "restless" in GameState.bells:
		for row: Array in rows:
			for stop: MapGenerator.Stop in row:
				stop.waves.append(stop.waves.back().duplicate())
	current = rows[0][0]
	current.visited = true
	cleared = false
	gold = GameState.level("pocket")*15
	gold_bonus = 0.0
	receipt = ""

func advance(destination: MapGenerator.Stop) -> bool:
	if not cleared or destination not in current.exits:
		return false
	current = destination
	current.visited = true
	cleared = false
	return true

func gold_value() -> int:
	return roundi(40 * (1.0 + gold_bonus * 0.01))

func claim(hero: Hunter) -> void:
	if cleared:
		return
	cleared = true
	base_memories += 5
	receipt = current.base_prize()
	match current.reward:
		0:
			gold += gold_value()
		1:
			hero.health.maximum += 15
			hero.health.current += 15
		2:
			hero.stats.power += 0.1

func payout() -> int:
	return roundi(base_memories*(1.0+GameState.points()*0.1))

func finish(victory: bool) -> void:
	if settled:
		return
	settled = true
	if victory:
		base_memories += 25
	GameState.settle(payout(),victory)

func leave() -> void:
	current = null
	rows.clear()
	gold = 0
	gold_bonus = 0
	base_memories = 0
	cleared = false
	expired = false
	receipt = ""