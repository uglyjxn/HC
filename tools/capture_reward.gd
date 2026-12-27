extends Node

# Der Lohn liegt im Raum: je ein Foto mit Gott, Amboss, Herz und Gold in vier Räumen der Altstadt.
# <godot> --resolution 1920x1080 --fixed-fps 30 --path . res://tools/capture_reward.tscn -- ordner=/tmp/bilder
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
	var stops: Array[MapGenerator.Stop] = []
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == "fight" and stops.all(func(other: MapGenerator.Stop) -> bool: return other.layout != stop.layout):
				stops.append(stop)
	var prizes := [["Segen","Perun"],["Augment",""],["Herz",""],["Gold",""]]
	for i: int in prizes.size():
		var stop := stops[i]
		stop.bonus = prizes[i][0]
		stop.patron = prizes[i][1]
		RunManager.current = stop
		RunManager.cleared = false
		room.enter()
		room.delay = 0
		room.hero.position = room.reward_spot()+Vector2(-190,60)
		main.view.snap()
		var foe := room.spawn("revenant",room.hero.position+Vector2(110,-20))
		room.wave = stop.waves.size()
		foe.stagger(5)
		await frames(20)
		foe.receive(9999,Vector2(300,-60))
		while not is_instance_valid(room.reward):
			await get_tree().process_frame
		await frames(75)
		await shot("%d_fern" % i)
		room.hero.position = room.reward.position+Vector2(-80,20)
		await frames(20)
		await shot("%d_nah" % i)
	get_tree().quit()
