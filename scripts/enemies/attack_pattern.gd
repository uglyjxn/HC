class_name AttackPattern
extends RefCounted

var kind := ""
var points: Array[Vector2] = []
var headings: Array[Vector2] = []
var warnings: Array[Node2D] = []
var radius := 0.0
var arc := 360.0
var phase := 1
var index := 0
var timer := 0.0
var remaining := 0
# Zählt die Sprünge des Walzers, damit das Bild jeden neu ansetzt.
var beat := 0
var bells: Array[TollBell] = []
const WALTZ_STEP := 0.62
const TOLL_STEP := 0.42
const TOLL_FUSE := 0.85
const TOLL_SIZE := 84.0
const SWEEP := 3.6
const SONG := 1.6
const PULL := 165.0
# Bei diesem Lebensanteil beginnt die Zugabe.
const ENCORE := 0.2

# Angriffsfolgen der Akte und die Lebensanteile, bei denen der nächste beginnt.
static func acts(data: EnemyData) -> Array[PackedStringArray]:
	var found: Array[PackedStringArray] = [data.patterns]
	for sequence: PackedStringArray in [data.second,data.third,data.encore]:
		if not sequence.is_empty():
			found.append(sequence)
	return found

static func marks(data: EnemyData) -> Array[float]:
	var found: Array[float] = []
	match acts(data).size()-int(not data.encore.is_empty()):
		2: found = [0.5]
		3: found = [0.7,0.35]
	if not data.encore.is_empty():
		found.append(ENCORE)
	return found

func clear() -> void:
	for warning: Node2D in warnings:
		if is_instance_valid(warning):
			warning.queue_free()
	warnings.clear()
	bells.clear()
	remaining = 0

func update_phase(actor: Revenant) -> void:
	if actor.health.current <= 0:
		return
	var act := 1
	for mark: float in marks(actor.data):
		if actor.health.current <= actor.health.maximum*mark:
			act += 1
	if act > phase:
		phase = act
		preload("res://district/ink.gd").spawn(actor.get_parent(),actor.position,"ring",Color("ef285e"),185,.66)
		index = 0
		actor.turn(phase)

func next(actor: Revenant) -> String:
	var sequence := acts(actor.data)[phase-1]
	return sequence[index % sequence.size()]

func range_for(actor: Revenant) -> float:
	match next(actor):
		"bite","claws": return minf(110,actor.data.reach-18)
		"howl","croak": return 175
		"stomp": return 140
	return actor.data.reach-18

func area(actor: Revenant, at: Vector2, size: float, angle := 360.0) -> void:
	radius = size
	arc = angle
	points.append(at)
	var warning := HitboxComponent.create(actor,actor.facing,size,angle,0,0,true)
	warning.position = at
	warnings.append(warning)

func ray(actor: Revenant, direction: Vector2, width := 5.0) -> void:
	headings.append(direction)
	var line := Line2D.new()
	actor.get_parent().add_child(line)
	line.points = PackedVector2Array([actor.position,actor.position+direction*(370 if kind == "charge" else 670)])
	line.width = width
	line.width_curve=Curve.new()
	line.width_curve.add_point(Vector2(0,1))
	line.width_curve.add_point(Vector2(.85,.85))
	line.width_curve.add_point(Vector2(1,.02))
	for i in 4:
		var chevron:=Line2D.new()
		line.add_child(chevron)
		chevron.position=line.points[0].lerp(line.points[1],.18+i*.22)
		chevron.rotation=direction.angle()
		chevron.points=PackedVector2Array([Vector2(-9,-7),Vector2.ZERO,Vector2(-9,7)])
		chevron.width=2.2
		chevron.default_color=Color("ff907d")
	line.default_color = Color("ff465a98")
	warnings.append(line)

