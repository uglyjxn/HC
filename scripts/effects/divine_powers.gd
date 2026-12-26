class_name DivinePowers
extends Node

# Segen, die zuschlagen statt Status zu verteilen: Geisterspeere, Windhose, Himmelshammer, Raben, Lawine,
# Wölfe, Amboss … Fliegendes läuft über WildPowers.throw(), Fallendes und Verzögertes liegt hier.
const Seal := preload("res://district/seal.gd")
# Passive Segen auf Kills: beim wievielten es so weit ist.
const RIDER_KILLS := 4
const PHOENIX_KILLS := 3
const BREAD_KILLS := 5
const GRAVE_KILLS := 4
const HAMMER_HITS := 4
const GUARD_PAUSE := 6.0
const CROWD := 200.0
const CROWD_LIMIT := 8
const WOLVES := 2
const LEDGER_KILLS := 3
const FATTEN_KILLS := 5
const BITES := 5

var build: BuildManager
var hero: Hunter
# Was gleich passiert: [Sekunden, Aufruf]. Nie Gegner merken, sie können dann schon weg sein.
var later: Array[Array] = []
# Fallendes: {node, left, whole, at, amount, radius, patron, force, lightning}.
var falls: Array[Dictionary] = []
# Läuft am Ende des Dashs: [Sekunden, Aufruf].
var landings: Array[Array] = []
var wolves: Array[Dictionary] = []
var loaves: Array[PowerBody] = []
var guard: PowerBody
var guard_wait := 0.0
var hammer_hits := 0
var kills := 0
# Je Schlag zündet ein Schlusshieb-Segen nur einmal, egal wie viele Gegner er trifft.
var spent: Array[String] = []
var last_step := -1
# Zorn des Perun: Restzeit und Schaden je Blitz.
# Wachsen ohne Grenze, aber nur in diesem Raum: Tempo aus Treffern und Stärke der Blitze, beides in Prozent.
var speed := 0.0
var current := 0.0
var untouched := true
var bites := 0
var wrath := 0.0
var wrath_amount := 0
var zapping := false
# Krähensturm, Schneesturm, Drachenatem: {kind, left, next, amount}.
var storms: Array[Dictionary] = []
var gusts: Dictionary[int,float] = {}

func setup(manager: BuildManager) -> void:
	build = manager
	hero = build.hero
	hero.attack.struck.connect(swung)

func reset_room() -> void:
	later.clear()
	landings.clear()
	storms.clear()
	gusts.clear()
	speed = 0
	current = 0
	untouched = true
	wrath = 0
	for fall: Dictionary in falls:
		drop(fall.node)
	falls.clear()
	for wolf: Dictionary in wolves:
		drop(wolf.node)
	wolves.clear()
	for loaf: PowerBody in loaves:
		drop(loaf)
	loaves.clear()
	drop(guard)
	guard = null

func drop(node: Variant) -> void:
	if is_instance_valid(node):
		node.queue_free()

func has(key: String) -> bool:
	return build.stat(key) > 0

func after(seconds: float, what: Callable) -> void:
	later.append([seconds,what])

# ---- Bausteine ----

func near(at: Vector2, radius: float) -> Array[Revenant]:
	return build.powers.foes().filter(func(foe: Revenant) -> bool: return foe.position.distance_to(at) <= radius)

# Einschlag in der Farbe des Gottes: Schaden im Umkreis und Wucht nach außen.
func blast(at: Vector2, radius: float, amount: float, patron: String, force := 0.0) -> void:
	build.executor.flare(at,patron,radius)
	build.executor.pulse(at,radius,roundi(amount),force)

func fall(kind: String, patron: String, at: Vector2, wait: float, amount: float, radius: float, force := 0.0, lightning := false) -> void:
	falls.append({"node":null,"kind":kind,"wait":wait,"left":0.32,"at":at,"amount":amount,"radius":radius,"patron":patron,"force":force,"lightning":lightning})

