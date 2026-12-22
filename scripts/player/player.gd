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

# Domtür: Beim Laden trifft nur ein Teil, auch der Rückstoß wird gedämpft.
func guard(amount: int) -> int:
	return attack.door.absorb(amount) if attack.weapon.door else amount

func receive(base: int, impulse: Vector2, slam := false, secondary := false, armor_scale := 1.0) -> void:
	var braced := attack.weapon.door and attack.door.bracing >= 0
	super(base,impulse*(CathedralDoor.LEAK if braced else 1.0),slam,secondary,armor_scale)

func _physics_process(delta: float) -> void:
	if health.current <= 0:
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	facing = controls.aim(self)
	travel(dash.update(self, movement * attack.pace(), delta), delta)
	attack.update(self, dash, delta)
	if build and Input.is_action_just_pressed("ultimate"):
		var ready := build.charge >= 100
		build.call_power()
		if ready:
			ultimate_called.emit()
	if Input.is_action_just_pressed("cast") and (ammo > 0 or infinite_cast):
		if not infinite_cast:
			ammo -= 1
		var bolt := SilverBolt.new()
		get_parent().add_child(bolt)
		bolt.launch(self, not infinite_cast)
		cast_fired.emit()