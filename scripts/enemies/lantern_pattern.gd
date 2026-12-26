class_name LanternPattern
extends AttackPattern

# Die Laternenfrau: Drei Lichter kreisen um sie. Mal schießen sie nacheinander auf Elias,
# mal fliegen sie im weiten Kreis nach außen und wieder zurück.
const COUNT := 3
const ORBIT := 74.0
const WIDE := 225.0
const WHIRL := 1.5
const PAUSE := 0.2
const TOUCH := 32.0
var lights: Array[LanternLight] = []
var turn := 0.0
var volleys := 0

func update_phase(actor: Revenant) -> void:
	if lights.is_empty():
		for i: int in COUNT:
			var light := LanternLight.new()
			actor.get_parent().add_child(light)
			lights.append(light)
			actor.health.died.connect(light.queue_free)
			actor.tree_exiting.connect(light.queue_free)
	var dt := actor.get_physics_process_delta_time()*(actor.build.executor.pace(actor) if actor.build else 1.0)
	var busy := actor.state in [Revenant.State.TELEGRAPH,Revenant.State.ATTACK]
	var whirling := kind == "whirl" and actor.state == Revenant.State.ATTACK
	# Beim Zielen stehen die Lichter still, sonst stimmen die Linien am Boden nicht.
	turn += dt*(4.6 if whirling else (0.0 if busy and kind == "volley" else 1.9))
	var far := ORBIT
	if whirling:
		far = lerpf(ORBIT,WIDE,sin(PI*clampf(1.0-actor.timer/WHIRL,0,1)))
	for i: int in COUNT:
		lights[i].position = actor.position+Vector2.from_angle(turn+TAU*i/COUNT)*far
		lights[i].glow = move_toward(lights[i].glow,float(busy),dt*3)
		lights[i].visible = actor.health.current > 0
	if whirling:
		for light: LanternLight in lights:
			if light.position.distance_to(actor.target.position) < TOUCH:
				actor.target.receive(roundi(actor.data.damage*1.4*actor.weakness()),actor.position.direction_to(actor.target.position)*240)

func range_for(actor: Revenant) -> float:
	return 260.0 if next(actor) == "whirl" else super(actor)

func prepare(actor: Revenant) -> void:
	if next(actor) not in ["volley","whirl"]:
		super(actor)
		return
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	if kind == "whirl":
		area(actor,actor.position,WIDE+TOUCH*0.5)
		return
	for light: LanternLight in lights:
		ray(actor,light.position.direction_to(actor.target.position))
		var line := warnings.back() as Line2D
		line.position = light.position-actor.position

func execute(actor: Revenant) -> void:
	if kind not in ["volley","whirl"]:
		super(actor)
		return
	clear()
	if kind == "whirl":
		actor.timer = WHIRL
		return
	timer = 0
	# Ab der Hälfte ihres Lebens schießt jedes Licht zweimal.
	remaining = COUNT*(2 if actor.health.current*2 <= actor.health.maximum else 1)
	volleys = remaining
	actor.timer = PAUSE*remaining+0.5

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind not in ["volley","whirl"]:
		return super(actor,dt)
	timer -= dt
	if kind == "volley" and remaining > 0 and timer <= 0:
		var shot := volleys-remaining
		var light := lights[shot % COUNT]
		# Die zweite Runde zielt neu.
		var bolt := EnemyProjectile.new()
		actor.get_parent().add_child(bolt)
		bolt.launch(actor,headings[shot] if shot < COUNT else light.position.direction_to(actor.target.position))
		bolt.position = light.position
		remaining -= 1
		timer = PAUSE
	return Vector2.ZERO
