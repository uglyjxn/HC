extends Node

# Screenshots aller Begegnungen nach art_preview_ingame/begegnungen/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_talk.tscn
# Nur neuere Begegnungen:  -- from=7
const OUT := "res://art_preview_ingame/begegnungen/"

var main: Node
var room: OldTown

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file+".png"))
	print("Bild: ",OUT,file)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	await wait(0.5)
	for slot: String in ["Attack","Dash","Augment"]:
		for item: BuildItem in room.build.catalog:
			if item.slot == slot and room.build.eligible(item) and not room.build.conflict(item):
				room.build.equip(room.build.make_entry(item,1),true)
				break
	GameState.past = {"ice":1,"raven":2}
	RunManager.gold = 90
	room.hero.health.current = 70
	var start := 0
	for argument: String in OS.get_cmdline_user_args():
		if argument.begins_with("from="):
			start = int(argument.trim_prefix("from="))
	for i: int in range(start,Encounters.LIST.size()):
		var id: String = Encounters.LIST[i].id
		while RunManager.area() not in Encounters.LIST[i].get("areas",[RunManager.area()]):
			main.menu.go_down(main,room)
		main.menu.open_talk(main,room,i)
		room.hero.position = room.layout.get_node("Station").position+Vector2(-150,60)
		main.view.snap()
		await wait(3.6 if i == start else 0.4)
		await shot("%d_%s_raum" % [i,id])
		main.station.open()
		await wait(1.6)
		await shot("%d_%s_text" % [i,id])
		main.station.talk.advance()
		main.station.talk.advance()
		await wait(1.2)
		await shot("%d_%s_antwort" % [i,id])
		main.station.talk.skip()
		await wait(0.5)
		await shot("%d_%s_wahl" % [i,id])
		if id == "gericht":
			main.station.choose("blessing")
			main.station.talk.skip()
			await wait(0.3)
			await shot("%d_%s_beweise" % [i,id])
		main.station.hide()
		main.station.talk.hide()
		main.sync_pause()
	if start > 6:
		get_tree().quit()
		return
	# Nachwirkungen im HUD und das Duell
	RunManager.sorrow = 3
	RunManager.ambush = true
	RunManager.toast = true
	main.menu.open_talk(main,room,6)
	main.station.open()
	main.station.talk.skip()
	main.station.choose("attack")
	main.station.talk.skip()
	await wait(4.2)
	await shot("8_duell")
	get_tree().quit()
