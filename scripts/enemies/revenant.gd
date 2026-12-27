class_name Revenant
extends Fighter

# Ein Boss beginnt seinen nächsten Akt.
signal act_changed(act: int)

# Nur Schützen weichen nach dem Angriff zurück. Stürmer und Springer bleiben dran.
const RANGED: Array[String] = ["shot","fan","summon","spiral","blasts","swarm"]
enum State { IDLE, CHASE, TELEGRAPH, ATTACK, STUNNED, DEAD }
@export var data: EnemyData
# Name der Datei in data/enemies.
var id := ""
# Aufgabe einer Begegnung: liefert statt Angriff und Verfolgung die Geschwindigkeit. errand(gegner, dt) -> Vector2
var errand: Callable
# Ziel anstelle von Elias (Martas Stand), bis Elias ihn trifft.
var quarry: Node2D
var state := State.IDLE
var timer := 0.8
var paths: AStarGrid2D
var target: Hunter
var pattern := AttackPattern.new()
var minion := false
# Wartet mit seiner Gruppe im Lager, bis OldTown.notice sie weckt.
var dozing := false
var squad := -1
# Gestrandet oder festgehakt: So lange zählt jeder Treffer doppelt.
var stranded := 0.0
# Schwimmt gerade in der gefluteten Rinne (nur für die Darstellung).
var submerged := false
const CHAIN := 1.5
# Drehung eines Gepanzerten in Bogenmaß je Sekunde. Wer schnell ist, kommt in seinen Rücken.
const PLOD := 2.2
# So lange ist ein großer Boss zwischen zwei Akten unverwundbar.
const TURN := 1.7
# Kurzer Anlauf und kurzes Auslaufen beim Verfolgen, in Sekunden bis zum vollen Tempo.
const START := 0.16
const HALT := 0.08
var drive := Vector2.ZERO

func _ready() -> void:
	if data.brain:
		pattern = data.brain.new()
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	# Normale Gegner kommen nach dem Erscheinen schneller in Gang als Bosse.
	if data.second.is_empty():
		timer = 0.35
	health.died.connect(die)

func cancel_preview() -> void:
	pattern.clear()

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

# Aktwechsel: Severin löst sich auf, steht wieder in der Mitte des Tors und schiebt Elias zurück.
func turn(act: int) -> void:
	act_changed.emit(act)
	if build and data.barks.size() > act:
		build.town.bark.emit(data.barks[act-1])
	var encore := act == AttackPattern.acts(data).size() and not data.encore.is_empty()
	if encore:
		# Für die Zugabe legt er noch einmal Rüstung an und holt schneller aus.
		health.max_armor = maxi(health.max_armor,ceili(health.maximum*0.1))
		health.armor = ceili(health.maximum*0.1)
		data.warning *= 0.85
	if data.third.is_empty() and not encore:
		return
	cancel_preview()
	state = State.IDLE
	timer = TURN
	push = Vector2.ZERO
	health.immune = TURN
	if build:
		position = build.town.layout.get_node("Station").position
	for shot: Node in get_parent().get_children():
		if shot is EnemyProjectile:
			shot.queue_free()
	preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ffc861"),260,.9)
	if position.distance_to(target.position) < 230:
		target.push = position.direction_to(target.position)*620

# Die Flut ist weg, er liegt auf dem Trockenen.
func strand(seconds: float) -> void:
	cancel_preview()
	state = State.STUNNED
	timer = seconds
	stranded = seconds
	preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ffe28a"),70,.4)

func receive(base: int, impulse: Vector2, slam := false, secondary := false, armor_scale := 1.0) -> void:
	if dozing and build:
		build.town.rouse(squad)
	if not secondary:
		quarry = null
	if stranded > 0:
		base *= 2
	if data.shell > 0 and impulse != Vector2.ZERO:
		base = roundi(base*(CHAIN if impulse.dot(facing) > 0 else 1.0-data.shell))
	super.receive(base,impulse,slam,secondary,armor_scale)

