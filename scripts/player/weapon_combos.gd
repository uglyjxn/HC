class_name WeaponCombos
extends Node

# Augments, die Tastenfolgen belohnen. Jedes gilt für alle Formen seiner Waffe und hängt nur an gemeinsamen
# Ereignissen: Schlag ausgelöst, Treffer, Spezial, Dash, Ausweichen, Kill, Wandaufprall, Silberkette.
# Was nur eine Form betrifft, steht in WeaponAugments und in der Form selbst.
const Ink := preload("res://district/ink.gd")

const CUTS := 5
const CUT := &"cut"
const HOLE := &"bullseye"
const AIMED := &"aimed"
# So lange muss die Pause vor dem Schlusshieb dauern, und so viel länger wartet die Hiebkette dafür.
const PAUSE := 0.14
const PATIENCE := 0.35
const FLYING := 220.0
const BLADES := 5
const KEGS := 4
const MINES := 3
const STAINED := 14
const DOOR_HALF := 80.0

var build: BuildManager
var hero: Hunter
var clock := 0.0
# Was in ein paar Augenblicken passiert: [Sekunden, Aufruf]. Nie Gegner merken, sie können dann schon weg sein.
var later: Array[Array] = []
# Alles, was im Raum steht: Klingen, Fässer, Minen, Blitzableiter, Türen, fallende Lanzen, Schatten.
var props: Array[ForgeProp] = []
# Gegner-ID -> Restzeit.
var crossed: Dictionary[int,float] = {}
var hooked: Dictionary[int,float] = {}
var rebounds: Dictionary[int,float] = {}
var gated: Dictionary[int,float] = {}
# Fliegende Gegner, die andere umreißen: ID -> {left, amount, hit}.
var balls: Dictionary[int,Dictionary] = {}
# Je Schlag: wie viele schon getroffen sind.
var volley := 0
var special_hits: Dictionary[int,bool] = {}
var special_at := -INF
var dash_at := -INF
var dashing := false
var encore := false
# Restzeiten.
var riposte := 0.0
var back := 0.0
var flurry := 0.0
var quick := 0.0
var noon := 0.0
var bell := 0.0
var ringing := 0.0
var rod_wait := 0.0
var rally_left := 0.0
var rally := 0
var ready_pause := false
var stitched := 0
var stitches := 0
var stitch_left := 0.0
var plow := 0
var plow_left := 0.0
var plow_now := 0
var chant := 0
var chant_left := 0.0
var chant_last := ""
# Der laufende Treffer erwischt einen ausholenden Gegner.
var countering := false

func setup(manager: BuildManager) -> void:
	build = manager
	hero = build.hero
	hero.attack.struck.connect(swung)

func has(key: String) -> bool:
	return build.stat("forge_"+key) > 0

func reset_room() -> void:
	for prop: ForgeProp in props:
		if is_instance_valid(prop):
			prop.queue_free()
	props.clear()
	later.clear()
	for list: Dictionary in [crossed,hooked,rebounds,gated,balls,special_hits]:
		list.clear()
	for key: String in ["riposte","back","flurry","quick","noon","bell","ringing","rod_wait","rally_left","stitch_left","plow_left","chant_left"]:
		set(key,0.0)
	for key: String in ["rally","stitches","plow","plow_now","chant","volley"]:
		set(key,0)
	special_at = -INF
	dash_at = -INF
	dashing = false
	encore = false
	ready_pause = false
	chant_last = ""

# ---- Fragen aus Angriff und Bewegung ----

func tempo() -> float:
	return (0.5 if flurry > 0 else 0.0) + (0.6 if noon > 0 else 0.0) + 0.08*stitches

func reach() -> float:
	return 1.5 if back > 0 else 1.0

# Kunstpause: So viel länger bleibt die Hiebkette offen.
func patience() -> float:
	return PATIENCE if has("art_pause") else 0.0