func prepare(actor: Revenant) -> void:
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	var aim := actor.target.position
	match kind:
		"shot","fan","spiral":
			var count := 1 if kind == "shot" else (5 if kind == "fan" else 14)
			if actor.data.elite and kind == "shot":
				count = 3
			for i: int in count:
				var spread := i*TAU/count if kind == "spiral" else (i-(count-1)*0.5)*0.23
				ray(actor,actor.facing.rotated(spread))
		"summon":
			if actor.build and actor.build.town.minions() < 3:
				area(actor,actor.build.town.summon_point(),34)
			else:
				kind = "shot"
				ray(actor,actor.facing)
		"charge":
			ray(actor,actor.facing,46)
		"hands":
			clock(actor,true)
		"toll":
			toll(actor,aim)
		"leap","blink","waltz":
			area(actor,aim,86)
		"swarm":
			area(actor,aim,110)
			for i: int in 8:
				ray(actor,Vector2.from_angle(i*TAU/8))
		"blasts":
			for i: int in 5:
				area(actor,aim+Vector2.from_angle(i*TAU/5)*103,78)
			area(actor,aim,65)
		"howl","croak": area(actor,actor.position,210)
		"stomp": area(actor,actor.position,165)
		"song": ray(actor,actor.facing,26)
		"smash": area(actor,actor.position,actor.data.reach)
		"claws": area(actor,actor.position,150,155)
		_: area(actor,actor.position,actor.data.reach,145 if actor.data.elite else 105)

func strike(actor: Revenant) -> void:
	for point: Vector2 in points:
		var hit := HitboxComponent.create(actor,actor.facing,radius,arc,actor.data.damage,260 if kind == "smash" else 190)
		hit.position = point

func shoot(actor: Revenant, heading: Vector2) -> void:
	var shot := EnemyProjectile.new()
	actor.get_parent().add_child(shot)
	shot.launch(actor,heading)

func execute(actor: Revenant) -> void:
	clear()
	timer = 0
	match kind:
		"summon":
			actor.build.town.summon(points[0])
		"shot","fan":
			for heading: Vector2 in headings:
				shoot(actor,heading)
		"spiral":
			remaining = headings.size()
			actor.timer = 1.65
		"charge":
			timer = 0.4
			actor.timer = 0.78
		"swarm":
			for heading: Vector2 in headings:
				shoot(actor,heading)
			strike(actor)
		"blink","leap":
			# Die markierte Landefläche bleibt beim Ausweichen stehen.
			land(actor)
		"waltz":
			land(actor)
			remaining = 2
			timer = WALTZ_STEP
			actor.timer = WALTZ_STEP*2+0.6
			mark_step(actor)
		"hands":
			clock(actor,false)
			actor.timer = SWEEP+0.35
		"toll":
			strike_at(actor,actor.target.position if points.is_empty() else points[0],TOLL_SIZE)
			remaining = 7
			actor.timer = TOLL_STEP*7+TOLL_FUSE
		"song":
			remaining = 4
			actor.timer = SONG
		"claws":
			strike(actor)
			timer = 0.32
			remaining = 2
			actor.timer = 1.18
			area_repeat(actor)
		_: strike(actor)

# Springt auf die markierte Fläche und schlägt dort zu.
func land(actor: Revenant) -> void:
	var goal := points[0]
	if goal.distance_to(actor.target.position) < 34:
		goal -= actor.facing*38
	if not actor.test_move(Transform2D(0.0,goal),Vector2.ZERO,null,0.08,true):
		actor.position = goal
	strike(actor)

func strike_at(actor: Revenant, at: Vector2, size: float) -> void:
	HitboxComponent.create(actor,actor.facing,size,360,actor.data.damage,190).position = at

# Walzer: Der nächste Schritt wird markiert, bevor Severin ihn tanzt.
func mark_step(actor: Revenant) -> void:
	points.clear()
	area(actor,actor.target.position,86)
	(warnings.back() as HitboxComponent).fuse = WALTZ_STEP

