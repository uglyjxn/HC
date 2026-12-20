## project.godot

~~~
; Engine configuration file.
; It's best edited using the editor UI and not directly,
; since the parameters that go here are not all obvious.
;
; Format:
;   [section] ; section goes between []
;   param=value ; assign values to parameters

config_version=5

[application]

config/name="Die dreizehnte Stunde"
run/main_scene="res://scenes/main/old_town.tscn"
config/features=PackedStringArray("4.8", "GL Compatibility")

[autoload]

EventBus="*res://autoload/event_bus.gd"
RNG="*res://autoload/rng.gd"
RunManager="*res://autoload/run_manager.gd"

[display]

window/size/viewport_width=1280
window/size/viewport_height=720
window/stretch/mode="canvas_items"

[input]

move_up={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 87,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 1,
"axis_value": -1.0,
"script": null
)]
}
move_down={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 83,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 1,
"axis_value": 1.0,
"script": null
)]
}
move_left={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 65,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 0,
"axis_value": -1.0,
"script": null
)]
}
move_right={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 68,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 0,
"axis_value": 1.0,
"script": null
)]
}
aim_up={
"deadzone": 0.25,
"events": [Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 3,
"axis_value": -1.0,
"script": null
)]
}
aim_down={
"deadzone": 0.25,
"events": [Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 3,
"axis_value": 1.0,
"script": null
)]
}
aim_left={
"deadzone": 0.25,
"events": [Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 2,
"axis_value": -1.0,
"script": null
)]
}
aim_right={
"deadzone": 0.25,
"events": [Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 2,
"axis_value": 1.0,
"script": null
)]
}
attack={
"deadzone": 0.2,
"events": [Object(InputEventMouseButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 32,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"button_mask": 0,
"position": Vector2(0, 0),
"global_position": Vector2(0, 0),
"factor": 1.0,
"button_index": 1,
"canceled": false,
"pressed": false,
"double_click": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 10,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
special={
"deadzone": 0.2,
"events": [Object(InputEventMouseButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 32,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"button_mask": 0,
"position": Vector2(0, 0),
"global_position": Vector2(0, 0),
"factor": 1.0,
"button_index": 2,
"canceled": false,
"pressed": false,
"double_click": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 5,
"axis_value": 1.0,
"script": null
)]
}
cast={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 81,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 9,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
dash={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 32,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadMotion,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"axis": 4,
"axis_value": 1.0,
"script": null
)]
}
ultimate={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 70,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 3,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
interact={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 69,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 0,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
toggle_map={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 4194306,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 4,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
toggle_build={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 66,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 2,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
pause={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 4194305,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
), Object(InputEventJoypadButton,
"resource_local_to_scene": false,
"resource_name": "",
"device": 0,
"button_index": 6,
"pressure": 0.0,
"pressed": false,
"script": null
)]
}
debug_toggle={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 4194332,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
)]
}
debug_restart={
"deadzone": 0.2,
"events": [Object(InputEventKey,
"resource_local_to_scene": false,
"resource_name": "",
"device": 16,
"window_id": 0,
"alt_pressed": false,
"shift_pressed": false,
"ctrl_pressed": false,
"meta_pressed": false,
"pressed": false,
"keycode": 0,
"physical_keycode": 4194336,
"key_label": 0,
"unicode": 0,
"location": 0,
"echo": false,
"script": null
)]
}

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

[rendering]

renderer/rendering_method="gl_compatibility"
environment/defaults/default_clear_color=Color(0.035, 0.043, 0.067, 1)
~~~

## autoload/event_bus.gd

~~~
extends Node

signal impact(at: Vector2, amount: int, heavy: bool, friendly: bool)
signal finished
signal wall_slam(at: Vector2)
~~~

## autoload/rng.gd

~~~
extends Node

const RUN_SEED := 18800217
var combat := RandomNumberGenerator.new()
var cosmetic := RandomNumberGenerator.new()
var map := RandomNumberGenerator.new()
var rewards := RandomNumberGenerator.new()
var encounters := RandomNumberGenerator.new()
var seeds := RandomNumberGenerator.new()

func _ready() -> void:
	seeds.randomize()

func reset(value := RUN_SEED) -> void:
	combat.seed = value
	cosmetic.seed = value + 1
	map.seed = value + 2
	rewards.seed = value + 3
	encounters.seed = value + 4
~~~

## autoload/run_manager.gd

~~~
extends Node

var run_seed := RNG.RUN_SEED
var rows: Array[Array] = []
var current: MapGenerator.Stop
var gold := 0
var cleared := false
var pending_seed := -1

func begin() -> void:
	run_seed = pending_seed if pending_seed >= 0 else RNG.seeds.randi()
	pending_seed = -1
	RNG.reset(run_seed)
	rows = MapGenerator.generate()
	current = rows[0][0]
	current.visited = true
	cleared = false
	gold = 0

func advance(destination: MapGenerator.Stop) -> bool:
	if not cleared or destination not in current.exits:
		return false
	current = destination
	current.visited = true
	cleared = false
	return true

func claim(hero: Hunter) -> void:
	if cleared:
		return
	cleared = true
	match current.reward:
		0:
			gold += 40
		1:
			hero.health.maximum += 15
			hero.health.current += 15
		2:
			hero.stats.power += 0.1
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
[node name="Result" type="CanvasLayer" parent="."]
layer = 5
visible = false
[node name="Shade" type="ColorRect" parent="Result"]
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

## scenes/main/old_town.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/main/main.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/rooms/old_town.tscn" id="2"]
[node name="Main" type="Node"]
script = ExtResource("1")
[node name="Room" parent="." instance=ExtResource("2")]
[node name="Result" type="CanvasLayer" parent="."]
layer = 5
visible = false
[node name="Shade" type="ColorRect" parent="Result"]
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

## scenes/rooms/old_town.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://scripts/rooms/old_town.gd" id="1"]
[node name="Room" type="Node2D"]
script = ExtResource("1")
[node name="Entities" type="Node2D" parent="."]
y_sort_enabled = true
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

## scenes/rooms/old_town/alley.tscn

~~~
[gd_scene format=3]
[node name="Layout" type="Node2D"]
[node name="Edge" type="Marker2D" parent="."]
position = Vector2(180,80)
[node name="PlayerStart" type="Marker2D" parent="."]
position = Vector2(640,560)
[node name="Lamp" type="Marker2D" parent="."]
position = Vector2(640,365)
[node name="Spawn0" type="Marker2D" parent="."]
position = Vector2(274,220)
[node name="Spawn1" type="Marker2D" parent="."]
position = Vector2(1006,220)
[node name="Spawn2" type="Marker2D" parent="."]
position = Vector2(280,465)
[node name="Spawn3" type="Marker2D" parent="."]
position = Vector2(1000,465)
[node name="Door0" type="Marker2D" parent="."]
position = Vector2(392,105)
[node name="Door1" type="Marker2D" parent="."]
position = Vector2(640,105)
[node name="Door2" type="Marker2D" parent="."]
position = Vector2(888,105)
[node name="Block0" type="Marker2D" parent="."]
position = Vector2(640,295)
~~~

## scenes/rooms/old_town/court.tscn

~~~
[gd_scene format=3]
[node name="Layout" type="Node2D"]
[node name="Edge" type="Marker2D" parent="."]
position = Vector2(110,80)
[node name="PlayerStart" type="Marker2D" parent="."]
position = Vector2(640,560)
[node name="Lamp" type="Marker2D" parent="."]
position = Vector2(490,365)
[node name="Spawn0" type="Marker2D" parent="."]
position = Vector2(204,220)
[node name="Spawn1" type="Marker2D" parent="."]
position = Vector2(1076,220)
[node name="Spawn2" type="Marker2D" parent="."]
position = Vector2(210,465)
[node name="Spawn3" type="Marker2D" parent="."]
position = Vector2(1070,465)
[node name="Door0" type="Marker2D" parent="."]
position = Vector2(392,105)
[node name="Door1" type="Marker2D" parent="."]
position = Vector2(640,105)
[node name="Door2" type="Marker2D" parent="."]
position = Vector2(888,105)
[node name="Block0" type="Marker2D" parent="."]
position = Vector2(460,258)
[node name="Block1" type="Marker2D" parent="."]
position = Vector2(820,430)
~~~

## scenes/rooms/old_town/market.tscn

~~~
[gd_scene format=3]
[node name="Layout" type="Node2D"]
[node name="Edge" type="Marker2D" parent="."]
position = Vector2(54,80)
[node name="PlayerStart" type="Marker2D" parent="."]
position = Vector2(640,560)
[node name="Lamp" type="Marker2D" parent="."]
position = Vector2(790,365)
[node name="Spawn0" type="Marker2D" parent="."]
position = Vector2(148,220)
[node name="Spawn1" type="Marker2D" parent="."]
position = Vector2(1132,220)
[node name="Spawn2" type="Marker2D" parent="."]
position = Vector2(154,465)
[node name="Spawn3" type="Marker2D" parent="."]
position = Vector2(1126,465)
[node name="Door0" type="Marker2D" parent="."]
position = Vector2(392,105)
[node name="Door1" type="Marker2D" parent="."]
position = Vector2(640,105)
[node name="Door2" type="Marker2D" parent="."]
position = Vector2(888,105)
[node name="Block0" type="Marker2D" parent="."]
position = Vector2(440,270)
[node name="Block1" type="Marker2D" parent="."]
position = Vector2(840,270)
[node name="Block2" type="Marker2D" parent="."]
position = Vector2(440,465)
[node name="Block3" type="Marker2D" parent="."]
position = Vector2(840,465)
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

func receive(base: int, impulse: Vector2, slam := false) -> void:
	var hero := collision_layer == 2
	var amount := roundi(base * (1.0 + 0.15 * status.count(&"mark")))
	if not health.hurt(amount, 0.6 if hero else 0.0):
		return
	flash = 0.09
	EventBus.impact.emit(global_position, amount, slam or impulse.length() > 400, hero)
	if slam:
		EventBus.wall_slam.emit(global_position)
	if health.elite and health.armor > 0:
		push = impulse * 0.2
		return
	push = impulse
	if not hero and health.current > 0:
		stagger(0.25 if slam else 0.14)

func stagger(_duration: float) -> void:
	pass

func travel(motion: Vector2, delta: float) -> void:
	flash = maxf(0, flash - delta)
	velocity = motion + push
	move_and_slide()
	# Nur die senkrechte Komponente des Rückstoßes zählt.
	if collision_layer == 4 and push.length() > 220:
		for i: int in get_slide_collision_count():
			var hit := get_slide_collision(i)
			if hit.get_collider() is StaticBody2D and -push.dot(hit.get_normal()) > 220:
				push = Vector2.ZERO
				receive(15, Vector2.ZERO, true)
				break
	push = push.move_toward(Vector2.ZERO, 1650 * delta)
~~~

## scripts/combat/silver_bolt.gd

~~~
class_name SilverBolt
extends Node2D

enum State { FLYING, EMBEDDED, GROUND }
var state := State.FLYING
var shooter: Hunter
var target: Fighter
var direction: Vector2
var remaining := 1.1
var refundable: bool

func launch(actor: Hunter, spent: bool) -> void:
	shooter = actor
	refundable = spent
	global_position = actor.global_position
	direction = actor.facing
	rotation = direction.angle()
	z_index = 3

func drop() -> void:
	state = State.GROUND
	remaining = 0.18
	queue_redraw()

func _physics_process(delta: float) -> void:
	remaining -= delta
	match state:
		State.FLYING:
			# Segmentprüfung verhindert das Überspringen dünner Ziele.
			var end := global_position + direction * 650 * delta
			var query := PhysicsRayQueryParameters2D.create(global_position, end, 17)
			query.collide_with_areas = true
			query.hit_from_inside = true
			var hit := get_world_2d().direct_space_state.intersect_ray(query)
			if hit.is_empty():
				global_position = end
				if remaining <= 0:
					drop()
			elif hit.collider is HurtboxComponent:
				target = hit.collider.get_parent() as Fighter
				global_position = target.global_position
				target.receive(shooter.stats.roll(25), direction * 90)
				target.status.add(&"mark", get_instance_id(), 5)
				state = State.EMBEDDED
			else:
				global_position = hit.position + hit.normal * 10
				drop()
		State.EMBEDDED:
			if is_instance_valid(target) and target.status.active(&"mark", get_instance_id()):
				global_position = target.global_position - direction * 12 - Vector2(0,20)
			else:
				global_position += Vector2(0,20)
				drop()
		State.GROUND:
			if remaining <= 0 and global_position.distance_to(shooter.global_position) < 42:
				if refundable:
					shooter.ammo = mini(3, shooter.ammo + 1)
				queue_free()

func _draw() -> void:
	if state == State.GROUND:
		draw_circle(Vector2.ZERO, 16, Color("fada82"), false, 2)
	draw_colored_polygon(PackedVector2Array([Vector2(-12,-5),Vector2(14,0),Vector2(-12,5)]), Color("fff3bb"))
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
var invincible := false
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
	if invincible or immune > 0 or current <= 0:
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
var paths: AStarGrid2D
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
				motion = pursuit() * stats.speed
		State.TELEGRAPH:
			if timer <= 0:
				cancel_preview()
				HitboxComponent.create(self, facing, data.reach, 105, data.damage, 190)
				state = State.ATTACK
				timer = 0.54
	travel(motion, dt)
	if is_instance_valid(preview):
		preview.global_position = global_position

func pursuit() -> Vector2:
	# Freie Sicht erlaubt direkte Verfolgung ohne Rasterbewegung.
	if paths == null:
		return facing
	var blocked := false
	for offset: int in [-15,0,15]:
		var shift := facing.orthogonal() * offset
		var ray := PhysicsRayQueryParameters2D.create(global_position + shift, target.global_position + shift, 1)
		if not get_world_2d().direct_space_state.intersect_ray(ray).is_empty():
			blocked = true
			break
	if not blocked:
		return facing
	var start := Vector2i((global_position / paths.cell_size).round())
	var goal := Vector2i((target.global_position / paths.cell_size).round())
	if paths.is_point_solid(start):
		for neighbor: Vector2i in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			if not paths.is_point_solid(start + neighbor):
				start += neighbor
				break
	var route := paths.get_point_path(start, goal, true)
	for point: Vector2 in route:
		if global_position.distance_to(point) > 12:
			return global_position.direction_to(point)
	return facing
~~~

## scripts/main/main.gd

~~~
extends Node

const HUD := preload("res://ui/hud.gd")
const DEBUG := preload("res://ui/debug.gd")
var hud: CanvasLayer
var menu: CanvasLayer
var chart: CanvasLayer
var stop := 0.0
var shake := 0.0
var hitstop_enabled := true
var shake_enabled := true

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	$Room.process_mode = Node.PROCESS_MODE_PAUSABLE
	hud = HUD.new()
	add_child(hud)
	hud.setup($Room.hero)
	menu = DEBUG.new()
	add_child(menu)
	menu.setup(self, $Room)
	if $Room is OldTown:
		chart = CanvasLayer.new()
		chart.layer = 3
		add_child(chart)
		chart.add_child(preload("res://ui/map.gd").new())
		chart.hide()
		$Room.completed.connect(end_town)
		hud.town = $Room
	EventBus.finished.connect(end_duel)
	EventBus.impact.connect(impact)
	project_world(Vector2.ZERO)

func project_world(offset: Vector2) -> void:
	# Nur die Welt wird projiziert. Menüs bleiben pixelgenau.
	get_viewport().canvas_transform = Transform2D(Vector2.RIGHT, Vector2(0,0.78), Vector2(0,80) + offset)

func impact(_at: Vector2, _amount: int, heavy: bool, _friendly: bool) -> void:
	if hitstop_enabled:
		stop = maxf(stop, 0.065 if heavy else 0.035)
		sync_pause.call_deferred()
	if shake_enabled:
		shake = maxf(shake, 7 if heavy else 3)

func sync_pause() -> void:
	get_tree().paused = stop > 0 or (chart != null and chart.visible) or menu.visible or $Result.visible

func _process(delta: float) -> void:
	if stop > 0:
		stop = maxf(0, stop - delta)
		if stop == 0:
			sync_pause()
	if shake > 0:
		shake = maxf(0, shake - 45 * delta)
		project_world(Vector2.from_angle(RNG.cosmetic.randf() * TAU) * shake)

func end_town() -> void:
	$Result/Caption.text = "03:00   ·   Das Domtor ist frei.\n%d Stationen   /   %d Gold   /   Seed %d\n\nEnter oder A   ·   Neue Nacht" % [RunManager.rows.size(),RunManager.gold,RunManager.run_seed]
	end_duel()

func end_duel() -> void:
	$Result.show()
	menu.hide()
	sync_pause.call_deferred()

func _input(event: InputEvent) -> void:
	if chart and event.is_action_pressed("toggle_map") and not menu.visible and not $Result.visible:
		chart.visible = not chart.visible
		chart.get_child(0).queue_redraw()
		sync_pause()
		get_viewport().set_input_as_handled()
		return
	if chart and chart.visible:
		return
	if OS.is_debug_build() and event.is_action_pressed("debug_toggle") and not $Result.visible:
		menu.visible = not menu.visible
		sync_pause()
		get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_restart") or ($Result.visible and (event.is_action_pressed("ui_accept") or event.is_action_pressed("interact"))):
		get_tree().paused = false
		get_tree().reload_current_scene()

func _exit_tree() -> void:
	get_tree().paused = false
	get_viewport().canvas_transform = Transform2D.IDENTITY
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

var infinite := false
var charges := 2
var remaining := 0.0
var window := 0.0
var refill := 0.0
var direction := Vector2.ZERO

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	if infinite:
		charges = 2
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
		return (stick / actor.get_canvas_transform().get_scale()).normalized()
	return movement.normalized() if movement.length() else actor.facing
~~~

## scripts/player/player.gd

~~~
class_name Hunter
extends Fighter

@onready var controls: PlayerInput = $Controls
@onready var dash: DashController = $Dash
@onready var attack: AttackController = $Attack


var ammo := 3
var infinite_cast := false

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
	if Input.is_action_just_pressed("cast") and (ammo > 0 or infinite_cast):
		if not infinite_cast:
			ammo -= 1
		var bolt := SilverBolt.new()
		get_parent().add_child(bolt)
		bolt.launch(self, not infinite_cast)
~~~

## scripts/rooms/arena.gd

~~~
extends Node2D

const PLAYER := preload("res://scenes/player/player.tscn")
const ENEMY := preload("res://scenes/enemies/revenant.tscn")
var paths := AStarGrid2D.new()
var hero: Hunter
var foe: Revenant

func build_walls(container: Node2D, bounds: Array[Rect2]) -> void:
	paths = AStarGrid2D.new()
	paths.region = Rect2i(0,0,80,45)
	paths.cell_size = Vector2(16,16)
	paths.diagonal_mode = AStarGrid2D.DIAGONAL_MODE_ONLY_IF_NO_OBSTACLES
	paths.update()
	for rect: Rect2 in bounds:
		for cell: Vector2i in grid_cells(rect.grow(16)):
			paths.set_point_solid(cell)
		var wall := StaticBody2D.new()
		wall.position = rect.get_center()
		var collider := CollisionShape2D.new()
		var shape := RectangleShape2D.new()
		shape.size = rect.size
		collider.shape = shape
		wall.add_child(collider)
		container.add_child(wall)
		var art := Polygon2D.new()
		var half := rect.size/2
		art.polygon = PackedVector2Array([-half,Vector2(half.x,-half.y),half,Vector2(-half.x,half.y)])
		art.color = Color("30354a")
		wall.add_child(art)
		if rect.size.x > 100 and rect.size.y < 60:
			var top := art.duplicate() as Polygon2D
			top.position.y = -22
			top.color = Color("66617a")
			wall.add_child(top)
			art.color = Color("403b50")

func grid_cells(bounds: Rect2) -> Array[Vector2i]:
	var cells: Array[Vector2i] = []
	for x: int in range(80):
		for y: int in range(45):
			if bounds.has_point(Vector2(x,y) * 16):
				cells.append(Vector2i(x,y))
	return cells

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("191d2b"))
	for i: int in range(-12, 24):
		for slope: int in [-1,1]:
			draw_line(Vector2(i*96,0), Vector2(i*96+slope*960,720), Color("282b3c"))
	for r: int in [100,109]:
		draw_circle(Vector2(640,365), r, Color("55483d"), false, 2)
~~~

## scripts/rooms/door.gd

~~~
class_name TownDoor
extends Node2D

var target: MapGenerator.Stop
var unlocked := false
var near := false

func _draw() -> void:
	var tint := Color("71e4c8") if unlocked else Color("b59570")
	draw_rect(Rect2(-49,-24,98,57), Color("101321"))
	draw_rect(Rect2(-49,-24,98,57), tint, false, 3)
	draw_line(Vector2(0,-24),Vector2(0,32),tint,2)
	draw_circle(Vector2(0,7),6,tint)
	draw_rect(Rect2(-115,-80,230,54), Color("0d1120"))
	var font := ThemeDB.fallback_font
	draw_string(font, Vector2(-115,-59),target.title(),HORIZONTAL_ALIGNMENT_CENTER,230,18,Color.WHITE)
	draw_string(font, Vector2(-115,-34),target.prize(),HORIZONTAL_ALIGNMENT_CENTER,230,21,tint)
	if near and unlocked:
		draw_string(font,Vector2(-95,65),"E / A   •   Betreten",HORIZONTAL_ALIGNMENT_CENTER,190,20,tint)
~~~

## scripts/rooms/old_town.gd

~~~
class_name OldTown
extends "res://scripts/rooms/arena.gd"

signal completed
const LAYOUTS := [
	preload("res://scenes/rooms/old_town/alley.tscn"),
	preload("res://scenes/rooms/old_town/court.tscn"),
	preload("res://scenes/rooms/old_town/market.tscn")
]
var layout: Node2D
var doors: Array[TownDoor] = []
var enemies: Array[Revenant] = []
var warnings: Array[Line2D] = []
var wave := 0
var delay := 0.0
var lamp: GasLamp

func _ready() -> void:
	RunManager.begin()
	hero = PLAYER.instantiate()
	$Entities.add_child(hero)
	enter()

func enter() -> void:
	if layout:
		layout.free()
		for child: Node in $Entities.get_children():
			if child != hero:
				child.free()
	doors.clear()
	enemies.clear()
	layout = LAYOUTS[RunManager.current.layout].instantiate()
	add_child(layout)
	move_child(layout,0)
	var edge: float = layout.get_node("Edge").position.x
	var bounds: Array[Rect2] = [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,edge,570),Rect2(1280-edge,80,edge,570)]
	for marker: Node in layout.get_children():
		if marker.name.begins_with("Block"):
			bounds.append(Rect2(marker.position - Vector2(68,28),Vector2(136,56)))
	build_walls(layout,bounds)
	hero.position = layout.get_node("PlayerStart").position
	hero.push = Vector2.ZERO
	hero.ammo = 3
	hero.dash.remaining = 0
	hero.dash.window = 0
	hero.attack.windup = 0
	hero.attack.buffer = 0
	hero.attack.combo = 0
	var exits := RunManager.current.exits
	for i: int in exits.size():
		var door := TownDoor.new()
		door.target = exits[i]
		var slot := i if exits.size() == 3 else (1 if exits.size() == 1 else i*2)
		door.position = layout.get_node("Door%d" % slot).position
		layout.add_child(door)
		doors.append(door)
	lamp = GasLamp.new()
	lamp.position = layout.get_node("Lamp").position
	layout.add_child(lamp)
	wave = 0
	announce(0.8)

