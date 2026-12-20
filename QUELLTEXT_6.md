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
run/main_scene="res://scenes/hub/clock_tower.tscn"
config/features=PackedStringArray("4.8", "GL Compatibility")

[autoload]

EventBus="*res://autoload/event_bus.gd"
RNG="*res://autoload/rng.gd"
SaveManager="*res://autoload/save_manager.gd"
GameState="*res://autoload/game_state.gd"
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

## autoload/game_state.gd

~~~
extends Node

var talents: Dictionary[String,MetaOption] = {}
var modifiers: Dictionary[String,MetaOption] = {}
var ranks: Dictionary[String,int] = {}
var bells: Array[String] = []
var weapon := "sabre"
var memories := 0
var runs := 0
var wins := 0
var best := 0
var loaded := false

func _ready() -> void:
	for folder: String in ["talents","modifiers"]:
		var base := "res://data/"+folder+"/"
		var files := ResourceLoader.list_directory(base)
		files.sort()
		for file: String in files:
			if file.ends_with(".tres"):
				var option := load(base+file) as MetaOption
				if option.points:
					modifiers[file.get_basename()] = option
				else:
					talents[file.get_basename()] = option

func load_profile() -> void:
	var data := SaveManager.load_meta()
	memories = int(data.get("memories",0))
	runs = int(data.get("runs",0))
	wins = int(data.get("wins",0))
	best = int(data.get("best",0))
	weapon = data.get("weapon","sabre")
	ranks.clear()
	bells.clear()
	var saved: Dictionary = data.get("talents",{})
	for key: String in talents:
		if typeof(saved.get(key)) in [TYPE_INT,TYPE_FLOAT]:
			ranks[key] = clampi(int(saved[key]),0,talents[key].limit)
	for id: Variant in data.get("bells",[]):
		if id is String and can_ring(id) and id not in bells:
			bells.append(id)
	loaded = true

func persist() -> void:
	if loaded:
		SaveManager.save({"version":1,"memories":memories,"runs":runs,"wins":wins,
			"best":best,"weapon":weapon,"talents":ranks,"bells":bells})

func level(key: String) -> int:
	return ranks.get(key,0)

func price(key: String) -> int:
	return talents[key].cost*(level(key)+1)

func buy(key: String) -> void:
	if level(key) >= talents[key].limit or memories < price(key):
		return
	memories -= price(key)
	ranks[key] = level(key)+1
	persist()

func refund_value() -> int:
	var total := 0
	for key: String in ranks:
		for i: int in ranks[key]:
			total += talents[key].cost*(i+1)
	return total

func refund() -> void:
	memories += refund_value()
	ranks.clear()
	bells.erase("broken")
	persist()

func can_ring(key: String) -> bool:
	return wins > 0 and key in modifiers and (key != "broken" or level("breath") > 0)

func toggle(key: String) -> void:
	if not can_ring(key):
		return
	if key in bells:
		bells.erase(key)
	else:
		bells.append(key)
	persist()

func points() -> int:
	var total := 0
	for key: String in bells:
		total += modifiers[key].points
	return total

func select_weapon(id: String) -> void:
	if id in ["sabre","spear"]:
		weapon = id
		persist()

func weapon_data() -> WeaponData:
	return preload("res://data/weapons/silver_spear.tres") if weapon == "spear" else preload("res://data/weapons/hunter_sabre.tres")

func apply_to(hero: Hunter) -> void:
	hero.attack.weapon = weapon_data()
	hero.health.setup(100+10*level("blood"))
	hero.health.lives = maxi(0,level("breath")-int("broken" in bells))
	hero.dash.maximum = 2+level("shadow")
	hero.dash.charges = hero.dash.maximum
	hero.stats.crit = 0.05+0.02*level("aim")

func settle(earned: int, victory: bool) -> void:
	memories += earned
	runs += 1
	if victory:
		wins += 1
		best = maxi(best,points())
	persist()
~~~

## autoload/rng.gd

~~~
extends Node

const RUN_SEED := 18800217
var builds := RandomNumberGenerator.new()
var combat := RandomNumberGenerator.new()
var cosmetic := RandomNumberGenerator.new()
var map := RandomNumberGenerator.new()
var rewards := RandomNumberGenerator.new()
var encounters := RandomNumberGenerator.new()
var seeds := RandomNumberGenerator.new()

func _ready() -> void:
	seeds.randomize()

func reset(value := RUN_SEED) -> void:
	builds.seed = value + 5
	combat.seed = value
	cosmetic.seed = value + 1
	map.seed = value + 2
	rewards.seed = value + 3
	encounters.seed = value + 4
~~~

## autoload/run_manager.gd

~~~
extends Node

var base_memories := 0
var remaining := 480.0
var expired := false
var settled := false
var run_seed := RNG.RUN_SEED
var rows: Array[Array] = []
var current: MapGenerator.Stop
var gold := 0
var gold_bonus := 0.0
var receipt := ""
var cleared := false
var pending_seed := -1

func begin() -> void:
	run_seed = pending_seed if pending_seed >= 0 else RNG.seeds.randi()
	pending_seed = -1
	RNG.reset(run_seed)
	rows = MapGenerator.generate()
	base_memories = 0
	remaining = 480.0
	expired = false
	settled = false
	if "restless" in GameState.bells:
		for row: Array in rows:
			for stop: MapGenerator.Stop in row:
				if stop.peaceful():
					continue
				stop.waves.push_front(PackedInt32Array([1,2]))
				stop.roster.push_front(PackedStringArray(["revenant","will_o_wisp"]))
	current = rows[0][0]
	current.visited = true
	cleared = false
	gold = GameState.level("pocket")*15
	gold_bonus = 0.0
	receipt = ""

func advance(destination: MapGenerator.Stop) -> bool:
	if not cleared or destination not in current.exits:
		return false
	current = destination
	current.visited = true
	cleared = false
	return true

func gold_value() -> int:
	return roundi(40 * (1.0 + gold_bonus * 0.01))

func claim(hero: Hunter) -> void:
	if cleared:
		return
	cleared = true
	base_memories += 5
	receipt = current.base_prize()
	var factor := current.factor()
	match current.reward:
		0:
			gold += gold_value()*factor
		1:
			hero.health.maximum += 15*factor
			hero.health.current += 15*factor
		2:
			hero.stats.power += 0.1*factor

func payout() -> int:
	return roundi(base_memories*(1.0+GameState.points()*0.1))

func finish(victory: bool) -> void:
	if settled:
		return
	settled = true
	if victory:
		base_memories += 25
	GameState.settle(payout(),victory)

func leave() -> void:
	current = null
	rows.clear()
	gold = 0
	gold_bonus = 0
	base_memories = 0
	cleared = false
	expired = false
	receipt = ""
~~~

## autoload/save_manager.gd

~~~
extends Node

var path := "user://meta_save.json"
var warning := ""
var blocked := false

func read_file(file: String) -> Dictionary:
	if not FileAccess.file_exists(file):
		return {}
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(file)) != OK or not json.data is Dictionary:
		return {}
	var data: Dictionary = json.data
	if data.get("version") != 1 or not data.get("talents") is Dictionary or not data.get("bells") is Array:
		return {}
	for key: String in ["memories","wins","runs","best"]:
		if typeof(data.get(key)) not in [TYPE_INT,TYPE_FLOAT] or data[key] < 0:
			return {}
	if data.get("weapon") not in ["sabre","spear"]:
		return {}
	return data

func load_meta() -> Dictionary:
	warning = ""
	blocked = false
	var data := read_file(path)
	if not data.is_empty():
		return data
	for suffix: String in [".tmp",".bak"]:
		data = read_file(path+suffix)
		if not data.is_empty():
			warning = "Fortschritt aus Sicherung geladen."
			return data
	if FileAccess.file_exists(path) or FileAccess.file_exists(path+".bak"):
		blocked = true
		warning = "Spielstand unlesbar. Dateien bleiben geschützt."
	return {}

func save(data: Dictionary) -> bool:
	if blocked:
		return false
	warning = "Speichern fehlgeschlagen. Fortschritt nur im Arbeitsspeicher."
	var temp := path+".tmp"
	var file := FileAccess.open(temp, FileAccess.WRITE)
	if not file:
		return false
	file.store_string(JSON.stringify(data,"  "))
	file.close()
	if read_file(temp).is_empty():
		return false
	# Nur einen gültigen Stand als Sicherung übernehmen.
	if not read_file(path).is_empty():
		if DirAccess.copy_absolute(path,path+".bak") != OK:
			return false
	elif not FileAccess.file_exists(path+".bak"):
		if DirAccess.copy_absolute(temp,path+".bak") != OK:
			return false
	if DirAccess.rename_absolute(temp,path) != OK:
		return false
	warning = ""
	return true
~~~

## data/blessings/alchemy.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "hit"
operation = "burst"
amount = 28
duration = 0
radius = 130
conditions = PackedStringArray("poison","burn")
[resource]
script = ExtResource("1")
title = "Alchemistenbrand"
patron = "Brigid + Veles"
slot = "Duo"
description = "Gift und Brennen lösen eine Explosion für {a} Schaden aus."
requires = PackedStringArray("Brigid","Veles")
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/carrion.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "weak_power"
amount = 35
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Aaslächeln"
patron = "Morrígan"
slot = "Passiv"
description = "+{a} % direkter Schaden gegen geschwächte Gegner."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/embers.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "special"
operation = "field_burn"
amount = 1
duration = 3
radius = 154
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Glutkreis"
patron = "Brigid"
slot = "Special"
description = "Hinterlässt eine brennende Fläche für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/fang.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "attack"
operation = "poison"
amount = 1
duration = 4
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Schlangenzahn"
patron = "Veles"
slot = "Attack"
description = "Säbeltreffer vergiften für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/frost.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "attack"
operation = "frost"
amount = 1
duration = 3
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Frostklinge"
patron = "Perchta"
slot = "Attack"
description = "Säbeltreffer verursachen Frost für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/hearth.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "kill"
operation = "heal_third"
amount = 6
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Herdfeuer"
patron = "Brigid"
slot = "Passiv"
description = "Jeder dritte Kill heilt {a} LP."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/hunt.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "rage_weak"
amount = 50
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Wilde Krähenjagd"
patron = "Wodan + Morrígan"
slot = "Duo"
description = "In Raserei +{a} % Schaden gegen geschwächte Gegner."
requires = PackedStringArray("Wodan","Morrígan")
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/ice.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "cast"
operation = "frost"
amount = 3
duration = 3
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Eisige Stille"
patron = "Perchta"
slot = "Cast"
description = "Silberkeile geben drei Stapel Frost für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/miasma.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "dash"
operation = "field_poison"
amount = 1
duration = 3
radius = 95
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Totenhauch"
patron = "Veles"
slot = "Dash"
description = "Hinterlässt eine Giftwolke für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/raven.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "cast"
operation = "vulnerable"
amount = 1
duration = 4
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Rabenmal"
patron = "Morrígan"
slot = "Cast"
description = "Silberkeile machen Ziele für {d} s verwundbar."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/roots.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "poison_cap"
amount = 6
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Tiefe Wurzeln"
patron = "Veles"
slot = "Passiv"
description = "Erhöht das Stapellimit von Gift um {a}."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/sky.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "special"
operation = "bolt"
amount = 20
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Himmelszorn"
patron = "Perun"
slot = "Special"
description = "Getroffene Gegner erleiden zusätzlich {a} Blitzschaden."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/sleet.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "frost_chain"
amount = 60
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Gewitterfrost"
patron = "Perun + Perchta"
slot = "Duo"
description = "Kettenblitze bevorzugen frostige Ziele und treffen sie für +{a} %."
requires = PackedStringArray("Perun","Perchta")
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/storm_hand.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "attack"
operation = "rage"
amount = 1
duration = 4
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Sturmhand"
patron = "Wodan"
slot = "Attack"
description = "Säbeltreffer geben Raserei für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/sun.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "ultimate"
operation = "nova"
amount = 45
duration = 0
radius = 340
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "ultimate"
operation = "heal"
amount = 15
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Sonnenbrand"
patron = "Brigid"
slot = "Ultimate"
description = "Feuerwelle für {a} Schaden, heilt {b} LP."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/blessings/tempest.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "ultimate"
operation = "storm"
amount = 18
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Gewitterruf"
patron = "Perun"
slot = "Ultimate"
description = "Drei Blitzschläge mit je {a} Schaden auf alle Gegner."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/thaw.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "hit"
operation = "burst"
amount = 32
duration = 0
radius = 175
conditions = PackedStringArray("frost","burn")
[resource]
script = ExtResource("1")
title = "Tauwasser"
patron = "Perchta + Brigid"
slot = "Duo"
description = "Frost und Brennen lösen eine Dampfwelle für {a} Schaden aus."
requires = PackedStringArray("Perchta","Brigid")
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/thunder.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "attack"
operation = "chain"
amount = 12
duration = 0
radius = 220
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Donnerstahl"
patron = "Perun"
slot = "Attack"
description = "Blitze springen für {a} Schaden auf bis zu drei weitere Ziele."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/wild_hunt.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "kill"
operation = "extend"
amount = 1
duration = 1.5
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Wilde Jagd"
patron = "Wodan"
slot = "Passiv"
description = "Kills verlängern aktive Raserei um {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/wind_ride.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "dash"
operation = "rage"
amount = 2
duration = 3
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Windritt"
patron = "Wodan"
slot = "Dash"
description = "Dash gibt zwei Stapel Raserei für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/wings.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "dash"
operation = "weak"
amount = 1
duration = 4
radius = 74
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Schwarze Schwingen"
patron = "Morrígan"
slot = "Dash"
description = "Schwächt Gegner entlang der Spur für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/blessings/winter.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "special"
operation = "field_frost"
amount = 1
duration = 3
radius = 154
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Winteratem"
patron = "Perchta"
slot = "Special"
description = "Der Rundumschlag hinterlässt ein Frostfeld für {d} s."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0")])
~~~