# Sucht sich selbst ein Ziel. bites: so viele Gegner trifft es, bevor es vergeht.
func hunt(kind: String, patron: String, at: Vector2, way: Vector2, amount: float, bites := 1, burst := 0.0) -> void:
	build.powers.throw(kind,patron,at,way,{"speed":560.0,"left":2.2,"amount":build.powers.scaled(amount),"radius":34.0,"homing":9.0,"bites":bites,"burst":burst,"ghostly":true})

func fan(kind: String, patron: String, count: int, spread: float, amount: float, traits := {}) -> void:
	for i: int in count:
		var way := hero.facing.rotated(spread*(float(i)/maxi(1,count-1)-0.5))
		var own := {"speed":720.0,"left":0.7,"amount":build.powers.scaled(amount),"radius":32.0,"force":90.0}
		own.merge(traits,true)
		build.powers.throw(kind,patron,hero.position+way*24,way,own)

func around(at: Vector2, kind: String, patron: String, count: int, amount: float, skip := 0) -> void:
	for i: int in count:
		var way := Vector2.from_angle(TAU*i/count+0.3)
		build.powers.throw(kind,patron,at+way*20,way,{"speed":560.0,"left":0.5,"amount":build.powers.scaled(amount),"radius":30.0,"single":true,"skip":skip})

# Verteilt Einschläge auf die Gegner im Raum, reihum.
func rain(kind: String, patron: String, count: int, pause: float, amount: float, radius: float, force := 0.0) -> void:
	for i: int in count:
		after(i*pause,func() -> void:
			var flock := build.powers.foes()
			if not flock.is_empty():
				fall(kind,patron,flock[i % flock.size()].position,0,amount,radius,force))

# ---- Fragen und Meldungen aus dem Kampf ----

# Im Getümmel: je Gegner in der Nähe mehr Schaden.
func weigh() -> float:
	var kept := build.hoard
	var scale: float = 1.0+(kept.get("ledger",0.0)+kept.get("year_rings",0.0))*0.01
	if last_step == 2 and kept.has("reforge"):
		scale *= 1.0+kept.reforge*0.01
	if not has("throng"):
		return scale
	return scale*(1.0+build.stat("throng")*0.01*mini(CROWD_LIMIT,near(hero.position,CROWD).size()))

func tempo() -> float:
	return speed*0.01

# Stehende Ladung: Jeder Blitz macht den nächsten stärker.
func conduct() -> float:
	if not has("conductor"):
		return 1.0
	current += build.stat("conductor")
	return 1.0+(current-build.stat("conductor"))*0.01

# Alles wieder bereit.
func recharge(dash := true, chain := true, special := true) -> void:
	if dash:
		hero.dash.charges = hero.dash.maximum
	if chain:
		hero.ammo = maxi(hero.ammo,hero.chains())
	if special:
		build.combos.renew()

# Elias wurde getroffen.
func hurt() -> void:
	speed *= 0.5
	untouched = false

# Der Raum ist geschafft.
func cleared() -> void:
	if has("year_rings"):
		build.collect("year_rings",build.stat("year_rings")*(2 if untouched else 1))
		build.combos.word("Unberührt!" if untouched else "Ein Ring mehr")

# Eispanzer: fängt den nächsten Treffer ab. Wahr heißt, der Treffer ist weg.
func shield() -> bool:
	if not has("snow_guard") or guard_wait > 0:
		return false
	guard_wait = GUARD_PAUSE
	drop(guard)
	guard = null
	hero.health.immune = maxf(hero.health.immune,0.5)
	Sound.play("freeze",hero.global_position)
	blast(hero.position,170,build.stat("snow_guard"),"Perchta",460)
	around(hero.position,"icicle","Perchta",10,build.stat("snow_guard")*0.3)
	return true

func swung(index: int) -> void:
	spent.clear()
	last_step = index

