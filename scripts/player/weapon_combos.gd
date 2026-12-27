class_name WeaponCombos
extends Node

# Augments, die auf Ereignisse antworten: Schlag ausgelöst, Treffer, Spezial, Dash, Kill, Wandaufprall.
# Richtungen, Wiederholungen und alles Fliegende regelt WeaponMods. Was nur eine Form betrifft, steht dort.
const Ink := preload("res://district/ink.gd")

const FLYING := 220.0
const BLADES := 5
const RAIN := 4
const KEGS := 4
const MINES := 3
const STITCHES := 5
# Rausch: höchstens so viele Treffer zählen, und so lange hält er ohne neuen.
const RUSH_LIMIT := 20
const RUSH_TIME := 2.0
# So lange braucht eine Zusatzladung des Spezials, bis sie zurück ist.
const SPARE_REFILL := 4.0
const SPARE: Array[String] = ["da_capo","spare_lance","double_load","second_wing"]
const DOOR_HALF := 80.0

var build: BuildManager
var mods: WeaponMods
var hero: Hunter
var clock := 0.0
# Was in ein paar Augenblicken passiert: [Sekunden, Aufruf]. Nie Gegner merken, sie können dann schon weg sein.
var later: Array[Array] = []
# Alles, was im Raum steht: Klingen, Fässer, Minen, Blitzableiter, Türen, fallende Lanzen, Schatten.
var props: Array[ForgeProp] = []
# Gegner-ID -> Restzeit.
var rebounds: Dictionary[int,float] = {}
var gated: Dictionary[int,float] = {}
# Fliegende Gegner, die andere umreißen: ID -> {left, amount, hit}.
var balls: Dictionary[int,Dictionary] = {}
# Je Schlag: wie viele schon getroffen sind.
var volley := 0
var special_hits: Dictionary[int,bool] = {}
var dash_at := -INF
var dashing := false
# Restzeiten.
var flurry := 0.0
# Schneller Zug: So lange trifft der nächste Schuss härter.
var loaded := 0.0
# Zusatzladungen des Spezials. renewed: Prozent, um die das nächste Spezial nach einem Reset stärker ist.
var spare := 0
var spare_wait := 0.0
var spare_full := 0
var renewed := 0.0
var boost := 0.0
# Ohne Grenze, aber nur in diesem Raum: Schlussapplaus und Nachgespitzt.
var applause := 0
var honed := 0
var eager := 0.0
var special_kill := false
var dash_hits := 0
# Wen der laufende Dash schon getroffen hat.
var rammed: Array[int] = []
# Von den kreisenden Klingen Geschnittene: ID -> Restzeit.
var sliced: Dictionary[int,float] = {}
var rod_wait := 0.0
var rally_left := 0.0
var rally := 0
var stitched := 0
var stitches := 0
var stitch_left := 0.0
# Rausch: Treffer in Folge.
var rush := 0
var rush_left := 0.0

func setup(manager: BuildManager) -> void:
	build = manager
	hero = build.hero
	mods = WeaponMods.new(self)
	hero.attack.struck.connect(swung)

func has(key: String) -> bool:
	return build.stat("forge_"+key) > 0

# Grundwert mal Seltenheit. Derselbe Grundwert steht im Text des Augments in Klammern.
func n(key: String, base: float) -> float:
	return base*build.stat("forge_"+key)

# So viel Prozent mehr Schaden als Faktor.
func more(key: String, percent: float) -> float:
	return 1.0+n(key,percent)*0.01

func reset_room() -> void:
	for prop: ForgeProp in props:
		if is_instance_valid(prop):
			prop.queue_free()
	props.clear()
	later.clear()
	for list: Dictionary in [rebounds,gated,balls,special_hits,sliced]:
		list.clear()
	for key: String in ["flurry","loaded","rod_wait","rally_left","stitch_left","rush_left"]:
		set(key,0.0)
	for key: String in ["rally","stitches","rush","volley"]:
		set(key,0)
	for key: String in ["applause","honed","dash_hits"]:
		set(key,0)
	renewed = 0
	boost = 0
	eager = 0
	special_kill = false
	spare = spares()
	spare_full = spare
	dash_at = -INF
	dashing = false
	rammed.clear()