# Rinne, solange die Flut ruft und er darin zu Hause ist.
func water() -> SluiceChannel:
	if not data.swims or build == null or build.town.layout.channel == null or not build.town.layout.channel.calling():
		return null
	return build.town.layout.channel

# Beim Grollen hinein, danach mit der Strömung auf Elias' Höhe. Zuschlagen kann er auch von dort.
func swim(channel: SluiceChannel) -> Vector2:
	var berth := channel.middle(position.x)
	if not channel.holds(position):
		if absf(channel.locate(position).y) < channel.breadth()*0.5:
			# Unter dem Steg hindurch.
			return channel.along(position.x)*signf(target.position.x-position.x)*stats.speed
		var heading := position.direction_to(berth)
		return pursuit(berth,heading)*stats.speed*1.35
	if not channel.flooding():
		return Vector2.ZERO
	var ahead := target.position.x-position.x
	if absf(ahead) < 24:
		return Vector2.ZERO
	var next := channel.middle(position.x+signf(ahead)*40)
	return position.direction_to(next)*stats.speed*1.7

func fall() -> void:
	if data.second.is_empty():
		super.fall()

# Nach dem ersten Drittel des Ausholens zieht er seinen Schlag durch: Leichte Treffer schaden, halten ihn
# aber nicht mehr auf. Eliten mit Namen ziehen ihn von Anfang an durch. Schwere Hiebe, Wandstöße und Betäubungen brechen den Angriff weiter ab.
# Solange seine Rüstung hält, steckt ein Gepanzerter leichte Treffer immer weg.
func committed(duration: float) -> bool:
	if duration >= 0.2 or blow.length() > 400:
		return false
	return guarded() or state == State.TELEGRAPH and (data.alias != "" or timer < data.warning*Tuning.value("commit"))

# Eliten stoppt mit Rüstung ohnehin nichts (Fighter.receive), Bosse nie.
func guarded() -> bool:
	return health.armor > 0 and not health.elite and data.second.is_empty()

# Ein Spezial unterbricht auch einen Gepanzerten, egal wie weit es stößt.
func rattle() -> void:
	if guarded():
		stagger(0.25)

func stagger(duration: float) -> void:
	if not data.second.is_empty():
		push *= 0.1
		return
	if committed(duration):
		push *= 0.25
		return
	cancel_preview()
	# Ein kurzer Treffer verkürzt keine längere Betäubung.
	timer = maxf(timer,duration) if state == State.STUNNED else duration
	state = State.STUNNED

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	pattern.update_phase(self)
	stranded = maxf(0,stranded-dt)
	if hold > 0:
		hold -= dt
		# Warnung und Schlag laufen weiter, sonst stimmen die roten Flächen nicht mehr.
		# Und ein Gepanzerter läuft weiter.
		if state in [State.IDLE,State.CHASE,State.STUNNED] and not guarded():
			return
	var channel := water()
	submerged = channel != null and channel.flooding() and channel.holds(position)
	var pace := build.executor.pace(self) if build else 1.0
	if pace == 0:
		travel(Vector2.ZERO,dt)
		return
	if dozing:
		facing = facing.lerp(position.direction_to(target.position),minf(1.0,dt*2.0)).normalized()
		travel(Vector2.ZERO,dt)
		return
	timer -= dt*pace
	var motion := Vector2.ZERO
	if errand.is_valid():
		if state == State.STUNNED and timer > 0:
			travel(Vector2.ZERO,dt)
			return
		state = State.CHASE
		motion = errand.call(self,dt)
		if motion.length() > 1:
			facing = motion.normalized()
		travel(motion*pace,dt)
		return
	match state:
		State.IDLE, State.STUNNED:
			if timer <= 0:
				state = State.CHASE
		State.ATTACK:
			motion = pattern.advance(self,dt*pace)
			if timer <= 0:
				state = State.CHASE
		State.CHASE:
			var goal := aim()
			var toward := global_position.direction_to(goal)
			facing = facing.rotated(clampf(facing.angle_to(toward),-PLOD*dt,PLOD*dt)) if data.shell > 0 else toward
			var distance := position.distance_to(goal)
			var ray := PhysicsRayQueryParameters2D.create(position,goal,1)
			var visible_target := get_world_2d().direct_space_state.intersect_ray(ray).is_empty()
			if channel and not submerged:
				motion = swim(channel)
			elif submerged and distance >= pattern.range_for(self) and pattern.range_for(self) < 200:
				# Aus der Rinne reicht kein Biss.
				pattern.index += 1
			elif distance < pattern.range_for(self) and visible_target:
				state = State.TELEGRAPH
				timer = data.warning
				pattern.prepare(self)
			else:
				motion = swim(channel) if channel else pursuit() * stats.speed
		State.TELEGRAPH:
			# Totenstille: geschwächte, frostige Gegner holen langsamer aus.
			if build and build.stat("hush") > 0 and status.count(&"weak") and status.count(&"frost"):
				timer += dt*pace*(1.0-1.0/build.multiplier("hush"))
			if timer <= 0:
				state = State.ATTACK
				timer = 0.54 if data.reach < 200 else 1.15
				pattern.execute(self)
	if state == State.ATTACK and data.second.is_empty() and data.reach > 200 and pattern.kind in RANGED and position.distance_to(target.position) < 225:
		motion = -facing*stats.speed
	if state == State.ATTACK or state == State.STUNNED:
		drive = motion
	else:
		drive = drive.limit_length(maxf(stats.speed,motion.length())).move_toward(motion,stats.speed/(START if motion.length() > 1 else HALT)*dt)
	travel(drive*pace,dt)

