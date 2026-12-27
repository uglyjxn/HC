extends Node

# Jeder gemalte Raum im Spiel, mit Elias und Gegnern. Nach art_preview_ingame/atelier/.
# Fotos:  <godot> --resolution 1920x1080 --path . res://tools/capture_atelier.tscn -- old_town/market sewers/lock
# Film:   <godot> --resolution 1920x1080 --fixed-fps 30 --write-movie film.avi --path . res://tools/capture_atelier.tscn -- film old_town/market
# Ohne Raumnamen kommen alle dran. Zusatz "hud" lässt die Anzeigen stehen, "ganz" zeigt den ganzen Raum. Nutzt ein Wegwerf-Profil.
const OUT := "res://art_preview_ingame/atelier/"
const FOES := {"old_town": ["revenant","grave_guard","nightmare"], "catacombs": ["nachzehrer","aufhocker","nachzehrer"], "sewers": ["ertrunkener","kettenkrebs","ertrunkener"]}
const TOWN: Array[String] = ["court","alley","market","churchyard","fountain","gallows","brewery","timber","bridge","stage"]
const KINDS := {"graveyard": "mini", "cathedral_gate": "boss", "nest": "mini", "foundry": "boss", "hookyard": "mini", "basin": "boss"}
var main: Node
var room: OldTown
var hud_layers: Array[Node] = []
var args := PackedStringArray()

func play(seconds: float) -> void:
	for i: int in roundi(seconds*60):
		await get_tree().physics_frame

func shot(file: String) -> void:
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT,file)

func clear() -> void:
	for enemy: Revenant in room.enemies.duplicate():
		enemy.cancel_preview()
		enemy.queue_free()
	room.enemies.clear()
	room.boss = null

func layouts(area: int) -> Array:
	return [TOWN,OldTown.BELOW,OldTown.SEWERS][area]

func all_rooms() -> PackedStringArray:
	var result := PackedStringArray()
	for area: int in 3:
		var region: String = ["old_town","catacombs","sewers"][area]
		var special: Dictionary = [{"mini": "graveyard", "boss": "cathedral_gate", "rest": "rest", "treasure": "treasure", "shop": "shop", "event": "event"},OldTown.BELOW_SPECIAL,OldTown.SEWERS_SPECIAL][area]
		for id: String in layouts(area)+special.values():
			result.append(region+"/"+id)
	return result

# Betritt einen Raum ohne Wellen.
func enter(key: String) -> void:
	var region := key.get_slice("/",0)
	var id := key.get_slice("/",1)
	var area: int = ["old_town","catacombs","sewers"].find(region)
	if RunManager.current.area != area:
		main.menu.go_down(main,room,area)
	var stop := RunManager.current
	stop.kind = "fight" if id in layouts(area) else str(KINDS.get(id,id))
	stop.layout = maxi(0,layouts(area).find(id))
	stop.waves.clear()
	stop.waves.append(PackedInt32Array())
	stop.roster.clear()
	stop.roster.append(PackedStringArray())
	RunManager.cleared = false
	room.enter()
	room.delay = 99999.0
	room.clear_warnings()
	room.build.choices.clear()
	room.unlock()
	clear()
	for layer: Node in main.get_children():
		if layer is CanvasLayer:
			layer.visible = layer in hud_layers and ("hud" in args or "film" in args)

# Nächster freier Punkt des Wegrasters.
func open_near(at: Vector2) -> Vector2:
	for reach: int in 60:
		for turn: int in 12:
			var point := at+Vector2.from_angle(turn*TAU/12)*reach*16
			var cell := Vector2i((point/room.paths.cell_size).round())
			if room.paths.is_in_boundsv(cell) and not room.paths.is_point_solid(cell):
				return point
	return at

