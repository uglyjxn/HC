extends Node

# Dichter Kampf im Weinkeller als Bilderfolge, für Vergleiche der Warnungen. Gleicher Ablauf bei jedem Aufruf.
# Aufruf (mit Fenster): <godot> --path . --resolution 1920x1080 --fixed-fps 30 res://tools/capture_warnings.tscn -- out=/tmp/bilder style=0 room=5
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const CROWD: Array[String] = ["aufhocker","nachzehrer","lehmgolem","basilisk","pestmaid","aufhocker","weisse_frau","nachzehrer","basilisk"]
var options := {"out":"/tmp/warnungen","style":"0","room":"5","first":"40","last":"190","every":"5","crowd":""}
var main: Node
var room: OldTown

func play(count: int) -> void:
	for i: int in count:
		await get_tree().process_frame

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for argument: String in OS.get_cmdline_user_args():
		var pair := argument.split("=")
		options[pair[0]] = pair[1]
	if "style" in DangerGround:
		DangerGround.style = int(options.style)
	DirAccess.make_dir_recursive_absolute(options.out)
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	seed(7)
	HitFeel.fixed = 1.0/30.0
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	RenderingServer.render_loop_enabled = false
	await play(10)
	main.menu.go_down(main,room,1)
	await play(36)
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "fight" and node.depth > 0:
				RunManager.current = node
	RunManager.current.layout = int(options.room)
	RunManager.current.waves.clear()
	RunManager.current.waves.append(PackedInt32Array())
	RunManager.current.roster.clear()
	RunManager.current.roster.append(PackedStringArray())
	RunManager.cleared = false
	room.enter()
	room.delay = 99999.0
	room.build.choices.clear()
	var center: Vector2 = room.spots[0] if not room.spots.is_empty() else room.layout.camera_bounds().get_center()
	center = center.lerp(room.layout.camera_bounds().get_center(),0.5)
	room.hero.position = center
	main.view.snap()
	RNG.combat.seed = 7
	var crowd := PackedStringArray(CROWD) if options.crowd == "" else (options.crowd as String).split(",")
	for i: int in crowd.size():
		var far := 170.0+45.0*(i%4)
		var unit := room.spawn(crowd[i],center+Vector2.from_angle(TAU*i/crowd.size()+0.4)*far)
		unit.data.life *= 6
		unit.health.setup(unit.data.life,unit.data.armor,unit.data.elite)
	for i: int in int(options.last):
		await get_tree().process_frame
		if i > 45 and i%9 == 0 and not room.enemies.is_empty():
			var foes := room.enemies.duplicate()
			foes.sort_custom(func(a: Revenant, b: Revenant) -> bool:
				return a.position.distance_to(room.hero.position) < b.position.distance_to(room.hero.position))
			room.hero.facing = room.hero.position.direction_to(foes[0].position)
			room.hero.attack.buffer = 0.12
		# Ohne Grafikkarte dauert jedes Bild lange: Gezeichnet wird nur kurz vor einer Aufnahme (braucht --fixed-fps).
		var due := i >= int(options.first)
		var part := i % int(options.every)
		RenderingServer.render_loop_enabled = due and (part == 0 or part >= int(options.every)-2)
		if due and part == 0:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_jpg("%s/%03d.jpg" % [options.out,i],0.92)
	get_tree().quit()
