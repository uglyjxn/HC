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
const Ink := preload("res://district/ink.gd")
const Seal := preload("res://district/seal.gd")
# Kugelblitze, Eisfäden und das Ende laufender Dashs.
var orbs: Array[Dictionary] = []
var threads: Array[Dictionary] = []
var sparks: Array[Dictionary] = []
# Schattenschwestern der Dreigestalt.
var sisters: Array[AnimatedSprite2D] = []
var sister_time := 0.0
var sister_share := 0.0
# Zwischen den Jahren bremst, der Zeiger der Domuhr hält an.
var slow_time := 0.0
var slow_rate := 1.0
var stasis := 0.0
var shed_used := false
var powers: WildPowers
# Die Anrufung wirkt in Vierteln. PART: Anteil an Schaden oder Dauer bei 25, 50, 75 und 100 %.
# Voll ist sie ein Viertel stärker als vier kleine.
const PART: Array[float] = [0.2,0.42,0.66,1.0]
# Diese Anrufungen kommen in mehreren Schlägen, eine kleine hat weniger davon.
const SALVOS: Dictionary[String,int] = {"storm":3,"riders":3,"world_snake":3,"spear_storm":12,"meteors":7,"undead":2}
# Und diese wirken eine Weile, eine kleine kürzer.
const SPELLS: Array[String] = ["slow_time","sisters","bear","wrath","crow_storm","blizzard","dragon_breath"]
var quarters := 4
# So lange lädt ausgeteilter Schaden die Anrufung nicht auf, sonst bezahlt sie sich selbst.
const MUTE := 2.2
const BARRAGE: Array[String] = ["crow_storm","blizzard","dragon_breath"]
var muted := 0.0
# So viele Schläge hat die laufende Anrufung.
var salvo := 0

func reset_room() -> void:
	muted = 0
	powers.reset_room()
	build.combos.reset_room()
	build.divine.reset_room()
	build.trophies.reset_room()
	fields.clear()
	volleys.clear()
	strikes.clear()
	for orb: Dictionary in orbs:
		if is_instance_valid(orb.node):
			orb.node.queue_free()
	orbs.clear()
	threads.clear()
	sparks.clear()
	dismiss_sisters()
	slow_time = 0
	stasis = 0
	shed_used = false

func fire(trigger: String, target: Fighter) -> void:
	if trigger == "dash":
		dash_origin = build.hero.position
		powers.dashed()
		build.trophies.dashed()
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger != trigger or trigger == "stat":
				continue
			if trigger == "special" and rule.operation.begins_with("field_"):
				continue
			apply(rule,target,entry.power(rule.operation))

func special() -> void:
	powers.special()
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "special" and rule.operation.begins_with("field_"):
				apply(rule,build.hero,entry.power(rule.operation))

