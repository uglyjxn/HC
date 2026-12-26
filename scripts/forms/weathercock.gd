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
# Folgesprünge des Dreisprungs landen so knapp vor dem Gegner und ziehen ihm im Flug so schnell nach.
const SHY := 40.0
const CHASE := 420.0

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
# Gegner, den der nächste oder laufende Folgesprung sucht.
var prey: Revenant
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
	seek()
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
		if prey:
			leap(landing(prey))
			return
		# In der Kette ist der Stab schon gespannt.
		held = FULL if again > 0 else 0.0
	elif pressed():
		swing(beat,["stab_a","stab_b","sweep"][beat],0.14 if beat == 2 else 0.08,poke.bind(beat))
		owner.timeout = owner.cooldown+0.65
		beat = (beat+1) % 3

func poke(index: int) -> void:
	hero.push = hero.facing*(150.0 if index == 2 else 210.0)
	blow(index)

# Dreisprung: Solange der nächste Sprung frei ist, zeigt die Marke auf den nächsten Gegner,
# den eine Landung trifft. Ohne einen wird wie sonst mit der Maus gezielt.
func seek() -> void:
	if held >= 0:
		return
	prey = null
	if again > 0:
		for foe: Revenant in foes(hero.position,FAR+SHY):
			if foe.visible and landing(foe).distance_to(foe.position) < reach(3)*0.8:
				prey = foe
				break
	if prey:
		point(landing(prey))
	else:
		leave()

func landing(foe: Revenant) -> Vector2:
	var way := hero.position.direction_to(foe.position)
	return Footing.furthest(hero,hero.position,hero.position+way*clampf(hero.position.distance_to(foe.position)-SHY,0,FAR))

func point(at: Vector2) -> void:
	if not is_instance_valid(mark):
		mark = fx("landing",hero.position,0,true)
	mark.position = hero.position
	mark.tip = at-hero.position

func aim(dt: float) -> void:
	held += dt
	to = Footing.furthest(hero,hero.position,hero.position+hero.facing*lerpf(SHORT,FAR,clampf(held/FULL,0,1)))
	point(to)
	if Input.is_action_pressed("special") or held < 0.12:
		return
	leap(to)

func leap(goal: Vector2) -> void:
	leave()
	held = -1
	flight = 0
	from = hero.position
	to = goal
	hero.push = Vector2.ZERO
	diving = false
	dive = -1
	jumps += 1
	act("vault",AIR,from.direction_to(prey.position) if prey else Vector2.ZERO)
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
	# Weicht das Ziel aus, zieht der Sprung nach, aber nur über festen Boden.
	if is_instance_valid(prey) and prey.health.current > 0:
		var goal := to.move_toward(prey.position-from.direction_to(prey.position)*SHY,CHASE*dt)
		if from.distance_to(goal) <= FAR and Footing.open(hero,goal):
			to = goal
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
	var damage := roundi(owner.weapon.damage[3]*(1.0+owner.forge.n("plunge",1.3) if diving else 1.0)*(1.0+owner.forge.n("skip_jump",0.35)*(jumps-1)))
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