# Der Schlusshieb hat getroffen, einmal je Hieb.
func finished() -> void:
	if has("spear_echo"):
		fan("spear","Wodan",1,0,build.stat("spear_echo"),{"speed":1050.0,"left":0.75,"radius":40.0,"force":220.0})
		Sound.play("spear_throw",hero.global_position)
	if has("ice_lance"):
		fan("icicle","Perchta",3,0.5,build.stat("ice_lance"),{"speed":820.0})
	if has("raven_strike"):
		for i: int in 3:
			hunt("raven","Morrígan",hero.position,hero.facing.rotated((i-1)*0.9),build.stat("raven_strike"))
	if has("vipers"):
		for side: int in [-1,1]:
			hunt("snake","Veles",hero.position,hero.facing.rotated(side*0.7),build.stat("vipers"),3)
	if has("forge_hammer"):
		var way := hero.facing
		var from := hero.position
		var far := Footing.clear(hero,from,from+way*330)
		for i: int in 3:
			if 90+i*100 <= far+40:
				after(0.05+i*0.09,erupt.bind(from+way*(90+i*100),build.stat("forge_hammer")))

func erupt(at: Vector2, amount: float) -> void:
	Sound.play("blast",hero.get_parent().to_global(at),-5)
	var column := build.powers.body("flame","Brigid",at)
	column.life = 0.45
	blast(at,72,amount,"Brigid",240)

# Direkte Treffer mit Waffe, Spezial und Silberkette.
func landed(target: Fighter, kind: String) -> void:
	if kind not in ["attack","special","cast"]:
		return
	if has("insatiable"):
		speed += build.stat("insatiable")
	if kind == "attack" and last_step == 2 and "finish" not in spent:
		spent.append("finish")
		finished()
	if has("reforge") and kind == "attack" and last_step == 2 and "reforge" not in spent:
		spent.append("reforge")
		build.collect("reforge",build.stat("reforge"))
	if has("crit") and kind != "cast" and hero.stats.critical and "crit" not in spent:
		spent.append("crit")
		recharge()
		build.combos.word("Rückschlag!")
	if has("fifth_bite") and kind == "attack":
		bites += 1
		if bites >= BITES:
			bites = 0
			build.combos.renew(build.stat("fifth_bite"))
	if has("sky_hammer") and kind != "cast":
		hammer_hits += 1
		if hammer_hits % HAMMER_HITS == 0:
			fall("hammer","Perun",target.position,0,build.stat("sky_hammer"),95,260,true)
	if wrath > 0 and not zapping:
		zapping = true
		build.powers.bolt("Perun",target.position+Vector2(0,-420),target.position)
		build.executor.lightning_area(target.position,60,wrath_amount)
		zapping = false

func killed(foe: Revenant) -> void:
	kills += 1
	var at := foe.position
	var skip := foe.get_instance_id()
	if has("ledger") and kills % LEDGER_KILLS == 0:
		build.collect("ledger",build.stat("ledger"))
	if has("fatten") and kills % FATTEN_KILLS == 0:
		var fat := maxi(1,roundi(build.stat("fatten")))
		build.collect("fatten",fat)
		hero.health.maximum += fat
		hero.health.current = mini(hero.health.maximum,hero.health.current+fat)
	if has("open_grave"):
		recharge(true,true,false)
		build.gain(build.stat("open_grave"))
	if has("ghost_rider") and kills % RIDER_KILLS == 0:
		build.executor.volleys.append({"kind":"riders","amount":roundi(build.stat("ghost_rider")),"left":1,"pause":0.1,"next":0.1})
	if has("discharge"):
		after(0.08,discharge.bind(at))
	if has("soul_harvest"):
		hunt("ghost","Morrígan",at,Vector2.UP,build.stat("soul_harvest"),1,60.0)
	if has("shatter"):
		after(0.05,func() -> void: around(at,"icicle","Perchta",6,build.stat("shatter"),skip))
	if has("phoenix") and kills % PHOENIX_KILLS == 0:
		hunt("phoenix","Brigid",at,Vector2.UP,build.stat("phoenix"),1,115.0)
	if has("bread") and kills % BREAD_KILLS == 0 and not foe.fell:
		loaves.append(build.powers.body("bread","Brigid",at))