# Aus der Hüfte: Ist das nächste Spezial sofort voll geladen?
func quickdraw() -> bool:
	if quick <= 0 or not has("quickdraw"):
		return false
	quick = 0
	word("Aus der Hüfte!")
	return true

# Zähler über dem Hut: [Stand, Höchststand] oder leer.
func pips() -> Array[int]:
	if chant > 0:
		return [chant,5]
	if plow > 0:
		return [plow,5]
	if stitches > 1:
		return [ceili(stitches/2.0),5]
	return []

# ---- Schaden ----

func weigh(target: Fighter, kind: String, step: int) -> float:
	countering = false
	if kind not in ["attack","special"]:
		return 1.0
	var id := target.get_instance_id()
	var scale := 1.0
	if riposte > 0:
		scale *= 3.0
	if crossed.has(id):
		scale *= 2.0
	if has("coup") and step == 4 and wounded(target):
		scale *= 2.0
	if has("shish"):
		scale *= 1.0+0.4*volley
	if back > 0 and kind == "attack":
		scale *= 1.8
	if (has("counter") or has("stand_firm")) and target is Revenant and target.state == Revenant.State.TELEGRAPH:
		countering = true
		scale *= 2.2 if has("counter") else 1.8
	if has("skeet") and kind == "attack" and target.push.length() > FLYING:
		scale *= 3.0
		word("Tontaube!",target.position)
	if has("last_shell") and last_shot(step):
		scale *= 2.0
	if noon > 0:
		scale *= 1.5
	if rebounds.has(id) and target.push.length() > 150:
		rally = mini(4,rally+1)
		rally_left = 4.0
		scale *= 1.5+0.5*rally
		word("Squash!" if rally == 1 else "Squash  ×%d" % rally,target.position)
	if step == 2 and plow_now > 0:
		scale *= 1.0+0.25*plow_now
	if ringing > 0 and kind == "special":
		scale *= 1.75
	return scale*(1.0+0.15*chant)

func last_shot(step: int) -> bool:
	var form := hero.attack.form
	if form:
		return step == 0 and form.gauge() > 0.75
	return step == 2

func wounded(target: Fighter) -> bool:
	return target.health.current*4 < target.health.maximum

func landed(target: Fighter, kind: String, step: int) -> void:
	if kind not in ["attack","special"]:
		return
	var id := target.get_instance_id()
	var alive := target.health.current > 0
	var first := volley == 0
	volley += 1
	if has("liturgy") and first:
		sing("special" if kind == "special" else ("dash" if step == 4 else "attack"))
	if countering:
		countering = false
		word("Konter!",target.position)
		Sound.play("armor_break",target.global_position,-4)
		if has("stand_firm"):
			for foe: Revenant in near(target.position,150):
				foe.stagger(1.2)
		elif alive:
			target.stagger(0.7)
	if riposte > 0:
		word("Riposte!",target.position)
		target.stagger(1.0)
	if kind == "attack":
		attack_landed(target,id,step,alive,first)
	else:
		special_landed(target,id)
	if rebounds.has(id):
		rebounds.erase(id)
	if has("wrecking") and alive and target.push.length() > 380:
		roll(id,35)

