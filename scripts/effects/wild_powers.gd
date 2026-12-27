class_name WildPowers
extends Node

# Segen, die ändern, wie sich Elias spielt: Galopp, Äxte, Krähen, Feuerrad, Zurückdrehen …
# BuildManager und EffectExecutor fragen hier nach Tempo und Wucht und melden Treffer, Hiebe und Dashs.
const Ink := preload("res://district/ink.gd")
const Seal := preload("res://district/seal.gd")

const GALLOP_TIME := 1.2
const GALLOP_SPEED := 0.45
const DRUM_LIMIT := 20
const DRUM_TIME := 2.5
const HEAT_TEMPO := 0.6
const CROW_LIMIT := 6
const AXE_ORBIT := 105.0
const REWIND := 4.0
const BLINK := 230.0
const LANE_WIDTH := 34.0

var build: BuildManager
var hero: Hunter
var aura := PowerAura.new()
# Acht Hufe: 0 bis 1. surge hält den Galopphieb für alle Ziele desselben Schlags offen.
var gallop := 0.0
var surge := 0.0
var ride := 0.0
# Kriegstrommel.
var drum := 0
var drum_left := 0.0
# Überhitzt.
var heat := 0.0
var heat_rest := 0.0
var crow_hits := 0
var crows: Array[Dictionary] = []
var axes: Array[PowerBody] = []
var axe_left := 0.0
var axe_turn := 0.0
var axe_amount := 0
var axe_hits: Dictionary[int,float] = {}
# Alles, was selbst fliegt: Donnerwelle, Eiszapfen, Feuerrad, zurückgeworfene Geschosse.
var missiles: Array[Dictionary] = []
var stones: Array[Dictionary] = []
var lanes: Array[Dictionary] = []
var lane_speed := 0.0
# Spur der letzten Sekunden für „Zurückgedreht“.
var past: Array[Dictionary] = []
var past_tick := 0.0
var bear := 0.0
var bear_power := 0.0
# Sturmlauf: Schaden des laufenden Dashs, 0 = keiner.
var trample := 0
var trampled: Array[int] = []
var dodged_now := false
# Schritt des laufenden Hiebs, bis er das erste Mal trifft, danach -1.
var pending := -1
# Nach einem Zug der Silberkette: Restzeit für Sogwind und Ausgeglüht.
var tug := 0.0
var temper := 0.0
var bowled: Dictionary[int,float] = {}

func setup(manager: BuildManager) -> void:
	build = manager
	hero = build.hero
	aura.powers = self
	aura.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	hero.add_child(aura)
	hero.attack.struck.connect(swung)
	var first := PowerBody.new()
	first.kind = "warm"
	first.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	hero.add_child(first)

func reset_room() -> void:
	for missile: Dictionary in missiles:
		drop(missile.node)
	missiles.clear()
	for stone: Dictionary in stones:
		drop(stone.node)
	stones.clear()
	for lane: Dictionary in lanes:
		drop(lane.node)
	lanes.clear()
	for axe: PowerBody in axes:
		drop(axe)
	axes.clear()
	axe_left = 0
	axe_hits.clear()
	# Der Schwarm zieht mit in den nächsten Raum, seine Figuren entstehen dort neu.
	for crow: Dictionary in crows:
		drop(crow.node)
		crow.node = null
		crow.prey = null
	past.clear()
	past_tick = 0
	bowled.clear()
	trample = 0
	drum = 0
	heat = 0
	tug = 0
	temper = 0
	calm()

func drop(node: Variant) -> void:
	if is_instance_valid(node):
		node.queue_free()

func foes() -> Array[Revenant]:
	var found: Array[Revenant] = []
	for foe: Revenant in build.town.enemies:
		if is_instance_valid(foe) and foe.health.current > 0:
			found.append(foe)
	return found

func closest(at: Vector2, radius := INF) -> Revenant:
	var best: Revenant
	for foe: Revenant in foes():
		var distance := at.distance_to(foe.position)
		if distance <= radius and (best == null or distance < at.distance_to(best.position)):
			best = foe
	return best

func body(kind: String, patron: String, at: Vector2) -> PowerBody:
	var node := PowerBody.new()
	node.kind = kind
	node.tone = Seal.tone(patron)
	node.position = at
	build.town.get_node("Entities").add_child(node)
	return node

