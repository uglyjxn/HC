class_name StatsComponent
extends Node

var speed := 260.0
var power := 1.0
var crit := 0.05
# War der letzte Wurf kritisch?
var critical := false

func roll(base: int) -> int:
	critical = RNG.combat.randf() < crit
	return roundi(base * power * (1.5 if critical else 1.0))
