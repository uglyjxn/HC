extends WeaponForm

# Drehtür: Gehalten dreht sie Gegner und Geschosse mit, losgelassen fliegt alles in Blickrichtung hinaus.
const CATCH := 150.0
const ORBIT := 92.0
const LONGEST := 2.6
const SHORTEST := 0.25
const GUESTS := 5
const CROWD := 8

var second := false
# Unter 0: Die Tür steht.
var held := -1.0
var angle := 0.0
# Mitfahrer und ihr Platz auf dem Kreis. Ohne Typ, sonst lässt sich ein freigegebener Gegner nicht mehr löschen.
var guests := {}
# Von Mitfahrern Angerempelte: Gegner-ID -> Pause bis zum nächsten Mal.
var bumped: Dictionary[int,float] = {}
var shots := 0
var tick := 0.0
var vortex: FormFx

func pace() -> float:
	if held < 0:
		return 1.0
	return minf(1.9,1.1+owner.forge.n("free_ride",0.25)) if forged("free_ride") else 0.55

func stance() -> String:
	return "whirl" if held >= 0 else ""

func leave() -> void:
	if is_instance_valid(vortex):
		vortex.queue_free()

func update(dt: float) -> void:
	if dash.remaining > 0 and held >= 0:
		stop()
	if owner.timeout <= 0:
		second = false
	if dash.remaining <= 0 and rushing():
		# Sturmlauf: einmal ganz herum, mit dem Schwung des Dashs.
		stop()
		if forged("house_right"):
			owner.forge.parry(reach(4),360,0.3,"house_right")
		swing(4,"bash_b",0.05,ram)
		return
	if waiting(dt):
		return
	if held >= 0:
		turn(dt)
		return
	if owner.cooldown > 0 or dash.remaining > 0:
		return
	if called():
		held = 0
		shots = 0
		tick = 0
		guests.clear()
		bumped.clear()
		Sound.play("door_slam",hero.global_position,-6)
	elif pressed():
		var index := 2 if second else 0
		swing(index,"bash_b" if second else "bash_a",0.14 if second else 0.1,bash.bind(index))
		owner.timeout = owner.cooldown+0.65
		second = not second

func ram() -> void:
	hero.push = dash.direction*430
	blow(4)

func bash(index: int) -> void:
	hero.push = hero.facing*(280.0 if index == 2 else 220.0)
	blow(index)

# ---- Drehen ----

func turn(dt: float) -> void:
	held += dt
	angle += dt*(7.0+4.0*minf(1,held))
	hero.health.immune = maxf(hero.health.immune,0.06)
	if not is_instance_valid(vortex):
		vortex = fx("vortex",hero.position,0)
	vortex.position = hero.position+hero.facing*20
	vortex.amount = angle
	collect()
	vortex.shots = shots
	tick -= dt
	carry(dt)
	if forged("carousel"):
		jostle(dt)
	if tick <= 0:
		tick = 0.3
	if (not Input.is_action_pressed("special") and held > SHORTEST) or held > LONGEST:
		fling()

func collect() -> void:
	var seats := CROWD if forged("carousel") else GUESTS
	for foe: Revenant in foes(hero.position,CATCH):
		if guests.size() < seats and not guests.has(foe) and not foe.health.elite and foe.data.second.is_empty() and Footing.clear(hero,hero.position,foe.position) >= hero.position.distance_to(foe.position)-1:
			guests[foe] = (foe.position-hero.position).angle()-angle
	for child: Node in world().get_children():
		if child is EnemyProjectile and not child.consumed and child.position.distance_to(hero.position) < CATCH:
			child.consumed = true
			child.queue_free()
			shots += 1
			fx("chip",child.position+Vector2(0,-50),0.3)
			Sound.play("door_guard",child.global_position)

func carry(dt: float) -> void:
	for foe: Variant in guests.keys():
		if not is_instance_valid(foe) or foe.health.current <= 0:
			guests.erase(foe)
			continue
		foe.stagger(0.3)
		foe.push = Vector2.ZERO
		# An Wand und Abgrund wird der Kreis enger.
		var way := Vector2.from_angle(guests[foe]+angle)
		var room := Footing.clear(hero,hero.position,hero.position+way*(ORBIT+24),1 | AbyssPit.LAYER)-24
		foe.position = foe.position.lerp(hero.position+way*clampf(room,30,ORBIT),1.0-exp(-14*dt))
		if tick <= 0:
			graze(foe,8+owner.forge.n("free_ride",8))

# Karussell: Die Mitfahrer stoßen um, wer daneben steht.
func jostle(dt: float) -> void:
	for id: int in bumped.keys():
		bumped[id] -= dt
		if bumped[id] <= 0:
			bumped.erase(id)
	for other: Revenant in foes(hero.position,CATCH+40):
		if guests.has(other) or bumped.has(other.get_instance_id()):
			continue
		for foe: Variant in guests.keys():
			if is_instance_valid(foe) and foe.position.distance_to(other.position) < 62:
				bumped[other.get_instance_id()] = 0.6
				hurt(other,owner.forge.n("carousel",36),hero.position.direction_to(other.position)*460,2)
				other.stagger(0.5)
				break

func stop() -> void:
	held = -1
	guests.clear()
	shots = 0
	leave()

func fling() -> void:
	var crowd: Array[Revenant] = []
	for foe: Variant in guests.keys():
		if is_instance_valid(foe) and foe.health.current > 0:
			crowd.append(foe)
	var caught := shots
	stop()
	special()
	spend(3)
	act("fling")
	hero.push = hero.facing*260
	var wave := fx("verdict",hero.position,0.4)
	wave.tip = hero.facing*reach(3)
	wave.lit = true
	echo(3,owner.weapon.damage[3])
	for i: int in crowd.size():
		var side := i-(crowd.size()-1)*0.5
		var way := hero.facing.rotated(side*0.5)
		var room := Footing.clear(hero,hero.position,hero.position+way*104,1 | AbyssPit.LAYER)-24
		crowd[i].position = hero.position+way*clampf(room,30,80)
		hurt(crowd[i],owner.weapon.damage[3],hero.facing.rotated(side*0.12)*owner.weapon.push[3],3)
	if hero.build == null:
		return
	for i: int in caught:
		var way := hero.facing.rotated((i-(caught-1)*0.5)*0.2)
		hero.build.powers.hurl(hero.position,way,WeaponAugments.RETURNED)
