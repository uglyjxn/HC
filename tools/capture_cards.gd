extends Node

# Karten der Segen und Augments als Bilder nach user://: alle Seltenheiten, Verbessern, Duo, Ersetzen, Amboss, Übersicht, HUD.
# Aufruf mit Fenster: <godot> --path . res://tools/capture_cards.tscn -- [Form]
var main: Node
var build: BuildManager

func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds,true,false,true).timeout

func shot(file: String) -> void:
	await wait(0.3)
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("user://karten_%s.png" % file)

func entry(id: String, tier := 0) -> BuildManager.Entry:
	var shelf := "blessings" if ResourceLoader.exists("res://data/blessings/%s.tres" % id) else "augments"
	return build.make_entry(load("res://data/%s/%s.tres" % [shelf,id]),tier)

func deck(file: String, entries: Array[BuildManager.Entry]) -> void:
	build.choices.assign(entries)
	main.builds.offer()
	await shot(file)
	build.choices.clear()
	main.builds.close()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var args := OS.get_cmdline_user_args()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room: OldTown = main.get_node("Room")
	build = room.build
	room.hero.health.invincible = true
	var id: String = args[0] if args else "sabre"
	room.hero.attack.weapon = GameState.form_data(id) if id in GameState.FORMS else GameState.weapon_named(id)
	await wait(0.6)
	await deck("seltenheiten",[entry("fang",0),entry("ember_wedge",1),entry("rigor",2)])
	await deck("legendaer",[entry("gust",3),entry("adder",3),entry("alchemy")])
	# Dasselbe Augment und derselbe Segen in drei Stufen, damit der Unterschied auffällt.
	var sample: String = {"sabre":"flurry","spear":"shish","gun":"powder_keg","door":"big_bell"}.get(id,"flurry")
	await deck("stufen_augment",[entry(sample,0),entry(sample,1),entry(sample,3)])
	await deck("neue_segen",[entry("bear_paw",0),entry("sky_hammer",2),entry("world_snake",3)])
	build.equip(entry("fang",1),true)
	build.equip(entry("rigor",0),true)
	await deck("verbessern",[entry("fang",2),entry("rigor",0),entry("thunder",3)])
	build.choices.assign([entry("thunder",3)])
	main.builds.choose(build.choices[0])
	await shot("ersetzen")
	build.choices.clear()
	main.builds.close()
	for i: int in 3:
		build.offer("Augment")
		await shot("amboss_%d" % (i+1))
		build.equip(build.choices[1])
		main.builds.close()
	build.equip(entry("gust",3),true)
	main.builds.overview()
	await shot("uebersicht")
	main.builds.close()
	await wait(3.0)
	await shot("hud")
	get_tree().quit()