func scaled(amount: float) -> int:
	return roundi(amount*hero.stats.force())

# ---- Fragen aus Bewegung, Angriff und Schaden ----

func swiftness() -> float:
	var value := 1.0 + drum*0.0125
	if build.stat("gallop") > 0:
		value += gallop*GALLOP_SPEED
	if lane_speed > 0:
		value += lane_speed
	if bear > 0:
		value += 0.2
	return value

func tempo() -> float:
	return drum*build.stat("drum")*0.01 + (build.stat("slipstream")*0.01 if tug > 0 else 0.0) + (heat*HEAT_TEMPO if build.stat("heat") > 0 else 0.0) + build.combos.tempo() + build.divine.tempo()

func reach() -> float:
	return (1.4 if bear > 0 else 1.0)*build.combos.reach()

func behind(target: Fighter) -> bool:
	return target is Revenant and target.facing.dot(target.position.direction_to(hero.position)) < -0.25

# Faktor auf den Schaden eines direkten Treffers.
func weigh(target: Fighter, kind: String) -> float:
	var scale := 1.0
	var weapon := kind in ["attack","special"]
	if weapon and build.stat("gallop") > 0:
		if gallop >= 1:
			gallop = 0
			surge = 0.15
			Ink.spawn(build.town.layout,target.position,"ring",Seal.tone("Wodan"),110,0.4).patron = "Wodan"
			Sound.play("heavy_swing",target.global_position)
		if surge > 0:
			scale *= build.multiplier("gallop")
	if weapon and build.stat("ambush") > 0 and behind(target):
		scale *= build.multiplier("ambush")
		Ink.spawn(build.town.layout,target.position+Vector2(0,-46),"hit",Seal.tone("Veles"),105,0.35)
		Sound.play("crit",target.global_position)
	if weapon and temper > 0 and build.stat("annealed") > 0:
		# Gilt für alle Ziele desselben Hiebs.
		if temper > 0.15:
			temper = 0.15
			Ink.spawn(build.town.layout,target.position,"ring",Seal.tone("Brigid"),105,0.4).patron = "Brigid"
			Sound.play("burn",target.global_position)
		scale *= build.multiplier("annealed")
	if kind == "attack":
		scale *= build.multiplier("blood_edge")
	if bear > 0:
		scale *= 1.0 + bear_power
	scale *= build.divine.weigh()
	return scale

func shove(target: Fighter, impulse: Vector2, kind: String) -> Vector2:
	if kind == "special" and build.stat("grasp") > 0:
		return haul(target)
	if surge > 0 and kind in ["attack","special"]:
		return impulse.normalized()*maxf(620,impulse.length()*1.5)
	return impulse

# Genau so viel Schwung, dass das Ziel kurz vor Elias zum Stehen kommt.
func haul(target: Fighter) -> Vector2:
	var way := hero.position-target.position
	return way.normalized()*minf(1000,sqrt(3300*maxf(0,way.length()-70)))

# ---- Meldungen aus dem Kampf ----

func landed(target: Fighter, kind: String) -> void:
	build.divine.landed(target,kind)
	if build.stat("drum") > 0 and kind in ["attack","special","cast"]:
		drum = mini(DRUM_LIMIT,drum+1)
		drum_left = DRUM_TIME
	if kind == "attack" and pending >= 0:
		var index := pending
		pending = -1
		connected(index)
	if kind == "attack" and build.stat("blood_edge") > 0:
		var health := hero.health
		if health.current*10 < health.maximum*3:
			build.heal(3)
		else:
			health.current = maxi(1,health.current-2)
	if kind == "attack" and build.stat("crows") > 0:
		crow_hits += 1
		if crow_hits % 3 == 0 and crows.size() < CROW_LIMIT:
			crows.append({"node":null,"prey":null,"at":target.position,"angle":TAU*crows.size()/CROW_LIMIT})

func hurt() -> void:
	drum = 0
	build.divine.hurt()

# Jeder ausgelöste Schlag, auch wenn er nichts trifft.
func swung(index: int) -> void:
	pending = index