# ---- Fragen aus Angriff und Bewegung ----

func tempo() -> float:
	return 0.08*stitches + n("bloodrush",0.04)*rush

func reach() -> float:
	return mods.reach()

# Zähler über der Kapuze: [Stand, Höchststand] oder leer.
func pips() -> Array[int]:
	if stitches > 1:
		return [(stitches-1) % STITCHES+1,STITCHES]
	if rush > 1:
		return [ceili(rush*5.0/RUSH_LIMIT),5]
	return []

# ---- Ladungen und Resets ----

func spares() -> int:
	var count := roundi(build.stat("special_charges"))+RunManager.count("fuse")
	for key: String in SPARE:
		count += roundi(n(key,1))
	return count

# Das Spezial ist sofort wieder bereit. stronger: So viel Prozent mehr macht das nächste.
func renew(stronger := 0.0) -> void:
	renewed = maxf(renewed,stronger)
	ready_special()
	hero.attack.forge.glint()

# Räumt weg, was dem nächsten Spezial im Weg steht.
func ready_special() -> void:
	var attack := hero.attack
	attack.cooldown = minf(attack.cooldown,0)
	if attack.weapon.gun:
		attack.gun.reload = 0
		attack.gun.shells = maxi(1,attack.gun.shells)
	elif attack.weapon.door and attack.door.away():
		attack.door.recall()

# Rechtsklick, während das Spezial noch lädt: Eine Zusatzladung springt ein.
func use_spare() -> void:
	var attack := hero.attack
	var busy := attack.cooldown > 0 or (attack.weapon.door and attack.door.away()) or (attack.weapon.gun and (attack.gun.reload > 0 or attack.gun.shells == 0))
	if spare <= 0 or not busy or attack.bound() or attack.windup > 0 or (is_instance_valid(attack.lance) and attack.lance.stuck):
		return
	spare -= 1
	ready_special()
	attack.special_buffer = 0.3
	for key: String in SPARE:
		renewed = maxf(renewed,n(key,30))

# ---- Schaden ----

func weigh(target: Fighter, kind: String, step: int) -> float:
	if kind not in ["attack","special"]:
		return 1.0
	var scale := 1.0
	if loaded > 0 and kind == "attack":
		scale *= more("fast_hands",50)
	if has("upbeat") and hero.attack.form:
		scale *= 1.0+n("upbeat",0.05)*int(hero.attack.form.get("takt"))
	if rebounds.has(target.get_instance_id()) and target.push.length() > 150:
		rally = mini(4,rally+1)
		rally_left = 4.0
		scale *= 1.0+n("squash",1.0)*(1.0+0.5*(rally-1))
		word("Squash!" if rally == 1 else "Squash  ×%d" % rally,target.position)
	if kind == "special":
		scale *= 1.0+boost*0.01+n("ovation",0.35)*applause
	if eager > 0 and kind == "attack":
		scale *= 1.0+eager*0.01
	if has("whetted_tip") and at_tip(target,step) and kind == "attack":
		scale *= 1.0+n("whetted_tip",0.05)*honed
	var kept := build.hoard
	if has("notches"):
		scale *= 1.0+kept.get("notches",0.0)*0.01
	if has("bounty_list") and kind == "attack":
		scale *= 1.0+kept.get("bounty_list",0.0)*0.01
	if has("brick_by_brick"):
		scale *= 1.0+kept.get("brick_by_brick",0.0)*0.01
	return scale

func at_tip(target: Fighter, step: int) -> bool:
	return hero.position.distance_to(target.position) >= hero.attack.weapon.reach[maxi(0,step)]*reach()*WeaponAugments.TIP

func landed(target: Fighter, kind: String, step: int) -> void:
	if kind not in ["attack","special"]:
		return
	var id := target.get_instance_id()
	var alive := target.health.current > 0
	var first := volley == 0
	volley += 1
	if not alive and target is Revenant:
		slain(kind,step)
	if has("bloodrush"):
		rush = mini(RUSH_LIMIT,rush+1)
		rush_left = RUSH_TIME
	if kind == "attack":
		attack_landed(target,id,step,first)
	else:
		special_landed(target,id)
	if rebounds.has(id):
		rebounds.erase(id)
	if has("wrecking") and alive and target.push.length() > 380:
		roll(id,n("wrecking",60))

