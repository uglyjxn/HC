extends Node

# Screenshots der Karte nach art_preview_ingame/karte/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_map.tscn
const OUT := "res://art_preview_ingame/karte/"

func shot(file: String) -> void:
	await get_tree().create_timer(0.4,true,false,true).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT + file))
	print("Bild: ",OUT + file)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	GameState.echo = 8
	RunManager.pending_seed = 18800217
	var main: Node = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	var room := main.get_node("Room") as OldTown
	for i: int in 4:
		RunManager.cleared = true
		RunManager.advance(RunManager.current.exits[i % RunManager.current.exits.size()])
	room.enter()
	var map: Node2D = main.chart.get_child(0)
	main.chart.show()
	main.sync_pause()
	await shot("1_mitte.png")
	# Route bis hinter den Fluss einzeichnen
	var from := RunManager.current
	var line := PackedVector2Array()
	for i: int in 3:
		var to: MapGenerator.Stop = from.exits.back()
		var path := MapGround.way(from,to)
		for k: int in range(8 if i == 0 else 0,path.size(),2):
			line.append(path[k] + Vector2(7+sin(k*1.7)*1.5,5))
		from = to
	RunManager.chalk.append(line)
	RunManager.marked.append(from)
	RunManager.marked.append(RunManager.current.exits.back())
	map.hover = from
	await shot("2_kreide.png")
	map.hover = null
	map.highlight = "elite"
	await shot("3_legende.png")
	map.highlight = ""
	map.goal = 0.0
	await get_tree().create_timer(0.6,true,false,true).timeout
	await shot("4_dom.png")
	map.goal = map.limit()
	await get_tree().create_timer(0.6,true,false,true).timeout
	await shot("5_start.png")
	main.chart.hide()
	main.sync_pause()
	room.skip()
	main.builds.close()
	room.build.choices.clear()
	room.hero.position = room.doors.back().position + Vector2(0,150)
	await get_tree().create_timer(2.5,true,false,true).timeout
	await shot("6_tuer.png")
	get_tree().quit()