func announce(seconds: float) -> void:
	delay = seconds
	for slot: int in RunManager.current.waves[wave]:
		var ring := Line2D.new()
		ring.position = layout.get_node("Spawn%d" % slot).position
		ring.default_color = Color("ef8169")
		ring.width = 3
		ring.closed = true
		for i: int in 24:
			ring.add_point(Vector2.from_angle(i * TAU / 24) * 25)
		layout.add_child(ring)
		warnings.append(ring)

func clear_warnings() -> void:
	for ring: Line2D in warnings:
		ring.queue_free()
	warnings.clear()

func spawn_wave() -> void:
	clear_warnings()
	var slots := RunManager.current.waves[wave]
	wave += 1
	for slot: int in slots:
		var enemy := ENEMY.instantiate() as Revenant
		enemy.position = layout.get_node("Spawn%d" % slot).position
		enemy.target = hero
		enemy.paths = paths
		$Entities.add_child(enemy)
		enemies.append(enemy)
		enemy.health.died.connect(on_kill.bind(enemy))
	foe = enemies.front()

func on_kill(enemy: Revenant) -> void:
	enemies.erase(enemy)
	if not enemies.is_empty():
		foe = enemies.front()
		return
	foe = null
	if wave < RunManager.current.waves.size():
		announce(1.15)
	else:
		finish_room()