func attack_landed(target: Fighter, id: int, step: int, alive: bool, first: bool) -> void:
	if crossed.has(id):
		crossed.erase(id)
		word("Seitenwechsel!",target.position)
		cut(target,2)
	if hooked.has(id):
		hooked.erase(id)
		snatched(target,id,alive)
	if step == 2 and has("open_wounds"):
		tear(target,12)
	elif step in [0,1] and has("open_wounds"):
		cut(target,1)
	if step == 4:
		if has("red_thread"):
			cut(target,3)
		if has("coup"):
			finish(target)
		if has("plow"):
			plow = mini(5,plow+1)
			plow_left = 5.0
	if step == 2 and has("big_bell"):
		bell = 1.6
	if has("bullseye") and target.health.current > 0 and hero.position.distance_to(target.position) >= hero.attack.weapon.reach[step]*reach()*WeaponAugments.TIP:
		target.status.stack(HOLE,1,6.0,3)
		if target.status.count(HOLE) >= 3:
			target.status.stacks.erase(HOLE)
			word("Ins Schwarze!",target.position)
			boom(target.position,100,70,260,1.2)
	if has("sewing"):
		if stitched == id:
			stitches = mini(10,stitches+1)
		elif first:
			stitched = id
			stitches = 1
		stitch_left = 2.0
	if has("rod"):
		for prop: ForgeProp in props:
			if prop.kind == "rod" and first:
				arc(target.position,prop.position)
				break
	if has("quickdraw"):
		quick = 0.9
	if has("tracer") and target.status.count(AIMED):
		target.status.stacks.erase(AIMED)
		boom(target.position,110,45,240)
	if has("ricochet") and first:
		var next := closest(target.position,260,id)
		if next:
			build.executor.streak(target.position,next.position,GunBlast.SILVER,0.14)
			next.receive(scaled(hero.attack.weapon.damage[step]*(0.5 if hero.attack.form else 1.5)),Vector2.ZERO,false,true)

func special_landed(target: Fighter, id: int) -> void:
	if has("red_thread"):
		var torn := tear(target,14)
		if torn > 0:
			build.heal(torn)
	if has("flurry"):
		flurry = 3.0
	if has("tracer"):
		target.status.stack(AIMED,1,6.0,1)
	if has("rod") and rod_wait > 0:
		rod_wait = 0
		clear_kind("rod",0)
		place("rod",target.position,6.0)
	if has("stained_glass"):
		var turn := hero.facing.angle()
		for i: int in 3:
			var way := Vector2.from_angle(turn+TAU*i/3+0.5)
			build.powers.hurl(target.position+way*46,way,STAINED,"glass",0.5)
	if has("rain") and not special_hits.has(id):
		special_hits[id] = true
		if special_hits.size() == 3:
			rain()

# Der erste Treffer gegen jemanden, der an der Silberkette hing.
func snatched(target: Fighter, id: int, alive: bool) -> void:
	if has("hook_cut"):
		cut(target,CUTS)
		target.receive(scaled(40),Vector2.ZERO,false,true)
	if not alive:
		return
	if has("pitchfork"):
		target.receive(scaled(45),hero.facing*900)
		target.stagger(0.6)
		roll(id,45)
		word("Heugabel!",target.position)
	if has("bouncer"):
		target.push *= 1.8

func cut(target: Fighter, amount: int) -> void:
	if target.health.current > 0:
		target.status.stack(CUT,amount,8.0,CUTS)

# Reißt alle Schnitte auf und sagt, wie viele es waren.
func tear(target: Fighter, each: int) -> int:
	var count := target.status.count(CUT)
	if count == 0:
		return 0
	target.status.stacks.erase(CUT)
	Ink.spawn(build.town.layout,target.position+Vector2(0,-46),"hit",Color("ff3f5a"),60+16*count,0.34)
	Sound.play("crit",target.global_position)
	target.receive(scaled(each*count),Vector2.ZERO,false,true)
	return count

func finish(target: Fighter) -> void:
	var health := target.health
	if health.current > 0 and wounded(target) and not health.elite and target is Revenant and target.data.second.is_empty():
		target.receive(health.current+health.armor,Vector2.ZERO,false,true)
	if health.current <= 0:
		word("Gnadenstoß!",target.position)
		hero.dash.charges = mini(hero.dash.maximum,hero.dash.charges+1)

func sing(kind: String) -> void:
	if chant_last == kind:
		return
	chant = mini(5,chant+1) if chant_last != "" else 0
	chant_last = kind
	chant_left = 3.0
	if chant == 5:
		word("Amen!")

# ---- Meldungen aus dem Kampf ----