# Der Hieb hat getroffen, einmal je Hieb.
func connected(index: int) -> void:
	if build.stat("rumble") > 0 and index == 2:
		throw("wave","Perun",hero.position,hero.facing,{"speed":640.0,"left":0.75,"amount":scaled(build.stat("rumble")),"radius":44.0,"lightning":true})
		Sound.play("wave",hero.global_position)
	if build.stat("heat") > 0 and index != 3:
		heat += 0.09
		heat_rest = 0.8
		if heat >= 1:
			heat = 0
			Ink.spawn(build.town.layout,hero.position,"ring",Seal.tone("Brigid"),170,0.5).patron = "Brigid"
			Sound.play("blast",hero.global_position)
			build.executor.pulse(hero.position,170,roundi(build.stat("heat")),520)

func special() -> void:
	build.combos.special()
	var flock := foes()
	if flock.is_empty():
		return
	flock.sort_custom(func(a: Revenant, b: Revenant) -> bool:
		return hero.position.distance_squared_to(a.position) < hero.position.distance_squared_to(b.position))
	for i: int in crows.size():
		if crows[i].prey == null:
			crows[i].prey = flock[i % flock.size()]

func dashed() -> void:
	build.combos.dashed()
	dodged_now = false
	trample = 0
	trampled.clear()

# Ein Treffer ging in die Unverwundbarkeit des Dashs.
func dodged() -> void:
	if dodged_now:
		return
	dodged_now = true
	build.executor.fire("dodge",hero)

# ---- Silberkette ----

# Zackiger Strahl in der Farbe des Gottes.
func bolt(patron: String, from: Vector2, to: Vector2) -> void:
	var arc := body("arc",patron,from)
	arc.reach = to-from
	arc.life = 0.3

# Die Kette hat jemanden herangerissen oder Elias hingezogen.
func hauled() -> void:
	tug = 2.5
	temper = 3.0

# Schicksalsband: Ein Teil des Treffers springt auf alle anderen Markierten über.
func share(target: Fighter, amount: int) -> void:
	if build.stat("fate_bond") <= 0 or target.status.count(&"mark") == 0:
		return
	for foe: Revenant in foes():
		if foe != target and foe.status.count(&"mark") > 0:
			bolt("Morrígan",target.position,foe.position)
			foe.receive(roundi(amount*build.stat("fate_bond")*0.01),Vector2.ZERO,false,true)

# Eiskette: Der Gepackte kommt als Eisblock an.
func encase(foe: Fighter, seconds: float) -> void:
	Sound.play("freeze",foe.global_position)
	Ink.spawn(build.town.layout,foe.position,"ring",Seal.tone("Perchta"),75,0.4).patron = "Perchta"
	foe.stagger(seconds)
	foe.modulate = Color("8fdcff")
	foe.create_tween().tween_property(foe,"modulate",Color.WHITE,0.2).set_delay(maxf(0,seconds-0.2))

# ---- Auslöser aus den Segen ----

func apply(rule: EffectRule, target: Fighter, amount: int, seconds: float) -> void:
	if build.divine.apply(rule,target,amount,seconds):
		return
	match rule.operation:
		"trample":
			hero.dash.remaining = 0.27
			trample = scaled(amount)
		"blink":
			blink(amount)
		"ice_lane":
			lay_ice(amount*0.01,seconds)
		"encase":
			encase(target,seconds)
		"hairbreadth":
			var fx := build.executor
			fx.slow_rate = minf(fx.slow_rate,0.25) if fx.slow_time > 0 else 0.25
			fx.slow_time = maxf(fx.slow_time,seconds)
			hero.dash.charges = mini(hero.dash.maximum,hero.dash.charges+1)
			Ink.spawn(build.town.layout,hero.position,"ring",Seal.tone("Perchta"),210,0.6).patron = "Perchta"
			Sound.play("stasis",hero.global_position)
		"field_axes":
			axe_left = seconds
			axe_amount = amount
			if axes.is_empty():
				for i: int in 2:
					axes.append(body("axe","Perun",hero.position))
		"field_wheel":
			throw("wheel","Brigid",hero.position+hero.facing*30,hero.facing,{"speed":430.0,"left":seconds,"amount":scaled(amount),"radius":46.0,"again":0.5,"bounce":true,"force":430.0})
			Sound.play("riders",hero.global_position)
		"field_grasp":
			build.executor.flare(hero.position,"Veles",rule.radius)
			for foe: Revenant in foes():
				if foe.position.distance_to(hero.position) <= rule.radius:
					build.executor.streak(hero.position,foe.position,Seal.tone("Veles"),0.25)
					foe.receive(scaled(amount),haul(foe))
		"ice_bloom":
			for i: int in 6:
				var way := Vector2.from_angle(TAU*i/6+0.3)
				throw("icicle","Perchta",target.position+way*20,way,{"speed":520.0,"left":0.5,"amount":scaled(amount),"radius":28.0,"single":true,"skip":target.get_instance_id()})
		"rewind":
			rewind(amount,rule.radius)
		"bear":
			bear = seconds
			bear_power = amount*0.01
			var sprite := hero.get_node("Sprite") as Node2D
			sprite.modulate = Color("c4f08a")
			sprite.create_tween().tween_property(sprite,"scale",HunterSprite.full_size()*1.3,0.25)
			build.executor.flare(hero.position,"Veles",190)
			Sound.play("howl",hero.global_position)
		"meteors":
			for i: int in build.executor.salvo:
				stones.append({"node":null,"wait":i*0.18,"left":0.45,"at":Vector2.ZERO,"amount":amount,"radius":rule.radius,"index":i})

