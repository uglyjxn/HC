extends Node

# Gegner mit Rüstung: stehen, ein leichter Treffer, der Bruch.
# <godot> --resolution 1920x1080 --fixed-fps 30 --path . res://tools/capture_armor.tscn -- ordner=/tmp/bilder
var folder := ""
var room: OldTown
var main: Node

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame

func shot(file: String) -> void:
	if folder:
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(folder.path_join(file+".png"))

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for word: String in OS.get_cmdline_user_args():
		if word.begins_with("ordner="):
			folder = word.trim_prefix("ordner=")
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 7
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == "fight" and stop.depth >= OldTown.PLATED_FROM:
				RunManager.current = stop
	RunManager.cleared = false
	room.enter()
	room.clear_warnings()
	room.delay = 9999
	room.hero.position = room.reward_spot()
	main.view.snap()
	var foes: Array[Revenant] = []
	for i: int in 3:
		var foe := room.spawn("revenant",room.hero.position+[Vector2(95,10),Vector2(-170,60),Vector2(230,-150)][i])
		foe.health.setup(150,90 if i < 2 else 0)
		foe.timer = 9999
		foe.state = Revenant.State.IDLE
		foes.append(foe)
	await frames(50)
	await shot("0_stehen")
	foes[0].receive(30,Vector2(140,0))
	await frames(3)
	await shot("1_leicht")
	await frames(20)
	foes[0].receive(70,Vector2(140,0))
	for i: int in 4:
		await frames(3)
		await shot("2_bruch%d" % i)
	get_tree().quit()