# Ein direkter Treffer hat getötet.
func slain(kind: String, step: int) -> void:
	if kind == "special":
		if has("ovation") and not special_kill:
			special_kill = true
			applause += 1
			word("Applaus!" if applause == 1 else "Applaus  ×%d" % applause)
			renew()
		return
	if step == 2 and has("notches"):
		build.collect("notches",n("notches",2))
	if has("bounty_list"):
		build.collect("bounty_list",n("bounty_list",1))
	if has("lucky_round"):
		refill()
		eager = n("lucky_round",70)
		word("Glückspatrone!")

# Der Schlusshieb hat getroffen, einmal je Hieb.
func finished() -> void:
	if has("ghost_blades"):
		clear_kind("blade",BLADES-1)
		place("blade",hero.position+hero.facing*minf(110,Footing.clear(hero,hero.position,hero.position+hero.facing*110)),12.0)
	if has("windmill"):
		after(0.16,whirl)
	if has("ghost_door"):
		clear_kind("door",0)
		place("door",hero.position+hero.facing*175,4.0).aim = hero.facing

func attack_landed(target: Fighter, id: int, step: int, first: bool) -> void:
	if step == 2 and first:
		finished()
		if has("open_wounds"):
			leap(target)
	if has("whetted_tip") and at_tip(target,step):
		honed += 1
	if step == 4:
		dash_hits += 1
		if has("second_wind") and dash_hits == 1:
			word("Nochmal!")
			hero.dash.charges = hero.dash.maximum
			renew(n("second_wind",50))
	if has("sewing"):
		if stitched == id:
			stitches += 1
		elif first:
			stitched = id
			stitches = 1
		stitch_left = 2.0
		if stitches > 1 and stitches % STITCHES == 0 and stitched == id:
			word("Steppstich!",target.position)
			Sound.play("crit",target.global_position)
			Ink.spawn(build.town.layout,target.position+Vector2(0,-46),"hit",Color("ffd86b"),130,0.34)
			target.receive(scaled(n("sewing",75)),Vector2.ZERO,false,true)
	if has("rod") and first:
		for prop: ForgeProp in props:
			if prop.kind == "rod":
				arc(target.position,prop.position)
				break
	if has("ricochet") and first:
		var next := closest(target.position,300,id)
		if next:
			build.executor.streak(target.position,next.position,GunBlast.SILVER,0.14)
			next.receive(scaled(hero.attack.weapon.damage[step]*n("ricochet",0.8 if hero.attack.form else 2.4)),Vector2.ZERO,false,true)

func special_landed(target: Fighter, id: int) -> void:
	if has("flurry"):
		if flurry <= 0:
			for i: int in 3:
				place("orbit",hero.position,3.0).uses = i
		flurry = 3.0
	if has("rod") and rod_wait > 0:
		rod_wait = 0
		clear_kind("rod",0)
		place("rod",target.position,6.0)
	if has("stained_glass"):
		var turn := hero.facing.angle()
		for i: int in 3:
			var way := Vector2.from_angle(turn+TAU*i/3+0.5)
			mods.fly("glass",target.position+way*46,way,n("stained_glass",30),{"single":true,"left":0.5})
	if has("rain") and not special_hits.has(id):
		special_hits[id] = true
		if special_hits.size() == 1:
			rain()

# Offene Wunden: Der Schlusshieb reißt weiter, vom Getroffenen auf bis zu drei andere.
func leap(target: Fighter) -> void:
	var from := target.position
	var flock := near(from,240).filter(func(foe: Revenant) -> bool: return foe != target)
	flock.sort_custom(func(a: Revenant, b: Revenant) -> bool: return from.distance_squared_to(a.position) < from.distance_squared_to(b.position))
	for foe: Revenant in flock.slice(0,3):
		build.executor.streak(from,foe.position,Color("ff3f5a"),0.2)
		Ink.spawn(build.town.layout,foe.position+Vector2(0,-46),"cut",Color("ff3f5a"),110,0.34)
		Sound.play("crit",foe.global_position,-4)
		foe.receive(scaled(n("open_wounds",38)),from.direction_to(foe.position)*180)

