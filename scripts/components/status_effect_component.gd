class_name StatusEffectComponent
extends Node

# Unabhängige Laufzeiten pro Stapel.
var stacks: Dictionary[StringName, Dictionary] = {}

func add(kind: StringName, token: int, duration: float) -> void:
	if not stacks.has(kind):
		stacks[kind] = {}
	stacks[kind][token] = duration

func count(kind: StringName) -> int:
	return stacks.get(kind, {}).size()

func active(kind: StringName, token: int) -> bool:
	return stacks.get(kind, {}).has(token)

func _physics_process(delta: float) -> void:
	for kind: StringName in stacks:
		var times: Dictionary = stacks[kind]
		for token: int in times.keys():
			times[token] -= delta
			if times[token] <= 0:
				times.erase(token)
