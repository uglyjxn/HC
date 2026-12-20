class_name DashController
extends Node

var infinite := false
var maximum := 2
var charges := 2
var remaining := 0.0
var window := 0.0
var refill := 0.0
var direction := Vector2.ZERO

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	if infinite:
		charges = maximum
	if charges < maximum:
		refill += dt
		if refill >= 1.1:
			charges += 1
			refill = 0
	if Input.is_action_just_pressed("dash") and charges > 0 and remaining == 0:
		charges -= 1
		direction = movement.normalized() if movement.length() else actor.facing
		remaining = 0.16
		if actor.build:
			actor.build.executor.fire("dash",actor)
		window = 0.34
		actor.push = Vector2.ZERO
		actor.health.immune = maxf(actor.health.immune, remaining)
	actor.collision_mask = 1 if remaining > 0 else 5
	return direction * 850 if remaining > 0 else movement * actor.stats.speed