func calm() -> void:
	if bear <= 0 and bear_power == 0:
		return
	bear = 0
	bear_power = 0
	var sprite := hero.get_node("Sprite") as Node2D
	sprite.modulate = Color.WHITE
	sprite.create_tween().tween_property(sprite,"scale",HunterSprite.full_size(),0.25)

# Blitzschritt: sofort am Ziel, Wände und Abgründe halten auf.
func blink(amount: int) -> void:
	var from := hero.position
	var mask := hero.collision_mask
	hero.collision_mask = 1 | AbyssPit.LAYER
	hero.move_and_collide(hero.dash.direction*BLINK)
	hero.collision_mask = mask
	hero.dash.remaining = 0.05
	hero.health.immune = maxf(hero.health.immune,0.25)
	var arc := body("arc","Perun",from)
	arc.reach = hero.position-from
	arc.life = 0.3
	Ink.spawn(build.town.layout,hero.position,"ring",Seal.tone("Perun"),90,0.35).patron = "Perun"
	Sound.play("lightning",hero.global_position)
	for foe: Revenant in foes():
		if Geometry2D.get_closest_point_to_segment(foe.position,from,hero.position).distance_to(foe.position) <= 52:
			build.executor.lightning(foe,amount)

func lay_ice(speed: float, seconds: float) -> void:
	var from := hero.position
	var to := from+hero.dash.direction*170
	var node := PowerBody.new()
	node.kind = "ice"
	node.tone = Seal.tone("Perchta")
	node.position = from
	node.reach = to-from
	build.town.layout.add_child(node)
	node.z_index = -1
	lanes.append({"node":node,"from":from,"to":to,"left":seconds,"speed":speed,"slipped":[]})
	Sound.play("freeze",hero.global_position)

func on_lane(lane: Dictionary, at: Vector2) -> bool:
	return Geometry2D.get_closest_point_to_segment(at,lane.from,lane.to).distance_to(at) <= LANE_WIDTH

# Zurückgedreht: Ort und Leben von vor vier Sekunden (je Viertel der Anrufung eine), der erlittene Schaden trifft die Gegner.
func rewind(share: int, radius: float) -> void:
	var before := hero.position
	var lost := 0
	if not past.is_empty():
		var then := past[maxi(0,past.size()-roundi(REWIND/0.4)*build.executor.quarters)]
		lost = maxi(0,then.life-hero.health.current)
		hero.position = then.at
		hero.push = Vector2.ZERO
		hero.health.current = mini(hero.health.maximum,maxi(hero.health.current,then.life))
	hero.health.immune = maxf(hero.health.immune,0.8)
	past.clear()
	Sound.play("stasis",hero.global_position)
	for at: Vector2 in [before,hero.position]:
		Ink.spawn(build.town.layout,at,"ring",Seal.tone("Perchta"),radius,0.6).patron = "Perchta"
		build.executor.pulse(at,radius,40+roundi(lost*share*0.01),380)
		if before.distance_to(hero.position) < radius*0.5:
			break