# Jeder ausgelöste Schlag, auch wenn er nichts trifft.
func swung(index: int) -> void:
	volley = 0
	plow_now = 0
	riposte = minf(riposte,0.25)
	if index != 3:
		back = minf(back,0.22)
	else:
		special_at = clock
	var data := hero.attack.weapon
	if index == 2:
		var paused := ready_pause and has("art_pause")
		if paused:
			word("Kunstpause!")
			Sound.play("heavy_swing",hero.global_position)
			after(0.05,func() -> void: boom(hero.position,165,data.damage[2],480))
		if has("air_cut"):
			for turn: float in ([-0.35,0.0,0.35] if paused else [0.0]):
				build.powers.throw("wave","",hero.position,hero.facing.rotated(turn),{"speed":780.0,"left":0.6,"amount":scaled(22),"radius":46.0,"force":120.0})
		if has("ghost_blades"):
			clear_kind("blade",BLADES-1)
			place("blade",hero.position+hero.facing*minf(110,Footing.clear(hero,hero.position,hero.position+hero.facing*110)),12.0)
		if has("windmill"):
			after(0.16,whirl)
		if has("ghost_door"):
			clear_kind("door",0)
			place("door",hero.position+hero.facing*175,4.0).aim = hero.facing
		plow_now = plow
		plow = 0
	ready_pause = false
	if index == 4:
		if has("triple"):
			for wait: float in [0.13,0.26]:
				after(wait,stab)
		if has("rocket_jump") and boom(hero.position,120,40,320) > 0:
			hero.dash.charges = mini(hero.dash.maximum,hero.dash.charges+1)
	if has("phantom") and index != 3:
		after(0.1,mirror.bind(index))
	if data.family == "gun" and not (index == 3 and hero.attack.form):
		after(0.03,spark.bind(index))

# Einmal je Spezial, bevor es trifft.
func special() -> void:
	special_hits.clear()
	rod_wait = 1.8
	for prop: ForgeProp in props:
		if prop.kind == "blade" and not prop.homing:
			prop.homing = true
			Sound.play("spear_throw",prop.global_position,-8)
	if bell > 0:
		bell = 0
		ringing = 2.5
		word("Große Glocke!")
		Sound.play("bell_low",hero.global_position)
		boom(hero.position,180,30,300)

# Rechtsklick, schon bevor das Spezial losgeht.
func called() -> void:
	if not has("foundation") or clock-dash_at > 0.6 or hero.attack.cooldown > 0.15 or hero.attack.door.away():
		return
	dash_at = -INF
	word("Grundstein!")
	DoorBlast.slam(hero,1.0)
	boom(hero.position,160,55,180,0.8)

func dashed() -> void:
	dash_at = clock
	dashing = true
	encore = has("encore") and clock-special_at < 0.8
	if has("backstep") and hero.dash.direction.dot(hero.facing) < -0.3:
		back = 1.4
	if has("phantom"):
		clear_kind("phantom",0)
		place("phantom",hero.position,3.0).uses = 3
	if has("trip_mine"):
		clear_kind("mine",MINES-1)
		place("mine",hero.position,14.0)
	if has("fast_hands"):
		refill()

# Schneller Zug: Läufe voll, Kessel kalt.
func refill() -> void:
	var attack := hero.attack
	if attack.form:
		if attack.form.gauge() > 0:
			attack.form.set("heat",0.0)
			attack.form.set("hot",false)
			attack.form.set("warm",false)
			reloaded()
		return
	if attack.gun.shells < attack.gun.capacity() or attack.gun.reload > 0:
		attack.gun.shells = attack.gun.capacity()
		if attack.gun.reload <= 0:
			reloaded()
		attack.gun.reload = 0
		Sound.play("gun_reload",hero.global_position)

func reloaded() -> void:
	if has("hot_shells"):
		boom(hero.position,145,24,340)

