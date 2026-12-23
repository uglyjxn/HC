class_name Hunter
extends Fighter

# Nur für die Darstellung.
signal cast_fired
signal ultimate_called

@onready var controls: PlayerInput = $Controls
@onready var dash: DashController = $Dash
@onready var attack: AttackController = $Attack


var max_ammo := 3
var ammo := 3
var infinite_cast := false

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
		attack.door.absorb(roundi(base*(build.multiplier("incoming") if build else 1.0)))
		if attack.door.bull <= 0:
			push = impulse*0.3
		return
	# In der Bärenhaut wirft Elias nichts um.
	if build and build.powers.bear > 0:
		impulse = Vector2.ZERO
	super(base,impulse,slam,secondary,armor_scale)

func _physics_process(delta: float) -> void:
	if health.current <= 0:
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	facing = controls.aim(self)
	var pace := attack.pace()
	if build:
		build.powers.run(movement,delta)
		pace *= build.powers.swiftness()
	dash.locked = attack.bound()
	travel(dash.update(self, movement * pace, delta), delta)
	attack.update(self, dash, delta)
	if build and Input.is_action_just_pressed("ultimate"):
		var ready := build.charge >= 100
		build.call_power()
		if ready:
			ultimate_called.emit()
	if build and Input.is_action_just_pressed("cast") and ammo == 0 and not infinite_cast:
		build.powers.recall()
	elif Input.is_action_just_pressed("cast") and (ammo > 0 or infinite_cast):
		if not infinite_cast:
			ammo -= 1
		var bolt := SilverBolt.new()
		get_parent().add_child(bolt)
		bolt.launch(self, not infinite_cast)
		if build and build.stat("twins") > 0:
			for side: int in [-1,1]:
				var twin := SilverBolt.new()
				get_parent().add_child(twin)
				twin.launch(self,false)
				twin.lend(side*0.21,build.stat("twins")*0.01)
		cast_fired.emit()