func apply(rule: EffectRule, target: Fighter, scale: float) -> void:
	var amount := roundi(rule.amount*scale)
	# Nur TIMED skaliert die Dauer, sonst wirkt die Seltenheit über BuildManager.potency().
	var seconds := rule.duration * (scale if rule.operation in BuildManager.TIMED else 1.0)
	var hero := build.hero
	salvo = SALVOS.get(rule.operation,0)
	if rule.trigger == "ultimate" and quarters < 4:
		var part := PART[quarters-1]
		if salvo > 0:
			var full := salvo
			salvo = ceili(full*part)
			amount = roundi(amount*part*full/salvo)
			seconds *= part*full/salvo
		elif rule.operation in SPELLS:
			seconds *= part
		elif rule.operation != "rewind":
			amount = maxi(1,roundi(amount*part))
	if rule.operation in BARRAGE:
		muted = maxf(muted,seconds+0.5)
	match rule.operation:
		"rage":
			hero.status.stack(&"rage",int(rule.amount),seconds,5)
		"extend":
			hero.status.extend(&"rage",seconds)
		"chain":
			chain(target,amount,rule.radius)
		"storm":
			volleys.append({"kind":"storm","amount":amount,"left":salvo,"pause":0.35,"next":0.0})
		"riders":
			volleys.append({"kind":"riders","amount":amount,"left":salvo,"pause":0.4,"next":0.0})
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
				build.heal(amount)
		"field_frost", "field_poison", "field_burn":
			var kind := rule.operation.trim_prefix("field_")
			show_area(target.position,rule.radius,seconds,Color("79dcff44") if kind == "frost" else (Color("95cb6255") if kind == "poison" else Color("ff784653")),kind)
			fields.append({"kind":kind,"at":target.position,"radius":rule.radius,"left":seconds,"next":0.0})
		"weak":
			for foe: Revenant in build.town.enemies.duplicate():
				var end := dash_origin + hero.dash.direction * 136
				if Geometry2D.get_closest_point_to_segment(foe.position,dash_origin,end).distance_to(foe.position) < rule.radius:
					inflict(foe,"weak",1,seconds)
		"frost","poison","vulnerable","burn":
			inflict(target,rule.operation,int(rule.amount),seconds)
		"weaken":
			inflict(target,"weak",int(rule.amount),seconds)
		"poison_area":
			FxSkin.blast(build.town.layout,target.position,rule.radius,Color("95cb62"),0.3)
			inflict_area(target.position,rule.radius,"poison",int(rule.amount),seconds)
		"frost_burst":
			if hero.status.count(&"rage"):
				FxSkin.blast(build.town.layout,target.position,rule.radius,Color("79dcff"),0.3)
				inflict_area(target.position,rule.radius,"frost",int(rule.amount),seconds)
		"spread_poison":
			if chain_from.status.count(&"poison"):
				inflict(target,"poison",int(rule.amount),seconds)
		"pyre":
			if target.status.count(&"burn") and target.status.count(&"weak"):
				pulse(target.position,rule.radius,amount)
		"toll":
			if target.status.count(&"poison"):
				build.gain(amount)
		"field_orb":
			var node := sigil("Perun",34)
			node.position = target.position
			build.town.layout.add_child(node)
			orbs.append({"node":node,"at":target.position,"radius":rule.radius,"amount":amount,"left":seconds,"next":0.5})
		"thread":
			var tip := dash_origin + hero.dash.direction * 136
			streak(dash_origin,tip,Color("c9f1ff"),seconds)
			threads.append({"from":dash_origin,"to":tip,"left":seconds,"amount":int(rule.amount),"caught":[]})
		"sparks":
			sparks.append({"left":hero.dash.remaining,"radius":rule.radius,"amount":int(rule.amount),"seconds":seconds})
		"shed":
			if not shed_used:
				shed_used = true
				hero.health.immune = maxf(hero.health.immune,1.0)
				flare(hero.position,"Veles",rule.radius)
				inflict_area(hero.position,rule.radius,"poison",int(rule.amount),seconds)
		"lament":
			var stacks := target.status.count(&"weak")
			if stacks:
				for foe: Revenant in nearest(target,2,INF):
					streak(target.position,foe.position,Color("ce92ff"),0.25)
					inflict(foe,"weak",stacks,seconds)
		"grave_storm":
			if target.status.count(&"weak"):
				flare(target.position,"Perun",rule.radius)
				lightning_area(target.position,rule.radius,amount)
		"finale_burn":
			if build.combo_step == 2:
				inflict(target,"burn",int(rule.amount),seconds)
		"burn_area":
			flare(target.position,"Brigid",rule.radius)
			inflict_area(target.position,rule.radius,"burn",int(rule.amount),seconds)
		"slow_time":
			slow_time = seconds
			slow_rate = 1.0-rule.amount*0.01
		"sisters":
			call_sisters(seconds,amount*0.01)
		"undead":
			for i: int in salvo:
				Ghoul.summon.call_deferred(build.town,Vector2(52*(1 if i % 2 == 0 else -1),0),seconds)
		_:
			powers.apply(rule,target,amount,seconds)

func inflict(target: Fighter, kind: String, amount: int, duration: float) -> void:
	if target.health.current <= 0:
		return
	var cap := 5 if kind in ["burn","frost"] else 3
	if kind == "poison":
		cap = 10 + roundi(build.stat("poison_cap"))
	target.status.stack(kind,amount,duration,cap)
	Sound.play({"weak":"curse","vulnerable":"curse"}.get(kind,kind),target.global_position)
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
	if kind == "frost" and build.stat("freeze") > 0 and target.status.count(&"frost") >= 5 and target.health.current > 0:
		freeze(target as Revenant)

func inflict_area(at: Vector2, radius: float, kind: String, amount: int, duration: float) -> void:
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			inflict(foe,kind,amount,duration)

# Gemeinsamer Weg für jeden Blitzschaden, damit Duos und Gespaltene Eiche überall greifen.
func lightning(target: Fighter, amount: int) -> void:
	if target.health.current <= 0:
		return
	var scale := build.divine.conduct()*build.hero.stats.force() * (1.0 + build.stat("rage_lightning")*0.01*build.hero.status.count(&"rage"))
	if target.status.count(&"poison"):
		scale *= build.multiplier("poison_lightning")
	target.receive(roundi(amount*scale),Vector2.ZERO,false,true,build.multiplier("armor_break"))
	Sound.play("lightning",target.global_position)