func throw(kind: String, patron: String, at: Vector2, way: Vector2, traits: Dictionary) -> void:
	var node := body(kind,patron,at)
	node.heading = way
	var missile := {"node":node,"patron":patron,"at":at,"way":way,"again":INF,"bounce":false,"single":false,"lightning":false,"force":0.0,"skip":0,"homing":0.0,"bites":0,"burst":0.0,"grow":0.0,"drag":0.0,"ghostly":false,"returns":0.0,"split":0.0,"hop":0.0,"home":false,"bent":false,"hits":{}}
	missile.merge(traits,true)
	missiles.append(missile)

# Wirft feindliche Geschosse im Umkreis zurück. cone: halber Winkel vor Elias. Gibt zurück, wie viele es waren.
func turn_back(radius: float, amount: float, cone := PI) -> int:
	var count := 0
	for child: Node in hero.get_parent().get_children():
		if not child is EnemyProjectile or child.is_queued_for_deletion() or child.position.distance_to(hero.position) > radius:
			continue
		if absf(hero.facing.angle_to(hero.position.direction_to(child.position))) > cone:
			continue
		var prey := closest(child.position)
		var way: Vector2 = child.position.direction_to(prey.position) if prey else -child.direction
		hurl(child.position,way,amount)
		child.consumed = true
		child.queue_free()
		count += 1
	return count

# Ein Geschoss in Elias' Diensten: trifft den ersten Gegner auf seinem Weg.
func hurl(at: Vector2, way: Vector2, amount: float, kind := "shot", seconds := 1.2) -> void:
	throw(kind,"",at,way,{"speed":760.0,"left":seconds,"amount":scaled(amount),"radius":34.0,"single":true})

# ---- Ablauf ----

# Aus Hunter: movement ist die gewünschte Laufrichtung.
func run(movement: Vector2, dt: float) -> void:
	if hero.dash.remaining > 0:
		return
	if movement.length() > 0.5 and hero.attack.pace() >= 1:
		gallop = minf(1,gallop+dt/GALLOP_TIME)
	else:
		gallop = maxf(0,gallop-dt*3)

func _physics_process(dt: float) -> void:
	surge = maxf(0,surge-dt)
	tug = maxf(0,tug-dt)
	temper = maxf(0,temper-dt)
	drum_left -= dt
	if drum_left <= 0 or build.stat("drum") <= 0:
		drum = 0
	heat_rest -= dt
	if heat_rest <= 0:
		heat = maxf(0,heat-dt*0.5)
	if bear > 0:
		bear -= dt
		if bear <= 0:
			calm()
	remember(dt)
	tick_dash()
	tick_ride(dt)
	tick_lanes(dt)
	tick_axes(dt)
	tick_crows(dt)
	tick_missiles(dt)
	tick_stones(dt)
	tick_bowling(dt)

func remember(dt: float) -> void:
	past_tick -= dt
	if past_tick > 0:
		return
	past_tick = 0.1
	past.append({"at":hero.position,"life":hero.health.current})
	if past.size() > roundi(REWIND/0.1):
		past.pop_front()

func tick_dash() -> void:
	if hero.dash.remaining <= 0:
		trample = 0
		return
	if trample <= 0:
		return
	hero.health.immune = maxf(hero.health.immune,0.05)
	for foe: Revenant in foes():
		if foe.get_instance_id() in trampled or foe.position.distance_to(hero.position) > 62:
			continue
		trampled.append(foe.get_instance_id())
		var way := hero.dash.direction
		var side := signf(way.cross(hero.position.direction_to(foe.position)))
		foe.receive(trample,(way+way.orthogonal()*(side if side != 0 else 1.0)*-1.0).normalized()*640)

func tick_ride(dt: float) -> void:
	ride -= dt
	if gallop < 1 or build.stat("thunder_ride") <= 0 or build.stat("gallop") <= 0 or ride > 0:
		return
	var prey := closest(hero.position,280)
	if prey:
		ride = 0.4
		build.executor.streak(hero.position,prey.position,Seal.tone("Perun"),0.18)
		build.executor.lightning(prey,roundi(build.stat("thunder_ride")))