## data/enemies/ancient_vampire.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Graf Severin von Rabenau"
life = 1800
speed = 138.0
damage = 24
reach = 490.0
warning = 0.86
armor = 200
elite = true
tint = Color(0.8509803921568627,0.1607843137254902,0.35294117647058826,1)
patterns = PackedStringArray("blink","claws","fan")
second = PackedStringArray("swarm","summon","spiral","blasts","blink","claws")
~~~

## data/enemies/church_grim.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Kirchengrimm"
life = 650
speed = 155.0
damage = 22
reach = 430.0
warning = 0.8
armor = 100
elite = true
tint = Color(1,0.592156862745098,0.30196078431372547,1)
patterns = PackedStringArray("charge","bite","leap")
second = PackedStringArray("charge","charge","howl","leap","bite")
~~~

## data/enemies/grave_guard.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Grabwächter"
life = 90
speed = 66.0
damage = 23
reach = 129.0
warning = 1
armor = 50
elite = false
tint = Color(0.788235294117647,0.5803921568627451,0.3803921568627451,1)
patterns = PackedStringArray("smash")
second = PackedStringArray()
~~~

## data/enemies/nightmare.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Alb"
life = 65
speed = 97.0
damage = 11
reach = 460.0
warning = 1
armor = 0
elite = false
tint = Color(0.8823529411764706,0.4196078431372549,0.8,1)
patterns = PackedStringArray("summon","shot")
second = PackedStringArray()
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

## data/enemies/will_o_wisp.tres