func finish_room() -> void:
	if RunManager.cleared or hero.health.current <= 0:
		return
	clear_warnings()
	RunManager.claim(hero)
	delay = 0
	lamp.hide()
	for door: TownDoor in doors:
		door.unlocked = true
		door.queue_redraw()
	if doors.is_empty():
		completed.emit()

func skip() -> void:
	if RunManager.cleared:
		return
	for enemy: Revenant in enemies:
		enemy.cancel_preview()
		enemy.queue_free()
	enemies.clear()
	foe = null
	finish_room()

func _physics_process(dt: float) -> void:
	if hero.health.current <= 0:
		return
	if RunManager.cleared:
		for door: TownDoor in doors:
			door.near = hero.position.distance_to(door.position) < 88
			door.queue_redraw()
			if door.near and Input.is_action_just_pressed("interact") and RunManager.advance(door.target):
				enter()
				return
	elif delay > 0:
		delay -= dt
		for ring: Line2D in warnings:
			ring.scale = Vector2.ONE * (0.8 + delay * 0.6)
		if delay <= 0:
			spawn_wave()
	else:
		lamp.tick(dt,hero)
~~~

## scripts/rooms/test_room.gd

~~~
extends "res://scripts/rooms/arena.gd"

func _ready() -> void:
	RNG.reset()
	build_walls(self, [Rect2(0,0,1280,80),Rect2(0,650,1280,70),Rect2(0,80,54,570),Rect2(1226,80,54,570),Rect2(564,175,152,56),Rect2(564,499,152,56)])
	hero = PLAYER.instantiate()
	hero.position = $PlayerStart.position
	$Entities.add_child(hero)
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)