func tick_lanes(dt: float) -> void:
	lane_speed = 0
	for lane: Dictionary in lanes.duplicate():
		lane.left -= dt
		if lane.left <= 0:
			drop(lane.node)
			lanes.erase(lane)
			continue
		lane.node.modulate.a = minf(1,lane.left*2)
		if on_lane(lane,hero.position):
			lane_speed = maxf(lane_speed,lane.speed)
		for foe: Revenant in foes():
			if foe.get_instance_id() in lane.slipped or not on_lane(lane,foe.position):
				continue
			lane.slipped.append(foe.get_instance_id())
			var way := foe.velocity.normalized() if foe.velocity.length() > 20 else foe.facing
			foe.push = way*560
			foe.stagger(0.7)

func tick_axes(dt: float) -> void:
	if axes.is_empty():
		return
	axe_left -= dt
	axe_turn += dt*6.5
	for id: int in axe_hits.keys():
		axe_hits[id] -= dt
	for i: int in axes.size():
		axes[i].position = hero.position+Vector2.from_angle(axe_turn+PI*i)*AXE_ORBIT
		for foe: Revenant in foes():
			if axe_hits.get(foe.get_instance_id(),0.0) <= 0 and foe.position.distance_to(axes[i].position) <= 48:
				axe_hits[foe.get_instance_id()] = 0.4
				build.executor.lightning(foe,axe_amount)
	if axe_left <= 0:
		for axe: PowerBody in axes:
			drop(axe)
		axes.clear()

func tick_crows(dt: float) -> void:
	if crows.is_empty():
		return
	if build.stat("crows") <= 0:
		for crow: Dictionary in crows:
			drop(crow.node)
		crows.clear()
		return
	for crow: Dictionary in crows.duplicate():
		if not is_instance_valid(crow.node):
			crow.node = body("crow","Morrígan",crow.at if crow.at.distance_to(hero.position) < 400 else hero.position)
		crow.angle += dt*2.6
		# Untypisiert, weil das Ziel inzwischen freigegeben sein kann.
		var prey = crow.prey
		if prey != null and (not is_instance_valid(prey) or prey.health.current <= 0):
			crow.prey = closest(crow.node.position)
			prey = crow.prey
		var goal: Vector2 = prey.position if prey else hero.position+Vector2.from_angle(crow.angle)*78
		crow.node.heading = crow.node.position.direction_to(goal)
		crow.node.position = crow.node.position.move_toward(goal,dt*(820.0 if prey else 420.0))
		crow.at = crow.node.position
		if prey and crow.node.position.distance_to(goal) < 18:
			prey.receive(scaled(build.stat("crows")),Vector2.ZERO,false,true)
			Ink.spawn(build.town.layout,goal+Vector2(0,-40),"hit",Seal.tone("Morrígan"),80,0.3)
			drop(crow.node)
			crows.erase(crow)

