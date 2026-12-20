class_name EffectExecutor
extends Node

var build: BuildManager
var fields: Array[Dictionary] = []
var dash_origin := Vector2.ZERO
var storm_left := 0
var storm_power := 0
var storm_delay := 0.0


func reset_room() -> void:
	fields.clear()
	storm_left = 0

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
	var seconds := rule.duration*scale
	var hero := build.hero
	match rule.operation:
		"rage":
			hero.status.stack(&"rage",int(rule.amount),seconds,5)
		"extend":
			hero.status.extend(&"rage",seconds)
		"chain":
			chain(target,amount,rule.radius)
		"storm":
			storm_power = amount
			storm_left = 3
			storm_delay = 0
		"bolt":
			damage(target,amount)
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

func damage(target: Fighter, amount: int) -> void:
	if target.health.current > 0:
		target.receive(amount,Vector2.ZERO,false,true)

func chain(origin: Fighter, amount: int, radius: float) -> void:
	var visited: Array[Fighter] = [origin]
	var start := origin.position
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
		damage(next,roundi(amount * (build.multiplier("frost_chain") if next.status.count(&"frost") else 1.0)))

func pulse(at: Vector2, radius: float, amount: int, force := 0.0) -> void:
	show_area(at,radius,0.22,Color("ffcc7466"))
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			foe.receive(amount,at.direction_to(foe.position)*force,false,force == 0)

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
	if storm_left > 0:
		storm_delay -= dt
		if storm_delay <= 0:
			storm_left -= 1
			storm_delay = 0.35
			for foe: Revenant in build.town.enemies.duplicate():
				show_area(foe.position,37,0.22,Color("96ccff99"))
				damage(foe,storm_power)