func landed_dash() -> void:
	if encore:
		encore = false
		word("Zugabe!")
		Sound.play("sabre_spin",hero.global_position)
		boom(hero.position,160,hero.attack.weapon.damage[3]*0.6,260)

func dodged() -> void:
	if has("riposte"):
		riposte = 1.8
		hero.attack.forge.glint()
	if has("high_noon"):
		noon = 2.5
		word("Zwölf Uhr!")
		Sound.play("bell_small",hero.global_position)

func killed(foe: Revenant) -> void:
	if has("powder_keg") and not foe.fell:
		clear_kind("keg",KEGS-1)
		place("keg",foe.position,14.0)

func slammed(foe: Fighter) -> void:
	if has("tithe"):
		RunManager.gold += 3
		build.heal(2)
	if has("squash") and foe.health.current > 0 and foe is Revenant and foe.data.second.is_empty() and not rebounds.has(foe.get_instance_id()):
		rebounds[foe.get_instance_id()] = 1.0
		foe.push = foe.position.direction_to(hero.position)*640
		foe.stagger(0.7)

# Die Silberkette greift zu.
func caught(foe: Fighter) -> void:
	hooked[foe.get_instance_id()] = 2.2
	if has("liturgy"):
		sing("chain")

# Ein leichter Gegner ist bei Elias angekommen.
func hauled(foe: Fighter) -> void:
	if has("bouncer"):
		DoorBlast.slam(hero,0.7)
		foe.receive(scaled(35),Vector2.ZERO)
		foe.stagger(1.2)

# ---- Wirkungen ----

func scaled(amount: float) -> int:
	return roundi(amount*hero.stats.force())

func near(at: Vector2, radius: float) -> Array[Revenant]:
	return build.powers.foes().filter(func(foe: Revenant) -> bool: return foe.position.distance_to(at) <= radius)

func closest(at: Vector2, radius: float, skip: int) -> Revenant:
	var best: Revenant
	for foe: Revenant in near(at,radius):
		if foe.get_instance_id() != skip and (best == null or foe.position.distance_to(at) < best.position.distance_to(at)):
			best = foe
	return best

# Flächenschaden ohne weitere Auslöser. Gibt zurück, wie viele getroffen wurden.
func boom(at: Vector2, radius: float, amount: float, force: float, daze := 0.0) -> int:
	Ink.spawn(build.town.layout,at,"ring",Color("ffbf43"),radius,0.4)
	Sound.play("blast",hero.get_parent().to_global(at),-4)
	var hit := near(at,radius)
	for foe: Revenant in hit:
		foe.receive(scaled(amount),at.direction_to(foe.position)*force)
		if daze > 0 and foe.health.current > 0:
			foe.stagger(daze)
	return hit.size()

func roll(id: int, amount: int) -> void:
	balls[id] = {"left":0.8,"amount":amount,"hit":[id]}

# Windmühle: Die Lanze wirbelt nach dem Schlusshieb einmal herum.
func whirl() -> void:
	Sound.play("sabre_spin",hero.global_position)
	build.powers.turn_back(190,WeaponAugments.RETURNED)
	boom(hero.position,185,hero.attack.weapon.damage[2]*0.6,300)

# Dreifachstich: echte Treffer, sie lösen Segen aus.
func stab() -> void:
	var data := hero.attack.weapon
	hero.push += hero.facing*150
	var box := HitboxComponent.create(hero,hero.facing,data.reach[4],data.arc[4],hero.stats.roll(roundi(data.damage[4]*0.5)),120,false,data.lane(4))
	box.step = 1
	box.critical = hero.stats.critical
	Sound.play("spear",hero.global_position)