func respawn() -> void:
	await get_tree().create_timer(1.4, false).timeout
	if not is_inside_tree() or hero.health.current <= 0:
		return
	foe = ENEMY.instantiate()
	foe.position = $EnemyStart.position if hero.position.x < 640 else $PlayerStart.position
	foe.target = hero
	foe.paths = paths
	$Entities.add_child(foe)
	foe.health.died.connect(respawn)
~~~

## scripts/run/map_generator.gd

~~~
class_name MapGenerator
extends RefCounted

const NAMES := ["Krämergasse", "Laternenhof", "Dommarkt"]
const REWARDS := ["+40 Gold", "+15 Max-LP", "+10 % Schaden"]

class Stop:
	var depth: int
	var lane: int
	var layout: int
	var reward: int
	var waves: Array[PackedInt32Array] = []
	var exits: Array[Stop] = []
	var visited := false

	func title() -> String:
		return "Domtor" if exits.is_empty() else NAMES[layout]

	func prize() -> String:
		return REWARDS[reward]

static func generate() -> Array[Array]:
	var rows: Array[Array] = []
	var length := RNG.map.randi_range(8,12)
	for depth: int in range(length + 1):
		var row: Array[Stop] = []
		var width := RNG.map.randi_range(2,3)
		if depth == 0 or depth == length:
			width = 1
		var first := RNG.rewards.randi_range(0,2)
		var offset := RNG.map.randi_range(0,2)
		for lane: int in width:
			var node := Stop.new()
			node.depth = depth
			node.lane = lane
			node.layout = (offset + lane) % 3
			if depth == 0:
				node.layout = 0
			elif depth >= length - 1:
				node.layout = 2 if depth == length else 1 + lane % 2
			node.reward = (first + lane) % 3
			for wave: int in (3 if depth == length else 2):
				var slots := PackedInt32Array([0,1,2,3])
				var group := PackedInt32Array()
				var count := mini(4, 1 + wave + floori(depth / 4.0))
				for i: int in count:
					var pick := RNG.encounters.randi_range(0, slots.size()-1)
					group.append(slots[pick])
					slots.remove_at(pick)
				node.waves.append(group)
			row.append(node)
		if depth > 0:
			var previous: Array = rows.back()
			# Überlappende Intervalle verbinden alle Spuren ohne Sackgassen.
			for parent: Stop in previous:
				for child: Stop in row:
					if parent.lane * width <= (child.lane+1) * previous.size() and child.lane * previous.size() <= (parent.lane+1) * width:
						parent.exits.append(child)
		rows.append(row)
	return rows
