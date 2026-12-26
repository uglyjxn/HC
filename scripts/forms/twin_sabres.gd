extends WeaponForm

# Säbelpaar: schneller Wirbel. Jeder Treffer gibt einen Takt, der Totentanz gibt sie wieder aus:
# je Takt ein Sprung zum nächsten Gegner.
const FULL := 9
const START := 5
# So lange hält der Takt ohne Treffer, danach verfällt alle halbe Sekunde einer.
const PATIENCE := 3.5
const RANGE := 330.0
const LEAP := 0.1

var takt := 0
var beat := 0
var calm := 0.0
var dancing := false
var leaps := 0
var double := false
var pause := 0.0
var last: Revenant
var from := Vector2.ZERO
var to := Vector2.ZERO
var ring: FormFx

func begin() -> void:
	if forged("upbeat"):
		takt = START

func leave() -> void:
	if is_instance_valid(ring):
		ring.queue_free()

func pace() -> float:
	return 0.0 if dancing else 1.0

func stance() -> String:
	return "dance" if dancing else ""

func bound() -> bool:
	return dancing

func finisher() -> bool:
	return beat % 5 == 4

func update(dt: float) -> void:
	if not is_instance_valid(ring):
		ring = fx("takt",hero.position,0,true)
		ring.follow = hero
	ring.amount = takt
	calm += dt
	if calm > PATIENCE and takt > 0 and not forged("upbeat"):
		takt -= 1
		calm = PATIENCE-0.5
	if dancing:
		dance(dt)
		return
	if owner.timeout <= 0:
		beat = 0
	if rushing():
		swing(4,"duo_x",0.05,strike.bind(4))
		return
	if waiting(dt) or owner.cooldown > 0:
		return
	if called():
		start()
	elif pressed():
		# Vier leichte Hiebe, dann beide Klingen über Kreuz.
		var last_beat := beat % 5 == 4
		swing(2 if last_beat else beat % 2,"duo_x" if last_beat else ("duo_a" if beat % 2 == 0 else "duo_b"),0.05,strike.bind(2 if last_beat else beat % 2))
		owner.cooldown *= 1.0-0.035*takt
		owner.timeout = owner.cooldown+0.65+(hero.build.combos.patience() if hero.build else 0.0)
		beat += 1

func strike(index: int) -> void:
	hero.push = hero.facing*(230.0 if index >= 2 else 120.0)
	blow(index)
	if forged("basket"):
		owner.forge.parry(reach(index),owner.weapon.arc[index])
	var half := deg_to_rad(owner.weapon.arc[index])*0.5
	if foes(hero.position,reach(index)+14).any(func(foe: Revenant) -> bool: return ahead(foe,half)):
		takt = mini(FULL,takt+1)
		calm = 0

# ---- Totentanz ----

func partners() -> Array[Revenant]:
	return foes(hero.position,RANGE).filter(func(foe: Revenant) -> bool:
		return Footing.clear(hero,hero.position,foe.position) >= hero.position.distance_to(foe.position)-1)

func start() -> void:
	special()
	if partners().is_empty():
		# Niemand zum Tanzen da: eine Drehung auf der Stelle, der Takt bleibt.
		swing(3,"duo_x",0.05,blow.bind(3))
		return
	dancing = true
	leaps = maxi(1,takt)
	double = takt == FULL and forged("last_waltz")
	takt = 0
	pause = 0
	last = null
	from = hero.position
	to = hero.position
	hero.push = Vector2.ZERO

func dance(dt: float) -> void:
	hero.health.immune = maxf(hero.health.immune,0.06)
	pause -= dt
	hero.position = from.lerp(to,clampf(1.0-pause/LEAP,0,1))
	if pause > 0:
		return
	var near := partners() if leaps > 0 else ([] as Array[Revenant])
	if near.is_empty():
		dancing = false
		owner.cooldown = owner.weapon.recovery[3]
		hero.health.immune = maxf(hero.health.immune,0.25)
		act("duo_x")
		return
	if near.size() > 1 and is_instance_valid(last):
		near.erase(last)
	last = near[RNG.combat.randi_range(0,mini(2,near.size()-1))]
	from = hero.position
	to = spot(last)
	pause = LEAP
	owner.struck.emit(3)
	var cut := fx("cut",from,0.38)
	cut.tip = last.position-from
	cut.ink = Color("7ff3e4") if leaps % 2 == 0 else Color("ff6a4d")
	leaps -= 1
	var way := from.direction_to(last.position)
	hurt(last,owner.weapon.damage[3],way*owner.weapon.push[3],3)
	echo(3,owner.weapon.damage[3])
	if double:
		after(0.06,encore.bind(last.get_instance_id(),way*owner.weapon.push[3]))

# Letzter Walzer: der zweite Hieb. Nur die ID merken, denn der erste kann den Gegner schon besiegt haben,
# und ein freigegebenes Objekt darf nicht an hurt() übergeben werden.
func encore(id: int, impulse: Vector2) -> void:
	var foe := instance_from_id(id) as Fighter
	if foe:
		hurt(foe,owner.weapon.damage[3]*owner.forge.n("last_waltz",1.2),impulse,3)

# Fester Boden dicht neben dem Gegner, möglichst auf der anderen Seite.
func spot(foe: Revenant) -> Vector2:
	var way := hero.position.direction_to(foe.position)
	if way == Vector2.ZERO:
		way = hero.facing
	for turn: float in [0.5,-0.5,1.4,-1.4,PI]:
		var at := foe.position+way.rotated(turn)*58
		if Footing.clear(hero,foe.position,at) >= 57 and Footing.open(hero,at):
			return at
	return hero.position
