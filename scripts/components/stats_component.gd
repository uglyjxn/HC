class_name StatsComponent
extends Node

var speed := 260.0
var power := 1.0
# Vorübergehende Schwäche, z. B. durch die Tränen des Engels.
var burden := 1.0
# Goldzahn: mehr Schaden, je voller die Tasche (RunManager.greed).
var greed := 1.0
var crit := 0.05
# War der letzte Wurf kritisch?
var critical := false

func force() -> float:
	return power * burden * greed

func roll(base: int) -> int:
	critical = RNG.combat.randf() < crit
	return roundi(base * force() * (1.5 if critical else 1.0))