func discharge(at: Vector2) -> void:
	var flock := near(at,300)
	flock.sort_custom(func(a: Revenant, b: Revenant) -> bool: return at.distance_squared_to(a.position) < at.distance_squared_to(b.position))
	for foe: Revenant in flock.slice(0,3):
		build.powers.bolt("Perun",at,foe.position)
		build.executor.lightning(foe,roundi(build.stat("discharge")))

# ---- Auslöser aus den Segen ----

# Gibt zurück, ob die Operation hierher gehört.
func apply(rule: EffectRule, target: Fighter, amount: int, seconds: float) -> bool:
	var at := target.position
	match rule.operation:
		"blast":
			blast(at,rule.radius,amount,patron_of(rule),220)
		"bite":
			target.receive(build.powers.scaled(amount),Vector2.ZERO,false,true)
		"finale_blast":
			if last_step == 2 and once(rule):
				blast(at,rule.radius,amount,patron_of(rule),160)
		"end_blast":
			landings.append([hero.dash.remaining,func() -> void: blast(hero.position,rule.radius,amount,patron_of(rule),520)])
		"end_pull":
			hero.health.immune = maxf(hero.health.immune,0.45)
			landings.append([hero.dash.remaining,burrow.bind(rule.radius,amount)])
		"trail_hit":
			var tip := hero.position+hero.dash.direction*136
			for foe: Revenant in build.powers.foes():
				if Geometry2D.get_closest_point_to_segment(foe.position,hero.position,tip).distance_to(foe.position) <= rule.radius:
					foe.receive(build.powers.scaled(amount),Vector2.ZERO,false,true)
		"dash_wave":
			build.powers.throw("wave","Wodan",hero.position,hero.dash.direction,{"speed":900.0,"left":0.5,"amount":build.powers.scaled(amount),"radius":46.0,"force":260.0})
		"sparks_out":
			for i: int in 5:
				hunt("shot","Perun",hero.position,Vector2.from_angle(TAU*i/5),amount)
		"decoy":
			decoy(hero.position,amount,rule.radius)
		"ice_statue":
			var statue := build.powers.body("statue","Perchta",hero.position)
			statue.life = 0.7
			var spot := hero.position
			after(0.7,func() -> void:
				blast(spot,rule.radius,amount,"Perchta",300)
				around(spot,"icicle","Perchta",8,amount*0.5))
		"flame_steps":
			for i: int in 4:
				after(0.18+i*0.07,erupt.bind(hero.position+hero.dash.direction*(10+i*42),amount))
		"anchor":
			for i: int in 4:
				after(i*0.35,strike_down.bind(at,rule.radius,amount))
		"scream":
			Sound.play("howl",target.global_position)
			for i: int in 3:
				after(i*0.12,func() -> void: build.executor.flare(at,"Morrígan",rule.radius*(0.5+i*0.25)))
			blast(at,rule.radius,amount,"Morrígan",560)
		"icicle_fall":
			for i: int in 5:
				fall("icicle","Perchta",at+(Vector2.from_angle(i*TAU/4)*60 if i else Vector2.ZERO),i*0.09,amount,52)
		"bone_hand":
			for foe: Revenant in near(at,rule.radius):
				foe.receive(build.powers.scaled(amount),foe.position.direction_to(at)*minf(700,foe.position.distance_to(at)*4.5))
			var hand := build.powers.body("hand","Veles",at)
			hand.life = 0.6
			build.executor.flare(at,"Veles",rule.radius)
		"anvil":
			fall("anvil","Brigid",at,0,amount,rule.radius,320)
		"field_whirlwind":
			build.powers.throw("tornado","Wodan",hero.position+hero.facing*40,hero.facing,{"speed":150.0,"left":seconds,"amount":build.powers.scaled(amount),"radius":78.0,"again":0.35,"bounce":true,"homing":2.5,"drag":150.0})
			Sound.play("riders",hero.global_position)
		"field_rings":
			for i: int in 3:
				after(i*0.22,func() -> void:
					build.executor.flare(hero.position,"Perun",rule.radius*(0.55+i*0.225))
					build.executor.lightning_area(hero.position,rule.radius*(0.55+i*0.225),amount))
		"field_feathers":
			fan("feather","Morrígan",7,1.3,amount,{"speed":880.0})
		"field_snowball":
			build.powers.throw("snowball","Perchta",hero.position+hero.facing*30,hero.facing,{"speed":420.0,"left":1.6,"amount":build.powers.scaled(amount),"radius":30.0,"force":520.0,"grow":1.0})
			Sound.play("riders",hero.global_position)
		"field_paw":
			fall("paw","Veles",hero.position+hero.facing*minf(130,Footing.clear(hero,hero.position,hero.position+hero.facing*130)),0,amount,rule.radius,480)
		"field_fireballs":
			fan("fireball","Brigid",5,1.0,amount,{"speed":620.0,"single":true,"burst":rule.radius})
		"wind_slam":
			var id := target.get_instance_id()
			if not gusts.has(id):
				gusts[id] = 0.6
				blast(at,rule.radius,amount,"Wodan",430)
		"refill":
			recharge(true,false,false)
		"clap":
			for foe: Revenant in near(hero.position,rule.radius):
				build.powers.bolt("Perun",hero.position,foe.position)
				build.executor.lightning(foe,amount)
		"graveyard":
			if build.kills % GRAVE_KILLS == 0:
				var ghoul := Ghoul.new()
				build.town.get_node("Entities").add_child(ghoul)
				ghoul.rise(build.town,at-hero.position,seconds)
		"spear_storm":
			rain("spear","Wodan",12,0.09,amount,70,180)
		"wrath":
			wrath = seconds
			wrath_amount = amount
			build.executor.flare(hero.position,"Perun",210)
			Sound.play("lightning",hero.global_position)
		"crow_storm", "blizzard", "dragon_breath":
			storms.append({"kind":rule.operation,"left":seconds,"next":0.0,"amount":amount,"radius":rule.radius})
		"world_snake":
			rain("serpent","Veles",3,0.55,amount,rule.radius,420)
			Sound.play("howl",hero.global_position)
		_:
			return false
	return true