func tick_missiles(dt: float) -> void:
	for missile: Dictionary in missiles.duplicate():
		missile.left -= dt
		if missile.homing > 0:
			steer(missile,dt)
		if missile.home:
			missile.way = missile.at.direction_to(hero.position)
			if missile.at.distance_to(hero.position) < 34:
				missile.left = 0
		if missile.grow > 0:
			# Der Schneeball wird im Rollen größer und schwerer.
			missile.node.size = minf(2.6,missile.node.size+dt*1.3*missile.grow)
		var next: Vector2 = missile.at+missile.way*missile.speed*dt
		var ray := PhysicsRayQueryParameters2D.create(missile.at,next+missile.way*14,1)
		# Was abprallt, bleibt auf dem Platz und rollt nicht in den Abgrund.
		if missile.bounce:
			ray.collision_mask |= AbyssPit.LAYER
		var wall := hero.get_world_2d().direct_space_state.intersect_ray(ray)
		if not wall.is_empty() and not missile.ghostly:
			if missile.bounce and wall.normal != Vector2.ZERO:
				missile.way = missile.way.bounce(wall.normal)
				next = missile.at
				Ink.spawn(build.town.layout,wall.position,"hit",missile.node.tone,60,0.25)
			else:
				missile.left = 0
		missile.at = next
		missile.node.position = next
		missile.node.heading = missile.way
		for id: int in missile.hits.keys():
			missile.hits[id] -= dt
		for foe: Revenant in foes():
			var id := foe.get_instance_id()
			if id == missile.skip or missile.hits.get(id,0.0) > 0 or foe.position.distance_to(next) > missile.radius*missile.node.size:
				continue
			missile.hits[id] = missile.again
			if missile.node.skin:
				FxSkin.hit(build.town.layout,foe.position+Vector2(0,-50),58,missile.node.skin.tone,0.3)
			if missile.lightning:
				# lightning() rechnet die Stärke von Elias selbst ein.
				build.executor.lightning(foe,roundi(missile.amount/hero.stats.force()))
			else:
				foe.receive(roundi(missile.amount*missile.node.size),missile.way*missile.force,false,missile.force == 0)
			build.combos.mods.struck(missile,foe)
			if missile.bent:
				missile.bent = false
				break
			if missile.bites > 0:
				missile.bites -= 1
				if missile.bites == 0:
					missile.left = 0
					break
			if missile.single:
				missile.left = 0
				break
		if missile.drag > 0:
			for foe: Revenant in foes():
				if foe.data.second.is_empty() and foe.position.distance_to(next) < missile.radius*1.7:
					foe.push = foe.position.direction_to(next)*missile.drag
		if missile.left <= 0 and not build.combos.mods.turned(missile):
			if missile.burst > 0:
				build.executor.flare(missile.at,missile.patron,missile.burst)
				build.executor.pulse(missile.at,missile.burst,roundi(missile.amount/hero.stats.force()),260)
			drop(missile.node)
			missiles.erase(missile)

# Dreht ein Geschoss auf den nächsten Gegner, den es noch nicht getroffen hat.
func steer(missile: Dictionary, dt: float) -> void:
	var prey: Revenant
	for foe: Revenant in foes():
		var id := foe.get_instance_id()
		if id == missile.skip or missile.hits.get(id,0.0) > 0:
			continue
		if prey == null or missile.at.distance_squared_to(foe.position) < missile.at.distance_squared_to(prey.position):
			prey = foe
	# Dreht mit der Zeit enger, sonst kreist es um nahe Ziele.
	missile.homing += dt*30
	if prey:
		missile.way = Vector2.from_angle(rotate_toward(missile.way.angle(),missile.at.angle_to_point(prey.position),missile.homing*dt))

func tick_stones(dt: float) -> void:
	for stone: Dictionary in stones.duplicate():
		if stone.wait > 0:
			stone.wait -= dt
			continue
		if stone.node == null:
			var targets := foes()
			if targets.is_empty():
				stones.erase(stone)
				continue
			stone.at = targets[stone.index % targets.size()].position
			stone.node = body("stone","Brigid",stone.at)
			build.executor.show_area(stone.at,stone.radius,stone.left,Color("ff784633"))
		stone.left -= dt
		stone.node.height = maxf(0,stone.left/0.45)*520
		if stone.left <= 0:
			drop(stone.node)
			stones.erase(stone)
			Ink.spawn(build.town.layout,stone.at,"ring",Seal.tone("Brigid"),stone.radius,0.45).patron = "Brigid"
			Sound.play("blast",stone.node.global_position)
			build.executor.pulse(stone.at,stone.radius,stone.amount,460)

# Kegelbahn: geschleuderte Gegner reißen andere mit.
func tick_bowling(dt: float) -> void:
	if build.stat("bowling") <= 0:
		return
	for id: int in bowled.keys():
		bowled[id] -= dt
		if bowled[id] <= 0:
			bowled.erase(id)
	for ball: Revenant in foes():
		if ball.push.length() < 240 or bowled.has(ball.get_instance_id()):
			continue
		for pin: Revenant in foes():
			if pin == ball or bowled.has(pin.get_instance_id()) or ball.position.distance_to(pin.position) > 58:
				continue
			var swing := ball.push
			# Der Getroffene darf weiterrollen, nur dasselbe Paar prallt nicht doppelt.
			bowled[ball.get_instance_id()] = 0.5
			Ink.spawn(build.town.layout,pin.position,"ring",Seal.tone("Wodan"),70,0.3)
			ball.receive(scaled(build.stat("bowling")),swing*0.35)
			pin.receive(scaled(build.stat("bowling")),swing.normalized()*maxf(460,swing.length()*0.9))
			break
