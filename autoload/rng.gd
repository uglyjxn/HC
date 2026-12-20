extends Node

const RUN_SEED := 18800217
var combat := RandomNumberGenerator.new()
var cosmetic := RandomNumberGenerator.new()
var map := RandomNumberGenerator.new()
var rewards := RandomNumberGenerator.new()
var encounters := RandomNumberGenerator.new()
var seeds := RandomNumberGenerator.new()

func _ready() -> void:
	seeds.randomize()

func reset(value := RUN_SEED) -> void:
	combat.seed = value
	cosmetic.seed = value + 1
	map.seed = value + 2
	rewards.seed = value + 3
	encounters.seed = value + 4