func patron_of(rule: EffectRule) -> String:
	for entry: BuildManager.Entry in build.active:
		if rule in entry.item.effects:
			return entry.item.patron.split(" + ")[0]
	return ""

func once(rule: EffectRule) -> bool:
	var key := str(rule.get_instance_id())
	if key in spent:
		return false
	spent.append(key)
	return true

func strike_down(at: Vector2, radius: float, amount: int) -> void:
	build.powers.bolt("Perun",at+Vector2(0,-420),at)
	build.executor.lightning_area(at,radius,amount)

func decoy(at: Vector2, amount: int, radius: float) -> void:
	var ghost := build.powers.body("ghost","Morrígan",at)
	ghost.life = 0.55
	after(0.55,func() -> void: blast(at,radius,amount,"Morrígan",380))

# Unter die Erde: Elias bricht hervor und reißt alles zu sich.
func burrow(radius: float, amount: int) -> void:
	build.executor.flare(hero.position,"Veles",radius)
	Sound.play("wall_slam",hero.global_position)
	for foe: Revenant in near(hero.position,radius):
		foe.receive(build.powers.scaled(amount),build.powers.haul(foe))

# ---- Ablauf ----

func _physics_process(dt: float) -> void:
	for list: Array in [later,landings]:
		for item: Array in list.duplicate():
			item[0] -= dt
			if item[0] <= 0:
				list.erase(item)
				(item[1] as Callable).call()
	wrath = maxf(0,wrath-dt)
	for id: int in gusts.keys():
		gusts[id] -= dt
		if gusts[id] <= 0:
			gusts.erase(id)
	tick_falls(dt)
	tick_storms(dt)
	tick_wolves(dt)
	tick_guard(dt)
	tick_bread()