func lightning_area(at: Vector2, radius: float, amount: int) -> void:
	FxSkin.blast(build.town.layout,at,radius,Color("96ccff"),0.3)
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
		streak(start,next.position,Color("98ddff"),0.18)
		start = next.position
		lightning(next,roundi(amount * (build.multiplier("frost_chain") if next.status.count(&"frost") else 1.0)))
		chain_from = previous
		fire("chain",next)
		previous = next

func pulse(at: Vector2, radius: float, amount: int, force := 0.0) -> void:
	FxSkin.blast(build.town.layout,at,radius,Color("ffcc74"),0.3)
	Sound.play("wave",at)
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			foe.receive(roundi(amount*build.hero.stats.force()),at.direction_to(foe.position)*force,false,force == 0)

# Kind: "frost", "poison", "burn" oder "mark" für die Marke vor einem Einschlag.
func show_area(at: Vector2, radius: float, seconds: float, tint: Color, kind := "mark") -> void:
	FxZone.lay(build.town.layout,at,radius,seconds,tint,kind)

func killed(foe: Revenant) -> void:
	build.kills += 1
	if build.stat("kindle") > 0 and build.kills % 3 == 0:
		build.heal(build.stat("kindle"))
	build.combos.killed(foe)
	build.divine.killed(foe)
	Market.popped(build,foe)
	fire("kill",foe)

func streak(from: Vector2, to: Vector2, tint: Color, seconds: float) -> void:
	var line := Line2D.new()
	line.points = PackedVector2Array([from,to])
	line.width = 3
	line.default_color = tint
	build.town.layout.add_child(line)
	line.create_tween().tween_callback(line.queue_free).set_delay(seconds)

# Pinselring in der Farbe des Gottes.
func flare(at: Vector2, patron: String, radius: float) -> void:
	var fx = Ink.spawn(build.town.layout,at,"ring",Seal.tone(patron),radius,0.4)
	fx.patron = patron

# Schwebendes Götterzeichen, aufrecht trotz gestauchter Welt.
func sigil(patron: String, radius: float) -> Node2D:
	var node := Node2D.new()
	var tone := Seal.tone(patron)
	node.scale.y = 1.0/WorldView.PROJECTION
	node.z_index = 3
	node.draw.connect(func() -> void:
		for i: int in 6:
			node.draw_circle(Vector2.ZERO,radius*(1.0-i*0.14),Color(tone,0.1))
		node.draw_arc(Vector2.ZERO,radius,0,TAU,40,tone,2,true)
		Seal.rune(node,patron,Vector2.ZERO,1.5,Color.WHITE))
	return node

func nearest(origin: Fighter, limit: int, radius: float) -> Array[Revenant]:
	var found: Array[Revenant] = []
	for foe: Revenant in build.town.enemies:
		if foe != origin and foe.health.current > 0 and origin.position.distance_to(foe.position) <= radius:
			found.append(foe)
	found.sort_custom(func(a: Revenant, b: Revenant) -> bool:
		return origin.position.distance_squared_to(a.position) < origin.position.distance_squared_to(b.position))
	return found.slice(0,limit)

# Gewitterfront: der achte Waffentreffer.
func front(target: Fighter, amount: int) -> void:
	flare(target.position,"Perun",70)
	lightning(target,amount)

# Kerzenweihe: der Haken der Silberkette zündet beim Zupacken.
func candle(at: Vector2) -> void:
	var entry := build.find("candle")
	if entry:
		var rule := entry.item.effects[0]
		FxSkin.blast(build.town.layout,at,rule.radius,Color("ff7846"),0.3)
		inflict_area(at,rule.radius,"burn",int(rule.amount),rule.duration)

# Starre: fünf Stapel Frost werden zu Eis.
func freeze(foe: Revenant) -> void:
	foe.status.stacks.erase(&"frost")
	Sound.play("freeze",foe.global_position)
	flare(foe.position,"Perchta",70)
	if not foe.data.second.is_empty():
		foe.receive(roundi(build.stat("freeze")*build.hero.stats.force()),Vector2.ZERO,false,true)
		return
	foe.stagger(1.0)
	foe.modulate = Color("8fdcff")
	foe.create_tween().tween_property(foe,"modulate",Color.WHITE,0.2).set_delay(0.8)

func wounded() -> void:
	var health := build.hero.health
	if not shed_used and health.current > 0 and health.current < health.maximum*0.3:
		fire("wounded",build.hero)

func escorted() -> bool:
	if build.stat("escort") <= 0:
		return false
	for foe: Revenant in build.town.enemies:
		if foe.status.count(&"poison"):
			return true
	return false