~~~

## scripts/traps/gas_lamp.gd

~~~
class_name GasLamp
extends Node2D

var timer := 5.0
var interval := 5.0

func tick(dt: float, hero: Hunter) -> void:
	timer -= dt
	if timer <= 0:
		if position.distance_to(hero.position) <= 84:
			hero.receive(10,position.direction_to(hero.position)*160)
		interval = maxf(2.5,interval-0.45)
		timer = interval
	queue_redraw()

func _draw() -> void:
	if timer < 1.2:
		draw_circle(Vector2.ZERO,84,Color("d9464266"))
		draw_circle(Vector2.ZERO,84,Color("ff8264"),false,3)
		draw_circle(Vector2.ZERO,84*(1-timer/1.2),Color("ffbe6e"),false,2)
	draw_line(Vector2.ZERO,Vector2(0,-38),Color("987555"),5)
	draw_circle(Vector2(0,-38),18,Color("ffb64c30"))
	draw_circle(Vector2(0,-38),8,Color("ffd285"))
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
	draw_circle(Vector2.ZERO, 21, Color("00000080"))
	draw_colored_polygon(PackedVector2Array([Vector2(-19,0),Vector2(-10,-39),Vector2(10,-39),Vector2(19,0)]), color.darkened(0.35))
	draw_line(Vector2(0,-35), Vector2(-4,-6), color, 5)
	draw_circle(Vector2(0,-44), 12, color)
	if hero:
		draw_line(Vector2(-17,-50),Vector2(17,-50),Color("111826"),6)
		draw_rect(Rect2(-10,-66,20,16),Color("111826"))
	else:
		draw_line(Vector2(-6,-45), Vector2(6,-45), Color("ffddb0"), 3)
	var front := actor.facing
	var side := front.orthogonal()
	draw_colored_polygon(PackedVector2Array([front*27, front*8+side*7, front*8-side*7]), Color("fff3db"))
	if hero:
		draw_line(side*18, side*20+front*33, Color("eee3cb"), 4)
		if hero.attack.windup > 0:
			draw_circle(Vector2.ZERO, 154, Color("7ef6d4"), false, 2)
		if hero.dash.remaining > 0:
			draw_line(Vector2.ZERO, -hero.dash.direction * 55, Color("59eacd70"), 18)
	for i: int in actor.status.count(&"mark"):
		draw_circle(Vector2(-10+i*10,-63),4,Color("ffe7a2"))
	var hp := actor.health
	bar(-78, float(hp.current)/hp.maximum, color)
	if hp.max_armor > 0:
		bar(-85, float(hp.armor)/hp.max_armor, Color("ffce68"))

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
	# Der Combo-Test misst reine Simulationsschritte.
	main.hitstop_enabled = false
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