# Schattenlanze: Der Schatten zielt auf dieselbe Stelle wie Elias.
func mirror(index: int) -> void:
	for prop: ForgeProp in props:
		if prop.kind != "phantom" or prop.uses <= 0:
			continue
		prop.uses -= 1
		var data := hero.attack.weapon
		var way := prop.position.direction_to(hero.position+hero.facing*200)
		prop.aim = way
		var box := HitboxComponent.create(hero,way,data.reach[index],data.arc[index],scaled(data.damage[index]*0.6),0,false,data.lane(index))
		box.kind = "echo"
		box.position = prop.position
		if prop.uses == 0:
			prop.left = 0.3

# Blitzableiter: Der Blitz trifft alle zwischen Gestochenem und Stange.
func arc(from: Vector2, to: Vector2) -> void:
	build.powers.bolt("Perun",from,to)
	for foe: Revenant in build.powers.foes():
		if Geometry2D.get_closest_point_to_segment(foe.position,from,to).distance_to(foe.position) <= 46:
			build.executor.lightning(foe,18)

func rain() -> void:
	word("Lanzenregen!")
	var flock := build.powers.foes()
	if flock.is_empty():
		return
	for i: int in 5:
		var prop := place("lance",flock[i % flock.size()].position+Vector2.from_angle(i*2.4)*(0 if i < flock.size() else 40),0.4+i*0.12)
		prop.fall = prop.left

# Ein Schuss lässt Fässer und Minen in seiner Bahn hochgehen.
func spark(index: int) -> void:
	var data := hero.attack.weapon
	for prop: ForgeProp in props.duplicate():
		if prop.kind not in ["keg","mine"]:
			continue
		var gap := hero.position.distance_to(prop.position)
		var half := maxf(deg_to_rad(data.arc[index])*0.5,0.1)+atan2(26,maxf(1,gap))
		if gap <= data.reach[index] and absf(hero.facing.angle_to(hero.position.direction_to(prop.position))) <= half and Footing.clear(hero,hero.position,prop.position) >= gap-1:
			ignite(prop)

func ignite(prop: ForgeProp) -> void:
	if prop not in props:
		return
	var at := prop.position
	var keg := prop.kind == "keg"
	drop(prop)
	boom(at,140 if keg else 110,60 if keg else 50,420)
	for other: ForgeProp in props:
		if other.kind in ["keg","mine"] and other.position.distance_to(at) < 170:
			after(0.12,light.bind(other.get_instance_id()))

func light(id: int) -> void:
	var prop := instance_from_id(id) as ForgeProp
	if prop:
		ignite(prop)

# ---- Ablauf ----

func after(seconds: float, what: Callable) -> void:
	later.append([seconds,what])

func place(kind: String, at: Vector2, seconds: float) -> ForgeProp:
	var prop := ForgeProp.new()
	prop.kind = kind
	prop.position = at
	prop.left = seconds
	prop.aim = hero.facing
	hero.get_parent().add_child(prop)
	props.append(prop)
	return prop

func drop(prop: ForgeProp) -> void:
	props.erase(prop)
	if is_instance_valid(prop):
		prop.queue_free()

# Lässt höchstens so viele dieser Art stehen, die ältesten gehen zuerst.
func clear_kind(kind: String, keep: int) -> void:
	var same := props.filter(func(prop: ForgeProp) -> bool: return prop.kind == kind)
	while same.size() > keep:
		drop(same.pop_front())

# Kurzer Ruf über dem Kopf, damit man sieht, dass die Combo saß.
func word(text: String, at := Vector2.INF) -> void:
	var prop := ForgeProp.new()
	prop.kind = "word"
	prop.text = text
	prop.left = 0.8
	prop.position = at if at.is_finite() else hero.position
	hero.get_parent().add_child(prop)

