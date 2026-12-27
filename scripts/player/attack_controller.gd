class_name AttackController
extends Node

# Nur für die Darstellung: meldet jeden ausgelösten Schlag mit Combo-Stufe.
signal struck(index: int)
# Formen spielen ihre Clips selbst ab.
signal acted(clip: String, seconds: float, toward: Vector2)

@export var weapon: WeaponData:
	set(value):
		weapon = value
		renew()
# Eigene Angriffe einer freigeschalteten Form, null bei den Grundformen.
var form: WeaponForm
var forge := WeaponAugments.new(self)
var combo := 0
var timeout := 0.0
var cooldown := 0.0
var buffer := 0.0
var special_buffer := 0.0
var windup := 0.0
var gun := DoubleGun.new(self)
var door := CathedralDoor.new(self)
# Seilwurf: Elias fliegt zur steckenden Lanze.
var lance: ReturningSpear
var pull := 0.0
var pull_time := 0.0
var pull_from := Vector2.ZERO
var pull_to := Vector2.ZERO
# Kreiselschritt: noch ausstehende Drehungen und die Zeit bis zur nächsten.
var spins := 0
var spin_wait := 0.0
const SPIN_PAUSE := 0.17

func renew() -> void:
	if form:
		form.leave()
	form = null
	if weapon and weapon.form:
		form = weapon.form.new()
		form.owner = self

# Raumwechsel: Alles Gehaltene, Gestapelte und Halbfertige endet.
func refresh() -> void:
	windup = 0
	buffer = 0
	special_buffer = 0
	combo = 0
	pull = 0
	spins = 0
	lance = null
	gun.aiming = -1
	door.recall()
	forge.reset()
	renew()

# Elias ist gerade in der Luft oder im Tanz.
func bound() -> bool:
	return pull > 0 or (form != null and form.bound())

# Zielen und Laden bremsen, alles andere nicht.
func pace() -> float:
	if pull > 0:
		return 0.0
	if form:
		return form.pace()
	if weapon.door:
		return door.pace()
	return gun.pace() if weapon.gun else 1.0

# Angriffstempo aus Segen und Wut.
func tempo(actor: Fighter) -> float:
	return 1.0 + 0.1*actor.status.count(&"rage")*actor.potency(&"rage") + actor.build.powers.tempo() if actor.build else 1.0

# Jeden Physikschritt, auch im Kettenflug und in der Trefferpause. Zu frühe Tasten gelten noch kurz.
func listen(actor: Fighter) -> void:
	if Input.is_action_just_pressed("attack"):
		buffer = DashController.BUFFER
	if Input.is_action_just_pressed("special"):
		special_buffer = DashController.BUFFER
		if actor.build:
			actor.build.combos.called()

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	timeout -= dt
	cooldown -= dt
	buffer -= dt
	special_buffer -= dt
	forge.update(dt)
	if timeout <= 0:
		combo = 0
	if form:
		form.hero = actor as Hunter
		form.dash = dash
		form.step(dt)
		return
	if weapon.gun:
		gun.update(actor,dash,dt)
		return
	if weapon.door:
		door.update(actor,dash,dt)
		return
	if pull > 0:
		haul(actor,dt)
		return
	if special_buffer > 0 and is_instance_valid(lance) and lance.stuck:
		special_buffer = 0
		climb(actor as Hunter)
		return
	if spins > 0:
		spin_wait -= dt
		if spin_wait <= 0:
			whirl(actor)
	if windup > 0:
		windup -= dt
		if windup <= 0:
			strike(actor, 3)
		return
	if buffer > 0 and dash.window > 0:
		dash.window = 0
		combo = 0
		strike(actor, 4)
	elif cooldown <= 0:
		if special_buffer > 0:
			special_buffer = 0
			windup = 0.24
			combo = 0
		elif buffer > 0 or Input.is_action_pressed("attack"):
			strike(actor, combo)
			# Henkershieb: Auf den ersten Hieb folgt gleich der schwere Schlusshieb.
			combo = 2 if combo == 0 and forge.has("headsman") else (combo + 1) % 3
			timeout = 0.65

func strike(actor: Fighter, index: int) -> void:
	buffer = 0
	cooldown = weapon.recovery[index]
	if actor.build:
		if index == 3:
			actor.build.executor.special()
		else:
			cooldown /= tempo(actor)
	struck.emit(index)
	if index == 3 and weapon.returning:
		var spear := ReturningSpear.new()
		actor.get_parent().add_child(spear)
		spear.launch(actor,weapon)
		lance = spear
		if actor.build:
			actor.build.executor.echo(weapon,index,0)
		return
	if index == 3 and forge.has("gyre"):
		spins = 3
		whirl(actor)
		return
	cut(actor,index,weapon.damage[index])

func cut(actor: Fighter, index: int, base: int) -> void:
	var power := actor.stats.roll(roundi(base*(1.0+forge.n("headsman",0.4) if index == 2 else 1.0)))
	var box := HitboxComponent.create(actor, actor.facing, weapon.reach[index], weapon.arc[index], power, weapon.push[index], false, weapon.lane(index))
	box.kind = "special" if index == 3 else "attack"
	box.step = index
	box.critical = actor.stats.critical
	if forge.has("basket"):
		forge.parry(weapon.reach[index],weapon.arc[index])
	if actor.build:
		actor.build.executor.echo(weapon,index,power)
		if index != 3:
			actor.build.combos.mods.multiply(index,actor.build.combos.mods.slash.bind(index))

# Kreiselschritt: Jede Drehung sitzt dort, wo Elias gerade ist.
func whirl(actor: Fighter) -> void:
	spins -= 1
	spin_wait = SPIN_PAUSE
	cut(actor,3,roundi(weapon.damage[3]*forge.n("gyre",0.6)))

func climb(actor: Hunter) -> void:
	pull_from = actor.position
	pull_to = Footing.furthest(actor,actor.position,lance.position-actor.position.direction_to(lance.position)*46)
	pull_time = clampf(pull_from.distance_to(pull_to)/1300,0.06,0.4)
	pull = pull_time
	actor.push = Vector2.ZERO
	Sound.play("dash",actor.global_position)

func haul(actor: Fighter, dt: float) -> void:
	pull -= dt
	actor.health.immune = maxf(actor.health.immune,0.08)
	actor.position = pull_from.lerp(pull_to,clampf(1.0-pull/pull_time,0,1))
	if pull <= 0:
		cooldown = 0
		if is_instance_valid(lance):
			lance.queue_free()
		if forge.has("rope"):
			(actor as Hunter).build.combos.boom(actor.position,130,forge.n("rope",60),380)
