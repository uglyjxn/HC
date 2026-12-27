extends Node

# Die Anrufung in Vierteln: Anzeige bei 15, 60 und 100 %, dann Speersturm und Drachenatem klein und voll, dazu die Karten.
# <godot> --resolution 1920x1080 --fixed-fps 30 --path . res://tools/capture_calls.tscn -- ordner=/tmp/bilder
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

func crowd(id: String) -> void:
	for foe: Revenant in room.enemies.duplicate():
		foe.free()
	room.enemies.clear()
	room.build.executor.reset_room()
	room.build.active.clear()
	room.build.active.append(room.build.make_entry(load("res://data/blessings/%s.tres" % id)))
	room.build.rebuild()
	for at: Vector2 in [Vector2(170,0),Vector2(230,90),Vector2(250,-110),Vector2(-190,60),Vector2(-160,-110)]:
		var foe := room.spawn("revenant",room.hero.position+at)
		foe.health.setup(3000)
		foe.timer = 9999
		foe.state = Revenant.State.IDLE
	room.hero.facing = Vector2.RIGHT
	await frames(40)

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
	room.clear_warnings()
	room.delay = 9999
	room.hero.position = room.reward_spot()
	main.view.snap()
	await crowd("spear_storm")
	for charge: int in [15,60,100]:
		room.build.charge = charge
		await frames(4)
		await shot("anzeige_%d" % charge)
	for id: String in ["spear_storm","blizzard"]:
		for charge: int in [25,100]:
			await crowd(id)
			room.build.charge = charge
			room.build.call_power()
			await frames(14)
			await shot("%s_%d" % [id,charge])
			await frames(60)
	room.build.choices.assign(["rewind","between_years","dragon_breath"].map(func(id: String) -> BuildManager.Entry: return room.build.make_entry(load("res://data/blessings/%s.tres" % id))))
	main.builds.offer()
	await frames(40)
	await shot("karten")
	get_tree().quit()
