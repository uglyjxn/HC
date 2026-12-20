class_name EffectExecutor
extends Node

var build: BuildManager
var fields: Array[Dictionary] = []
var dash_origin := Vector2.ZERO
var chain_from: Fighter
# Anrufungen, die in mehreren Schüben wirken.
var volleys: Array[Dictionary] = []
# Angekündigte Blitzeinschläge.
var strikes: Array[Dictionary] = []

func reset_room() -> void:
	fields.clear()
	volleys.clear()
	strikes.clear()

func fire(trigger: String, target: Fighter) -> void:
	if trigger == "dash":
		dash_origin = build.hero.position
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger != trigger or trigger == "stat":
				continue
			if trigger == "special" and rule.operation.begins_with("field_"):
				continue
			apply(rule,target,entry.factor())

func special() -> void:
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "special" and rule.operation.begins_with("field_"):
				apply(rule,build.hero,entry.factor())

func apply(rule: EffectRule, target: Fighter, scale: float) -> void:
	var amount := roundi(rule.amount*scale)
	# Nur „extend" skaliert die Dauer, sonst wirkt die Seltenheit über BuildManager.potency().
	var seconds := rule.duration * (scale if rule.operation == "extend" else 1.0)
	var hero := build.hero
	match rule.operation:
		"rage":
			hero.status.stack(&"rage",int(rule.amount),seconds,5)
		"extend":
			hero.status.extend(&"rage",seconds)
		"chain":
			chain(target,amount,rule.radius)
		"storm":
			volleys.append({"kind":"storm","amount":amount,"left":3,"pause":0.35,"next":0.0})
		"riders":
			volleys.append({"kind":"riders","amount":amount,"left":3,"pause":0.4,"next":0.0})
		"bolt":
			lightning(target,amount)
		"bolt_area":
			lightning_area(target.position,rule.radius,amount)
		"bolt_delayed":
			show_area(dash_origin,rule.radius,seconds,Color("96ccff33"))
			strikes.append({"at":dash_origin,"radius":rule.radius,"amount":amount,"left":seconds})
		"nova":
			pulse(target.position,rule.radius,amount)
		"heal", "heal_third":
			if rule.operation == "heal" or build.kills % 3 == 0:
				if hero.health.current > 0:
					hero.health.current = mini(hero.health.maximum,hero.health.current+roundi(amount*build.multiplier("healing")*(0.75 if "cold" in GameState.bells else 1.0)))
		"field_frost", "field_poison", "field_burn":
			var kind := rule.operation.trim_prefix("field_")
			show_area(target.position,rule.radius,seconds,Color("79dcff44") if kind == "frost" else (Color("95cb6255") if kind == "poison" else Color("ff784653")))
			fields.append({"kind":kind,"at":target.position,"radius":rule.radius,"left":seconds,"next":0.0})
		"weak":
			for foe: Revenant in build.town.enemies:
				var end := dash_origin + hero.dash.direction * 136
				if Geometry2D.get_closest_point_to_segment(foe.position,dash_origin,end).distance_to(foe.position) < rule.radius:
					inflict(foe,"weak",1,seconds)
		"frost","poison","vulnerable","burn":
			inflict(target,rule.operation,int(rule.amount),seconds)
		"weaken":
			inflict(target,"weak",int(rule.amount),seconds)
		"poison_area":
			show_area(target.position,rule.radius,0.22,Color("95cb6255"))
			inflict_area(target.position,rule.radius,"poison",int(rule.amount),seconds)
		"frost_burst":
			if hero.status.count(&"rage"):
				show_area(target.position,rule.radius,0.22,Color("79dcff44"))
				inflict_area(target.position,rule.radius,"frost",int(rule.amount),seconds)
		"spread_poison":
			if chain_from.status.count(&"poison"):
				inflict(target,"poison",int(rule.amount),seconds)
		"pyre":
			if target.status.count(&"burn") and target.status.count(&"weak"):
				pulse(target.position,rule.radius,amount)
		"toll":
			if target.status.count(&"poison"):
				build.charge = minf(100,build.charge+amount)

func inflict(target: Fighter, kind: String, amount: int, duration: float) -> void:
	if target.health.current <= 0:
		return
	var cap := 5 if kind in ["burn","frost"] else 3
	if kind == "poison":
		cap = 10 + roundi(build.stat("poison_cap"))
		amount *= 1 + roundi(build.stat("poison_extra"))
	target.status.stack(kind,amount,duration,cap)
	# Nur neu gesetzte Effekte prüfen, Sekundärschaden löst keine Trefferkette aus.
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger != "hit" or rule.operation != "burst" or kind not in rule.conditions:
				continue
			var key := StringName(entry.item.title)
			if target.status.count(key):
				continue
			var ready := true
			for required: String in rule.conditions:
				if not target.status.count(required):
					ready = false
			if ready:
				target.status.stack(key,1,0.8,1)
				pulse(target.position,rule.radius,roundi(rule.amount*entry.factor()))