# Tempo der Gegner und ihrer Geschosse. Bosse stehen nie ganz still.
func pace(foe: Revenant = null) -> float:
	var value := slow_rate if slow_time > 0 else 1.0
	if stasis > 0:
		return minf(value,0.5) if foe and not foe.data.second.is_empty() else 0.0
	return value

func dismiss_sisters() -> void:
	for sister: AnimatedSprite2D in sisters:
		if is_instance_valid(sister):
			sister.queue_free()
	sisters.clear()
	sister_time = 0

func call_sisters(seconds: float, share: float) -> void:
	dismiss_sisters()
	sister_time = seconds
	sister_share = share
	var original := build.hero.get_node("Sprite") as AnimatedSprite2D
	for i: int in 2:
		var sister := AnimatedSprite2D.new()
		sister.sprite_frames = original.sprite_frames
		sister.scale = original.scale
		sister.offset = original.offset
		sister.modulate = Color(0.55,0.35,0.85,0.7)
		build.town.get_node("Entities").add_child(sister)
		sisters.append(sister)
	follow_sisters()

func follow_sisters() -> void:
	var original := build.hero.get_node("Sprite") as AnimatedSprite2D
	for i: int in sisters.size():
		sisters[i].position = build.hero.position + build.hero.facing.orthogonal()*(58 if i == 0 else -58)
		sisters[i].animation = original.animation
		sisters[i].frame = original.frame

# Die Schwestern wiederholen den Waffenangriff an ihrem Platz.
func echo(weapon: WeaponData, index: int, power: int) -> void:
	for sister: AnimatedSprite2D in sisters:
		if index == 3 and weapon.returning:
			var spear := ReturningSpear.new()
			build.hero.get_parent().add_child(spear)
			spear.launch(build.hero,weapon)
			spear.position = sister.position
			spear.share = sister_share
			continue
		if index == 3 and weapon.door:
			var shield := ThrownShield.new()
			build.hero.get_parent().add_child(shield)
			shield.launch(build.hero,weapon)
			shield.position = sister.position
			shield.share = sister_share
			continue
		var box := HitboxComponent.create(build.hero,build.hero.facing,weapon.reach[index],weapon.arc[index],roundi(power*sister_share),weapon.push[index],false,weapon.lane(index))
		box.kind = "echo"
		box.position = sister.position

func _physics_process(dt: float) -> void:
	muted = maxf(0,muted-dt)
	slow_time = maxf(0,slow_time-dt)
	stasis = maxf(0,stasis-dt)
	if sister_time > 0:
		sister_time -= dt
		follow_sisters()
		if sister_time <= 0:
			dismiss_sisters()
	for orb: Dictionary in orbs.duplicate():
		orb.left -= dt
		orb.next -= dt
		var goal: Revenant
		for foe: Revenant in build.town.enemies:
			if goal == null or foe.position.distance_to(orb.at) < goal.position.distance_to(orb.at):
				goal = foe
		if goal:
			orb.at = orb.at.move_toward(goal.position,120*dt)
			orb.node.position = orb.at
		if orb.next <= 0:
			orb.next += 0.5
			lightning_area(orb.at,orb.radius,orb.amount)
		if orb.left <= 0:
			orb.node.queue_free()
			orbs.erase(orb)
	for thread: Dictionary in threads.duplicate():
		thread.left -= dt
		if thread.left <= 0:
			threads.erase(thread)
			continue
		for foe: Revenant in build.town.enemies.duplicate():
			if foe.get_instance_id() in thread.caught or Geometry2D.get_closest_point_to_segment(foe.position,thread.from,thread.to).distance_to(foe.position) > 26:
				continue
			thread.caught.append(foe.get_instance_id())
			foe.stagger(0.35)
			inflict(foe,"frost",thread.amount,3)
	for spark: Dictionary in sparks.duplicate():
		spark.left -= dt
		if spark.left <= 0:
			sparks.erase(spark)
			flare(build.hero.position,"Brigid",spark.radius)
			inflict_area(build.hero.position,spark.radius,"burn",spark.amount,spark.seconds)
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
			FxSkin.blast(build.town.layout,foe.position,37,Color("96ccff"),0.3)
			lightning(foe,volley.amount)

# Geisterreiter fegen quer durch den Raum, side ist die Laufrichtung.
func ride(amount: int, side: int) -> void:
	var box: Rect2 = build.town.layout.area()
	Sound.play("riders")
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
		foe.receive(roundi(amount*build.hero.stats.force()),Vector2(360*side,0))
