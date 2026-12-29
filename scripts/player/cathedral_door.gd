class_name CathedralDoor
extends RefCounted

# Domschild: Klick stößt zu, Halten deckt nach vorn, Loslassen stürmt an, Spezial wirft den Schild.
# Dash-Angriff rammt. Die Schlüssel im Code heißen weiter "door", damit alte Spielstände gelten.
signal swung(clip: String, seconds: float)
signal absorbed(amount: int)
signal released(charge: float, amount: int)

# Deckung: Von vorn kommt nichts durch. Dieser Anteil des Schadens wandert in den nächsten Ansturm.
const RETURN := 0.7
const STORE := 150
# Halber Winkel der Deckung.
const COVER := deg_to_rad(85)
const PACE := 0.35
# Kürzer gehalten: Elias senkt den Schild nur.
const CHARGE_MIN := 0.12
const CHARGE_FULL := 1.0
# Ansturm, jeweils ohne und mit voller Ladung.
const BULL_DAMAGE: Array[int] = [32,72]
const BULL_TIME: Array[float] = [0.16,0.34]
const BULL_PUSH: Array[float] = [520.0,950.0]
const BULL_REST := 0.4
const BULL_SPEED := 980.0
const BULL_AHEAD := 60.0
const BULL_WIDTH := 84.0
# Ausholen vor dem Treffer, passend zu den Trefferbildern in timing.json.
const WINDUP: Dictionary[int,float] = {0:0.1,2:0.13,3:0.1}
# Sturmlauf nach dem Dash: Dauer, Tempo und wie weit vor Elias der Schild Gegner erfasst.
const RUSH := 0.2
const RUSH_SPEED := 640.0
const RUSH_AHEAD := 74.0

var owner: AttackController
var stored := 0
# Unter 0: es wird nicht geladen.
var bracing := -1.0
var second := false
var pending := -1
var windup := 0.0
var rush := 0.0
var rush_direction := Vector2.ZERO
var rammed: Array[Fighter] = []
# Restzeit und Stärke des Ansturms.
var bull := 0.0
var bull_charge := 0.0
var bull_power := 0
# Der geworfene Schild. Bis er zurück ist, kann Elias weder stoßen noch decken.
var thrown: ThrownShield

func _init(controller: AttackController) -> void:
	owner = controller

func focus() -> float:
	return clampf((bracing-CHARGE_MIN)/(CHARGE_FULL-CHARGE_MIN),0,1)

func pace() -> float:
	return PACE if guarding() else 1.0

func away() -> bool:
	return is_instance_valid(thrown) and not thrown.is_queued_for_deletion()

# Schild oben: beim Decken und im Ansturm.
func guarding() -> bool:
	return bracing >= 0 or bull > 0

# impulse zeigt vom Angreifer weg. Schaden ohne Richtung (Gift, Fallen, Pfützen) geht durch.
func blocks(impulse: Vector2) -> bool:
	return guarding() and impulse != Vector2.ZERO and absf(owner.forge.hero().facing.angle_to(-impulse)) <= COVER

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	if owner.timeout <= 0:
		second = false
	if rush > 0:
		charge(actor,dt)
		return
	if dash.remaining > 0:
		# Ausweichen bricht Decken und Ausholen ab, der Speicher geht ohne sicheren Riegel verloren.
		bull = 0
		drop(owner.forge.has("latch"))
		return
	if bull > 0:
		storm(actor,dt)
		return
	if away():
		return
	if owner.buffer > 0 and dash.window > 0:
		dash.window = 0
		drop(owner.forge.has("latch"))
		start_rush(actor,dash.direction)
		return
	if windup > 0:
		windup -= dt
		if windup <= 0:
			if pending == 3:
				hurl(actor)
			else:
				bash(actor)
		return
	if owner.special_buffer > 0 and (bracing >= 0 or owner.cooldown <= 0):
		owner.special_buffer = 0
		drop(true)
		pending = 3
		windup = WINDUP[3]
		spend(actor,3)
		swung.emit("throw",0.0)
		return
	if bracing >= 0:
		bracing += dt
		if not Input.is_action_pressed("attack"):
			release(actor)
		return
	if owner.cooldown > 0:
		return
	if owner.buffer > 0:
		# Der zweite Stoß zählt als Schlusshieb der Combo.
		pending = 2 if second else 0
		windup = WINDUP[pending]
		spend(actor,pending)
		swung.emit("bash_b" if second else "bash_a",owner.cooldown)
		second = not second
		owner.timeout = owner.cooldown+0.65
	elif Input.is_action_pressed("attack"):
		# Nach dem Stoß weiter gehalten: Schild hoch.
		if not owner.forge.has("latch"):
			stored = 0
		bracing = 0

func drop(keep := false) -> void:
	bracing = -1
	windup = 0
	if not keep:
		stored = 0

func spend(actor: Fighter, index: int) -> void:
	owner.buffer = 0
	owner.cooldown = owner.weapon.recovery[index]/(1.0 if index == 3 else owner.tempo(actor))
	owner.struck.emit(index)

# Gefangener Treffer: Ein Teil lädt den nächsten Ansturm auf.
func absorb(amount: int) -> void:
	var caught := roundi(amount*RETURN)
	stored = mini(STORE,stored+caught)
	absorbed.emit(caught)

func hit(actor: Fighter, index: int, base: int, reach: float, force: float) -> void:
	var weapon := owner.weapon
	var power := actor.stats.roll(base)
	var box := HitboxComponent.create(actor,actor.facing,reach,weapon.arc[index],power,force)
	box.kind = "attack"
	box.step = index
	box.critical = actor.stats.critical
	if actor.build:
		actor.build.executor.echo(weapon,index,power)
		actor.build.combos.mods.multiply(index,actor.build.combos.mods.slash.bind(index))

