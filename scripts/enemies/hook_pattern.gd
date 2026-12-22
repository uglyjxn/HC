class_name HookPattern
extends AttackPattern

# Der Hakenmann: Sein Bootshaken zieht Elias heran und damit gern durch die Rinne.
# Geht er daneben, sitzt er im Rost fest, und der Rücken ist frei. Die Flut reißt auch ihn um.
const OWN: Array[String] = ["hook","smash","tide"]
const LENGTH := 540.0
const FLY := 1500.0
const GRIP := 46.0
const CHOP := 125.0
const REACH := 100.0
const STUCK := 1.7
const SOAK := 90
var hook: BoatHook
# Jede Flut wirft ihn nur einmal um.
var soaked := false

func range_for(actor: Revenant) -> float:
	match next(actor):
		"smash": return 185
		"hook": return LENGTH-60
	return super.range_for(actor)

func clear() -> void:
	super.clear()
	if is_instance_valid(hook):
		hook.queue_free()
	hook = null

func channel(actor: Revenant) -> SluiceChannel:
	return actor.build.town.layout.channel if actor.build else null

func prepare(actor: Revenant) -> void:
	if channel(actor) and not channel(actor).flooding():
		soaked = false
	if next(actor) not in OWN:
		super.prepare(actor)
		return
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	match kind:
		"hook":
			ray(actor,actor.facing,GRIP)
			var line := warnings.back() as Line2D
			line.points = PackedVector2Array([actor.position,actor.position+actor.facing*LENGTH])
		"smash": area(actor,actor.position+actor.facing*REACH,CHOP)
		"tide": area(actor,actor.position,120)

func execute(actor: Revenant) -> void:
	if kind not in OWN:
		super.execute(actor)
		return
	clear()
	timer = 0
	match kind:
		"hook":
			hook = BoatHook.new()
			hook.position = actor.position
			hook.heading = actor.facing
			actor.get_parent().add_child(hook)
			actor.timer = LENGTH/FLY+0.7
		"smash":
			strike_at(actor,points[0],CHOP)
			actor.timer = 1.0
		"tide":
			strike_at(actor,actor.position,120)
			if channel(actor):
				channel(actor).call_flood()
			actor.timer = 0.7

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind not in OWN:
		return super.advance(actor,dt)
	if kind != "hook" or not is_instance_valid(hook) or hook.done:
		return Vector2.ZERO
	hook.length += FLY*dt
	var hero := actor.target
	var tip := actor.position+hook.heading*hook.length
	if hero.health.immune <= 0 and hero.position.distance_to(tip) < GRIP+22:
		hook.done = true
		hook.caught = hero
		hero.receive(actor.data.damage,Vector2.ZERO)
		# Bis kurz vor seine Füße: Der Rückstoß bremst mit 1650 je Sekunde².
		var haul := maxf(0,hero.position.distance_to(actor.position)-95)
		hero.push = hero.position.direction_to(actor.position)*sqrt(2*1650*haul)
		actor.timer = 0.75
	elif hook.length >= LENGTH:
		hook.done = true
		hook.length = LENGTH
		stick(actor)
	return Vector2.ZERO

func stick(actor: Revenant) -> void:
	actor.stranded = STUCK
	actor.timer = STUCK
	preload("res://district/ink.gd").spawn(actor.get_parent(),actor.position+hook.heading*LENGTH,"ring",Color("ffd27a"),60,.4)

func washed(actor: Revenant) -> void:
	if soaked:
		return
	soaked = true
	actor.strand(2.2)
	actor.receive(SOAK,Vector2.ZERO)
	# Er fängt sich am Ufer.
	actor.position = Vector2(actor.position.x,channel(actor).middle(actor.position.x).y)+channel(actor).bank(actor.position)*(channel(actor).width*0.5+34)