## tests/combat/feedback.gd

~~~
extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	var main := preload("res://scenes/main/main.tscn").instantiate()
	add_child(main)
	var room: Node = main.get_node("Room")
	var hero: Hunter = room.hero
	var foe: Revenant = room.foe
	hero.stats.crit = 0
	foe.position = hero.position + Vector2(125,0)
	foe.health.setup(200)
	await frames(3)
	Input.action_press("cast")
	await frames(2)
	Input.action_release("cast")
	await frames(16)
	assert(hero.ammo == 2 and foe.status.count(&"mark") == 1)
	assert(foe.health.current == 175)
	foe.receive(20,Vector2.ZERO)
	assert(foe.health.current == 152 and main.stop > 0 and main.shake > 0)
	await frames(1)
	assert(get_tree().paused)
	await frames(16)
	assert(not get_tree().paused and main.shake == 0)
	foe.stagger(8)
	await frames(310)
	assert(foe.status.count(&"mark") == 0)
	hero.position = foe.position
	await frames(20)
	assert(hero.ammo == 3)
	hero.position = Vector2(1040,365)
	foe.position = Vector2(1150,365)
	foe.health.setup(100)
	Input.action_press("special")
	await frames(2)
	Input.action_release("special")
	await frames(48)
	assert(foe.health.current == 45)
	var event := InputEventKey.new()
	event.physical_keycode = KEY_F1
	event.pressed = true
	main._input(event)
	assert(main.menu.visible and get_tree().paused)
	main._input(event)
	assert(not main.menu.visible and not get_tree().paused)
	hero.position = Vector2(160,365)
	hero.facing = Vector2.LEFT
	Input.action_press("cast")
	await frames(2)
	Input.action_release("cast")
	await frames(30)
	assert(hero.ammo == 2)
	hero.position = Vector2(75,365)
	await frames(5)
	assert(hero.ammo == 3)
	hero.position = Vector2(460,205)
	foe.position = Vector2(820,205)
	foe.stagger(0.1)
	await frames(385)
	assert(foe.position.distance_to(hero.position) < 100)
	print("PASS: navigation bolt mark timeout pickup wall slam hitstop shake F1")
	get_tree().quit()
