class_name MarePattern
extends AttackPattern

# Der Nachtmahr: Er springt durch die Schatten zu Elias. Wo er eben noch stand, bleibt ein Schatten, der platzt.
# Ab der Hälfte seines Lebens springt er gleich zweimal.
const SIZE := 88.0
const AGAIN := 0.6

func range_for(actor: Revenant) -> float:
	return 560.0 if next(actor) == "haunt" else super(actor)

func prepare(actor: Revenant) -> void:
	if next(actor) != "haunt":
		super(actor)
		return
	clear()
	points.clear()
	kind = "haunt"
	index += 1
	area(actor,actor.target.position,SIZE)

func execute(actor: Revenant) -> void:
	if kind != "haunt":
		super(actor)
		return
	clear()
	jump(actor)
	actor.timer = 0.6
	if actor.health.current*2 <= actor.health.maximum:
		remaining = 1
		timer = AGAIN
		actor.timer += AGAIN
		mark(actor)

func jump(actor: Revenant) -> void:
	MareShade.leave(actor)
	Sound.play("blink",actor.global_position)
	land(actor)

func mark(actor: Revenant) -> void:
	points.clear()
	area(actor,actor.target.position,SIZE)
	(warnings.back() as HitboxComponent).fuse = AGAIN

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind != "haunt":
		return super(actor,dt)
	timer -= dt
	for warning: Node2D in warnings:
		if warning is HitboxComponent and warning.fuse > 0:
			warning.burnt += dt
	if remaining > 0 and timer <= 0:
		clear()
		actor.facing = actor.position.direction_to(points[0])
		jump(actor)
	return Vector2.ZERO