func still(key: String) -> void:
	enter(key)
	var middle: Vector2 = room.layout.get_node("Lamp").position
	var start: Vector2 = room.layout.get_node("PlayerStart").position
	room.hero.position = start.lerp(room.layout.get_node("Spawn1").position,0.35)
	room.hero.position = open_near(room.hero.position)
	room.hero.facing = room.hero.position.direction_to(middle)
	if not RunManager.current.peaceful():
		for i: int in 3:
			var enemy := room.spawn(FOES[key.get_slice("/",0)][i],room.layout.get_node("Spawn%d" % (i+(1 if i > 1 else 0))).position)
			enemy.target = null
			enemy.facing = enemy.position.direction_to(room.hero.position)
	main.view.snap()
	await play(1.2)
	for sign: Node in main.find_children("*","Banner",true,false):
		sign.hide()
	if "ganz" in args:
		var box := room.layout.camera_bounds()
		var size := get_viewport().get_visible_rect().size
		var zoom := minf(size.x/box.size.x,size.y/(box.size.y*WorldView.PROJECTION))
		main.process_mode = Node.PROCESS_MODE_DISABLED
		await get_tree().process_frame
		get_viewport().canvas_transform = Transform2D(Vector2(zoom,0),Vector2(0,zoom*WorldView.PROJECTION),size*0.5-box.get_center()*Vector2(zoom,zoom*WorldView.PROJECTION))
	await shot(key.replace("/","_"))
	main.process_mode = Node.PROCESS_MODE_INHERIT

# Elias läuft durch den Raum und schlägt zu, sobald jemand nah genug ist.
func film(key: String) -> void:
	# Sonst läuft die Kamera nach der Uhr und bleibt beim langsamen Filmen zurück.
	HitFeel.fixed = 1.0/30.0
	enter(key)
	room.hero.position = room.layout.get_node("PlayerStart").position
	main.view.snap()
	print("Filmbeginn ",key,": ",Engine.get_frames_drawn())
	var goals: Array[Vector2] = []
	# Erst zu den Toren hinten, damit Mauern und Licht zu sehen sind, dann stehen Gegner auf.
	for spot: String in ["Door1","Spawn0","Spawn1","Spawn2"]:
		goals.append(open_near(room.layout.get_node(spot).position+Vector2(0,120 if spot == "Door1" else 0)))
	var left := 420
	for goal: Vector2 in goals:
		while left > 0:
			left -= 1
			if left == 260 and not RunManager.current.peaceful():
				for i: int in 3:
					room.spawn(FOES[key.get_slice("/",0)][i],room.layout.get_node("Spawn%d" % i).position)
			var near: Revenant = null
			for enemy: Revenant in room.enemies:
				if is_instance_valid(enemy) and enemy.position.distance_to(room.hero.position) < 130:
					near = enemy
			if near:
				room.hero.facing = room.hero.position.direction_to(near.position)
				steer(room.hero.facing*0.4)
				if left % 14 == 0:
					Input.action_press("attack")
				elif left % 14 == 3:
					Input.action_release("attack")
			else:
				Input.action_release("attack")
				var way := path_to(goal)
				if way == Vector2.ZERO:
					break
				steer(way)
			await get_tree().physics_frame
	Input.action_release("attack")
	steer(Vector2.ZERO)

func path_to(goal: Vector2) -> Vector2:
	if room.hero.position.distance_to(goal) < 40:
		return Vector2.ZERO
	var cell := func(at: Vector2) -> Vector2i: return Vector2i((at/room.paths.cell_size).round())
	var line := room.paths.get_point_path(cell.call(room.hero.position),cell.call(goal),true)
	if line.size() < 3:
		return room.hero.position.direction_to(goal)
	return room.hero.position.direction_to(line[mini(3,line.size()-1)])

func steer(way: Vector2) -> void:
	for row: Array in [["move_right",way.x],["move_left",-way.x],["move_down",way.y],["move_up",-way.y]]:
		if row[1] > 0.05:
			Input.action_press(row[0],row[1])
		else:
			Input.action_release(row[0])

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	args = OS.get_cmdline_user_args()
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await play(0.3)
	for layer: Node in main.get_children():
		if layer is CanvasLayer and layer.visible:
			hud_layers.append(layer)
	var keys := PackedStringArray()
	for word: String in args:
		if "/" in word:
			keys.append(word)
	for key: String in keys if not keys.is_empty() else all_rooms():
		if "film" in args:
			await film(key)
		else:
			await still(key)
	get_tree().quit()