~~~

## tests/combat/feedback.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/combat/feedback.gd" id="1"]
[node name="Test" type="Node"]
script = ExtResource("1")
~~~

## tests/generation/old_town.gd

~~~
extends Node

func signature(value: int) -> String:
	RNG.reset(value)
	var rows := MapGenerator.generate()
	assert(rows.size() >= 9 and rows.size() <= 13)
	var result := ""
	for row: Array in rows:
		for node: MapGenerator.Stop in row:
			assert(node.exits.size() <= 3)
			assert(node.exits.is_empty() == (node.depth == rows.size()-1))
			if node.depth > 0:
				var reachable := false
				for parent: MapGenerator.Stop in rows[node.depth-1]:
					if node in parent.exits:
						reachable = true
				assert(reachable)
			result += str(node.layout,node.reward,node.waves)
			for next: MapGenerator.Stop in node.exits:
				assert(next.depth == node.depth+1)
				result += str(next.lane)
	return result

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	for i: int in 100:
		assert(signature(i) == signature(i))
	assert(signature(5) != signature(6))
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room := main.get_node("Room") as OldTown
	var hero := room.hero
	hero.health.invincible = true
	await frames(3)
	var key := InputEventKey.new()
	key.physical_keycode = KEY_TAB
	key.pressed = true
	main._input(key)
	assert(main.chart.visible and get_tree().paused)
	await frames(2)
	main._input(key)
	assert(not get_tree().paused)
	var gold := 0
	var hp := 100
	var power := 1.0
	for depth: int in RunManager.rows.size():
		var node := RunManager.current
		assert(node.depth == depth and room.hero == hero and hero.ammo == 3)
		assert(not RunManager.cleared and not room.warnings.is_empty())
		for index: int in node.waves.size():
			await frames(76)
			assert(room.warnings.is_empty())
			assert(room.wave == index+1 and room.enemies.size() == node.waves[index].size())
			for door: TownDoor in room.doors:
				assert(not door.unlocked and not RunManager.advance(door.target))
			for enemy: Revenant in room.enemies.duplicate():
				enemy.receive(9999,Vector2.ZERO)
			await frames(9)
		assert(RunManager.cleared)
		RunManager.claim(hero)
		match node.reward:
			0: gold += 40
			1: hp += 15
			2: power += 0.1
		assert(RunManager.gold == gold and hero.health.maximum == hp and is_equal_approx(hero.stats.power,power))
		if room.doors.is_empty():
			assert(main.get_node("Result").visible)
			break
		var choice := room.doors[depth % room.doors.size()]
		assert(choice.unlocked)
		var dest := choice.target
		hero.position = choice.position
		hero.ammo = 1
		Input.action_press("interact")
		await frames(2)
		Input.action_release("interact")
		assert(RunManager.current == dest)
	print("PASS: 100 seeds, map, locked doors, waves, single rewards, transitions, victory, rooms=",RunManager.rows.size())
	get_tree().quit()
~~~

## tests/generation/old_town.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/generation/old_town.gd" id="1"]
[node name="OldTownTest" type="Node"]
script = ExtResource("1")
~~~

## ui/debug.gd

~~~
extends CanvasLayer

var list := VBoxContainer.new()

func setup(main: Node, room: Node) -> void:
	hide()
	layer = 4
	var panel := PanelContainer.new()
	panel.position = Vector2(440,40)
	panel.custom_minimum_size.x = 400
	add_child(panel)
	panel.add_child(list)
	var title := Label.new()
	title.text = "   ÜBUNGSHOF     /     Seed %d" % RNG.RUN_SEED
	list.add_child(title)
	if room is OldTown:
		title.text = "   ALTSTADT     /     Seed %d" % RunManager.run_seed
		var field := LineEdit.new()
		field.text = str(RunManager.run_seed)
		field.max_length = 10
		field.placeholder_text = "Seed 0 bis 4294967295"
		list.add_child(field)
		button("Mit diesem Seed neu starten", func() -> void:
			if field.text.is_valid_int() and field.text.to_int() >= 0 and field.text.to_int() <= 4294967295:
				RunManager.pending_seed = field.text.to_int()
				get_tree().paused = false
				get_tree().reload_current_scene()
			else:
				field.clear())
		button("Raum abschließen", room.skip)
	var hero: Hunter = room.hero
	toggle("Unverwundbar", hero.health, &"invincible")
	toggle("Unendlich Dash", hero.dash, &"infinite")
	toggle("Unendlich Silberkeile", hero, &"infinite_cast")
	toggle("Hitstop", main, &"hitstop_enabled")
	toggle("Kamerawackeln", main, &"shake_enabled")
	button("Vollständig heilen", func() -> void: hero.health.current = hero.health.maximum)
	button("Gegner mit 50 Rüstung ausstatten", func() -> void:
		if is_instance_valid(room.foe):
			room.foe.health.setup(45,50,true))
	if not room is OldTown:
		button("Wandaufprall vorbereiten · RMT", func() -> void:
			if is_instance_valid(room.foe):
				hero.position = Vector2(1040,365)
				hero.push = Vector2.ZERO
				room.foe.position = Vector2(1150,365)
				room.foe.health.setup(100)
				room.foe.push = Vector2.ZERO
				room.foe.stagger(2.0))
	button("Gegner besiegen", func() -> void:
		if is_instance_valid(room.foe):
			room.foe.receive(9999,Vector2.ZERO))
	button("Weiter    F1", func() -> void:
		hide()
		main.sync_pause())

