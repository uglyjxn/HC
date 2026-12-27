class_name DashController
extends Node

const SPEED := 850.0
# Der Dash wird auf dem letzten Stück langsamer und geht dann weich ins Laufen über.
const EASE := 0.06
const EXIT := 550.0
const TAIL := 0.07
# So lange merkt sich das Spiel einen zu frühen Druck.
const BUFFER := 0.2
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
var tail := 0.0

# Jeden Physikschritt, auch im Kettenflug und in der Trefferpause.
func listen() -> void:
	if Input.is_action_just_pressed("dash"):
		buffer = BUFFER

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	tail = 0.0 if locked else maxf(0,tail-dt)
	if remaining > 0 and remaining <= dt and not locked:
		tail = TAIL
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	buffer = maxf(0, buffer - dt)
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
		tail = 0
		actor.push = Vector2.ZERO
		actor.health.immune = maxf(actor.health.immune, remaining)
	# Abgründe sperren auch im Dash.
	actor.collision_mask = (1 if remaining > 0 else 5) | AbyssPit.LAYER
	if remaining > 0:
		return direction*lerpf(EXIT,SPEED,minf(1.0,remaining/EASE))
	return (movement*actor.stats.speed).lerp(direction*EXIT,smoothstep(0.0,1.0,tail/TAIL))