func aim() -> Vector2:
	return quarry.global_position if is_instance_valid(quarry) else target.global_position

# Die Wegsuche läuft je Gegner nur jedes sechste Bild, in großen Räumen kostet sie sonst zu viel.
var way := Vector2.ZERO
func pursuit(goal := aim(), heading := facing) -> Vector2:
	if way == Vector2.ZERO or (Engine.get_physics_frames()+get_instance_id()) % 6 == 0:
		way = steer(self,goal,paths,heading)
	return way

# Freie Zelle neben einer gesperrten, möglichst auf der Seite von from. Zu einem gesperrten Ziel (Rinne, Bodenkante)
# sucht Godot sonst jedes Mal den ganzen Raum ab, in den Sielen waren das 4 ms je Gegner und Bild.
const NUDGE := 8
static func open_cell(paths: AStarGrid2D, cell: Vector2i, from: Vector2i) -> Vector2i:
	if not paths.is_point_solid(cell):
		return cell
	var best := cell
	var score := INF
	for x: int in range(-NUDGE,NUDGE+1):
		for y: int in range(-NUDGE,NUDGE+1):
			var spot := cell+Vector2i(x,y)
			var cost := 2.0*Vector2(x,y).length()+spot.distance_to(from)
			if cost < score and paths.is_in_boundsv(spot) and not paths.is_point_solid(spot):
				best = spot
				score = cost
	return best

# Weg zum Ziel, auch für verbündete Wiedergänger.
static func steer(body: Node2D, to: Vector2, paths: AStarGrid2D, facing: Vector2) -> Vector2:
	# Freie Sicht erlaubt direkte Verfolgung ohne Rasterbewegung.
	if paths == null:
		return facing
	var blocked := false
	for offset: int in [-15,0,15]:
		var shift := facing.orthogonal() * offset
		# Abgründe zählen für den Weg als Hindernis, nicht für die Sicht.
		var ray := PhysicsRayQueryParameters2D.create(body.global_position + shift, to + shift, 1 | AbyssPit.LAYER)
		if not body.get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
			blocked = true
			break
	if not blocked:
		return facing
	var start := Vector2i((body.global_position / paths.cell_size).round())
	var goal := Vector2i((to / paths.cell_size).round())
	if not paths.is_in_boundsv(start) or not paths.is_in_boundsv(goal):
		return facing
	start = open_cell(paths,start,start)
	goal = open_cell(paths,goal,start)
	var route := paths.get_point_path(start, goal, true)
	for point: Vector2 in route:
		if body.global_position.distance_to(point) > 12:
			return body.global_position.direction_to(point)
	return facing