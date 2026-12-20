## project.godot

~~~
config_version=5
[application]
config/name="Die dreizehnte Stunde"
run/main_scene="res://scenes/main/main.tscn"
config/features=PackedStringArray("4.8", "GL Compatibility")
[autoload]
EventBus="*res://autoload/event_bus.gd"
RNG="*res://autoload/rng.gd"
[display]
window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"
window/stretch/aspect="keep"
[rendering]
renderer/rendering_method="gl_compatibility"
environment/defaults/default_clear_color=Color(0.035,0.043,0.067,1)
[input]
move_up={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":87),Object(InputEventJoypadMotion,"axis":1,"axis_value":-1.0)]}
move_down={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":83),Object(InputEventJoypadMotion,"axis":1,"axis_value":1.0)]}
move_left={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":65),Object(InputEventJoypadMotion,"axis":0,"axis_value":-1.0)]}
move_right={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":68),Object(InputEventJoypadMotion,"axis":0,"axis_value":1.0)]}
aim_up={"deadzone":0.25,"events":[Object(InputEventJoypadMotion,"axis":3,"axis_value":-1.0)]}
aim_down={"deadzone":0.25,"events":[Object(InputEventJoypadMotion,"axis":3,"axis_value":1.0)]}
aim_left={"deadzone":0.25,"events":[Object(InputEventJoypadMotion,"axis":2,"axis_value":-1.0)]}
aim_right={"deadzone":0.25,"events":[Object(InputEventJoypadMotion,"axis":2,"axis_value":1.0)]}
attack={"deadzone":0.2,"events":[Object(InputEventMouseButton,"button_index":1),Object(InputEventJoypadButton,"button_index":10)]}
special={"deadzone":0.2,"events":[Object(InputEventMouseButton,"button_index":2),Object(InputEventJoypadMotion,"axis":5,"axis_value":1.0)]}
cast={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":81),Object(InputEventJoypadButton,"button_index":9)]}
dash={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":32),Object(InputEventJoypadMotion,"axis":4,"axis_value":1.0)]}
ultimate={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":70),Object(InputEventJoypadButton,"button_index":3)]}
interact={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":69),Object(InputEventJoypadButton,"button_index":0)]}
toggle_map={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":4194306),Object(InputEventJoypadButton,"button_index":4)]}
toggle_build={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":66),Object(InputEventJoypadButton,"button_index":2)]}
pause={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":4194305),Object(InputEventJoypadButton,"button_index":6)]}
debug_toggle={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":4194332)]}
debug_restart={"deadzone":0.2,"events":[Object(InputEventKey,"physical_keycode":4194336)]}
[layer_names]
2d_physics/layer_1="World"
2d_physics/layer_2="PlayerBody"
2d_physics/layer_3="EnemyBody"
2d_physics/layer_4="PlayerHurtbox"
2d_physics/layer_5="EnemyHurtbox"
2d_physics/layer_6="PlayerHitbox"
2d_physics/layer_7="EnemyHitbox"
2d_physics/layer_8="Interactable"
2d_physics/layer_9="Pickup"
2d_physics/layer_10="Hazard"
2d_physics/layer_11="PlayerProjectile"
2d_physics/layer_12="EnemyProjectile"

~~~

## autoload/event_bus.gd

~~~
extends Node

signal impact(at: Vector2, amount: int, heavy: bool, friendly: bool)
signal finished

~~~

## autoload/rng.gd

~~~
extends Node

const RUN_SEED := 18800217
var combat := RandomNumberGenerator.new()
var cosmetic := RandomNumberGenerator.new()

func reset() -> void:
	combat.seed = RUN_SEED
	cosmetic.seed = RUN_SEED + 1

~~~

## data/enemies/revenant.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" load_steps=2 format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
life = 45
speed = 99.0
damage = 14
reach = 95.0
warning = 0.62

armor = 0
elite = false

~~~

## data/weapons/hunter_sabre.tres

~~~
[gd_resource type="Resource" script_class="WeaponData" load_steps=2 format=3]
[ext_resource type="Script" path="res://resources/definitions/weapon_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Jägersäbel"
damage = PackedInt32Array(18,22,32,40,28)
reach = PackedFloat32Array(108,115,128,154,139)
arc = PackedFloat32Array(125,145,165,360,182)
recovery = PackedFloat32Array(0.23,0.25,0.39,0.72,0.29)
push = PackedFloat32Array(108,145,570,655,425)

~~~

## resources/definitions/enemy_data.gd

~~~
class_name EnemyData
extends Resource

@export var life: int
@export var speed: float
@export var damage: int
@export var reach: float
@export var warning: float

@export var armor := 0
@export var elite := false

~~~

## resources/definitions/weapon_data.gd

~~~
class_name WeaponData
extends Resource

# Reihenfolge: drei Hiebe, Rundumschlag, Dash-Angriff.
@export var title: String
@export var damage: PackedInt32Array
@export var reach: PackedFloat32Array
@export var arc: PackedFloat32Array
@export var recovery: PackedFloat32Array
@export var push: PackedFloat32Array

~~~

## scenes/enemies/revenant.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/enemies/revenant.gd" id="root"]
[ext_resource type="Resource" path="res://data/enemies/revenant.tres" id="data"]
[ext_resource type="Script" path="res://scripts/components/health_component.gd" id="Health"]
[ext_resource type="Script" path="res://scripts/components/stats_component.gd" id="Stats"]
[ext_resource type="Script" path="res://scripts/components/status_effect_component.gd" id="Status"]
[ext_resource type="Script" path="res://scripts/components/hurtbox_component.gd" id="Hurtbox"]
[ext_resource type="Script" path="res://scripts/visuals/fighter_visual.gd" id="Visual"]
[sub_resource type="CircleShape2D" id="body"]
radius = 16.0
[node name="Revenant" type="CharacterBody2D"]
motion_mode = 1
collision_layer = 4
collision_mask = 7
script = ExtResource("root")
data = ExtResource("data")
[node name="Body" type="CollisionShape2D" parent="."]
shape = SubResource("body")
[node name="Health" type="Node" parent="."]

script = ExtResource("Health")
[node name="Stats" type="Node" parent="."]

script = ExtResource("Stats")
[node name="Status" type="Node" parent="."]

script = ExtResource("Status")
[node name="Hurtbox" type="Area2D" parent="."]
collision_layer = 16
script = ExtResource("Hurtbox")
[node name="Visual" type="Node2D" parent="."]

script = ExtResource("Visual")
~~~

## scenes/main/main.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/main/main.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/rooms/test_room.tscn" id="2"]
[node name="Main" type="Node"]
script = ExtResource("1")
[node name="Room" parent="." instance=ExtResource("2")]
[node name="Heading" type="Label" parent="."]
offset_left = 54.0
offset_top = 24.0
theme_override_colors/font_color = Color(1,0.84,0.57,1)
theme_override_font_sizes/font_size = 22
text = "F A L K E N B R Ü C K     /     Übungshof                                   17. Februar 1880     ·     02 Uhr"
[node name="Guide" type="Label" parent="."]
offset_left = 54.0
offset_top = 672.0
text = "WASD    Bewegen          Maus    Zielen          LMT    Säbel          RMT    Rundumschlag          Leertaste    Dash          F5    Neustart"
[node name="Result" type="ColorRect" parent="."]
visible = false
offset_right = 1280.0
offset_bottom = 720.0
color = Color(0.02,0.02,0.05,0.87)
[node name="Caption" type="Label" parent="Result"]
offset_right = 1280.0
offset_bottom = 720.0
horizontal_alignment = 1
vertical_alignment = 1
theme_override_font_sizes/font_size = 28
text = "Die Uhr schlägt wieder zwei.\n\nEnter oder A   ·   Neuer Versuch"
~~~

## scenes/player/player.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/player/player.gd" id="root"]
[ext_resource type="Resource" path="res://data/weapons/hunter_sabre.tres" id="data"]
[ext_resource type="Script" path="res://scripts/components/health_component.gd" id="Health"]
[ext_resource type="Script" path="res://scripts/components/stats_component.gd" id="Stats"]
[ext_resource type="Script" path="res://scripts/components/status_effect_component.gd" id="Status"]
[ext_resource type="Script" path="res://scripts/components/hurtbox_component.gd" id="Hurtbox"]
[ext_resource type="Script" path="res://scripts/visuals/fighter_visual.gd" id="Visual"]
[ext_resource type="Script" path="res://scripts/player/player_input.gd" id="Controls"]
[ext_resource type="Script" path="res://scripts/player/dash_controller.gd" id="Dash"]
[ext_resource type="Script" path="res://scripts/player/attack_controller.gd" id="Attack"]
[sub_resource type="CircleShape2D" id="body"]
radius = 16.0
[node name="Player" type="CharacterBody2D"]
motion_mode = 1
collision_layer = 2
collision_mask = 5
script = ExtResource("root")

[node name="Body" type="CollisionShape2D" parent="."]
shape = SubResource("body")
[node name="Health" type="Node" parent="."]

script = ExtResource("Health")
[node name="Stats" type="Node" parent="."]

script = ExtResource("Stats")
[node name="Status" type="Node" parent="."]

script = ExtResource("Status")
[node name="Hurtbox" type="Area2D" parent="."]
collision_layer = 8
script = ExtResource("Hurtbox")
[node name="Visual" type="Node2D" parent="."]

script = ExtResource("Visual")
[node name="Controls" type="Node" parent="."]

script = ExtResource("Controls")
[node name="Dash" type="Node" parent="."]

script = ExtResource("Dash")
[node name="Attack" type="Node" parent="."]

script = ExtResource("Attack")
weapon = ExtResource("data")
~~~

## scenes/rooms/test_room.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/rooms/test_room.gd" id="1"]
[node name="Room" type="Node2D"]
script = ExtResource("1")
[node name="Entities" type="Node2D" parent="."]
y_sort_enabled = true
[node name="PlayerStart" type="Marker2D" parent="."]
position = Vector2(360,365)
[node name="EnemyStart" type="Marker2D" parent="."]
position = Vector2(920,365)
~~~

## scripts/combat/fighter.gd

~~~
class_name Fighter
extends CharacterBody2D

@onready var health: HealthComponent = $Health
@onready var stats: StatsComponent = $Stats
@onready var status: StatusEffectComponent = $Status
var facing := Vector2.RIGHT
var push := Vector2.ZERO
var flash := 0.0

func receive(base: int, impulse: Vector2) -> void:
	var hero := collision_layer == 2
	var amount := base
	if not health.hurt(amount, 0.6 if hero else 0.0):
		return
	flash = 0.09
	if health.elite and health.armor > 0:
		push = impulse * 0.2
		return
	push = impulse
	EventBus.impact.emit(global_position, amount, impulse.length() > 400, hero)
	if not hero and health.current > 0:
		stagger(0.14)

func stagger(_duration: float) -> void:
	pass

func travel(motion: Vector2, delta: float) -> void:
	flash = maxf(0, flash - delta)
	velocity = motion + push
	move_and_slide()
	push = push.move_toward(Vector2.ZERO, 1650 * delta)

~~~

## scripts/components/health_component.gd

~~~
class_name HealthComponent
extends Node

signal died
var maximum: int
var current: int
var immune := 0.0
var lives := 0
var elite := false
var armor := 0
var max_armor := 0

func setup(value: int, shield := 0, armored_elite := false) -> void:
	max_armor = shield
	armor = shield
	elite = armored_elite
	maximum = value
	current = value

func _physics_process(delta: float) -> void:
	immune = maxf(0, immune - delta)

func hurt(amount: int, grace: float) -> bool:
	if immune > 0 or current <= 0:
		return false
	var absorbed := mini(armor, amount)
	armor -= absorbed
	current = maxi(0, current - (amount - absorbed))
	immune = grace
	if current == 0:
		if lives > 0:
			lives -= 1
			current = ceili(maximum * 0.5)
			immune = 1.5
		else:
			died.emit()
	return true


~~~

## scripts/components/hitbox_component.gd

~~~
class_name HitboxComponent
extends Area2D

var struck: Array[int] = []
var life := 0.13
var power: int
var force: float
var source: Fighter
var warning := false

static func create(actor: Fighter, direction: Vector2, radius: float, degrees: float, damage: int, strength: float, preview := false) -> HitboxComponent:
	var box := HitboxComponent.new()
	box.source = actor
	box.warning = preview
	box.power = damage
	box.force = strength
	box.collision_layer = 0 if preview else (32 if actor.collision_layer == 2 else 64)
	box.collision_mask = 0 if preview else (16 if actor.collision_layer == 2 else 8)
	var polygon := CollisionPolygon2D.new()
	var points := PackedVector2Array()
	if degrees < 360:
		points.append(Vector2.ZERO)
	for i: int in (33 if degrees < 360 else 32):
		points.append(Vector2.from_angle(deg_to_rad(degrees * (i / 32.0 - 0.5))) * radius)
	polygon.polygon = points
	polygon.disabled = preview
	box.add_child(polygon)
	var art := Polygon2D.new()
	art.polygon = points
	art.color = Color("ff384668") if preview else (Color("65ffe68a") if actor.collision_layer == 2 else Color("ff4141ca"))
	box.add_child(art)
	var line := Line2D.new()
	line.points = points
	line.closed = true
	line.width = 2
	line.default_color = Color("ffe6a5") if actor.collision_layer == 2 else Color("ff6262")
	box.add_child(line)
	actor.get_parent().add_child(box)
	box.global_position = actor.global_position
	box.rotation = direction.angle()
	box.area_entered.connect(box.contact)
	return box

func contact(area: Area2D) -> void:
	if not area is HurtboxComponent or not is_instance_valid(source) or source.health.current == 0:
		return
	var target := area.get_parent() as Fighter
	if target.get_instance_id() in struck:
		return
	struck.append(target.get_instance_id())
	target.receive(power, global_position.direction_to(target.global_position) * force)

func _physics_process(delta: float) -> void:
	if warning:
		return
	life -= delta
	if life <= 0:
		queue_free()
~~~

## scripts/components/hurtbox_component.gd

~~~
class_name HurtboxComponent
extends Area2D

func _ready() -> void:
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 17
	shape.shape = circle
	add_child(shape)
	collision_mask = 0

~~~

## scripts/components/stats_component.gd

~~~
class_name StatsComponent
extends Node

var speed := 260.0
var power := 1.0
var crit := 0.05

func roll(base: int) -> int:
	return roundi(base * power * (1.5 if RNG.combat.randf() < crit else 1.0))

~~~

## scripts/components/status_effect_component.gd

~~~
class_name StatusEffectComponent
extends Node

# Unabhängige Laufzeiten pro Stapel.
var stacks: Dictionary[StringName, Dictionary] = {}

func add(kind: StringName, token: int, duration: float) -> void:
	if not stacks.has(kind):
		stacks[kind] = {}
	stacks[kind][token] = duration

func count(kind: StringName) -> int:
	return stacks.get(kind, {}).size()

func active(kind: StringName, token: int) -> bool:
	return stacks.get(kind, {}).has(token)

func _physics_process(delta: float) -> void:
	for kind: StringName in stacks:
		var times: Dictionary = stacks[kind]
		for token: int in times.keys():
			times[token] -= delta
			if times[token] <= 0:
				times.erase(token)

~~~

## scripts/enemies/revenant.gd

~~~
class_name Revenant
extends Fighter

enum State { IDLE, CHASE, TELEGRAPH, ATTACK, STUNNED, DEAD }
@export var data: EnemyData
var state := State.IDLE
var timer := 0.8
var target: Hunter
var preview: HitboxComponent

func _ready() -> void:
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	health.died.connect(die)

func cancel_preview() -> void:
	if is_instance_valid(preview):
		preview.queue_free()
		preview = null

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

func stagger(duration: float) -> void:
	cancel_preview()
	state = State.STUNNED
	timer = duration

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	timer -= dt
	var motion := Vector2.ZERO
	match state:
		State.IDLE, State.STUNNED, State.ATTACK:
			if timer <= 0:
				state = State.CHASE
		State.CHASE:
			facing = global_position.direction_to(target.global_position)
			if global_position.distance_to(target.global_position) < data.reach - 18:
				state = State.TELEGRAPH
				timer = data.warning
				preview = HitboxComponent.create(self, facing, data.reach, 105, 0, 0, true)
			else:
				motion = facing * stats.speed
		State.TELEGRAPH:
			if timer <= 0:
				cancel_preview()
				HitboxComponent.create(self, facing, data.reach, 105, data.damage, 190)
				state = State.ATTACK
				timer = 0.54
	travel(motion, dt)
	if is_instance_valid(preview):
		preview.global_position = global_position
~~~

## scripts/main/main.gd

~~~
extends Node

func _ready() -> void:
	EventBus.finished.connect(end_duel)

func end_duel() -> void:
	$Result.show()
	$Room.set_deferred("process_mode", Node.PROCESS_MODE_DISABLED)

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_restart") or ($Result.visible and (event.is_action_pressed("ui_accept") or event.is_action_pressed("interact"))):
		get_tree().reload_current_scene()

~~~

## scripts/player/attack_controller.gd

~~~
class_name AttackController
extends Node

@export var weapon: WeaponData
var combo := 0
var timeout := 0.0
var cooldown := 0.0
var buffer := 0.0
var windup := 0.0

func update(actor: Fighter, dash: DashController, dt: float) -> void:
	timeout -= dt
	cooldown -= dt
	buffer -= dt
	if timeout <= 0:
		combo = 0
	if Input.is_action_just_pressed("attack"):
		buffer = 0.12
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
		if Input.is_action_just_pressed("special"):
			windup = 0.24
			combo = 0
		elif buffer > 0 or Input.is_action_pressed("attack"):
			strike(actor, combo)
			combo = (combo + 1) % 3
			timeout = 0.65

func strike(actor: Fighter, index: int) -> void:
	buffer = 0
	cooldown = weapon.recovery[index]
	HitboxComponent.create(actor, actor.facing, weapon.reach[index], weapon.arc[index], actor.stats.roll(weapon.damage[index]), weapon.push[index])
~~~

## scripts/player/dash_controller.gd

~~~
class_name DashController
extends Node

var charges := 2
var remaining := 0.0
var window := 0.0
var refill := 0.0
var direction := Vector2.ZERO

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	if charges < 2:
		refill += dt
		if refill >= 1.1:
			charges += 1
			refill = 0
	if Input.is_action_just_pressed("dash") and charges > 0 and remaining == 0:
		charges -= 1
		direction = movement.normalized() if movement.length() else actor.facing
		remaining = 0.16
		window = 0.34
		actor.push = Vector2.ZERO
		actor.health.immune = maxf(actor.health.immune, remaining)
	actor.collision_mask = 1 if remaining > 0 else 5
	return direction * 850 if remaining > 0 else movement * actor.stats.speed
~~~

## scripts/player/player_input.gd

~~~
class_name PlayerInput
extends Node

var mouse := false

func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton or (event is InputEventMouseMotion and event.relative.length() > 1):
		mouse = true
	elif event is InputEventJoypadButton or (event is InputEventJoypadMotion and absf(event.axis_value) > 0.25):
		mouse = false

func aim(actor: Fighter, movement: Vector2) -> Vector2:
	var stick := Input.get_vector("aim_left","aim_right","aim_up","aim_down")
	if mouse and actor.get_local_mouse_position().length() > 3:
		return actor.get_local_mouse_position().normalized()
	if stick.length() > 0:
		return stick.normalized()
	return movement.normalized() if movement.length() else actor.facing
~~~

## scripts/player/player.gd

~~~
class_name Hunter
extends Fighter

@onready var controls: PlayerInput = $Controls
@onready var dash: DashController = $Dash
@onready var attack: AttackController = $Attack


func _ready() -> void:
	health.setup(100)
	health.died.connect(EventBus.finished.emit)

func _physics_process(delta: float) -> void:
	if health.current <= 0:
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	facing = controls.aim(self, movement)
	travel(dash.update(self, movement, delta), delta)
	attack.update(self, dash, delta)

~~~

## scripts/rooms/test_room.gd

~~~
extends Node2D

const PLAYER := preload("res://scenes/player/player.tscn")
const ENEMY := preload("res://scenes/enemies/revenant.tscn")
var hero: Hunter
var foe: Revenant

func _ready() -> void:
	RNG.reset()
	for rect: Rect2 in [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,54,570),Rect2(1226,80,54,570)]:
		var wall := StaticBody2D.new()
		wall.position = rect.get_center()
		var collider := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = rect.size
		collider.shape = shape
		wall.add_child(collider)
		add_child(wall)
		var art := Polygon2D.new()
		var half := rect.size/2
		art.polygon = PackedVector2Array([-half,Vector2(half.x,-half.y),half,Vector2(-half.x,half.y)])
		art.color = Color("30354a")
		wall.add_child(art)
	hero = PLAYER.instantiate()
	hero.position = $PlayerStart.position
	$Entities.add_child(hero)
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position
	foe.target = hero
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func respawn() -> void:
	await get_tree().create_timer(1.4).timeout
	if not is_inside_tree() or hero.health.current <= 0:
		return
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position if hero.position.x < 640 else $PlayerStart.position
	foe.target = hero
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("191d2b"))
	for x: int in range(0,1280,64):
		draw_line(Vector2(x,0), Vector2(x,720), Color("222737"))
	for y: int in range(0,720,64):
		draw_line(Vector2(0,y), Vector2(1280,y), Color("222737"))
	for r: int in [100,109]:
		draw_circle(Vector2(640,365), r, Color("55483d"), false, 2)


~~~

## scripts/visuals/fighter_visual.gd

~~~
extends Node2D

@onready var actor := get_parent() as Fighter

func _process(_delta: float) -> void:
	queue_redraw()

func _draw() -> void:
	var hero := actor as Hunter
	var color := Color("40e7ce") if hero else Color("f25d60")
	if actor.flash > 0:
		color = Color.WHITE
	elif hero and hero.health.immune > 0:
		color.a = 0.5
	draw_circle(Vector2(0,5), 21, Color("00000080"))
	draw_circle(Vector2.ZERO, 18, Color("101321"))
	draw_circle(Vector2.ZERO, 15, color)
	var front := actor.facing
	var side := front.orthogonal()
	draw_colored_polygon(PackedVector2Array([front*27, front*8+side*7, front*8-side*7]), Color("fff3db"))
	if hero:
		draw_line(side*18, side*20+front*33, Color("eee3cb"), 4)
		if hero.attack.windup > 0:
			draw_circle(Vector2.ZERO, 154, Color("7ef6d4"), false, 2)
		if hero.dash.remaining > 0:
			draw_line(Vector2.ZERO, -hero.dash.direction * 55, Color("59eacd70"), 18)
	var hp := actor.health
	bar(-30, float(hp.current)/hp.maximum, color)
	if hp.max_armor > 0:
		bar(-37, float(hp.armor)/hp.max_armor, Color("ffce68"))

func bar(y: int, ratio: float, color: Color) -> void:
	draw_rect(Rect2(-23,y,46,5),Color("0c0d13"))
	if ratio > 0:
		draw_rect(Rect2(-22,y+1,44*ratio,3),color)
~~~

## tests/combat/duel.gd

~~~
extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	await get_tree().process_frame
	get_tree().root.add_child(main)
	get_tree().current_scene = main
	var room: Node = main.get_node("Room")
	var hero: Hunter = room.hero
	var foe: Revenant = room.foe
	await frames(2)
	foe.health.setup(45, 50, true)
	foe.receive(20, Vector2.ZERO)
	assert(foe.health.current == 45 and foe.health.armor == 30 and foe.state == Revenant.State.IDLE)
	foe.receive(35, Vector2.ZERO)
	assert(foe.health.current == 40 and foe.health.armor == 0 and foe.state == Revenant.State.STUNNED)
	Input.action_press("move_right")
	await frames(5)
	Input.action_release("move_right")
	assert(hero.position.x > 365)
	foe.position = hero.position + Vector2(70,0)
	hero.stats.crit = 0
	foe.health.setup(65)
	Input.action_press("attack")
	await frames(6)
	assert(foe.health.current == 47)
	await frames(29)
	Input.action_release("attack")
	assert(not is_instance_valid(foe))
	await frames(90)
	foe = room.foe
	assert(is_instance_valid(foe))
	foe.position = hero.position - Vector2(70,0)
	Input.action_press("special")
	await frames(21)
	Input.action_release("special")
	assert(foe.health.current == 5)
	await frames(50)
	foe.position = hero.position + Vector2(85,0)
	Input.action_press("dash")
	Input.action_press("attack")
	await frames(4)
	Input.action_release("dash")
	Input.action_release("attack")
	assert(hero.dash.charges == 1 and hero.health.immune > 0 and not is_instance_valid(foe))
	await frames(100)
	assert(hero.dash.charges == 2)
	foe = room.foe
	foe.position = hero.position + Vector2(60,0)
	await frames(65)
	assert(foe.state == Revenant.State.TELEGRAPH)
	await frames(32)
	assert(hero.health.current == 86)
	await frames(620)
	assert(main.get_node("Result").visible)
	var retry := InputEventAction.new()
	retry.action = &"interact"
	retry.pressed = true
	main._unhandled_input(retry)
	await get_tree().scene_changed
	var fresh: Hunter = get_tree().current_scene.get_node("Room").hero
	assert(fresh.health.current == 100)
	print("PASS: armor movement combo special dash respawn telegraph damage death restart")
	get_tree().quit()

~~~

## tests/combat/duel.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/combat/duel.gd" id="1"]
[node name="Test" type="Node"]
script = ExtResource("1")
~~~