func inflict_area(at: Vector2, radius: float, kind: String, amount: int, duration: float) -> void:
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			inflict(foe,kind,amount,duration)

# Gemeinsamer Weg für jeden Blitzschaden, damit Duos und Gespaltene Eiche überall greifen.
func lightning(target: Fighter, amount: int) -> void:
	if target.health.current <= 0:
		return
	var scale := build.hero.stats.power * (1.0 + build.stat("rage_lightning")*0.01*build.hero.status.count(&"rage"))
	if target.status.count(&"poison"):
		scale *= build.multiplier("poison_lightning")
	target.receive(roundi(amount*scale),Vector2.ZERO,false,true,build.multiplier("armor_break"))

func lightning_area(at: Vector2, radius: float, amount: int) -> void:
	show_area(at,radius,0.22,Color("96ccff99"))
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			lightning(foe,amount)

func chain(origin: Fighter, amount: int, radius: float) -> void:
	var visited: Array[Fighter] = [origin]
	var start := origin.position
	var previous := origin
	for jump: int in 3:
		var next: Revenant
		var score := INF
		for foe: Revenant in build.town.enemies:
			var dist := start.distance_to(foe.position)
			if foe in visited or dist > radius:
				continue
			if build.stat("frost_chain") > 0 and foe.status.count(&"frost"):
				dist -= radius
			if dist < score:
				score = dist
				next = foe
		if not next:
			break
		visited.append(next)
		var line := Line2D.new()
		line.points = PackedVector2Array([start,next.position])
		line.width = 3
		line.default_color = Color("98ddff")
		build.town.layout.add_child(line)
		line.create_tween().tween_callback(line.queue_free).set_delay(0.18)
		start = next.position
		lightning(next,roundi(amount * (build.multiplier("frost_chain") if next.status.count(&"frost") else 1.0)))
		chain_from = previous
		fire("chain",next)
		previous = next

func pulse(at: Vector2, radius: float, amount: int, force := 0.0) -> void:
	show_area(at,radius,0.22,Color("ffcc7466"))
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			foe.receive(roundi(amount*build.hero.stats.power),at.direction_to(foe.position)*force,false,force == 0)

func show_area(at: Vector2, radius: float, seconds: float, tint: Color) -> void:
	var shape := Polygon2D.new()
	var points := PackedVector2Array()
	for i: int in 36:
		points.append(Vector2.from_angle(i*TAU/36)*radius)
	shape.polygon = points
	shape.position = at
	shape.color = tint
	build.town.layout.add_child(shape)
	shape.create_tween().tween_callback(shape.queue_free).set_delay(seconds)

func killed(foe: Revenant) -> void:
	build.kills += 1
	fire("kill",foe)

func _physics_process(dt: float) -> void:
	for field: Dictionary in fields.duplicate():
		field.left -= dt
		field.next -= dt
		if field.left <= 0:
			fields.erase(field)
		elif field.next <= 0:
			field.next = 0.65
			for foe: Revenant in build.town.enemies.duplicate():
				if foe.position.distance_to(field.at) <= field.radius:
					inflict(foe,field.kind,1,3)
	for bolt: Dictionary in strikes.duplicate():
		bolt.left -= dt
		if bolt.left <= 0:
			strikes.erase(bolt)
			lightning_area(bolt.at,bolt.radius,bolt.amount)
	for volley: Dictionary in volleys.duplicate():
		volley.next -= dt
		if volley.next > 0:
			continue
		volley.left -= 1
		volley.next = volley.pause
		if volley.left <= 0:
			volleys.erase(volley)
		if volley.kind == "riders":
			ride(volley.amount,1 if volley.left % 2 == 0 else -1)
			continue
		for foe: Revenant in build.town.enemies.duplicate():
			show_area(foe.position,37,0.22,Color("96ccff99"))
			lightning(foe,volley.amount)

# Geisterreiter fegen quer durch den Raum, side ist die Laufrichtung.
func ride(amount: int, side: int) -> void:
	var box: Rect2 = build.town.layout.area()
	for i: int in 4:
		var rider := Polygon2D.new()
		rider.polygon = PackedVector2Array([Vector2(60*side,0),Vector2(-90*side,-34),Vector2(-40*side,0),Vector2(-90*side,34)])
		rider.color = Color("b9d4ff77")
		rider.position = Vector2(box.position.x if side > 0 else box.end.x,box.position.y+box.size.y*(0.2+i*0.2))
		build.town.layout.add_child(rider)
		var tween := rider.create_tween()
		tween.tween_property(rider,"position:x",box.end.x if side > 0 else box.position.x,0.35)
		tween.tween_callback(rider.queue_free)
	for foe: Revenant in build.town.enemies.duplicate():
		foe.receive(roundi(amount*build.hero.stats.power),Vector2(360*side,0))