func toggle(title: String, obj: Object, key: StringName) -> void:
	var box := CheckButton.new()
	box.text = title
	box.button_pressed = obj.get(key)
	box.toggled.connect(func(active: bool) -> void: obj.set(key,active))
	list.add_child(box)

func button(title: String, action: Callable) -> void:
	var item := Button.new()
	item.text = title
	item.pressed.connect(action)
	list.add_child(item)
~~~

## ui/hud.gd

~~~
extends CanvasLayer

var town: OldTown
var progress := Label.new()
var place := Label.new()
var guide := Label.new()
var player: Hunter
var hp := ProgressBar.new()
var life := Label.new()
var dash := Label.new()
var ammo := Label.new()
var notice := Label.new()
var duration := 0.0

func label(item: Label, x: int, y: int, title: String, tint := "efdbad") -> void:
	item.position = Vector2(x,y)
	item.text = title
	item.add_theme_color_override("font_color",Color(tint))
	item.add_theme_font_size_override("font_size",18)
	add_child(item)

func setup(actor: Hunter) -> void:
	player = actor
	label(life,54,24,"")
	hp.position = Vector2(54,58)
	hp.size = Vector2(280,13)
	hp.show_percentage = false
	var fill := StyleBoxFlat.new()
	fill.bg_color = Color("4cdbc3")
	hp.add_theme_stylebox_override("fill",fill)
	add_child(hp)
	label(dash,395,38,"","65e8d1")
	label(ammo,640,38,"")
	label(place,930,38,"FALKENBRÜCK   /   02:00")
	label(progress,54,601,"","86eadb")
	label(guide,54,654,"LMT   Säbel       RMT   Rundumschlag       Q   Silberkeil       Leertaste   Dash       F5   Neustart")
	if OS.is_debug_build():
		label(Label.new(),1100,654,"F1   Debug")
	label(notice,490,70,"","ffac77")
	EventBus.impact.connect(show_hit)
	EventBus.wall_slam.connect(show_slam)

func show_hit(_at: Vector2, amount: int, _heavy: bool, friendly: bool) -> void:
	notice.text = ("Elias" if friendly else "Wiedergänger") + "   −%d" % amount
	duration = 0.7

func show_slam(_at: Vector2) -> void:
	notice.text = "Wandaufprall   ·   " + notice.text

func _process(delta: float) -> void:
	duration -= delta
	notice.visible = duration > 0
	hp.max_value = player.health.maximum
	hp.value = player.health.current
	life.text = "ELIAS DORN     %d / %d" % [player.health.current,player.health.maximum]
	dash.text = "DASH    " + ("∞" if player.dash.infinite else "%d / 2" % player.dash.charges)
	ammo.text = "SILBERKEILE    " + ("∞" if player.infinite_cast else "%d / 3" % player.ammo)

	if town:
		var node := RunManager.current
		place.text = "ALTSTADT   %02d/%02d   ·   %d Gold" % [node.depth+1, RunManager.rows.size(), RunManager.gold]
		guide.text = "Tab  Karte      E  Tür      Q  Silberkeil      Leertaste  Dash      LMT / RMT  Säbel      F5  Neue Nacht"
		if RunManager.cleared:
			progress.text = "%s     /     %s erhalten     ·     Wähle eine Tür im Norden" % [node.title(), node.prize()]
		else:
			progress.text = "%s     /     Welle %d von %d     ·     %d Gegner     /     Lohn  %s" % [node.title(),mini(town.wave + (1 if town.delay > 0 else 0),node.waves.size()),node.waves.size(),town.enemies.size(),node.prize()]
		progress.text += "     /     Schaden +%d %%" % roundi((player.stats.power-1)*100)
~~~

## ui/map.gd

~~~
extends Node2D

const GOLD := Color("f6ce88")
const MINT := Color("6ee5cb")

func center(node: MapGenerator.Stop) -> Vector2:
	var count: int = RunManager.rows[node.depth].size()
	return Vector2(108 + 1064.0*node.depth/(RunManager.rows.size()-1),360 + (node.lane-(count-1)*0.5)*155)

func caption(at: Vector2, value: String, tint: Color, size: int) -> void:
	draw_string(ThemeDB.fallback_font,at-Vector2(70,0),value,HORIZONTAL_ALIGNMENT_CENTER,140,size,tint)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0c101cf9"))
	var font := ThemeDB.fallback_font
	draw_string(font,Vector2(65,68),"FALKENBRÜCK    /    Altstadt",HORIZONTAL_ALIGNMENT_LEFT,-1,28,GOLD)
	draw_string(font,Vector2(935,68),"Seed  %d" % RunManager.run_seed,HORIZONTAL_ALIGNMENT_LEFT,-1,18,GOLD)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			for child: MapGenerator.Stop in node.exits:
				var active := node.visited and child.visited
				draw_line(center(node),center(child),MINT if active else (GOLD if node == RunManager.current else Color("444759")),3,true)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			var p := center(node)
			var tint := MINT if node.visited else (GOLD if node in RunManager.current.exits else Color("abb0c0"))
			draw_circle(p,21,Color("141927"))
			draw_circle(p,21,tint,false,2,true)
			if node == RunManager.current:
				draw_circle(p,27,MINT,false,2,true)
			caption(p+Vector2(0,6),str(node.depth+1),tint,16)
			draw_rect(Rect2(p+Vector2(-42,29),Vector2(84,39)),Color("111624"))
			caption(p+Vector2(0,44),node.title(),tint,12)
			caption(p+Vector2(0,62),node.prize(),tint,12)
	draw_string(font,Vector2(65,656),"Doppelring   Standort       /       Türkis   Dein Weg       /       Gold   Nächste Türen                         Tab   Zurück",HORIZONTAL_ALIGNMENT_LEFT,-1,18,MINT)
~~~
