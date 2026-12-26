extends Node

# Screenshots von Martas Auslage nach art_preview_ingame/markt/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_market.tscn
const OUT := "res://art_preview_ingame/markt/"

var main: Node
var room: OldTown

func shot(file: String, wait := 0.4) -> void:
	await get_tree().create_timer(wait,true,false,true).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(OUT+file))
	print("Bild: ",OUT+file)

func visit(kind: String) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
	RunManager.cleared = false
	room.enter()

func give(id: String, shelf: String, tier := 0) -> void:
	room.build.equip(room.build.make_entry(load("res://data/%s/%s.tres" % [shelf,id]),tier),true)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT))
	SaveManager.path = "res://.godot/capture_%d.json" % OS.get_process_id()
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	await get_tree().process_frame
	room = main.get_node("Room")
	give("flurry","augments")
	for id: String in ["gust","thunder","fang"]:
		give(id,"blessings",1)
	main.chart.show()
	main.sync_pause()
	await get_tree().create_timer(0.3,true,false,true).timeout
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "shop":
				main.chart.get_child(0).hover = node
	await shot("0_karte.png")
	main.chart.hide()
	main.sync_pause()
	visit("shop")
	RunManager.gold = 265
	await shot("1_raum.png",1.5)
	main.station.open()
	await shot("2_auslage.png")
	# Alle Waren einmal, je sechs auf einer Seite.
	var ids := Market.WARES.keys()
	for page: int in ceili(ids.size()/6.0):
		room.goods.assign(ids.slice(page*6,page*6+6))
		main.station.refresh()
		await shot("3_waren_%d.png" % (page+1))
	RunManager.gold = 900
	room.goods.assign(["letter"])
	main.station.refresh()
	main.station.choose("letter")
	await shot("4_brief.png")
	main.station.choose("god:Veles")
	room.goods.assign(["polish","mirror","dice","tooth","crackers"])
	main.station.refresh()
	main.station.choose("polish")
	await shot("5_politur.png")
	main.station.choose("find:0")
	main.station.choose("mirror")
	await shot("6_spiegel.png")
	main.station.choose("find:0")
	for id: String in ["dice","tooth","crackers"]:
		main.station.choose(id)
	main.station.hide()
	room.build.offer("Segen")
	await shot("7_wuerfel.png",1.0)
	room.build.reroll()
	await shot("8_neue_karten.png",1.0)
	room.build.choices.clear()
	main.builds.close()
	visit("rest")
	for area: int in MapGenerator.AREAS.size():
		RunManager.current.area = area
		room.enter()
		room.hero.position = room.stall.position+Vector2(20,90)
		main.sync_pause()
		await shot("9_zuflucht_%d.png" % (area+1),1.5)
	main.station.open_market()
	await shot("10_stand.png")
	get_tree().quit()