# Klingensturm: drei Klingen kreisen um Elias.
func circle(prop: ForgeProp) -> void:
	prop.aim = Vector2.from_angle(clock*9+TAU*prop.uses/3)
	prop.position = hero.position+prop.aim*88
	for foe: Revenant in near(prop.position,46):
		if not sliced.has(foe.get_instance_id()):
			sliced[foe.get_instance_id()] = 0.3
			foe.receive(scaled(n("flurry",22)),prop.aim*140)

# ---- Meldungen aus dem Kampf ----

# Jeder ausgelöste Schlag, auch wenn er nichts trifft.
func swung(index: int) -> void:
	volley = 0
	if eager > 0 and index != 3:
		after(0.14,func() -> void: eager = 0)
	var data := hero.attack.weapon
	if index == 4:
		if has("triple"):
			for wait: float in [0.13,0.26]:
				after(wait,stab)
		if has("rocket_jump") and boom(hero.position,140,n("rocket_jump",70),420) > 0:
			hero.dash.charges = mini(hero.dash.maximum,hero.dash.charges+1)
	dash_hits = 0
	if index != 3:
		loaded = minf(loaded,0.15)
	if has("phantom") and index != 3:
		after(0.1,mirror.bind(index))
	if data.family == "gun" and not (index == 3 and hero.attack.form):
		after(0.03,spark.bind(index))

# Einmal je Spezial, bevor es trifft.
func special() -> void:
	boost = renewed
	renewed = 0
	# Hat das letzte Spezial niemanden besiegt, verhallt der Applaus.
	if not special_kill:
		applause = 0
	special_kill = false
	special_hits.clear()
	rod_wait = 1.8
	if has("tracer"):
		for i: int in 3:
			mods.fly("shot",hero.position,hero.facing.rotated((i-1)*0.8),n("tracer",35),{"speed":620.0,"left":2.0,"homing":9.0,"bites":1,"ghostly":true})
	if has("throwing_sabre"):
		for i: int in 4:
			mods.fly("blade",hero.position,hero.facing.rotated(i*TAU/4),hero.attack.weapon.damage[3]*n("throwing_sabre",0.7),{"speed":900.0,"left":0.6,"radius":52.0})
	if has("three_shields"):
		for turn: float in [-0.4,0.4]:
			var shield := ThrownShield.new()
			shield.share = n("three_shields",0.7)
			hero.get_parent().add_child(shield)
			shield.launch(hero,hero.attack.weapon)
			shield.direction = hero.facing.rotated(turn)
	for prop: ForgeProp in props:
		if prop.kind == "blade" and not prop.homing:
			prop.homing = true
			Sound.play("spear_throw",prop.global_position,-8)

# Rechtsklick, schon bevor das Spezial losgeht.
func called() -> void:
	use_spare()
	if not has("foundation") or clock-dash_at > 0.6 or hero.attack.cooldown > 0.15 or hero.attack.door.away():
		return
	dash_at = -INF
	word("Grundstein!")
	DoorBlast.slam(hero,1.0)
	boom(hero.position,170,n("foundation",95),620)

func dashed() -> void:
	dash_at = clock
	dashing = true
	rammed.clear()
	mods.dashed()
	if has("phantom"):
		clear_kind("phantom",0)
		place("phantom",hero.position,3.0).uses = 3
	if has("trip_mine"):
		clear_kind("mine",MINES-1)
		place("mine",hero.position,14.0)
	if has("fast_hands"):
		loaded = 1.2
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

# Heiße Hülsen: Beim Nachladen fliegen sie in alle Richtungen.
func reloaded() -> void:
	if not has("hot_shells"):
		return
	Sound.play("gun_shot",hero.global_position,-6)
	for i: int in 8:
		mods.fly("fireball",hero.position,Vector2.from_angle(i*TAU/8+0.2),n("hot_shells",35),{"speed":640.0,"left":0.45,"force":240.0})

func killed(foe: Revenant) -> void:
	if has("powder_keg") and not foe.fell:
		clear_kind("keg",KEGS-1)
		place("keg",foe.position,14.0)

