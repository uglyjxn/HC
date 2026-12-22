class_name CathedralDoor
extends RefCounted

# Domtür: zwei schwere Schildstöße, gehaltenes Spezial fängt Schaden und gibt ihn zurück, Dash-Angriff rammt.
signal swung(clip: String, seconds: float)
signal absorbed(amount: int)
signal released(charge: float, amount: int)

# Anteil jedes Treffers, der beim Laden noch bei Elias ankommt. Der Rest wird gesammelt.
const LEAK := 0.3
const STORE := 150
const CHARGE_MIN := 0.3
const CHARGE_FULL := 1.2
const CHARGE_LIMIT := 3.0
const PACE := 0.35
# Kurz angetippt: Werte des schwächsten Stoßes. Voll geladen gelten die Werte aus der .tres.
const TAP_DAMAGE := 20
const TAP_REACH := 130.0
const TAP_PUSH := 400.0
# Ausholen vor dem Treffer, passend zu den Trefferbildern in timing.json.
const WINDUP: Dictionary[int,float] = {0:0.1,2:0.14}
# Sturmlauf nach dem Dash: Dauer, Tempo und wie weit vor Elias die Tür Gegner erfasst.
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

func _init(controller: AttackController) -> void:
	owner = controller

func focus() -> float:
	return clampf((bracing-CHARGE_MIN)/(CHARGE_FULL-CHARGE_MIN),0,1)

func pace() -> float:
	return PACE if bracing >= 0 else 1.0

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	if owner.timeout <= 0:
		second = false
	if rush > 0:
		charge(actor,dt)
		return
	if dash.remaining > 0:
		# Ausweichen bricht Laden und Ausholen ab, der Speicher geht ohne sicheren Riegel verloren.
		drop(owner.forge.has("latch"))
		return
	if owner.buffer > 0 and dash.window > 0:
		dash.window = 0
		drop(owner.forge.has("latch"))
		start_rush(actor,dash.direction)
		return
	if windup > 0:
		windup -= dt
		if windup <= 0:
			bash(actor)
		return
	if bracing >= 0:
		bracing += dt
		if not Input.is_action_pressed("special") or bracing >= CHARGE_LIMIT:
			release(actor)
		return
	if owner.cooldown > 0:
		return
	if owner.special_buffer > 0:
		owner.special_buffer = 0
		if not owner.forge.has("latch"):
			stored = 0
		bracing = 0
	elif owner.buffer > 0 or Input.is_action_pressed("attack"):
		# Der zweite Stoß zählt als Schlusshieb der Combo.
		pending = 2 if second else 0
		windup = WINDUP[pending]
		spend(actor,pending)
		swung.emit("bash_b" if second else "bash_a",owner.cooldown)
		second = not second
		owner.timeout = owner.cooldown+0.65

func drop(keep := false) -> void:
	bracing = -1
	windup = 0
	if not keep:
		stored = 0

func spend(actor: Fighter, index: int) -> void:
	owner.buffer = 0
	owner.cooldown = owner.weapon.recovery[index]/(1.0 if index == 3 else owner.tempo(actor))
	owner.struck.emit(index)

# Teilt einen Treffer beim Laden auf: Rückgabe trifft Elias, der Rest geht in den Speicher.
func absorb(amount: int) -> int:
	if bracing < 0:
		return amount
	var taken := roundi(amount*LEAK)
	stored = mini(STORE,stored+amount-taken)
	absorbed.emit(amount-taken)
	return taken

func hit(actor: Fighter, index: int, base: int, reach: float, force: float) -> void:
	var weapon := owner.weapon
	var power := actor.stats.roll(base)
	var box := HitboxComponent.create(actor,actor.facing,reach,weapon.arc[index],power,force)
	box.kind = "special" if index == 3 else "attack"
	box.step = index
	box.critical = actor.stats.critical
	if actor.build:
		actor.build.executor.echo(weapon,index,power)

func bash(actor: Fighter) -> void:
	var weapon := owner.weapon
	actor.push = actor.facing*(330.0 if pending == 2 else 250.0)
	hit(actor,pending,weapon.damage[pending],weapon.reach[pending],weapon.push[pending])
	DoorBlast.slam(actor,0.75 if pending == 2 else 0.45)

func release(actor: Fighter) -> void:
	var weapon := owner.weapon
	var charge := focus()
	var bonus := stored
	drop()
	spend(actor,3)
	if actor.build:
		actor.build.executor.special()
	actor.push = actor.facing*lerpf(260,430,charge)
	hit(actor,3,roundi(lerpf(TAP_DAMAGE,weapon.damage[3],charge))+bonus,lerpf(TAP_REACH,weapon.reach[3],charge),lerpf(TAP_PUSH,weapon.push[3],charge))
	DoorBlast.burst(actor,charge,float(bonus)/STORE)
	released.emit(charge,bonus)
	if owner.forge.has("church_glass"):
		# Die Rose im Türblatt splittert in alle Richtungen.
		for i: int in 8:
			var way := actor.facing.rotated((i+0.5)*TAU/8)
			actor.build.powers.hurl(actor.position+way*30,way,18,"glass",0.5)
	swung.emit("release",0.0)

func start_rush(actor: Fighter, direction: Vector2) -> void:
	rush = RUSH
	rush_direction = actor.facing if direction == Vector2.ZERO else direction
	rammed.clear()
	spend(actor,4)
	swung.emit("charge",0.0)

# Die Tür schiebt erfasste Gegner vor sich her und stößt sie am Ende weg.
func charge(actor: Fighter, dt: float) -> void:
	rush -= dt
	if owner.forge.has("house_right"):
		owner.forge.parry(110,360,0.1)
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
			actor.build.strike(foe,power,rush_direction*owner.weapon.push[4],"attack",4,actor.stats.critical)
		else:
			foe.receive(power,rush_direction*owner.weapon.push[4])
	if actor.build:
		actor.build.executor.echo(owner.weapon,4,power)
	rammed.clear()