~~~
[gd_resource type="Resource" script_class="EnemyData" format=3]
[ext_resource type="Script" path="res://resources/definitions/enemy_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Irrlicht"
life = 30
speed = 117.0
damage = 10
reach = 415.0
warning = 0.8
armor = 0
elite = false
tint = Color(0.6470588235294118,0.5176470588235295,0.9803921568627451,1)
patterns = PackedStringArray("shot")
second = PackedStringArray()
~~~

## data/modifiers/broken.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Gebrochener Morgen"
detail = "−1 Extraleben · erfordert Letzter Atemzug"
cost = 0
limit = 1
points = 2
~~~

## data/modifiers/cold.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Kaltes Blut"
detail = "−25 % Heilung durch Segen"
cost = 0
limit = 1
points = 1
~~~

## data/modifiers/hunger.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Hunger der Toten"
detail = "+20 % gegnerischer Angriffsschaden"
cost = 0
limit = 1
points = 1
~~~

## data/modifiers/iron.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Eiserne Haut"
detail = "+20 Rüstung je Gegner"
cost = 0
limit = 1
points = 1
~~~

## data/modifiers/restless.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Unruhige Gräber"
detail = "Zusätzliche Welle in jedem Raum"
cost = 0
limit = 1
points = 2
~~~

## data/modifiers/short.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Die Nacht ist kürzer"
detail = "8 Minuten für die Altstadt"
cost = 0
limit = 1
points = 2
~~~

## data/modifiers/wrath.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Zorn der Alten"
detail = "Am Domtor 25 % kürzere Angriffswarnung"
cost = 0
limit = 1
points = 2
~~~

## data/relics/ducat.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "gold"
amount = 75
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "incoming"
amount = 15
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Verfluchter Dukat"
patron = ""
slot = "Relikt"
description = "+75 % Gold, +15 % erlittener Schaden."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/gloves.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "haste"
amount = 35
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "special"
amount = -20
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Handschuhe des Jägers"
patron = ""
slot = "Relikt"
description = "+35 % Angriffstempo, −20 % Special-Schaden."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/heart.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "hp"
amount = 60
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "speed"
amount = -15
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Bleiernes Herz"
patron = ""
slot = "Relikt"
description = "+60 Max-LP, −15 % Lauftempo."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/mirror.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "ammo"
amount = 2
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "haste"
amount = -15
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Blinder Silberspiegel"
patron = ""
slot = "Relikt"
description = "+2 Silberkeile, −15 % Angriffstempo."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/rosary.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "low"
amount = 40
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "healing"
amount = -30
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Schwarzer Rosenkranz"
patron = ""
slot = "Relikt"
description = "Unter 35 % Leben +40 % Schaden, −30 % Heilung."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/vial.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "poison_extra"
amount = 1
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "direct"
amount = -15
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Phiole des Alchemisten"
patron = ""
slot = "Relikt"
description = "Gift stapelt doppelt, −15 % direkter Schaden."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/watch.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "stat"
operation = "dash"
amount = 1
duration = 0
radius = 0
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "hp"
amount = -20
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Gesprungene Taschenuhr"
patron = ""
slot = "Relikt"
description = "+1 Dash, −20 Max-LP."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/relics/whistle.tres

~~~
[gd_resource type="Resource" script_class="BuildItem" format=3]
[ext_resource type="Script" path="res://resources/definitions/build_item.gd" id="1"]
[ext_resource type="Script" path="res://resources/definitions/effect_rule.gd" id="2"]
[sub_resource type="Resource" id="effect0"]
script = ExtResource("2")
trigger = "kill"
operation = "nova"
amount = 15
duration = 0
radius = 125
conditions = PackedStringArray()
[sub_resource type="Resource" id="effect1"]
script = ExtResource("2")
trigger = "stat"
operation = "enemy_hp"
amount = 20
duration = 0
radius = 0
conditions = PackedStringArray()
[resource]
script = ExtResource("1")
title = "Knochenpfeife"
patron = ""
slot = "Relikt"
description = "Kills verursachen 15 Flächenschaden, Gegner haben +20 % Leben."
requires = PackedStringArray()
effects = Array[ExtResource("2")]([SubResource("effect0"),SubResource("effect1")])
~~~

## data/talents/aim.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Ruhige Hand"
detail = "+2 Prozentpunkte kritische Treffer"
cost = 30
limit = 5
points = 0
~~~

## data/talents/blood.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Zähes Blut"
detail = "+10 Max-LP"
cost = 10
limit = 5
points = 0
~~~

## data/talents/breath.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Letzter Atemzug"
detail = "+1 Extraleben mit halben LP"
cost = 50
limit = 3
points = 0
~~~

## data/talents/lore.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Altes Wissen"
detail = "+3 Prozentpunkte für selten oder besser"
cost = 25
limit = 5
points = 0
~~~

## data/talents/pocket.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Verborgene Taschen"
detail = "+15 Startgold"
cost = 15
limit = 4
points = 0
~~~

## data/talents/shadow.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Flinker Schatten"
detail = "+1 Dash"
cost = 80
limit = 1
points = 0
~~~

## data/talents/silver.tres

~~~
[gd_resource type="Resource" script_class="MetaOption" format=3]
[ext_resource type="Script" path="res://resources/definitions/meta_option.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Silberner Fluch"
detail = "+10 % Schaden gegen markierte Ziele"
cost = 20
limit = 5
points = 0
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

## data/weapons/silver_spear.tres

~~~
[gd_resource type="Resource" script_class="WeaponData" format=3]
[ext_resource type="Script" path="res://resources/definitions/weapon_data.gd" id="1"]
[resource]
script = ExtResource("1")
title = "Silberlanze"
damage = PackedInt32Array(16,20,35,45,32)
reach = PackedFloat32Array(155,182,214,415,222)
arc = PackedFloat32Array(36,30,26,0,45)
recovery = PackedFloat32Array(0.25,0.28,0.44,0.82,0.32)
push = PackedFloat32Array(95,125,490,240,395)
returning = true
~~~

## resources/definitions/build_item.gd

~~~
class_name BuildItem
extends Resource

@export var title: String
@export var patron: String
@export_enum("Attack", "Special", "Cast", "Dash", "Ultimate", "Passiv", "Duo", "Relikt") var slot: String
@export_multiline var description: String
@export var requires: PackedStringArray
@export var effects: Array[EffectRule] = []
~~~

## resources/definitions/effect_rule.gd

~~~
class_name EffectRule
extends Resource

@export_enum("stat", "attack", "special", "cast", "dash", "ultimate", "kill", "hit") var trigger: String
@export var operation: String
@export var amount: float
@export var duration: float
@export var radius: float
@export var conditions: PackedStringArray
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
@export var title := "Wiedergänger"
@export var tint := Color("f25d60")
@export var patterns := PackedStringArray(["bite"])
@export var second := PackedStringArray()
~~~

## resources/definitions/meta_option.gd

~~~
class_name MetaOption
extends Resource

@export var title: String
@export var detail: String
@export var cost: int
@export var limit := 1
@export var points := 0
~~~

## resources/definitions/weapon_data.gd

~~~
class_name WeaponData
extends Resource

# Reihenfolge: drei Hiebe, Rundumschlag, Dash-Angriff.
@export var returning := false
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

## scenes/hub/clock_tower.tscn

~~~
[gd_scene format=3]

[ext_resource type="Script" path="res://scripts/hub/clock_tower.gd" id="1"]
[ext_resource type="PackedScene" path="res://scenes/player/player.tscn" id="2"]
[node name="ClockTower" type="Node2D"]
script = ExtResource("1")
[node name="Clock" type="Marker2D" parent="."]
position = Vector2(640,245)
[node name="Rack" type="Marker2D" parent="."]
position = Vector2(270,385)
[node name="Bells" type="Marker2D" parent="."]
position = Vector2(1010,385)
[node name="Gate" type="Marker2D" parent="."]
position = Vector2(640,550)
[node name="Hunter" parent="." instance=ExtResource("2")]
position = Vector2(640,442)
[node name="Interface" type="CanvasLayer" parent="."]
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

## scenes/rooms/old_town/cathedral_gate.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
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

## scenes/rooms/old_town/event.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
~~~

## scenes/rooms/old_town/graveyard.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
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

## scenes/rooms/old_town/rest.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
~~~

## scenes/rooms/old_town/shop.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
~~~

## scenes/rooms/old_town/treasure.tscn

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
position = Vector2(640,210)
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
[node name="Station" type="Marker2D" parent="."]
position = Vector2(640,350)
~~~

## scripts/builds/build_manager.gd

~~~
class_name BuildManager
extends Node

signal changed
signal offer_ready

const TIERS := ["Gewöhnlich","Selten","Episch","Legendär"]
const SCALE := [1.0,1.25,1.55,2.0]

class Entry:
	var item: BuildItem
	var tier := 0
	var level := 1

	func factor() -> float:
		return SCALE[tier] * (1.0 + (level-1)*0.25)

	func info() -> String:
		var first := item.effects[0]
		var second := item.effects.back() as EffectRule
		return item.description.replace("{a}",str(roundi(first.amount*factor()))).replace("{b}",str(roundi(second.amount*factor()))).replace("{d}",str(snappedf(first.duration*factor(),0.01)))

	func label() -> String:
		if item.slot == "Relikt":
			return "Relikt"
		return "%s · %s · St. %d" % [item.slot, TIERS[tier], level]

var catalog: Array[BuildItem] = []
var active: Array[Entry] = []
var choices: Array[Entry] = []
var hero: Hunter
var town: OldTown
var executor: EffectExecutor
var charge := 0.0
var kills := 0
var stats: Dictionary[String,float] = {}

func setup(room: OldTown) -> void:
	town = room
	hero = room.hero
	hero.build = self
	for folder: String in ["res://data/blessings/", "res://data/relics/"]:
		var files := ResourceLoader.list_directory(folder)
		files.sort()
		for file: String in files:
			if file.ends_with(".tres"):
				catalog.append(load(folder+file) as BuildItem)
	executor = EffectExecutor.new()
	add_child(executor)
	executor.build = self

func owned(item: BuildItem) -> Entry:
	for entry: Entry in active:
		if entry.item == item:
			return entry
	return null

func conflict(item: BuildItem) -> Entry:
	if item.slot in ["Passiv","Duo","Relikt"]:
		return null
	for entry: Entry in active:
		if entry.item.slot == item.slot and entry.item != item:
			return entry
	return null

func eligible(item: BuildItem) -> bool:
	for patron: String in item.requires:
		var found := false
		for entry: Entry in active:
			if entry.item.patron == patron:
				found = true
		if not found:
			return false
	return item.slot != "Relikt" or not owned(item)

func make_entry(item: BuildItem, tier := 0) -> Entry:
	var entry := Entry.new()
	entry.item = item
	entry.tier = tier
	var old := owned(item)
	if old:
		entry.level = old.level+1
		entry.tier = old.tier
	return entry

func offer(kind: String) -> void:
	var pool: Array[BuildItem] = []
	var priority: Array[BuildItem] = []
	for item: BuildItem in catalog:
		if (item.slot == "Relikt") != (kind == "Relikt") or not eligible(item):
			continue
		pool.append(item)
		if (kind == "Stufe" and owned(item)) or (item.slot == "Duo" and not owned(item)):
			priority.append(item)
	if pool.size() < 3:
		if kind == "Relikt":
			offer("Segen")
		else:
			push_error("Mindestens drei verfügbare Segen erforderlich.")
		return
	choices.clear()
	for i: int in 3:
		var candidates := priority if not priority.is_empty() else pool
		var pick := candidates[RNG.builds.randi_range(0,candidates.size()-1)]
		pool.erase(pick)
		priority.erase(pick)
		var roll := RNG.builds.randi_range(1,100)
		var tier := 0 if roll <= 60 - 3*GameState.level("lore") else (1 if roll <= 87 else (2 if roll <= 97 else 3))
		choices.append(make_entry(pick,0 if kind == "Relikt" else tier))
	offer_ready.emit()

func equip(entry: Entry, confirmed := false) -> bool:
	if not eligible(entry.item):
		return false
	var old := conflict(entry.item)
	if old and not confirmed:
		return false
	if old:
		active.erase(old)
	var same := owned(entry.item)
	if same:
		active.erase(same)
	active.append(entry)
	choices.clear()
	rebuild()
	changed.emit()
	return true

func rebuild() -> void:
	var old_hp := roundi(stat("hp"))
	var old_ammo := hero.max_ammo
	var old_dash := hero.dash.maximum
	stats.clear()
	for entry: Entry in active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "stat":
				stats[rule.operation] = stat(rule.operation) + rule.amount*entry.factor()
	var extra := roundi(stat("hp"))-old_hp
	hero.health.maximum += extra
	hero.health.current = clampi(hero.health.current+extra,1,hero.health.maximum)
	hero.max_ammo = 3 + roundi(stat("ammo"))
	hero.ammo += hero.max_ammo-old_ammo
	hero.dash.maximum = 2 + GameState.level("shadow") + roundi(stat("dash"))
	hero.dash.charges += hero.dash.maximum-old_dash
	hero.stats.speed = 260 * multiplier("speed")
	RunManager.gold_bonus = stat("gold")
	for door: TownDoor in town.doors:
		door.queue_redraw()

func stat(key: String) -> float:
	return stats.get(key,0.0)

func multiplier(key: String) -> float:
	return 1.0 + stat(key)*0.01

func strike(target: Fighter, amount: int, impulse: Vector2, kind: String) -> void:
	var scale := multiplier("direct")
	if kind == "special":
		scale *= multiplier("special")
	if hero.health.current < hero.health.maximum*0.35:
		scale *= multiplier("low")
	if target.status.count(&"weak"):
		scale *= multiplier("weak_power")
		if hero.status.count(&"rage"):
			scale *= multiplier("rage_weak")
	target.receive(roundi(amount*scale), impulse)
	executor.fire(kind,target)

func call_power() -> void:
	if charge < 100:
		return
	charge = 0
	executor.pulse(hero.position,230,45,300)
	executor.fire("ultimate",hero)
~~~

## scripts/combat/enemy_projectile.gd

~~~
class_name EnemyProjectile
extends Area2D

var direction: Vector2
var damage: int
var distance := 670.0
var consumed := false
var town: OldTown

func launch(source: Revenant, heading: Vector2) -> void:
	town = source.build.town if source.build else null
	position = source.position
	direction = heading
	damage = roundi(source.data.damage*(1.0-0.15*source.status.count(&"weak")))
	collision_layer = 2048
	collision_mask = 9
	var shape := CollisionShape2D.new()
	var circle := CircleShape2D.new()
	circle.radius = 8
	shape.shape = circle
	add_child(shape)
	body_entered.connect(func(_body: Node2D) -> void: queue_free())
	area_entered.connect(contact)

func contact(area: Area2D) -> void:
	if consumed or not area is HurtboxComponent or (town and RunManager.cleared):
		return
	consumed = true
	(area.get_parent() as Fighter).receive(damage,direction*124)
	queue_free()

func _physics_process(dt: float) -> void:
	position += direction*315*dt
	distance -= 315*dt
	if distance <= 0 or (town and RunManager.cleared):
		queue_free()

func _draw() -> void:
	draw_circle(Vector2.ZERO,11,Color("ff334978"))
	draw_circle(Vector2.ZERO,7,Color("ff5465"))
	draw_circle(Vector2.ZERO,3,Color("fff0b0"))
~~~

## scripts/combat/fighter.gd

~~~
class_name Fighter
extends CharacterBody2D

@onready var health: HealthComponent = $Health
@onready var stats: StatsComponent = $Stats
@onready var status: StatusEffectComponent = $Status
var build: BuildManager
var facing := Vector2.RIGHT
var push := Vector2.ZERO
var flash := 0.0

func receive(base: int, impulse: Vector2, slam := false, secondary := false) -> void:
	var hero := collision_layer == 2
	var amount := roundi(base * (1.0 + 0.15 * status.count(&"mark") + 0.15 * status.count(&"vulnerable")))
	if not hero and status.count(&"mark") > 0:
		amount = roundi(amount*(1.0+0.1*GameState.level("silver")))
	if hero and build:
		amount = roundi(amount * build.multiplier("incoming"))
	var dealt := mini(amount, health.current + health.armor)
	if not health.hurt(amount, 0.6 if hero else 0.0):
		return
	if build:
		build.charge = minf(100,build.charge + dealt * (1.0 if hero else 0.2))
	flash = 0.09
	if secondary:
		return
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
	velocity = motion * (1.0 - 0.12 * status.count(&"frost")) + push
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

## scripts/combat/returning_spear.gd

~~~
class_name ReturningSpear
extends Node2D

var hero: Hunter
var direction: Vector2
var remaining: float
var returning := false
var hits: Array[int] = []
var weapon: WeaponData

func launch(actor: Fighter, data: WeaponData) -> void:
	hero = actor as Hunter
	weapon = data
	position = hero.position
	direction = hero.facing
	remaining = data.reach[3]
	z_index = 2

func _physics_process(dt: float) -> void:
	if returning:
		direction = position.direction_to(hero.position)
		if position.distance_to(hero.position) <= 16:
			queue_free()
			return
	var step := minf(920*dt, position.distance_to(hero.position) if returning else remaining)
	var end := position+direction*step
	var wall := get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(position,end,1))
	if not wall.is_empty():
		if returning:
			queue_free()
			return
		end = wall.position + wall.normal*2
		remaining = 0
	rotation = direction.angle()
	for child: Node in get_parent().get_children():
		if not child is Revenant or child.get_instance_id() in hits or child.health.current <= 0:
			continue
		if Geometry2D.get_closest_point_to_segment(child.position,position,end).distance_to(child.position) > 24:
			continue
		hits.append(child.get_instance_id())
		var amount := hero.stats.roll(weapon.damage[3])
		if hero.build:
			hero.build.strike(child,amount,direction*weapon.push[3],"special")
		else:
			child.receive(amount,direction*weapon.push[3])
	position = end
	remaining -= step
	if remaining <= 0 and not returning:
		returning = true
		hits.clear()

func _draw() -> void:
	draw_line(Vector2(-38,0),Vector2(12,0),Color("f5cd89"),4)
	draw_colored_polygon(PackedVector2Array([Vector2(5,-7),Vector2(26,0),Vector2(5,7)]),Color("ccfff5"))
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
				if shooter.build:
					shooter.build.strike(target,shooter.stats.roll(25), direction * 90,"cast")
				else:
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
					shooter.ammo = mini(shooter.max_ammo, shooter.ammo + 1)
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
var kind := "attack"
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
	var impulse := global_position.direction_to(target.global_position) * force
	if source is Hunter and source.build:
		source.build.strike(target,power,impulse,kind)
	else:
		target.receive(roundi(power*(1.0-0.15*source.status.count(&"weak"))),impulse)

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

var serial := 0
var tick := 0.5

func stack(kind: StringName, amount: int, duration: float, cap: int) -> void:
	for i: int in amount:
		if count(kind) >= cap:
			stacks[kind].erase(stacks[kind].keys()[0])
		serial += 1
		add(kind,serial,duration)

func extend(kind: StringName, duration: float) -> void:
	for token: int in stacks.get(kind,{}):
		stacks[kind][token] += duration

func _physics_process(delta: float) -> void:
	tick -= delta
	if tick <= 0:
		tick += 0.5
		var amount := count(&"poison")*2 + count(&"burn")*3
		if amount > 0:
			(get_parent() as Fighter).receive(amount,Vector2.ZERO,false,true)
	for kind: StringName in stacks:
		var times: Dictionary = stacks[kind]
		for token: int in times.keys():
			times[token] -= delta
			if times[token] <= 0:
				times.erase(token)
~~~

## scripts/effects/effect_executor.gd

~~~
class_name EffectExecutor
extends Node

var build: BuildManager
var fields: Array[Dictionary] = []
var dash_origin := Vector2.ZERO
var storm_left := 0
var storm_power := 0
var storm_delay := 0.0


func reset_room() -> void:
	fields.clear()
	storm_left = 0

func fire(trigger: String, target: Fighter) -> void:
	if trigger == "dash":
		dash_origin = build.hero.position
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger != trigger or trigger == "stat":
				continue
			if trigger == "special" and rule.operation.begins_with("field_"):
				continue
			apply(rule,target,entry.factor())

func special() -> void:
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger == "special" and rule.operation.begins_with("field_"):
				apply(rule,build.hero,entry.factor())

func apply(rule: EffectRule, target: Fighter, scale: float) -> void:
	var amount := roundi(rule.amount*scale)
	var seconds := rule.duration*scale
	var hero := build.hero
	match rule.operation:
		"rage":
			hero.status.stack(&"rage",int(rule.amount),seconds,5)
		"extend":
			hero.status.extend(&"rage",seconds)
		"chain":
			chain(target,amount,rule.radius)
		"storm":
			storm_power = amount
			storm_left = 3
			storm_delay = 0
		"bolt":
			damage(target,amount)
		"nova":
			pulse(target.position,rule.radius,amount)
		"heal", "heal_third":
			if rule.operation == "heal" or build.kills % 3 == 0:
				if hero.health.current > 0:
					hero.health.current = mini(hero.health.maximum,hero.health.current+roundi(amount*build.multiplier("healing")*(0.75 if "cold" in GameState.bells else 1.0)))
		"field_frost", "field_poison", "field_burn":
			var kind := rule.operation.trim_prefix("field_")
			show_area(target.position,rule.radius,seconds,Color("79dcff44") if kind == "frost" else (Color("95cb6255") if kind == "poison" else Color("ff784653")))
			fields.append({"kind":kind,"at":target.position,"radius":rule.radius,"left":seconds,"next":0.0})
		"weak":
			for foe: Revenant in build.town.enemies:
				var end := dash_origin + hero.dash.direction * 136
				if Geometry2D.get_closest_point_to_segment(foe.position,dash_origin,end).distance_to(foe.position) < rule.radius:
					inflict(foe,"weak",1,seconds)
		"frost","poison","vulnerable","burn":
			inflict(target,rule.operation,int(rule.amount),seconds)

func inflict(target: Fighter, kind: String, amount: int, duration: float) -> void:
	if target.health.current <= 0:
		return
	var cap := 5 if kind in ["burn","frost"] else 3
	if kind == "poison":
		cap = 10 + roundi(build.stat("poison_cap"))
		amount *= 1 + roundi(build.stat("poison_extra"))
	target.status.stack(kind,amount,duration,cap)
	# Nur neu gesetzte Effekte prüfen, Sekundärschaden löst keine Trefferkette aus.
	for entry: BuildManager.Entry in build.active:
		for rule: EffectRule in entry.item.effects:
			if rule.trigger != "hit" or rule.operation != "burst" or kind not in rule.conditions:
				continue
			var key := StringName(entry.item.title)
			if target.status.count(key):
				continue
			var ready := true
			for required: String in rule.conditions:
				if not target.status.count(required):
					ready = false
			if ready:
				target.status.stack(key,1,0.8,1)
				pulse(target.position,rule.radius,roundi(rule.amount*entry.factor()))

func damage(target: Fighter, amount: int) -> void:
	if target.health.current > 0:
		target.receive(amount,Vector2.ZERO,false,true)

func chain(origin: Fighter, amount: int, radius: float) -> void:
	var visited: Array[Fighter] = [origin]
	var start := origin.position
	for jump: int in 3:
		var next: Revenant
		var score := INF
		for foe: Revenant in build.town.enemies:
			var dist := start.distance_to(foe.position)
			if foe in visited or dist > radius:
				continue
			if build.stat("frost_chain") > 0 and foe.status.count(&"frost"):
				dist -= radius
			if dist < score:
				score = dist
				next = foe
		if not next:
			break
		visited.append(next)
		var line := Line2D.new()
		line.points = PackedVector2Array([start,next.position])
		line.width = 3
		line.default_color = Color("98ddff")
		build.town.layout.add_child(line)
		line.create_tween().tween_callback(line.queue_free).set_delay(0.18)
		start = next.position
		damage(next,roundi(amount * (build.multiplier("frost_chain") if next.status.count(&"frost") else 1.0)))

func pulse(at: Vector2, radius: float, amount: int, force := 0.0) -> void:
	show_area(at,radius,0.22,Color("ffcc7466"))
	for foe: Revenant in build.town.enemies.duplicate():
		if at.distance_to(foe.position) <= radius:
			foe.receive(amount,at.direction_to(foe.position)*force,false,force == 0)

func show_area(at: Vector2, radius: float, seconds: float, tint: Color) -> void:
	var shape := Polygon2D.new()
	var points := PackedVector2Array()
	for i: int in 36:
		points.append(Vector2.from_angle(i*TAU/36)*radius)
	shape.polygon = points
	shape.position = at
	shape.color = tint
	build.town.layout.add_child(shape)
	shape.create_tween().tween_callback(shape.queue_free).set_delay(seconds)

func killed(foe: Revenant) -> void:
	build.kills += 1
	fire("kill",foe)

func _physics_process(dt: float) -> void:
	for field: Dictionary in fields.duplicate():
		field.left -= dt
		field.next -= dt
		if field.left <= 0:
			fields.erase(field)
		elif field.next <= 0:
			field.next = 0.65
			for foe: Revenant in build.town.enemies.duplicate():
				if foe.position.distance_to(field.at) <= field.radius:
					inflict(foe,field.kind,1,3)
	if storm_left > 0:
		storm_delay -= dt
		if storm_delay <= 0:
			storm_left -= 1
			storm_delay = 0.35
			for foe: Revenant in build.town.enemies.duplicate():
				show_area(foe.position,37,0.22,Color("96ccff99"))
				damage(foe,storm_power)
~~~

## scripts/enemies/attack_pattern.gd

~~~
class_name AttackPattern
extends RefCounted

var kind := ""
var points: Array[Vector2] = []
var headings: Array[Vector2] = []
var warnings: Array[Node2D] = []
var radius := 0.0
var arc := 360.0
var phase := 1
var index := 0
var timer := 0.0
var remaining := 0

func clear() -> void:
	for warning: Node2D in warnings:
		if is_instance_valid(warning):
			warning.queue_free()
	warnings.clear()
	remaining = 0

func update_phase(actor: Revenant) -> void:
	if phase == 1 and not actor.data.second.is_empty() and actor.health.current*2 <= actor.health.maximum:
		phase = 2
		index = 0

func next(actor: Revenant) -> String:
	var sequence := actor.data.patterns if phase == 1 else actor.data.second
	return sequence[index % sequence.size()]

func range_for(actor: Revenant) -> float:
	match next(actor):
		"bite","claws": return minf(110,actor.data.reach-18)
		"howl": return 175
	return actor.data.reach-18

func area(actor: Revenant, at: Vector2, size: float, angle := 360.0) -> void:
	radius = size
	arc = angle
	points.append(at)
	var warning := HitboxComponent.create(actor,actor.facing,size,angle,0,0,true)
	warning.position = at
	warnings.append(warning)

func ray(actor: Revenant, direction: Vector2, width := 5.0) -> void:
	headings.append(direction)
	var line := Line2D.new()
	actor.get_parent().add_child(line)
	line.points = PackedVector2Array([actor.position,actor.position+direction*(370 if kind == "charge" else 670)])
	line.width = width
	line.default_color = Color("ff465a98")
	warnings.append(line)

func prepare(actor: Revenant) -> void:
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	var aim := actor.target.position
	match kind:
		"shot","fan","spiral":
			var count := 1 if kind == "shot" else (5 if kind == "fan" else 14)
			if actor.data.elite and kind == "shot":
				count = 3
			for i: int in count:
				var spread := i*TAU/count if kind == "spiral" else (i-(count-1)*0.5)*0.23
				ray(actor,actor.facing.rotated(spread))
		"summon":
			if actor.build and actor.build.town.minions() < 3:
				area(actor,actor.build.town.summon_point(),34)
			else:
				kind = "shot"
				ray(actor,actor.facing)
		"charge":
			ray(actor,actor.facing,46)
		"leap","blink":
			area(actor,aim,86)
		"swarm":
			area(actor,aim,110)
			for i: int in 8:
				ray(actor,Vector2.from_angle(i*TAU/8))
		"blasts":
			for i: int in 5:
				area(actor,aim+Vector2.from_angle(i*TAU/5)*103,78)
			area(actor,aim,65)
		"howl": area(actor,actor.position,210)
		"smash": area(actor,actor.position,actor.data.reach)
		"claws": area(actor,actor.position,150,155)
		_: area(actor,actor.position,actor.data.reach,145 if actor.data.elite else 105)

func strike(actor: Revenant) -> void:
	for point: Vector2 in points:
		var hit := HitboxComponent.create(actor,actor.facing,radius,arc,actor.data.damage,260 if kind == "smash" else 190)
		hit.position = point

func shoot(actor: Revenant, heading: Vector2) -> void:
	var shot := EnemyProjectile.new()
	actor.get_parent().add_child(shot)
	shot.launch(actor,heading)

func execute(actor: Revenant) -> void:
	clear()
	timer = 0
	match kind:
		"summon":
			actor.build.town.summon(points[0])
		"shot","fan":
			for heading: Vector2 in headings:
				shoot(actor,heading)
		"spiral":
			remaining = headings.size()
			actor.timer = 1.65
		"charge":
			timer = 0.4
			actor.timer = 0.78
		"swarm":
			for heading: Vector2 in headings:
				shoot(actor,heading)
			strike(actor)
		"blink","leap":
			# Die markierte Landefläche bleibt beim Ausweichen stehen.
			var goal := points[0]
			if goal.distance_to(actor.target.position) < 34:
				goal -= actor.facing*38
			if not actor.test_move(Transform2D(0.0,goal),Vector2.ZERO,null,0.08,true):
				actor.position = goal
			strike(actor)
		"claws":
			strike(actor)
			timer = 0.32
			remaining = 2
			actor.timer = 1.18
			area_repeat(actor)
		_: strike(actor)

func area_repeat(actor: Revenant) -> void:
	var warning := HitboxComponent.create(actor,actor.facing,radius,arc,0,0,true)
	warning.position = points[0]
	warnings.append(warning)

func advance(actor: Revenant, dt: float) -> Vector2:
	timer -= dt
	if kind == "charge" and timer > 0:
		if actor.position.distance_to(actor.target.position) < 46:
			var hit := HitboxComponent.create(actor,actor.facing,46,360,actor.data.damage,350)
			hit.life = 0.06
			timer = 0
			return Vector2.ZERO
		return actor.facing*925
	if remaining > 0 and timer <= 0:
		if kind == "spiral":
			shoot(actor,headings[headings.size()-remaining])
			timer = 0.075
		elif kind == "claws":
			for warning: Node2D in warnings:
				warning.queue_free()
			warnings.clear()
			strike(actor)
			timer = 0.32
			if remaining > 1:
				area_repeat(actor)
		remaining -= 1
	return Vector2.ZERO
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
var pattern := AttackPattern.new()
var minion := false

func _ready() -> void:
	health.setup(data.life, data.armor, data.elite)
	stats.speed = data.speed
	health.died.connect(die)

func cancel_preview() -> void:
	pattern.clear()

func die() -> void:
	state = State.DEAD
	cancel_preview()
	queue_free()

func stagger(duration: float) -> void:
	if not data.second.is_empty():
		push *= 0.1
		return
	cancel_preview()
	state = State.STUNNED
	timer = duration

func _physics_process(dt: float) -> void:
	if not is_instance_valid(target) or target.health.current <= 0:
		return
	pattern.update_phase(self)
	timer -= dt
	var motion := Vector2.ZERO
	match state:
		State.IDLE, State.STUNNED:
			if timer <= 0:
				state = State.CHASE
		State.ATTACK:
			motion = pattern.advance(self,dt)
			if timer <= 0:
				state = State.CHASE
		State.CHASE:
			facing = global_position.direction_to(target.global_position)
			var distance := position.distance_to(target.position)
			var ray := PhysicsRayQueryParameters2D.create(position,target.position,1)
			var visible_target := get_world_2d().direct_space_state.intersect_ray(ray).is_empty()
			if distance < pattern.range_for(self) and visible_target:
				state = State.TELEGRAPH
				timer = data.warning
				pattern.prepare(self)
			else:
				motion = pursuit() * stats.speed
		State.TELEGRAPH:
			if timer <= 0:
				state = State.ATTACK
				timer = 0.54 if data.reach < 200 else 1.15
				pattern.execute(self)
	if state == State.ATTACK and data.second.is_empty() and data.reach > 200 and position.distance_to(target.position) < 225:
		motion = -facing*stats.speed
	travel(motion,dt)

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

## scripts/hub/clock_tower.gd

~~~
extends Node2D

const GOLD := Color("e8c689")
const MINT := Color("77e1cc")
const STATIONS := ["Talente","Waffen","Glockenschläge","Nacht beginnen"]
@onready var markers: Array[Marker2D] = [$Clock,$Rack,$Bells,$Gate]
@onready var hero: Hunter = $Hunter
var buttons: Array[Button] = []
var panel := PanelContainer.new()
var list := VBoxContainer.new()
var nearest := 3
var screen := -1
var reset_pending := false

func _ready() -> void:
	if not GameState.loaded:
		GameState.load_profile()
	RunManager.leave()
	hero.set_physics_process(false)
	GameState.apply_to(hero)
	DialogueHook.request(&"tower_arrival")
	for i: int in markers.size():
		var button := Button.new()
		button.position = markers[i].position - Vector2(122,0)
		button.size = Vector2(244,46)
		button.focus_mode = Control.FOCUS_NONE
		button.add_theme_font_size_override("font_size",18)
		button.pressed.connect(open.bind(i))
		$Interface.add_child(button)
		buttons.append(button)
	panel.position = Vector2(250,55)
	panel.custom_minimum_size = Vector2(780,610)
	$Interface.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_"+side,24)
	panel.add_child(margin)
	margin.add_child(list)
	list.add_theme_constant_override("separation",8)
	panel.hide()
	refresh()

func refresh() -> void:
	for i: int in buttons.size():
		buttons[i].disabled = panel.visible
		buttons[i].text = ("E / A   ·   " if i == nearest else "") + STATIONS[i]
		buttons[i].modulate = MINT if i == nearest else Color.WHITE
	queue_redraw()

func _physics_process(dt: float) -> void:
	if panel.visible or screen == 3 or not is_inside_tree():
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	if movement.length() > 0:
		hero.facing = movement.normalized()
		hero.position = (hero.position+movement*295*dt).clamp(Vector2(155,225),Vector2(1125,588))
	var next := -1
	var closest := 155.0
	for i: int in markers.size():
		var distance := hero.position.distance_to(markers[i].position)
		if distance < closest:
			closest = distance
			next = i
	if next != nearest:
		nearest = next
		refresh()
	if nearest >= 0 and Input.is_action_just_pressed("interact"):
		open(nearest)

func _input(event: InputEvent) -> void:
	if panel.visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()

func close() -> void:
	screen = -1
	panel.hide()
	reset_pending = false
	refresh()

func line(value: String, size := 18) -> void:
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",GOLD)
	list.add_child(label)

func action(value: String, handler: Callable, disabled := false) -> Button:
	var button := Button.new()
	button.text = value
	button.disabled = disabled
	button.custom_minimum_size.y = 42
	button.pressed.connect(handler)
	list.add_child(button)
	return button

func open(index: int, focus := 0) -> void:
	screen = index
	if index == 3:
		get_tree().change_scene_to_file.call_deferred("res://scenes/main/old_town.tscn")
		return
	for node: Node in list.get_children():
		list.remove_child(node)
		node.queue_free()
	panel.show()
	line(STATIONS[index].to_upper()+"     /     %d Erinnerungen" % GameState.memories,24)
	match index:
		0:
			line("Echos der Vergangenheit   ·   Wirkung je Stufe")
			for key: String in GameState.talents:
				var entry := GameState.talents[key]
				var rank := GameState.level(key)
				var price := GameState.price(key)
				var cost := "Maximum" if rank == entry.limit else "%d Erinnerungen" % price
				action("%s  %d/%d   ·   %s   ·   %s" % [entry.title,rank,entry.limit,entry.detail,cost],purchase.bind(key),rank == entry.limit or price > GameState.memories)
			var refund := GameState.refund_value()
			action(("Bestätigen" if reset_pending else "Alle Talente zurücksetzen")+"   ·   +%d Erinnerungen" % refund,reset_talents,refund == 0)
		1:
			line("Die Auswahl gilt ab der nächsten Nacht.")
			for id: String in ["sabre","spear"]:
				var title := "Jägersäbel   ·   Breite Hiebe und Rundumschlag" if id == "sabre" else "Silberlanze   ·   Lange Stiche und Rückwurf"
				action(("Aktiv   /   " if GameState.weapon == id else "")+title,select.bind(id))
		2:
			line("Bonus auf Erinnerungen   +%d %%" % (GameState.points()*10) if GameState.wins > 0 else "Nach dem ersten Sieg am Domtor verfügbar")
			for key: String in GameState.modifiers:
				var option := GameState.modifiers[key]
				var mark := "AN" if key in GameState.bells else "aus"
				action("%s    %s   ·   %s   (+%d)" % [mark,option.title,option.detail,option.points],ring.bind(key),not GameState.can_ring(key))
	if SaveManager.warning:
		line(SaveManager.warning,15)
	action("Zurück   ·   Esc / B",close)
	var available: Array[Button] = []
	for child: Node in list.get_children():
		if child is Button and not child.disabled:
			available.append(child)
	available[clampi(focus,0,available.size()-1)].grab_focus()
	refresh()

func purchase(key: String) -> void:
	GameState.buy(key)
	reset_pending = false
	GameState.apply_to(hero)
	open(0)

func reset_talents() -> void:
	if reset_pending:
		GameState.refund()
		GameState.apply_to(hero)
	reset_pending = not reset_pending
	open(0)
	if reset_pending:
		list.get_child(2+GameState.talents.size()).grab_focus()

func select(id: String) -> void:
	GameState.select_weapon(id)
	GameState.apply_to(hero)
	open(1,int(id == "spear"))

func ring(key: String) -> void:
	GameState.toggle(key)
	open(2)
	list.get_child(2+GameState.modifiers.keys().find(key)).grab_focus()

func caption(at: Vector2, value: String, size: int, tint: Color) -> void:
	draw_string(ThemeDB.fallback_font,at,value,HORIZONTAL_ALIGNMENT_LEFT,-1,size,tint)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0d1220"))
	draw_rect(Rect2(86,104,1108,508),Color("1b2132"))
	for x: int in range(110,1190,54):
		draw_line(Vector2(x,105),Vector2(x,612),Color("25293a"),1)
	for radius: int in [173,185,305]:
		draw_arc(Vector2(640,370),radius,0,TAU,96,Color("524639"),2,true)
	for x: int in [124,1156]:
		draw_line(Vector2(x,115),Vector2(x,605),Color("786047"),5)
		for y: int in [165,535]:
			draw_circle(Vector2(x,y),38,Color("ffb05016"))
			draw_circle(Vector2(x,y),9,GOLD)
	var center := Vector2(640,164)
	draw_circle(center,71,Color("101423"))
	draw_circle(center,71,GOLD,false,3,true)
	for i: int in 12:
		var ray := Vector2.from_angle(i*TAU/12)
		draw_line(center+ray*53,center+ray*63,GOLD,3)
	draw_line(center,center+Vector2(0,-48),MINT,4)
	draw_line(center,center+Vector2(30,-17),GOLD,5)
	for x: int in [990,1030]:
		draw_line(Vector2(x,110),Vector2(x,336),GOLD,3)
		draw_circle(Vector2(x,340),10,GOLD)
	draw_line(Vector2(228,361),Vector2(308,260),GOLD,6)
	draw_line(Vector2(228,280),Vector2(308,361),MINT,5)
	caption(Vector2(86,54),"DER STILLE GLOCKENTURM",26,GOLD)
	caption(Vector2(804,54),"%d Erinnerungen   ·   %d Siege   ·   %d Nächte" % [GameState.memories,GameState.wins,GameState.runs],19,MINT)
	caption(Vector2(90,650),"%s    /    %d LP    /    %d Dash    /    %d Atemzüge    /    %d Glockenschläge" % [hero.attack.weapon.title,hero.health.maximum,hero.dash.maximum,hero.health.lives,GameState.points()],18,GOLD)
	caption(Vector2(90,692),SaveManager.warning if SaveManager.warning else "WASD oder Stick   ·   E / A zum Benutzen   ·   Stationen auch direkt anklickbar",17,MINT)
~~~

## scripts/main/main.gd

~~~
extends Node

const HUD := preload("res://ui/hud.gd")
const DEBUG := preload("res://ui/debug.gd")
var hud: CanvasLayer
var menu: CanvasLayer
var station: StationMenu
var builds: BuildMenu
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
	if $Room is OldTown:
		station = StationMenu.new()
		add_child(station)
		station.setup($Room)
		station.changed.connect(sync_pause)
		builds = BuildMenu.new()
		add_child(builds)
		builds.setup($Room.build)
		builds.visibility_updated.connect(sync_pause)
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
	if not is_inside_tree():
		return
	get_tree().paused = stop > 0 or (station != null and station.visible) or (builds != null and builds.visible) or (chart != null and chart.visible) or menu.visible or $Result.visible

func _process(delta: float) -> void:
	if stop > 0:
		stop = maxf(0, stop - delta)
		if stop == 0:
			sync_pause()
	if shake > 0:
		shake = maxf(0, shake - 45 * delta)
		project_world(Vector2.from_angle(RNG.cosmetic.randf() * TAU) * shake)

func end_town() -> void:
	finish_run(true)

func end_duel() -> void:
	finish_run(false)

func finish_run(victory: bool) -> void:
	if $Result.visible:
		return
	if $Room is OldTown:
		var first := victory and GameState.wins == 0
		RunManager.finish(victory)
		var heading := "03:00   ·   Das Domtor ist frei." if victory else ("Die Nacht ist abgelaufen." if RunManager.expired else "Die Uhr schlägt wieder zwei.")
		var note := "Glockenschläge freigeschaltet" if first else "Gold und Funde vergehen."
		$Result/Caption.text = "%s\n\n+%d Erinnerungen   ·   Gesamt %d\n%s\n%s\nEnter oder A   ·   Zum Glockenturm" % [heading,RunManager.payout(),GameState.memories,note,SaveManager.warning]
	$Result.show()
	menu.hide()
	sync_pause.call_deferred()

func _input(event: InputEvent) -> void:
	if builds and builds.visible:
		if builds.viewing and (event.is_action_pressed("toggle_build") or event.is_action_pressed("ui_cancel")):
			builds.close()
			get_viewport().set_input_as_handled()
		elif builds.pending and event.is_action_pressed("ui_cancel"):
			builds.back()
			get_viewport().set_input_as_handled()
		return
	if station and station.visible:
		return
	if builds and event.is_action_pressed("toggle_build") and not chart.visible and not menu.visible and not $Result.visible:
		builds.overview()
		get_viewport().set_input_as_handled()
		return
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
		if $Room is OldTown and $Result.visible:
			get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
		else:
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
	if actor.build:
		if index == 3:
			actor.build.executor.special()
		else:
			cooldown /= actor.build.multiplier("haste") + 0.1 * actor.status.count(&"rage")
	if index == 3 and weapon.returning:
		var spear := ReturningSpear.new()
		actor.get_parent().add_child(spear)
		spear.launch(actor,weapon)
		return
	var box := HitboxComponent.create(actor, actor.facing, weapon.reach[index], weapon.arc[index], actor.stats.roll(weapon.damage[index]), weapon.push[index])
	box.kind = "special" if index == 3 else "attack"
~~~

## scripts/player/dash_controller.gd

~~~
class_name DashController
extends Node

var infinite := false
var maximum := 2
var charges := 2
var remaining := 0.0
var window := 0.0
var refill := 0.0
var direction := Vector2.ZERO

func update(actor: Fighter, movement: Vector2, dt: float) -> Vector2:
	remaining = maxf(0, remaining - dt)
	window = maxf(0, window - dt)
	if infinite:
		charges = maximum
	if charges < maximum:
		refill += dt
		if refill >= 1.1:
			charges += 1
			refill = 0
	if Input.is_action_just_pressed("dash") and charges > 0 and remaining == 0:
		charges -= 1
		direction = movement.normalized() if movement.length() else actor.facing
		remaining = 0.16
		if actor.build:
			actor.build.executor.fire("dash",actor)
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


var max_ammo := 3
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
	if build and Input.is_action_just_pressed("ultimate"):
		build.call_power()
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
	draw_string(font, Vector2(-115,-34),target.prize(),HORIZONTAL_ALIGNMENT_CENTER,230,16,tint)
	if near and unlocked:
		draw_string(font,Vector2(-95,65),"E / A   •   Betreten",HORIZONTAL_ALIGNMENT_CENTER,190,20,tint)
~~~

## scripts/rooms/old_town.gd

~~~
class_name OldTown
extends "res://scripts/rooms/arena.gd"

signal completed
signal station_requested
var boss: Revenant
var stock: Array[String] = []
var service_result := ""
const SPECIAL := {
	"mini": preload("res://scenes/rooms/old_town/graveyard.tscn"),
	"boss": preload("res://scenes/rooms/old_town/cathedral_gate.tscn"),
	"rest": preload("res://scenes/rooms/old_town/rest.tscn"),
	"treasure": preload("res://scenes/rooms/old_town/treasure.tscn"),
	"shop": preload("res://scenes/rooms/old_town/shop.tscn"),
	"event": preload("res://scenes/rooms/old_town/event.tscn")
}
var catalog: Dictionary[String,EnemyData] = {}
const LAYOUTS := [
	preload("res://scenes/rooms/old_town/alley.tscn"),
	preload("res://scenes/rooms/old_town/court.tscn"),
	preload("res://scenes/rooms/old_town/market.tscn")
]
var layout: Node2D
var doors: Array[TownDoor] = []
var enemies: Array[Revenant] = []
var warnings: Array[Line2D] = []
var build := BuildManager.new()
var wave := 0
var delay := 0.0
var lamp: GasLamp

func _ready() -> void:
	for file: String in ResourceLoader.list_directory("res://data/enemies/"):
		if file.ends_with(".tres"):
			catalog[file.get_basename()] = load("res://data/enemies/"+file)
	RunManager.begin()
	hero = PLAYER.instantiate()
	$Entities.add_child(hero)
	GameState.apply_to(hero)
	add_child(build)
	build.setup(self)
	enter()

func enter() -> void:
	clear_warnings()
	build.executor.reset_room()
	if layout:
		layout.free()
		for child: Node in $Entities.get_children():
			if child != hero:
				child.free()
	doors.clear()
	enemies.clear()
	boss = null
	stock.clear()
	service_result = ""
	var scene: PackedScene = SPECIAL.get(RunManager.current.kind,LAYOUTS[RunManager.current.layout])
	layout = scene.instantiate()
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
	hero.ammo = hero.max_ammo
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
	if RunManager.current.peaceful():
		lamp.hide()
		var station := preload("res://scripts/rooms/station.gd").new()
		station.position = layout.get_node("Station").position
		layout.add_child(station)
		delay = 0
	else:
		lamp.visible = not RunManager.current.kind in ["mini","boss"]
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
	var types := RunManager.current.roster[wave]
	wave += 1
	for i: int in slots.size():
		var at: Vector2 = layout.get_node("Spawn%d" % slots[i]).position
		spawn(types[i],at,RunManager.current.kind == "elite" and i == 0)
	foe = enemies.front()

func spawn(id: String, at: Vector2, enhanced := false, summoned := false) -> Revenant:
	var enemy := ENEMY.instantiate() as Revenant
	enemy.data = catalog[id].duplicate() as EnemyData
	var data := enemy.data
	if enhanced:
		data.elite = true
		data.armor += 50
		data.life = ceili(data.life*1.5)
		data.damage = roundi(data.damage*1.2)
		data.warning *= 0.9
	if "hunger" in GameState.bells:
		data.damage = roundi(data.damage*1.2)
	if "iron" in GameState.bells:
		data.armor += 20
	if not data.second.is_empty():
		boss = enemy
		if "wrath" in GameState.bells:
			data.warning *= 0.75
	enemy.minion = summoned
	enemy.position = at
	enemy.target = hero
	enemy.paths = paths
	$Entities.add_child(enemy)
	enemy.build = build
	enemy.health.setup(roundi(data.life*build.multiplier("enemy_hp")),data.armor,data.elite)
	enemies.append(enemy)
	enemy.health.died.connect(on_kill.bind(enemy))
	return enemy

func minions() -> int:
	var count := 0
	for unit: Revenant in enemies:
		if unit.minion:
			count += 1
	return count

func summon_point() -> Vector2:
	var best := Vector2.ZERO
	var score := -1.0
	for slot: int in 4:
		var point: Vector2 = layout.get_node("Spawn%d" % slot).position
		var distance := hero.position.distance_to(point)
		for unit: Revenant in enemies:
			distance = minf(distance,unit.position.distance_to(point))
		if distance > score:
			score = distance
			best = point
	return best

func summon(at: Vector2) -> void:
	if not RunManager.cleared and minions() < 3:
		spawn("revenant",at,false,true)

func on_kill(enemy: Revenant) -> void:
	enemies.erase(enemy)
	if boss == enemy:
		boss = null
	build.executor.killed(enemy)
	if RunManager.cleared:
		return
	if not enemies.is_empty():
		foe = enemies.front()
		return
	foe = null
	if wave < RunManager.current.waves.size():
		announce(1.15)
	else:
		finish_room()

func finish_room(extra := "") -> void:
	if RunManager.cleared or hero.health.current <= 0:
		return
	clear_warnings()
	RunManager.claim(hero)
	if service_result != "":
		RunManager.receipt = service_result
	delay = 0
	lamp.hide()
	for door: TownDoor in doors:
		door.unlocked = true
		door.queue_redraw()
	if not doors.is_empty():
		var offer := extra if extra else RunManager.current.bonus
		if offer:
			build.offer(offer)
	else:
		completed.emit()

func skip() -> void:
	if RunManager.cleared:
		return
	for enemy: Revenant in enemies:
		enemy.cancel_preview()
		enemy.queue_free()
	enemies.clear()
	foe = null
	boss = null
	finish_room()

func _physics_process(dt: float) -> void:
	if hero.health.current <= 0:
		return
	if RunManager.expired:
		return
	if "short" in GameState.bells:
		RunManager.remaining = maxf(0,RunManager.remaining-dt)
		if RunManager.remaining <= 0:
			RunManager.expired = true
			EventBus.finished.emit()
			return
	if not build.choices.is_empty():
		return
	if RunManager.cleared:
		for door: TownDoor in doors:
			door.near = hero.position.distance_to(door.position) < 88
			door.queue_redraw()
			if door.near and Input.is_action_just_pressed("interact") and RunManager.advance(door.target):
				enter()
				return
	elif RunManager.current.peaceful():
		if Input.is_action_just_pressed("interact") and hero.position.distance_to(layout.get_node("Station").position) <= 115:
			station_requested.emit()
	elif delay > 0:
		delay -= dt
		for ring: Line2D in warnings:
			ring.scale = Vector2.ONE * (0.8 + delay * 0.6)
		if delay <= 0:
			spawn_wave()
	elif lamp.visible:
		lamp.tick(dt,hero)
~~~

## scripts/rooms/station.gd

~~~
extends Node2D

func _process(_delta: float) -> void:
	if RunManager.cleared:
		hide()

func _draw() -> void:
	var kind := RunManager.current.kind
	var tint := Color("71e4c8") if kind == "rest" else Color("f6ce88")
	draw_circle(Vector2.ZERO,110,Color("d4b67016"))
	draw_circle(Vector2.ZERO,110,tint,false,2)
	draw_rect(Rect2(-48,-35,96,55),Color("373148"))
	draw_rect(Rect2(-48,-35,96,55),tint,false,3)
	if kind == "treasure":
		draw_line(Vector2(-48,-9),Vector2(48,-9),tint,4)
		draw_circle(Vector2(0,-9),9,tint)
	elif kind == "rest":
		draw_line(Vector2(0,-26),Vector2(0,12),tint,8)
		draw_line(Vector2(-18,-7),Vector2(18,-7),tint,8)
	else:
		draw_string(ThemeDB.fallback_font,Vector2(-40,5),"?" if kind == "event" else "G",HORIZONTAL_ALIGNMENT_CENTER,80,34,tint)
	draw_string(ThemeDB.fallback_font,Vector2(-160,-65),RunManager.current.title(),HORIZONTAL_ALIGNMENT_CENTER,320,26,tint)
	draw_string(ThemeDB.fallback_font,Vector2(-160,66),"E / A   ·   Benutzen",HORIZONTAL_ALIGNMENT_CENTER,320,21,Color.WHITE)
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
	var kind := "fight"
	var event_id := 0
	var roster: Array[PackedStringArray] = []
	var depth: int
	var lane: int
	var layout: int
	var reward: int
	var bonus := ""
	var waves: Array[PackedInt32Array] = []
	var exits: Array[Stop] = []
	var visited := false

	func title() -> String:
		return {"elite":"Elite","mini":"Kirchengrimm","boss":"Domtor","shop":"Nachtmarkt","event":"Begegnung","rest":"Zuflucht","treasure":"Schatz","curse":"Fluch"}.get(kind,NAMES[layout])

	func peaceful() -> bool:
		return kind in ["shop","event","rest","treasure"]

	func factor() -> int:
		return 2 if kind in ["curse","elite","mini"] else 1

	func base_prize() -> String:
		if peaceful():
			return {"event":"Entscheidung","shop":"Handel","rest":"Heilung / Stufe","treasure":"Freie Wahl"}[kind]
		if factor() == 2:
			return ["+%d Gold" % (2*RunManager.gold_value()),"+30 Max-LP","+20 % Schaden"][reward]
		if reward == 0:
			return "+%d Gold" % RunManager.gold_value()
		return REWARDS[reward]

	func prize() -> String:
		return base_prize() + (" · " + bonus if bonus != "" else "")

static func generate() -> Array[Array]:
	var rows: Array[Array] = []
	var length := RNG.map.randi_range(8,12)
	for depth: int in range(length + 1):
		var row: Array[Stop] = []
		var width := RNG.map.randi_range(2,3)
		if depth in [0,length,length >> 1]:
			width = 1
		elif depth == length-1:
			width = 2
		elif depth in [2,3]:
			width = 3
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
			if depth < length:
				node.bonus = "Relikt" if depth in [2,6] else ("Stufe" if depth == 4 else "Segen")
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
			configure(node,length)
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

static func configure(node: Stop, length: int) -> void:
	var depth := node.depth
	var lane := node.lane
	if depth == length:
		node.kind = "boss"
	elif depth == (length >> 1):
		node.kind = "mini"
	elif depth == length-1:
		node.kind = ["rest","shop"][lane]
	elif depth == 1 and lane == 1:
		node.kind = "event"
	elif depth == 2:
		node.kind = ["fight","shop","elite"][lane]
	elif depth == 3:
		node.kind = ["fight","treasure","curse"][lane]
	elif depth > 3 and lane > 0:
		node.kind = ["elite","event","curse","treasure","shop"][RNG.map.randi_range(0,4)]
	node.event_id = RNG.map.randi_range(0,1)
	if depth == 0:
		node.reward = 0
	if node.peaceful():
		node.reward = -1
		node.waves.clear()
		node.bonus = ""
		return
	if node.kind in ["mini","boss"]:
		node.waves.clear()
		node.waves.append(PackedInt32Array([0]))
		node.roster.append(PackedStringArray(["church_grim" if node.kind == "mini" else "ancient_vampire"]))
		if node.kind == "mini":
			node.bonus = "Relikt"
		return
	if node.kind == "curse":
		node.waves.append(PackedInt32Array([0,1,2,3]))
		node.bonus = "Relikt"
	for wave: PackedInt32Array in node.waves:
		var types := PackedStringArray()
		for slot: int in wave:
			var pool := ["revenant","will_o_wisp","grave_guard","nightmare"]
			var pick := RNG.encounters.randi_range(0,mini(3,depth))
			if pick == 3 and "nightmare" in types:
				pick = 0
			types.append(pool[pick])
		node.roster.append(types)
~~~

## scripts/story/dialogue_hook.gd

~~~
class_name DialogueHook
extends RefCounted

static func request(_event: StringName) -> void:
	pass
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
	if actor is Revenant:
		color = actor.data.tint
		if actor.data.elite:
			draw_circle(Vector2(0,-29),36,Color("f1ca76"),false,3)
		if actor.data.title != "Wiedergänger" or actor.data.elite:
			var title: String = ("Elite · " if actor.data.elite and actor.data.second.is_empty() else "") + actor.data.title
			draw_string(ThemeDB.fallback_font,Vector2(-130,-109),title,HORIZONTAL_ALIGNMENT_CENTER,260,16,color.lightened(0.35))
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
	if actor is Revenant:
		var enemy := actor as Revenant
		match enemy.data.patterns[0]:
			"shot":
				draw_circle(Vector2(0,-35),26,Color("beadff66"))
				draw_circle(Vector2(0,-35),7,Color.WHITE)
			"smash":
				draw_rect(Rect2(-25,-38,50,24),color.lightened(0.25))
				draw_line(Vector2(-21,-43),Vector2(21,-43),Color("0f1522"),5)
			"summon":
				for side_sign: int in [-1,1]:
					draw_line(Vector2(side_sign*7,-49),Vector2(side_sign*17,-68),color,6)
					draw_circle(Vector2(side_sign*25,-26),6,Color("f8b4e1"))
			"charge":
				draw_circle(Vector2(0,-19),26,color.darkened(0.35))
				for side_sign: int in [-1,1]:
					draw_colored_polygon(PackedVector2Array([Vector2(0,-39),Vector2(side_sign*19,-63),Vector2(side_sign*20,-28)]),color)
				draw_line(Vector2(-7,-41),Vector2(7,-41),Color("fff0b0"),4)
			"blink":
				for side_sign: int in [-1,1]:
					var span := 54 if enemy.pattern.phase == 2 else 32
					draw_colored_polygon(PackedVector2Array([Vector2(0,-32),Vector2(side_sign*span,-58),Vector2(side_sign*38,4)]),color.darkened(0.15))
				draw_circle(Vector2(0,-45),11,Color("e5c4ba"))
	var front := actor.facing
	var side := front.orthogonal()
	draw_colored_polygon(PackedVector2Array([front*27, front*8+side*7, front*8-side*7]), Color("fff3db"))
	if hero:
		var spear := hero.attack.weapon.returning
		draw_line(side*18-front*(35 if spear else 0), side*20+front*(72 if spear else 33), Color("eee3cb"), 4)
		if hero.attack.windup > 0:
			if spear:
				draw_line(Vector2.ZERO,front*hero.attack.weapon.reach[3],Color("7ef6d4"),2)
			else:
				draw_circle(Vector2.ZERO, 154, Color("7ef6d4"), false, 2)
		if hero.dash.remaining > 0:
			draw_line(Vector2.ZERO, -hero.dash.direction * 55, Color("59eacd70"), 18)
	for i: int in actor.status.count(&"mark"):
		draw_circle(Vector2(-10+i*10,-63),4,Color("ffe7a2"))
	var marks := ""
	for kind: String in ["poison","burn","frost","vulnerable","weak","rage"]:
		var n := actor.status.count(kind)
		if n > 0:
			var names := {"poison":"Gift","burn":"Glut","frost":"Frost","vulnerable":"Mal","weak":"Schwäche","rage":"Wut"}
			marks += "%s %d  " % [names[kind],n]
	if marks != "":
		draw_string(ThemeDB.fallback_font,Vector2(-120,-92),marks,HORIZONTAL_ALIGNMENT_CENTER,240,16,Color("ffe5a0"))
	var hp := actor.health
	bar(-78, float(hp.current)/hp.maximum, color)
	if hp.max_armor > 0:
		bar(-85, float(hp.armor)/hp.max_armor, Color("ffce68"))

func bar(y: int, ratio: float, color: Color) -> void:
	draw_rect(Rect2(-23,y,46,5),Color("0c0d13"))
	if ratio > 0:
		draw_rect(Rect2(-22,y+1,44*ratio,3),color)
~~~

## tests/builds/builds.gd

~~~
extends Node

var items: Dictionary[String,BuildItem] = {}
var build: BuildManager
var room: OldTown

func give(id: String) -> void:
	var ok := build.equip(build.make_entry(items[id]),true)
	assert(ok,id)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	build = room.build
	var hero := room.hero
	var patrons: Dictionary = {}
	for item: BuildItem in build.catalog:
		items[item.resource_path.get_file().get_basename()] = item
		assert(not item.effects.is_empty() and not build.make_entry(item).info().contains("{"))
		if item.slot not in ["Duo","Relikt"]:
			patrons[item.patron] = patrons.get(item.patron,0)+1
	assert(items.size() == 30 and patrons.size() == 6)
	for n: int in patrons.values():
		assert(n == 3)
	for duo: String in ["sleet","hunt","alchemy","thaw"]:
		assert(not build.eligible(items[duo]))
	for i: int in 60:
		build.offer("Segen")
		assert(build.choices.size() == 3)
		var unique := {}
		for entry: BuildManager.Entry in build.choices:
			assert(entry.item.slot not in ["Relikt","Duo"])
			unique[entry.item] = true
		assert(unique.size() == 3)
	give("fang")
	assert(not build.eligible(items.alchemy))
	give("embers")
	build.offer("Segen")
	assert(build.choices[0].item == items.alchemy)
	give("alchemy")
	give("ice")
	give("thaw")
	give("sky")
	give("sleet")
	give("wind_ride")
	give("carrion")
	give("hunt")
	var old := build.owned(items.fang)
	var replacement := build.make_entry(items.thunder,2)
	assert(not build.equip(replacement))
	main.builds.choose(replacement)
	assert(main.builds.pending and build.owned(items.fang) == old)
	main.builds.confirm()
	assert(build.owned(items.thunder) and not build.owned(items.fang))
	give("thunder")
	assert(build.owned(items.thunder).level == 2 and build.owned(items.thunder).tier == 2)
	give("watch")
	assert(hero.dash.maximum == 3 and hero.health.maximum == 80)
	give("mirror")
	assert(hero.max_ammo == 5 and hero.ammo == 5 and build.stat("haste") == -15)
	give("vial")
	give("heart")
	give("gloves")
	give("rosary")
	give("ducat")
	give("whistle")
	assert(RunManager.gold_value() == 70)
	assert(hero.health.maximum == 140 and hero.stats.speed == 221 and build.stat("gold") == 75)
	assert(not build.eligible(items.watch))
	give("sun")
	give("roots")
	give("wild_hunt")
	await frames(55)
	var foe := room.foe
	assert(foe.health.maximum == 54)
	foe.health.setup(1000)
	foe.stagger(8)
	var fx := build.executor
	fx.inflict(foe,"poison",1,4)
	assert(foe.status.count(&"poison") == 2)
	fx.inflict(foe,"burn",1,4)
	assert(foe.health.current == 972)
	fx.inflict(foe,"frost",1,4)
	assert(foe.health.current == 940)
	fx.fire("dash",hero)
	assert(hero.status.count(&"rage") == 2)
	fx.inflict(foe,"weak",1,4)
	build.strike(foe,100,Vector2.ZERO,"attack")
	assert(foe.health.current == 768)
	hero.health.current = 80
	build.charge = 100
	Input.action_press("ultimate")
	await frames(3)
	Input.action_release("ultimate")
	assert(build.charge < 100 and hero.health.current == 91)
	await frames(33)
	assert(foe.health.current < 768)
	give("embers")
	foe.position = hero.position + Vector2(60,0)
	fx.special()
	await frames(3)
	assert(foe.status.count(&"burn") >= 2)
	main.builds.overview()
	assert(get_tree().paused)
	main.builds.close()
	assert(not get_tree().paused)
	print("PASS: 18 blessings, 4 duo gates, 8 relics, replacement, levels, stacks, reactions, ultimate, fields, overview")
	get_tree().quit()
~~~

## tests/builds/builds.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/builds/builds.gd" id="1"]
[node name="BuildTest" type="Node"]
script = ExtResource("1")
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

## tests/content/encounters.gd

~~~
extends Node

var main: Node
var room: OldTown
var hero: Hunter
var station: StationMenu

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func visit(kind: String) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return
	assert(false,kind)

func accept() -> void:
	assert(room.build.choices.size() == 3)
	main.builds.choose(room.build.choices.front())
	if main.builds.pending:
		main.builds.confirm()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	station = main.station
	room = main.get_node("Room")
	hero = room.hero
	await frames(2)
	visit("shop")
	station.open()
	station.choose("power")
	assert(RunManager.gold == 0 and hero.stats.power == 1)
	RunManager.gold = 200
	hero.health.current = 40
	station.refresh()
	station.choose("tonic")
	station.choose("tonic")
	assert(hero.health.current == 75 and RunManager.gold == 175)
	station.choose("power")
	assert(is_equal_approx(hero.stats.power,1.15))
	station.choose("blessing")
	accept()
	assert(station.visible and get_tree().paused and RunManager.gold == 75)
	station.choose("relic")
	accept()
	assert(RunManager.gold == 0)
	station.choose("leave")
	assert(RunManager.cleared and not get_tree().paused)
	visit("event")
	RunManager.current.event_id = 0
	var before := hero.health.current
	station.open()
	station.choose("blood")
	accept()
	assert(hero.health.current == before-20)
	visit("event")
	RunManager.current.event_id = 1
	before = hero.health.maximum
	station.open()
	station.choose("bargain")
	assert(hero.health.maximum == before-10 and RunManager.gold == 100)
	visit("rest")
	hero.health.current = 1
	station.open()
	station.choose("rest")
	assert(hero.health.current == 1+ceili(hero.health.maximum*0.5))
	visit("treasure")
	station.open()
	station.choose("relic")
	accept()
	visit("curse")
	assert(RunManager.current.factor() == 2 and RunManager.current.waves.size() == 3)
	visit("elite")
	await frames(55)
	assert(room.foe.health.elite and room.foe.health.armor >= 50)
	hero.health.invincible = true
	for id: String in ["will_o_wisp","grave_guard","nightmare"]:
		visit("elite")
		room.clear_warnings()
		room.delay = 0
		hero.position = Vector2(640,365)
		var unit := room.spawn(id,Vector2(550,365),true)
		assert(unit.health.elite and unit.health.armor >= 50)
		unit.timer = 0
		await frames(5)
		assert(unit.state == Revenant.State.TELEGRAPH)
		assert(not unit.pattern.warnings.is_empty())
		await frames(60)
		match id:
			"will_o_wisp":
				assert(unit.pattern.kind == "shot" and unit.pattern.headings.size() == 3)
			"grave_guard": assert(unit.pattern.kind == "smash")
			"nightmare":
				assert(room.minions() == 1)
				for i: int in 5:
					room.summon(room.summon_point())
				assert(room.minions() == 3)
	main.menu.jump_to(main,room,"mini")
	await frames(55)
	assert(room.boss.data.title == "Kirchengrimm")
	assert(main.menu.list.size.y < 695)
	for kind: String in ["mini","boss"]:
		visit(kind)
		await frames(55)
		var boss := room.boss
		assert(boss.pattern.phase == 1)
		for phase: int in [1,2]:
			if phase == 2:
				boss.health.current = floori(boss.health.maximum*0.5)
				boss.pattern.update_phase(boss)
			assert(boss.pattern.phase == phase)
			var sequence := boss.data.patterns if phase == 1 else boss.data.second
			for i: int in sequence.size():
				boss.position = Vector2(640,260)
				hero.position = Vector2(640,350)
				boss.pattern.index = i
				boss.facing = Vector2.DOWN
				boss.state = Revenant.State.TELEGRAPH
				boss.timer = 0.1
				boss.pattern.prepare(boss)
				assert(not boss.pattern.warnings.is_empty())
				await frames(10)
				assert(boss.state == Revenant.State.ATTACK)
				if sequence[i] == "spiral" or sequence[i] == "claws":
					await frames(77)
				boss.cancel_preview()
		if kind == "boss":
			assert(room.minions() >= 1)
			boss.receive(9999,Vector2.ZERO)
			assert(not RunManager.cleared)
			for unit: Revenant in room.enemies.duplicate():
				unit.receive(9999,Vector2.ZERO)
			await frames(3)
			assert(main.get_node("Result").visible)
	print("PASS: shop stock, event prices, rest, treasure, curse, elite, both boss phases, summons and victory")
	get_tree().quit()
~~~

## tests/content/encounters.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/content/encounters.gd" id="1"]
[node name="EncounterTest" type="Node"]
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
	var kinds := {}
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
			kinds[node.kind] = true
			assert(node.waves.size() == node.roster.size())
			assert(node.peaceful() == node.waves.is_empty())
			result += str(node.kind,node.event_id,node.layout,node.reward,node.waves,node.roster)
			for next: MapGenerator.Stop in node.exits:
				assert(next.depth == node.depth+1)
				result += str(next.lane)
	assert(kinds.size() == 9)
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
		assert(node.depth == depth and room.hero == hero and hero.ammo == hero.max_ammo)
		assert(not RunManager.cleared)
		if node.peaceful():
			hero.position = room.layout.get_node("Station").position
			Input.action_press("interact")
			await frames(2)
			Input.action_release("interact")
			assert(main.station.visible and get_tree().paused)
			match node.kind:
				"shop": main.station.choose("leave")
				"rest": main.station.choose("upgrade")
				"treasure":
					main.station.choose("coins")
					gold += 80
				"event":
					if node.event_id == 0:
						main.station.choose("leave")
					else:
						main.station.choose("gift")
						gold += 15
		else:
			assert(not room.warnings.is_empty())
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
			0: gold += RunManager.gold_value()*node.factor()
			1: hp += 15*node.factor()
			2: power += 0.1*node.factor()
		assert(RunManager.gold == gold and hero.health.maximum == hp and is_equal_approx(hero.stats.power,power))
		if room.doors.is_empty():
			assert(main.get_node("Result").visible)
			break
		if not node.peaceful() or node.kind == "rest":
			assert(room.build.choices.size() == 3)
			main.builds.choose(room.build.choices[0])
			if main.builds.pending:
				main.builds.confirm()
		assert(not main.builds.visible)
		hp = hero.health.maximum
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

## tests/meta/profile.gd

~~~
extends Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func return_to_tower(main: Node) -> void:
	var event := InputEventAction.new()
	event.action = &"interact"
	event.pressed = true
	main._unhandled_input(event)
	await get_tree().scene_changed
	assert(get_tree().current_scene.name == "ClockTower")
	assert(not get_tree().paused and RunManager.gold == 0 and RunManager.rows.is_empty())

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var folder := "user://" if "--user-test" in OS.get_cmdline_user_args() else "res://.godot/"
	SaveManager.path = folder+"meta_test_%d_%d.json" % [OS.get_process_id(),Time.get_ticks_usec()]
	assert(not FileAccess.file_exists(SaveManager.path))
	await get_tree().process_frame
	var tower := preload("res://scenes/hub/clock_tower.tscn").instantiate()
	get_tree().root.add_child(tower)
	get_tree().current_scene = tower
	await frames(2)
	assert(GameState.memories == 0 and GameState.talents.size() == 7 and GameState.modifiers.size() == 7)
	GameState.toggle("short")
	assert(GameState.bells.is_empty())
	tower.open(0)
	tower.purchase("blood")
	assert(GameState.level("blood") == 0)
	tower.close()
	tower.open(1)
	tower.select("spear")
	tower.close()
	tower.open(2)
	tower.close()
	tower.open(3)
	await get_tree().scene_changed
	var main := get_tree().current_scene
	var town := main.get_node("Room") as OldTown
	main.hitstop_enabled = false
	await frames(55)
	assert(town.hero.attack.weapon.returning)
	town.foe.position = town.hero.position + Vector2(180,0)
	town.foe.stagger(5)
	town.foe.health.setup(250)
	town.hero.stats.crit = 0
	town.hero.facing = Vector2.RIGHT
	Input.action_press("special")
	await frames(2)
	Input.action_release("special")
	await frames(85)
	assert(town.foe.health.current == 160)
	town.skip()
	main.builds.choose(town.build.choices[0])
	town.hero.receive(9999,Vector2.ZERO)
	await frames(3)
	assert(GameState.memories == 5 and GameState.runs == 1 and GameState.wins == 0)
	RunManager.finish(false)
	assert(GameState.memories == 5)
	await return_to_tower(main)
	tower = get_tree().current_scene
	tower.open(3)
	await get_tree().scene_changed
	main = get_tree().current_scene
	town = main.get_node("Room")
	for row: Array in RunManager.rows:
		town.skip()
		if town.doors.is_empty():
			break
		if not town.build.choices.is_empty():
			main.builds.choose(town.build.choices[0])
		if main.builds.pending:
			main.builds.confirm()
		assert(RunManager.advance(town.doors[0].target))
		town.enter()
	assert(GameState.wins == 1 and GameState.memories == 30 + 5*RunManager.rows.size())
	await return_to_tower(main)
	GameState.memories = 1000
	tower = get_tree().current_scene
	tower.open(0)
	for id: String in GameState.talents:
		tower.purchase(id)
	tower.purchase("blood")
	var balance := GameState.memories
	assert(balance == 750)
	tower.close()
	tower.open(2)
	for id: String in GameState.modifiers:
		tower.ring(id)
	tower.close()
	GameState.load_profile()
	assert(GameState.memories == balance and GameState.weapon == "spear" and GameState.points() == 11)
	assert(GameState.runs == 2 and GameState.wins == 1)
	tower.open(3)
	await get_tree().scene_changed
	main = get_tree().current_scene
	town = main.get_node("Room")
	await frames(60)
	assert(town.hero.health.maximum == 120 and town.hero.health.lives == 0)
	assert(town.hero.dash.maximum == 3 and RunManager.gold == 15)
	for item: BuildItem in town.build.catalog:
		if item.title == "Gesprungene Taschenuhr":
			town.build.equip(town.build.make_entry(item))
	assert(town.hero.dash.maximum == 4)
	RunManager.base_memories = 10
	assert(RunManager.payout() == 21)
	RunManager.base_memories = 0
	assert(RunManager.current.waves.size() == 3 and town.foe.health.armor == 20)
	assert(town.foe.data.damage == 17 and RunManager.remaining < 480)
	RunManager.remaining = 0.001
	await frames(4)
	assert(RunManager.expired and main.get_node("Result").visible)
	await return_to_tower(main)
	tower = get_tree().current_scene
	tower.open(0)
	tower.reset_talents()
	assert(GameState.memories == balance)
	tower.reset_talents()
	assert(GameState.memories == 1000 and not "broken" in GameState.bells)
	GameState.load_profile()
	assert(GameState.ranks.is_empty())
	GameState.persist()
	var file := FileAccess.open(SaveManager.path,FileAccess.WRITE)
	file.store_string("invalid")
	file.close()
	GameState.load_profile()
	assert(GameState.memories == 1000 and not SaveManager.warning.is_empty())
	for suffix: String in ["",".bak"]:
		assert(DirAccess.remove_absolute(SaveManager.path+suffix) == OK)
	print("PASS: tower spear death victory memories talents bells timeout refund reload backup")
	get_tree().quit()
~~~

## tests/meta/profile.tscn

~~~
[gd_scene format=3]
[ext_resource type="Script" path="res://tests/meta/profile.gd" id="1"]
[node name="ProfileTest" type="Node"]
script = ExtResource("1")
~~~

## ui/build_menu.gd

~~~
class_name BuildMenu
extends CanvasLayer

signal visibility_updated
var build: BuildManager
var page := Control.new()
var viewing := false
var pending: BuildManager.Entry
var debug_choice := false

func setup(manager: BuildManager) -> void:
	layer = 6
	build = manager
	build.offer_ready.connect(offer)
	build.changed.connect(close)
	hide()
	add_child(page)

func clear(title: String) -> void:
	for child: Node in page.get_children():
		page.remove_child(child)
		child.queue_free()
	var bg := ColorRect.new()
	bg.color = Color("0d1120f7")
	bg.size = Vector2(1280,720)
	page.add_child(bg)
	text(title,Vector2(70,50),Vector2(1140,60),32,"f4d293")
	show()
	visibility_updated.emit()

func text(value: String, at: Vector2, dimensions: Vector2, size: int, tint: String) -> Label:
	var label := Label.new()
	label.position = at
	label.size = dimensions
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",Color(tint))
	page.add_child(label)
	return label

func button(title: String, at: Vector2, dimensions: Vector2, action: Callable) -> Button:
	var btn := Button.new()
	btn.text = title
	btn.position = at
	btn.size = dimensions
	btn.add_theme_font_size_override("font_size",19)
	btn.pressed.connect(action)
	page.add_child(btn)
	return btn

func close() -> void:
	viewing = false
	pending = null
	debug_choice = false
	hide()
	visibility_updated.emit()

func offer() -> void:
	viewing = false
	pending = null
	clear("Wähle ein Relikt" if build.choices[0].item.slot == "Relikt" else "Die alten Mächte   /   Wähle einen Segen")
	var colors := ["d2d7de","81cbff","d3a2ff","ffc564"]
	for i: int in build.choices.size():
		var entry := build.choices[i]
		var item := entry.item
		var anchor := Vector2(68 + i*388,155)
		var panel := ColorRect.new()
		panel.position = anchor
		panel.size = Vector2(368,390)
		panel.color = Color("1c2537")
		page.add_child(panel)
		text(item.patron if item.patron else "Fundstück",anchor+Vector2(12,28),Vector2(344,42),18,"87e4d1")
		text(item.title,anchor+Vector2(12,83),Vector2(344,72),23,"fff1d2")
		text(entry.label(),anchor+Vector2(12,161),Vector2(344,50),17,colors[entry.tier])
		text(entry.info(),anchor+Vector2(30,218),Vector2(308,114),18,"e2e8ef")
		var old := build.conflict(item)
		if old:
			text("Ersetzt " + old.item.title,anchor+Vector2(12,334),Vector2(344,48),16,"ffab91")
		var btn := button("Verbessern" if build.owned(item) else "Wählen",anchor+Vector2(0,406),Vector2(368,56),choose.bind(entry))
		if i == 0:
			btn.grab_focus()

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear("Segen im Slot %s ersetzen?" % entry.item.slot)
	for i: int in 2:
		var candidate: BuildManager.Entry = [old,entry][i]
		var x := 100 + 560*i
		text("Bisher" if i == 0 else "Neu",Vector2(x,180),Vector2(520,50),19,"81d9c6")
		text(candidate.item.title,Vector2(x,230),Vector2(520,70),26,"f5d894")
		text(candidate.label()+"\n\n"+candidate.info(),Vector2(x,310),Vector2(520,185),20,"dce2f3")
	button("Zurück",Vector2(200,535),Vector2(320,56),back).grab_focus()
	button("Ersetzen",Vector2(760,535),Vector2(320,56),confirm)

func back() -> void:
	if debug_choice:
		close()
	else:
		offer()

func confirm() -> void:
	build.equip(pending,true)

func overview() -> void:
	viewing = true
	clear("Elias Dorn   /   Segen und Relikte")
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(104,132)
	scroll.size = Vector2(1072,455)
	page.add_child(scroll)
	var list := VBoxContainer.new()
	scroll.add_child(list)
	if build.active.is_empty():
		text("Noch keine Funde in dieser Nacht.",Vector2(100,300),Vector2(1080,80),23,"dce2f3")
	for entry: BuildManager.Entry in build.active:
		var row := Label.new()
		row.custom_minimum_size = Vector2(1030,82)
		row.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.text = "%s   /   %s   ·   %s\n%s" % [entry.item.title,entry.item.patron,entry.label(),entry.info()]
		row.add_theme_font_size_override("font_size",18)
		list.add_child(row)
	button("Zurück   ·   B",Vector2(470,615),Vector2(340,55),close).grab_focus()
~~~

## ui/debug.gd

~~~
extends CanvasLayer

var list := VBoxContainer.new()

func setup(main: Node, room: Node) -> void:
	hide()
	layer = 4
	var panel := PanelContainer.new()
	panel.position = Vector2(440,15)
	panel.custom_minimum_size.x = 400
	add_child(panel)
	panel.add_child(list)
	list.add_theme_constant_override("separation",2)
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
		var quick := HBoxContainer.new()
		list.add_child(quick)
		for id: String in ["mini","boss","shop"]:
			var jump := Button.new()
			jump.text = {"mini":"Kirchengrimm","boss":"Domtor","shop":"Shop"}[id]
			jump.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			quick.add_child(jump)
			jump.pressed.connect(jump_to.bind(main,room,id))
		var money := Button.new()
		money.text = "+100 Gold"
		quick.add_child(money)
		money.pressed.connect(func() -> void: RunManager.gold += 100)
		button("+100 Erinnerungen für diesen Lauf", func() -> void:
			RunManager.base_memories += 100
			title.text = "   Erinnerungen im Lauf   +%d" % RunManager.payout())
		button("Nacht beenden und abrechnen", main.end_duel)
		var items := OptionButton.new()
		list.add_child(items)
		for item: BuildItem in room.build.catalog:
			items.add_item(item.title+"   /   "+item.slot)
		button("Auswahl geben",func() -> void:
			var item: BuildItem = room.build.catalog[items.selected]
			if room.build.eligible(item):
				main.builds.debug_choice = true
				main.builds.choose(room.build.make_entry(item))
			else:
				title.text = "Fehlt oder bereits aktiv: " + item.patron)
		button("Anrufung aufladen",func() -> void: room.build.charge = 100)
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

func jump_to(main: Node, room: OldTown, kind: String) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
				node.visited = true
				RunManager.cleared = false
				room.enter()
				hide()
				main.sync_pause()
				return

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
var charge := ProgressBar.new()
var boss_bar := ProgressBar.new()
var boss_title := Label.new()
var meta := Label.new()
var summary := Label.new()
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
	charge.position = Vector2(54,629)
	charge.size = Vector2(174,6)
	charge.show_percentage = false
	var gold := StyleBoxFlat.new()
	gold.bg_color = Color("f6c963")
	charge.add_theme_stylebox_override("fill",gold)
	charge.hide()
	add_child(charge)
	label(summary,54,635,"","e6c982")
	label(progress,54,601,"","86eadb")
	label(guide,54,675,"LMT   Angriff       RMT   Special       Q   Silberkeil       Leertaste   Dash       F5   Neustart")
	if OS.is_debug_build():
		label(Label.new(),1100,675,"F1   Debug")
	label(meta,54,76,"","d5c5fc")
	meta.add_theme_font_size_override("font_size",15)
	boss_bar.position = Vector2(395,121)
	boss_bar.size = Vector2(490,12)
	boss_bar.show_percentage = false
	boss_bar.hide()
	add_child(boss_bar)
	label(boss_title,395,93,"","ffaf91")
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
	dash.text = "DASH    " + ("∞" if player.dash.infinite else "%d / %d" % [player.dash.charges,player.dash.maximum])
	ammo.text = "SILBERKEILE    " + ("∞" if player.infinite_cast else "%d / %d" % [player.ammo,player.max_ammo])

	if town:
		var node := RunManager.current
		meta.text = "Erinnerungen +%d   ·   Atemzüge %d   ·   Schläge %d" % [RunManager.payout(),player.health.lives,GameState.points()]
		if "short" in GameState.bells:
			meta.text += "   ·   %02d:%02d" % [floori(RunManager.remaining/60.0),int(RunManager.remaining)%60]
		place.text = "ALTSTADT   %02d/%02d   ·   %d Gold" % [node.depth+1, RunManager.rows.size(), RunManager.gold]
		guide.text = "Tab  Karte      E  Tür      Q  Silberkeil      Leertaste  Dash      F  Anrufung      B  Build      F5  Neue Nacht"
		var names := PackedStringArray()
		for entry: BuildManager.Entry in town.build.active:
			names.append(entry.item.title)
		charge.show()
		charge.value = town.build.charge
		summary.text = "Anrufung   %d %%     /     %s" % [int(town.build.charge),"   ·   ".join(names).left(80)]
		boss_bar.visible = is_instance_valid(town.boss)
		boss_title.visible = boss_bar.visible
		if boss_bar.visible:
			var boss := town.boss
			boss_bar.max_value = boss.health.maximum
			boss_bar.value = boss.health.current
			boss_title.text = "%s   /   Phase %d   ·   %d LP   ·   %d Rüstung" % [boss.data.title,boss.pattern.phase,boss.health.current,boss.health.armor]
		if RunManager.cleared:
			progress.text = "%s     /     %s erhalten     ·     Wähle eine Tür im Norden" % [node.title(), RunManager.receipt]
		elif node.peaceful():
			progress.text = "%s     /     Station in der Mitte mit E oder A benutzen" % node.title()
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
			draw_rect(Rect2(p+Vector2(-42,29),Vector2(84,56)),Color("111624"))
			caption(p+Vector2(0,44),node.title(),tint,12)
			caption(p+Vector2(0,62),node.base_prize(),tint,12)
			caption(p+Vector2(0,78),node.bonus,tint,12)
	draw_string(font,Vector2(65,656),"Doppelring   Standort       /       Türkis   Dein Weg       /       Gold   Nächste Türen                         Tab   Zurück",HORIZONTAL_ALIGNMENT_LEFT,-1,18,MINT)
~~~

## ui/station_menu.gd

~~~
class_name StationMenu
extends CanvasLayer

signal changed
var town: OldTown
var list := VBoxContainer.new()
var actions: Dictionary = {}
var last := ""

func setup(room: OldTown) -> void:
	town = room
	layer = 5
	hide()
	var veil := ColorRect.new()
	veil.size = Vector2(1280,720)
	veil.color = Color("0d1120ed")
	add_child(veil)
	list.position = Vector2(258,92)
	list.custom_minimum_size.x = 764
	list.add_theme_constant_override("separation",12)
	add_child(list)
	room.station_requested.connect(open)
	room.build.changed.connect(resume)

func resume() -> void:
	if visible:
		refresh()

func open() -> void:
	if RunManager.cleared:
		return
	last = ""
	show()
	refresh()
	changed.emit()

func line(value: String, size := 18) -> void:
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",Color("f4d293"))
	list.add_child(label)

func option(id: String, title: String, price := 0, enabled := true) -> void:
	var button := Button.new()
	var sold := id in town.stock
	button.text = title + ("   ·   Ausverkauft" if sold else ("   /   %d Gold" % price if price else ""))
	button.disabled = sold or price > RunManager.gold or not enabled
	button.custom_minimum_size.y = 48
	button.add_theme_font_size_override("font_size",18)
	list.add_child(button)
	if not button.disabled:
		if actions.is_empty():
			button.grab_focus()
		actions[id] = price
		button.pressed.connect(choose.bind(id))

func refresh() -> void:
	for child: Node in list.get_children():
		list.remove_child(child)
		child.queue_free()
	actions.clear()
	var hp := town.hero.health
	line(RunManager.current.title().to_upper(),30)
	line("%d Gold     /     %d von %d LP" % [RunManager.gold,hp.current,hp.maximum])
	match RunManager.current.kind:
		"shop":
			line("Marta, Nachtapothekerin   ·   Jede Ware einmal pro Besuch.")
			option("tonic","Nachtelixier   +35 LP",25,hp.current < hp.maximum)
			option("power","Silberschliff   +15 % Schaden",45)
			option("blessing","Segen auswählen",55)
			option("relic","Relikt auswählen",75,available_relics() >= 3)
			option("leave","Weiterziehen")
		"rest":
			line("Im Licht der letzten Kerze   ·   Eine Wahl")
			option("rest","50 % der maximalen LP heilen",0,hp.current < hp.maximum)
			option("upgrade","Einen Segen verbessern oder neu wählen")
		"treasure":
			line("Der vergessene Koffer   ·   Eine Wahl")
			option("relic","Relikt auswählen",0,available_relics() >= 3)
			option("coins","80 Gold nehmen")
		"event":
			if RunManager.current.event_id == 0:
				line("Der Blutpfand   ·   Eine Stimme aus dem Brunnen bietet einen Handel an.")
				option("blood","20 LP für eine Segensauswahl opfern",0,hp.current > 20)
				option("leave","Den Brunnen umgehen")
			else:
				line("Die blinde Münzerin   ·   Sie bietet dir ihren letzten Dukaten an.")
				option("bargain","10 maximale LP gegen 100 Gold tauschen",0,hp.maximum > 10)
				option("gift","Das Wechselgeld behalten   +15 Gold")
	if last:
		line(last)

func available_relics() -> int:
	var count := 0
	for item: BuildItem in town.build.catalog:
		if item.slot == "Relikt" and town.build.eligible(item):
			count += 1
	return count

func choose(id: String) -> void:
	if not visible or not actions.has(id) or town.build.choices.size() > 0 or RunManager.cleared:
		return
	var price: int = actions[id]
	if price > RunManager.gold:
		return
	actions.clear()
	RunManager.gold -= price
	var hp := town.hero.health
	var offer := ""
	last = ""
	match id:
		"tonic","rest":
			var amount := 35 if id == "tonic" else ceili(hp.maximum*0.5)
			var before := hp.current
			hp.current = mini(hp.maximum,hp.current+amount)
			last = "+%d LP" % (hp.current-before)
		"power":
			town.hero.stats.power += 0.15
			last = "+15 % Schaden"
		"blood":
			hp.current -= 20
			offer = "Segen"
		"bargain":
			hp.maximum -= 10
			hp.current = mini(hp.current,hp.maximum)
			RunManager.gold += 100
			last = "+100 Gold"
		"gift","coins":
			var amount := 15 if id == "gift" else 80
			RunManager.gold += amount
			last = "+%d Gold" % amount
		"upgrade": offer = "Stufe"
		"blessing": offer = "Segen"
		"relic": offer = "Relikt"
	if RunManager.current.kind == "shop" and id != "leave":
		town.stock.append(id)
		refresh()
		if offer:
			town.build.offer(offer)
		return
	town.service_result = offer if offer else (last if last else "Weg frei")
	hide()
	town.finish_room(offer)
	changed.emit()
~~~