func slammed(foe: Fighter) -> void:
	if has("brick_by_brick"):
		build.collect("brick_by_brick",n("brick_by_brick",2))
	if has("open_house"):
		hero.dash.charges = mini(hero.dash.maximum,hero.dash.charges+1)
		eager = n("open_house",50)
	if has("tithe"):
		RunManager.gold += roundi(n("tithe",4))
		build.heal(n("tithe",3))
	if has("squash") and foe.health.current > 0 and foe is Revenant and foe.data.second.is_empty() and not rebounds.has(foe.get_instance_id()):
		rebounds[foe.get_instance_id()] = 1.0
		foe.push = foe.position.direction_to(hero.position)*640
		foe.stagger(0.7)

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

func roll(id: int, amount: float) -> void:
	balls[id] = {"left":0.8,"amount":amount,"hit":[id]}

# Windmühle: Die Lanze wirbelt nach dem Schlusshieb einmal herum.
func whirl() -> void:
	Sound.play("sabre_spin",hero.global_position)
	build.powers.turn_back(190,n("windmill",45))
	boom(hero.position,185,hero.attack.weapon.damage[2]*n("windmill",1.0),380)

# Dreifachstich: echte Treffer, samt allem, was jeden Stoß vervielfacht.
func stab() -> void:
	var share := n("triple",0.8)
	hero.push += hero.facing*150
	mods.slash(0,share,4,1)
	mods.multiply(4,mods.slash.bind(4,1),share)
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
		var box := HitboxComponent.create(hero,way,data.reach[index],data.arc[index],scaled(data.damage[index]*n("phantom",0.9)),0,false,data.lane(index))
		box.kind = "echo"
		box.position = prop.position
		mods.shoot(index,way,n("phantom",0.9),prop.position)
		if prop.uses == 0:
			prop.left = 0.3

# Blitzableiter: Der Blitz trifft alle zwischen Gestochenem und Stange.
func arc(from: Vector2, to: Vector2) -> void:
	build.powers.bolt("Perun",from,to)
	for foe: Revenant in build.powers.foes():
		if Geometry2D.get_closest_point_to_segment(foe.position,from,to).distance_to(foe.position) <= 46:
			build.executor.lightning(foe,roundi(n("rod",32)))

func rain() -> void:
	word("Lanzenregen!")
	var flock := build.powers.foes()
	if flock.is_empty():
		return
	for i: int in RAIN:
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
	boom(at,150 if keg else 120,n("powder_keg",95) if keg else n("trip_mine",80),480)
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
	var full := spares()
	if full > spare_full:
		# Neue Ladungen sind sofort da.
		spare += full-spare_full
	spare_full = full
	if spare < full:
		spare_wait += dt
		if spare_wait >= SPARE_REFILL:
			spare_wait = 0
			spare += 1
	else:
		spare = full
		spare_wait = 0
	for item: Array in later.duplicate():
		item[0] -= dt
		if item[0] <= 0:
			later.erase(item)
			(item[1] as Callable).call()
	for key: String in ["flurry","loaded","rod_wait"]:
		if get(key) > 0:
			set(key,maxf(0,get(key)-dt))
	for list: Dictionary in [rebounds,gated,sliced]:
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
	rush_left -= dt
	if rush_left <= 0:
		rush = 0
	watch_dash()
	tick_balls(dt)
	tick_props(dt)

func watch_dash() -> void:
	if not dashing:
		return
	mods.ram(rammed)
	if hero.dash.remaining <= 0:
		dashing = false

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
			"orbit":
				prop.left = flurry
				circle(prop)
			"door":
				gate(prop)
			"lance":
				if prop.left <= 0:
					var at := prop.position
					drop(prop)
					boom(at,90,n("rain",45),220)
					if has("fork"):
						for i: int in 3:
							mods.fly("spear",at,Vector2.from_angle(i*TAU/3+at.x),n("rain",45)*n("fork",0.6),{"speed":900.0,"left":0.35,"split":0.0})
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
			foe.receive(scaled(n("ghost_blades",50)),Vector2.ZERO)
			if has("splinter"):
				for turn: float in [-0.9,0.9]:
					mods.fly("blade",prop.position,prop.aim.rotated(turn),n("ghost_blades",50)*n("splinter",0.6),{"left":0.35,"split":0.0,"returns":0.0,"skip":foe.get_instance_id()})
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
		foe.receive(scaled(n("ghost_door",40)),Vector2.ZERO)
		foe.slam()