func bash(actor: Fighter) -> void:
	var weapon := owner.weapon
	actor.push = actor.facing*(330.0 if pending == 2 else 250.0)
	hit(actor,pending,weapon.damage[pending],weapon.reach[pending],weapon.push[pending])
	DoorBlast.slam(actor,0.75 if pending == 2 else 0.45)

func release(actor: Fighter) -> void:
	if bracing < CHARGE_MIN:
		drop()
		return
	var bonus := roundi(stored*(1.0+owner.forge.n("latch",0.6)))
	bull_charge = focus()
	drop()
	bull = lerpf(BULL_TIME[0],BULL_TIME[1],bull_charge)
	bull_power = actor.stats.roll(roundi(lerpf(BULL_DAMAGE[0],BULL_DAMAGE[1],bull_charge))+bonus)
	rush_direction = actor.facing
	rammed.clear()
	owner.buffer = 0
	owner.cooldown = bull+BULL_REST/owner.tempo(actor)
	owner.struck.emit(2)
	DoorBlast.burst(actor,bull_charge,float(bonus)/STORE)
	released.emit(bull_charge,bonus)
	if owner.forge.has("church_glass"):
		# Die Rose im Schild splittert in alle Richtungen.
		for i: int in 8:
			var way := actor.facing.rotated((i+0.5)*TAU/8)
			actor.build.combos.mods.fly("glass",actor.position+way*30,way,owner.forge.n("church_glass",32),{"single":true,"left":0.5})
	if actor.build:
		actor.build.executor.echo(owner.weapon,2,bull_power)
		actor.build.combos.mods.shoot(2,actor.facing)
	swung.emit("release",bull+0.16)

# Ansturm: Elias bricht durch die Reihe, jeder Gegner auf dem Weg fliegt einmal zur Seite.
func storm(actor: Fighter, dt: float) -> void:
	bull -= dt
	actor.push = rush_direction*BULL_SPEED if bull > 0 else rush_direction*260
	var tip := actor.position+rush_direction*BULL_AHEAD
	for child: Node in actor.get_parent().get_children():
		if not child is Revenant or child in rammed or child.health.current <= 0 or Geometry2D.get_closest_point_to_segment(child.position,actor.position,tip).distance_to(child.position) > BULL_WIDTH*0.5+22:
			continue
		rammed.append(child)
		var side := signf(rush_direction.cross(child.position-actor.position))
		var way := rush_direction.rotated(0.35*side)*lerpf(BULL_PUSH[0],BULL_PUSH[1],bull_charge)
		if actor.build:
			actor.build.strike(child,bull_power,way,"attack",2)
		else:
			child.receive(bull_power,way)
		if rammed.size() == 1:
			DoorBlast.slam(actor,0.6+0.4*bull_charge)
	if bull <= 0:
		rammed.clear()

# Schildwurf: springt von Gegner zu Gegner und kommt zurück.
func hurl(actor: Fighter) -> void:
	if actor.build:
		actor.build.executor.special()
	thrown = ThrownShield.new()
	actor.get_parent().add_child(thrown)
	thrown.launch(actor,owner.weapon)
	if actor.build:
		actor.build.executor.echo(owner.weapon,3,0)

func caught() -> void:
	thrown = null
	owner.cooldown = maxf(owner.cooldown,0.08)
	swung.emit("catch",0.0)

# Raumwechsel: Der Schild ist sofort wieder am Arm.
func recall() -> void:
	if is_instance_valid(thrown):
		thrown.queue_free()
	thrown = null
	rush = 0
	bull = 0
	drop()

func start_rush(actor: Fighter, direction: Vector2) -> void:
	rush = RUSH
	rush_direction = actor.facing if direction == Vector2.ZERO else direction
	rammed.clear()
	spend(actor,4)
	if actor.build:
		actor.build.combos.mods.shoot(4,rush_direction)
	swung.emit("charge",0.0)

# Der Schild schiebt erfasste Gegner vor sich her und stößt sie am Ende weg.
func charge(actor: Fighter, dt: float) -> void:
	rush -= dt
	actor.push = rush_direction*RUSH_SPEED
	var tip := actor.position+rush_direction*RUSH_AHEAD
	for child: Node in actor.get_parent().get_children():
		if child is Revenant and child not in rammed and child.health.current > 0 and Geometry2D.get_closest_point_to_segment(child.position,actor.position,tip).distance_to(child.position) <= owner.weapon.lane(4)*0.5+22:
			rammed.append(child)
			child.push = rush_direction*RUSH_SPEED*1.1
	for foe: Fighter in rammed:
		# An der Wand abgeprallte Gegner haben keinen Schub mehr und bleiben dort.
		if is_instance_valid(foe) and foe.push.length() > 220:
			foe.push = rush_direction*RUSH_SPEED*1.1
	if rush > 0:
		return
	DoorBlast.slam(actor,0.6)
	var power := actor.stats.roll(owner.weapon.damage[4])
	for foe: Fighter in rammed:
		if not is_instance_valid(foe) or foe.health.current <= 0:
			continue
		if actor.build:
			actor.build.strike(foe,power,rush_direction*owner.weapon.push[4],"attack",4)
		else:
			foe.receive(power,rush_direction*owner.weapon.push[4])
	if actor.build:
		actor.build.executor.echo(owner.weapon,4,power)
	rammed.clear()
