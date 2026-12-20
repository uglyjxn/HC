class_name StatsComponent
extends Node

var speed := 260.0
var power := 1.0
var crit := 0.05

func roll(base: int) -> int:
	return roundi(base * power * (1.5 if RNG.combat.randf() < crit else 1.0))
