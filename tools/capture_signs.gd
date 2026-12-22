extends Node

# Alle Fassungen der Türschilder im Spiel, Bilder nach art_preview_ingame/schilder/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_signs.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/schilder/"
const LOOKS := ["1_medaillon","2_wirtshausschild","3_strassenschild","4_aushang"]
var main: Node
var room: OldTown

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT+file)

func place(at: Vector2) -> void:
	room.hero.position = at
	room.hero.facing = Vector2(0.4,-1).normalized()
	main.view.snap()

# Drei Ziele: [Art, Raum, Lohn, Zusatz]
func dress(targets: Array) -> void:
	for i: int in room.doors.size():
		var stop: MapGenerator.Stop = room.doors[i].target
		stop.kind = targets[i][0]
		stop.layout = targets[i][1]
		stop.reward = targets[i][2]
		stop.bonus = targets[i][3]
		stop.lane = i+1
		stop.visited = false

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	await wait(0.3)
	var from: MapGenerator.Stop
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if from == null and node.exits.size() == 3:
				from = node
	from.kind = "fight"
	from.layout = 0
	RunManager.current = from
	RunManager.cleared = false
	room.enter()
	await wait(0.5)
	var middle: Vector2 = room.layout.get_node("Door1").position
	dress([["fight",3,0,"Segen"],["elite",0,1,"Relikt"],["event",0,-1,""]])
	place(middle+Vector2(-150,330))
	for i: int in 4:
		DoorSign.look = i as DoorSign.Look
		await wait(0.2)
		await shot(LOOKS[i]+"_zu")
	room.skip()
	if not room.build.choices.is_empty():
		main.builds.choose(room.build.choices.front())
		if main.builds.pending:
			main.builds.confirm()
	await wait(7.0)
	for set: int in 2:
		if set == 1:
			dress([["shop",0,-1,""],["fight",1,2,"Stufe"],["curse",0,0,"Relikt"]])
		for i: int in 4:
			DoorSign.look = i as DoorSign.Look
			place(middle+Vector2(-150,330))
			await wait(0.2)
			await shot("%s_offen%d" % [LOOKS[i],set+1])
			place(room.doors[set].position+Vector2(0,84))
			await wait(0.2)
			await shot("%s_nah%d" % [LOOKS[i],set+1])
	# Dieselben Schilder unter der Erde
	main.menu.go_down(main,room)
	await wait(1.2)
	room.skip()
	if not room.build.choices.is_empty():
		main.builds.choose(room.build.choices.front())
		if main.builds.pending:
			main.builds.confirm()
	await wait(7.0)
	place(room.doors[0].position+Vector2(120,260))
	for i: int in 4:
		DoorSign.look = i as DoorSign.Look
		await wait(0.2)
		await shot(LOOKS[i]+"_katakomben")
	get_tree().quit()
