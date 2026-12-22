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

var serial := 0
var tick := 0.5

func stack(kind: StringName, amount: int, duration: float, cap: int) -> void:
	for i: int in amount:
		if count(kind) >= cap:
			stacks[kind].erase(stacks[kind].keys()[0])
		serial += 1
		add(kind,serial,duration)

func extend(kind: StringName, duration: float) -> void:
	for token: int in stacks.get(kind,{}):
		stacks[kind][token] += duration

func _physics_process(delta: float) -> void:
	tick -= delta
	if tick <= 0:
		tick += 0.5
		var fighter := get_parent() as Fighter
		var poison := count(&"poison") * 2 * fighter.potency(&"poison")
		var amount := count(&"burn") * 3 * fighter.potency(&"burn")
		if fighter.build and fighter.collision_layer == 4:
			if count(&"frost"):
				poison *= fighter.build.multiplier("frost_poison")
			amount = (amount + poison) * fighter.build.hero.stats.force()
		else:
			amount += poison
		if amount > 0:
			fighter.receive(roundi(amount),Vector2.ZERO,false,true)
	for kind: StringName in stacks:
		# Seelengeleit: Raserei läuft nicht ab, solange ein vergifteter Gegner lebt.
		if kind == &"rage" and get_parent().build and get_parent().build.executor.escorted():
			continue
		var times: Dictionary = stacks[kind]
		for token: int in times.keys():
			times[token] -= delta
			if times[token] <= 0:
				times.erase(token)