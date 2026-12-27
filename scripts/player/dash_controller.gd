class_name DashController
extends Node

var infinite := false
var maximum := 2
var charges := 2
var remaining := 0.0
var window := 0.0
var refill := 0.0
var direction := Vector2.ZERO
var buffer := 0.0
# Im Sprung wartet der Dash bis zur Landung.
var locked := false

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	buffer = maxf(0, buffer - dt)
	# Dash-Druck kurz merken, falls gerade ein Dash läuft oder keine Ladung bereit ist.
	if Input.is_action_just_pressed("dash"):
		buffer = 0.12
	if infinite:
		charges = maximum
	if charges < maximum:
		refill += dt
		if refill >= Tuning.value("dash"):
			charges += 1
			refill = 0
	if buffer > 0 and charges > 0 and remaining == 0 and not locked:
		buffer = 0
		charges -= 1
		direction = movement.normalized() if movement.length() else actor.facing
		remaining = 0.16
		if actor.build:
			actor.build.executor.fire("dash",actor)
		window = 0.34
		actor.push = Vector2.ZERO
		actor.health.immune = maxf(actor.health.immune, remaining)
	# Abgründe sperren auch im Dash.
	actor.collision_mask = (1 if remaining > 0 else 5) | AbyssPit.LAYER
	return direction * 850 if remaining > 0 else movement * actor.stats.speed