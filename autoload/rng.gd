extends Node

const RUN_SEED := 18800217
var combat := RandomNumberGenerator.new()
var cosmetic := RandomNumberGenerator.new()

func reset() -> void:
	combat.seed = RUN_SEED
	cosmetic.seed = RUN_SEED + 1
