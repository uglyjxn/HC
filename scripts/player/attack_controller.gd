class_name AttackController
extends Node

# Nur für die Darstellung: meldet jeden ausgelösten Schlag mit Combo-Stufe.
signal struck(index: int)

@export var weapon: WeaponData
var combo := 0
var timeout := 0.0
var cooldown := 0.0
var buffer := 0.0
var special_buffer := 0.0
var windup := 0.0
var gun := DoubleGun.new(self)
var door := CathedralDoor.new(self)

# Zielen und Laden bremsen, alles andere nicht.
func pace() -> float:
	if weapon.door:
		return door.pace()
	return gun.pace() if weapon.gun else 1.0

# Angriffstempo aus Segen und Wut.
func tempo(actor: Fighter) -> float:
	return actor.build.multiplier("haste") + 0.1*actor.status.count(&"rage")*actor.potency(&"rage") + actor.build.powers.tempo() if actor.build else 1.0

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	timeout -= dt
	cooldown -= dt
	buffer -= dt
	special_buffer -= dt
	if timeout <= 0:
		combo = 0
	if Input.is_action_just_pressed("attack"):
		buffer = 0.12
	# Special wird gepuffert, damit es während der Erholung nicht verloren geht.
	if Input.is_action_just_pressed("special"):
		special_buffer = 0.15
	if weapon.gun:
		gun.update(actor,dash,dt)
		return
	if weapon.door:
		door.update(actor,dash,dt)
		return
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
			combo = (combo + 1) % 3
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
		if actor.build:
			actor.build.executor.echo(weapon,index,0)
		return
	var power := actor.stats.roll(weapon.damage[index])
	var box := HitboxComponent.create(actor, actor.facing, weapon.reach[index], weapon.arc[index], power, weapon.push[index], false, weapon.lane(index))
	box.kind = "special" if index == 3 else "attack"
	box.step = index
	box.critical = actor.stats.critical
	if actor.build:
		actor.build.executor.echo(weapon,index,power)