func tick_falls(dt: float) -> void:
	for item: Dictionary in falls.duplicate():
		if item.wait > 0:
			item.wait -= dt
			continue
		if item.node == null:
			item.node = build.powers.body(item.kind,item.patron,item.at)
			item.node.heading = Vector2.DOWN
			item.node.falling = true
			build.executor.show_area(item.at,item.radius,item.left,Color(Seal.tone(item.patron),0.2))
		item.left -= dt
		item.node.height = maxf(0,item.left/0.32)*480
		if item.left > 0:
			continue
		falls.erase(item)
		# Bleibt noch kurz stehen, damit man sieht, was da eingeschlagen ist.
		item.node.life = item.node.age+0.35
		Sound.play("blast",item.node.global_position,-3)
		if item.lightning:
			build.powers.bolt("Perun",item.at+Vector2(0,-420),item.at)
			build.executor.flare(item.at,"Perun",item.radius)
			build.executor.lightning_area(item.at,item.radius,roundi(item.amount))
		else:
			blast(item.at,item.radius,item.amount,item.patron,item.force)

func tick_storms(dt: float) -> void:
	for storm: Dictionary in storms.duplicate():
		storm.left -= dt
		storm.next -= dt
		if storm.left <= 0:
			storms.erase(storm)
			continue
		if storm.next > 0:
			continue
		match storm.kind:
			"crow_storm":
				storm.next = 0.12
				hunt("raven","Morrígan",hero.position,Vector2.from_angle(randf()*TAU),storm.amount)
			"blizzard":
				storm.next = 0.4
				build.executor.flare(hero.position,"Perchta",storm.radius)
				build.executor.pulse(hero.position,storm.radius,storm.amount)
				around(hero.position,"icicle","Perchta",8,storm.amount*0.5)
			"dragon_breath":
				storm.next = 0.15
				fan("fireball","Brigid",3,0.7,storm.amount,{"speed":760.0,"left":0.5,"radius":40.0,"force":60.0})

# Zwei Geisterwölfe laufen mit und springen an, was Elias zu nahe kommt.
func tick_wolves(dt: float) -> void:
	if not has("wolves"):
		if not wolves.is_empty():
			for wolf: Dictionary in wolves:
				drop(wolf.node)
			wolves.clear()
		return
	while wolves.size() < WOLVES:
		wolves.append({"node":build.powers.body("wolf","Veles",hero.position),"rest":0.4*wolves.size()})
	for i: int in wolves.size():
		var wolf := wolves[i]
		wolf.rest -= dt
		var body: PowerBody = wolf.node
		var prey: Revenant = null
		if wolf.rest <= 0:
			var flock := near(hero.position,330)
			flock.sort_custom(func(a: Revenant, b: Revenant) -> bool: return body.position.distance_squared_to(a.position) < body.position.distance_squared_to(b.position))
			if not flock.is_empty():
				# Der zweite Wolf nimmt sich, wenn möglich, einen anderen Gegner.
				prey = flock[mini(i,flock.size()-1)]
		var goal := prey.position if prey else hero.position-hero.facing*46+hero.facing.orthogonal()*(54 if i == 0 else -54)
		var gap := body.position.distance_to(goal)
		body.moving = gap > 12
		if gap > 6:
			body.heading = body.position.direction_to(goal)
		body.position = body.position.move_toward(goal,dt*(640.0 if prey else minf(420,gap*5)))
		if prey and gap < 34:
			wolf.rest = 0.9
			prey.receive(build.powers.scaled(build.stat("wolves")),body.heading*180)
			Sound.play("crit",prey.global_position,-6)

func tick_guard(dt: float) -> void:
	if not has("snow_guard"):
		drop(guard)
		guard = null
		return
	guard_wait -= dt
	if guard_wait > 0:
		return
	if not is_instance_valid(guard):
		guard = build.powers.body("guard","Perchta",hero.position)
	guard.position = hero.position

func tick_bread() -> void:
	for loaf: PowerBody in loaves.duplicate():
		if loaf.position.distance_to(hero.position) > 60:
			continue
		loaves.erase(loaf)
		build.heal(build.stat("bread"))
		blast(loaf.position,150,build.stat("bread")*5,"Brigid",380)
		drop(loaf)