# Das Lied der Nixe zieht Elias zur Rinne, ohne Rinne zu ihr. Gehen ist stärker als das Lied.
func lure(actor: Revenant) -> void:
	var hero := actor.target
	if hero.position.distance_to(actor.position) > actor.data.reach+120 or hero.dash.remaining > 0:
		return
	var channel: SluiceChannel = actor.build.town.layout.channel if actor.build else null
	var goal := channel.middle(hero.position.x) if channel else actor.position
	if hero.position.distance_to(goal) > 20 and hero.push.length() < PULL+40:
		hero.push = hero.position.direction_to(goal)*PULL

# Die Flut hat ihn in der Rinne erwischt. Nur große Gegner überstehen das.
func washed(_actor: Revenant) -> void:
	pass

# Uhrzeiger um Severin. Als Vorschau zeigen sie nur, wo sie stehen und wohin sie laufen.
func clock(actor: Revenant, preview: bool) -> void:
	var dial := ClockHands.new()
	dial.setup(actor,-1.0 if index % 2 == 0 else 1.0,preview)
	actor.get_parent().add_child(dial)
	warnings.append(dial)

func toll(actor: Revenant, at: Vector2) -> void:
	var bell := TollBell.new()
	bell.position = at
	bell.radius = TOLL_SIZE
	bell.fuse = TOLL_FUSE
	# Die erste Glocke fällt mit dem Ende der Warnzeit.
	if actor.state == Revenant.State.ATTACK:
		bells.append(bell)
	else:
		points.append(at)
		bell.actor = actor
	actor.get_parent().add_child(bell)
	warnings.append(bell)

func area_repeat(actor: Revenant) -> void:
	var warning := HitboxComponent.create(actor,actor.facing,radius,arc,0,0,true)
	warning.position = points[0]
	warnings.append(warning)

func advance(actor: Revenant, dt: float) -> Vector2:
	timer -= dt
	if kind == "hands" and not warnings.is_empty():
		var dial := warnings[0] as ClockHands
		if dial.sweep(dt) > SWEEP:
			clear()
		elif dial.touches(actor.target.position):
			actor.target.receive(roundi(actor.data.damage*actor.weakness()),dial.shove(actor.target.position)*240)
		return Vector2.ZERO
	for bell: TollBell in bells.duplicate():
		bell.age += dt
		if bell.age >= bell.fuse:
			strike_at(actor,bell.position,bell.radius)
			bells.erase(bell)
			warnings.erase(bell)
			bell.queue_free()
	for warning: Node2D in warnings:
		if warning is HitboxComponent and warning.fuse > 0:
			warning.burnt += dt
	if kind == "charge" and timer > 0:
		if actor.position.distance_to(actor.target.position) < 46:
			var hit := HitboxComponent.create(actor,actor.facing,46,360,actor.data.damage,350)
			hit.life = 0.06
			timer = 0
			return Vector2.ZERO
		return actor.facing*925
	if kind == "song":
		lure(actor)
	if remaining > 0 and timer <= 0:
		if kind == "song":
			preload("res://district/ink.gd").spawn(actor.get_parent(),actor.position,"ring",Color("ff9cd0"),120+(4-remaining)*70,.55)
			timer = SONG/4
		elif kind == "spiral":
			shoot(actor,headings[headings.size()-remaining])
			timer = 0.075
		elif kind == "toll":
			toll(actor,actor.target.position+actor.target.velocity*0.22)
			timer = TOLL_STEP
		elif kind == "waltz":
			for warning: Node2D in warnings:
				warning.queue_free()
			warnings.clear()
			actor.facing = actor.position.direction_to(points[0])
			land(actor)
			beat += 1
			timer = WALTZ_STEP
			if remaining > 1:
				mark_step(actor)
		elif kind == "claws":
			for warning: Node2D in warnings:
				warning.queue_free()
			warnings.clear()
			strike(actor)
			timer = 0.32
			if remaining > 1:
				area_repeat(actor)
		remaining -= 1
	return Vector2.ZERO