func _physics_process(dt: float) -> void:
	clock += dt
	for item: Array in later.duplicate():
		item[0] -= dt
		if item[0] <= 0:
			later.erase(item)
			(item[1] as Callable).call()
	for key: String in ["riposte","back","flurry","quick","noon","bell","ringing","rod_wait"]:
		if get(key) > 0:
			set(key,maxf(0,get(key)-dt))
	for list: Dictionary in [crossed,hooked,rebounds,gated]:
		for id: int in list.keys():
			list[id] -= dt
			if list[id] <= 0:
				list.erase(id)
	rally_left -= dt
	if rally_left <= 0:
		rally = 0
	stitch_left -= dt
	if stitch_left <= 0:
		stitches = 0
	plow_left -= dt
	if plow_left <= 0:
		plow = 0
	chant_left -= dt
	if chant_left <= 0:
		chant = 0
		chant_last = ""
	watch_dash()
	watch_pause()
	tick_balls(dt)
	tick_props(dt)

func watch_dash() -> void:
	if not dashing:
		return
	if hero.dash.remaining > 0:
		if has("cross_step"):
			for foe: Revenant in near(hero.position,54):
				crossed[foe.get_instance_id()] = 1.8
		return
	dashing = false
	landed_dash()

# Kunstpause: Steht der Schlusshieb an und Elias wartet, blitzt er einmal auf.
func watch_pause() -> void:
	if not has("art_pause"):
		return
	var attack := hero.attack
	var next: bool = attack.form.finisher() if attack.form else attack.combo == 2
	if not next or attack.timeout <= 0:
		ready_pause = false
	elif not ready_pause and attack.cooldown < -PAUSE:
		ready_pause = true
		attack.forge.glint()

func tick_balls(dt: float) -> void:
	for id: int in balls.keys():
		var ball: Dictionary = balls[id]
		ball.left -= dt
		var foe := instance_from_id(id) as Revenant
		if ball.left <= 0 or foe == null or foe.health.current <= 0 or foe.push.length() < FLYING:
			balls.erase(id)
			continue
		for other: Revenant in near(foe.position,62):
			if other.get_instance_id() in ball.hit:
				continue
			ball.hit.append(other.get_instance_id())
			var way := foe.push
			other.receive(scaled(ball.amount),way.normalized()*430)
			if ball.hit.size() == 2:
				foe.receive(scaled(ball.amount),way*0.7)
			if foe.health.current <= 0:
				break

func tick_props(dt: float) -> void:
	for prop: ForgeProp in props.duplicate():
		if prop not in props:
			continue
		prop.left -= dt
		match prop.kind:
			"blade":
				if prop.homing:
					fly_home(prop,dt)
					continue
			"mine":
				if prop.age > 0.4 and not near(prop.position,46).is_empty():
					ignite(prop)
					continue
			"door":
				gate(prop)
			"lance":
				if prop.left <= 0:
					var at := prop.position
					drop(prop)
					boom(at,70,30,160)
					continue
		if prop.left <= 0:
			drop(prop)

# Geisterklinge auf dem Rückweg zu Elias.
func fly_home(prop: ForgeProp, dt: float) -> void:
	prop.aim = prop.position.direction_to(hero.position)
	prop.position = prop.position.move_toward(hero.position,1150*dt)
	for foe: Revenant in near(prop.position,44):
		if foe.get_instance_id() not in prop.hit:
			prop.hit.append(foe.get_instance_id())
			foe.receive(scaled(26),Vector2.ZERO)
			if has("open_wounds"):
				cut(foe,1)
	if prop.position.distance_to(hero.position) < 26:
		drop(prop)

# Geistertür: Wer hineinfliegt, kracht dagegen wie gegen eine Wand.
func gate(prop: ForgeProp) -> void:
	var side := prop.aim.orthogonal()*DOOR_HALF
	for foe: Revenant in build.powers.foes():
		if gated.has(foe.get_instance_id()) or foe.push.length() <= FLYING or foe.push.dot(prop.aim) <= 0:
			continue
		if Geometry2D.get_closest_point_to_segment(foe.position,prop.position-side,prop.position+side).distance_to(foe.position) > 34:
			continue
		gated[foe.get_instance_id()] = 0.6
		prop.shake = 0.3
		foe.slam()
