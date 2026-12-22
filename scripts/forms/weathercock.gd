extends WeaponForm

# Wetterhahn: Stabhochsprung über Gegner und Abgründe, die Landung schlägt ein.
const SHORT := 170.0
const FAR := 430.0
# So lange muss man halten, bis der Sprung ganz weit geht.
const FULL := 0.7
const AIR := 0.5
const DIVE := 0.09
const HEIGHT := 170.0
const JUMPS := 3

var beat := 0
# Unter 0: es wird nicht gezielt, beziehungsweise Elias steht auf dem Boden.
var held := -1.0
var flight := -1.0
var from := Vector2.ZERO
var to := Vector2.ZERO
# Sturzflug: ab dem Klick geht es senkrecht nach unten.
var diving := false
var dive := -1.0
var drop := 0.0
# Dreisprung: wievielter Sprung der Kette und wie lange der nächste noch frei ist.
var jumps := 0
var again := 0.0
var mark: FormFx

func pace() -> float:
	return 0.0 if flight >= 0 else (0.25 if held >= 0 else 1.0)

func stance() -> String:
	return "vault_aim" if held >= 0 else ""

func bound() -> bool:
	return flight >= 0

func leave() -> void:
	if is_instance_valid(mark):
		mark.queue_free()

func update(dt: float) -> void:
	if flight >= 0:
		fly(dt)
		return
	again -= dt
	if again <= 0 and held < 0:
		jumps = 0
	if dash.remaining > 0:
		held = -1
		leave()
	if owner.timeout <= 0:
		beat = 0
	if rushing():
		held = -1
		swing(4,"stab_a",0.05,poke.bind(4))
		return
	if waiting(dt):
		return
	if held >= 0:
		aim(dt)
		return
	if owner.cooldown > 0 or dash.remaining > 0:
		return
	if called():
		# In der Kette ist der Stab schon gespannt.
		held = FULL if again > 0 else 0.0
	elif pressed():
		swing(beat,["stab_a","stab_b","sweep"][beat],0.14 if beat == 2 else 0.08,poke.bind(beat))
		owner.timeout = owner.cooldown+0.65
		beat = (beat+1) % 3

func poke(index: int) -> void:
	hero.push = hero.facing*(150.0 if index == 2 else 210.0)
	blow(index)

func aim(dt: float) -> void:
	held += dt
	to = Footing.furthest(hero,hero.position,hero.position+hero.facing*lerpf(SHORT,FAR,clampf(held/FULL,0,1)))
	if not is_instance_valid(mark):
		mark = fx("landing",hero.position,0,true)
	mark.position = hero.position
	mark.tip = to-hero.position
	if Input.is_action_pressed("special") or held < 0.12:
		return
	leave()
	held = -1
	flight = 0
	from = hero.position
	hero.push = Vector2.ZERO
	diving = false
	dive = -1
	jumps += 1
	act("vault",AIR)
	owner.struck.emit(3)
	special()

func fly(dt: float) -> void:
	hero.health.immune = maxf(hero.health.immune,0.06)
	if dive >= 0:
		dive += dt
		lift = drop*maxf(0,1.0-dive/DIVE)
		if dive >= DIVE:
			land()
		return
	flight += dt
	var t := clampf(flight/AIR,0,1)
	hero.position = from.lerp(to,t)
	lift = sin(PI*t)*HEIGHT
	if Input.is_action_just_pressed("attack") and forged("plunge"):
		diving = true
	if diving and t < 0.92 and Footing.open(hero,hero.position):
		dive = 0
		drop = lift
		return
	if t >= 1:
		diving = false
		land()

func land() -> void:
	flight = -1
	lift = 0
	hero.health.immune = maxf(hero.health.immune,0.15)
	owner.buffer = 0
	owner.cooldown = owner.weapon.recovery[3]
	act("land")
	# Sturzflug: halbe Fläche, doppelter Schaden.
	var radius := reach(3)*(0.71 if diving else 1.0)
	var damage := owner.weapon.damage[3]*(2 if diving else 1)
	var ring := fx("impact",hero.position,0.75)
	ring.scale = Vector2.ONE*radius/150.0
	Sound.play("blast",hero.global_position)
	var near := foes(hero.position,radius)
	for foe: Revenant in near:
		hurt(foe,damage,hero.position.direction_to(foe.position)*owner.weapon.push[3],3)
	echo(3,damage)
	diving = false
	if forged("skip_jump") and not near.is_empty() and jumps < JUMPS:
		again = 0.9
		owner.cooldown = 0
		owner.forge.glint()
	else:
		again = 0
