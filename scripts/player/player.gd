class_name Hunter
extends Fighter

# Nur für die Darstellung.
signal cast_fired
signal ultimate_called

@onready var controls: PlayerInput = $Controls
@onready var dash: DashController = $Dash
@onready var attack: AttackController = $Attack


# Würfe der Silberkette.
const MAX_AMMO := 2
var ammo := MAX_AMMO
var chain_wait := 0.0
var infinite_cast := false
var reeling := 0.0
var reel_time := 0.0
var reel_from := Vector2.ZERO
var reel_to := Vector2.ZERO

func _ready() -> void:
	health.setup(100)
	health.died.connect(EventBus.finished.emit)
	health.died.connect(func() -> void:
		if attack.form:
			attack.form.leave())

func receive(base: int, impulse: Vector2, slam := false, secondary := false, armor_scale := 1.0) -> void:
	if build and not secondary and dash.remaining > 0 and health.immune > 0:
		build.powers.dodged()
	# Domschild: Von vorn prallt alles ab, Elias rutscht nur etwas zurück.
	if attack.weapon.door and not secondary and health.immune <= 0 and not health.invincible and attack.door.blocks(impulse):
		attack.door.absorb(base)
		if attack.door.bull <= 0:
			push = impulse*0.3
		return
	if build and not secondary and health.immune <= 0 and not health.invincible and build.divine.shield():
		return
	# In der Bärenhaut wirft Elias nichts um.
	if build and build.powers.bear > 0:
		impulse = Vector2.ZERO
	var before := health.current
	super(base,impulse,slam,secondary,armor_scale)
	if build:
		build.town.toll += maxi(0,before-health.current)

func _physics_process(delta: float) -> void:
	if health.current <= 0:
		return
	rewind_chain(delta)
	if build:
		stats.greed = RunManager.greed()
	if reeling > 0:
		fly_along(delta)
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	facing = controls.aim(self)
	var pace := attack.pace()
	if build:
		build.powers.run(movement,delta)
		pace *= build.powers.swiftness()
	dash.locked = attack.bound()
	travel(dash.update(self, movement * pace * Tuning.value("walk"), delta), delta)
	attack.update(self, dash, delta)
	if build and Input.is_action_just_pressed("ultimate"):
		var ready := build.charge >= 100
		build.call_power()
		if ready:
			ultimate_called.emit()
	if Input.is_action_just_pressed("cast") and not attack.bound() and (ammo > 0 or infinite_cast):
		throw_chain()

# Ladungen der Silberkette samt Segen.
func chains() -> int:
	return MAX_AMMO+(roundi(build.stat("chains"))+RunManager.count("hook") if build else 0)

# Eine Kettenladung nach der anderen kommt von selbst zurück.
func rewind_chain(delta: float) -> void:
	if ammo >= chains():
		chain_wait = 0
		return
	chain_wait += delta*(2.0 if build and build.stat("chains") > 0 else 1.0)
	if chain_wait >= Tuning.value("chain"):
		chain_wait = 0
		ammo += 1

func throw_chain() -> void:
	if not infinite_cast:
		ammo -= 1
	var turns: Array[float] = [0.0]
	if build and build.stat("twins") > 0:
		turns = [0.0,-0.21,0.21]
	for turn: float in turns:
		var chain := SilverChain.new()
		get_parent().add_child(chain)
		chain.launch(self,turn,1.0 if turn == 0 else build.stat("twins")*0.01)
	cast_fired.emit()

# Die Silberkette hängt an etwas Schwerem: Elias fliegt hin, auch über Abgründe, und landet davor.
func reel(at: Vector2) -> void:
	reel_from = position
	reel_to = Footing.furthest(self,position,at-position.direction_to(at)*minf(84,position.distance_to(at)))
	reel_time = clampf(reel_from.distance_to(reel_to)/1300,0.06,0.4)
	reeling = reel_time
	push = Vector2.ZERO

func fly_along(delta: float) -> void:
	reeling -= delta
	health.immune = maxf(health.immune,0.08)
	position = reel_from.lerp(reel_to,clampf(1.0-reeling/reel_time,0,1))
	if reeling <= 0:
		attack.cooldown = 0
