extends Node

# Screenshots des zweiten Gebiets nach art_preview_ingame/katakomben/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_catacombs.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/katakomben/"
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

func enter(kind: String, layout := 0) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind and (kind != "fight" or node.depth > 0):
				node.layout = layout
				node.visited = true
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				return

func freeze() -> void:
	for unit: Revenant in room.enemies:
		unit.timer = 60
		unit.state = Revenant.State.IDLE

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
	main.menu.go_down(main,room)
	await wait(1.2)
	await shot("0_ankunft")
	main.chart.show()
	await wait(0.3)
	await shot("1_karte")
	main.chart.hide()
	var names := ["gebeinkammer","kerzengang","zisterne","domherren"]
	for i: int in 4:
		enter("fight",i)
		room.clear_warnings()
		room.delay = 0
		var pool: Array = MapGenerator.AREAS[1].pool
		for slot: int in 4:
			room.spawn(pool[(i+slot*2+slot/3) % pool.size()],room.layout.get_node("Spawn%d" % slot).position)
		freeze()
		await wait(0.4)
		for spot: String in ["PlayerStart","Lamp","Door1"]:
			place(room.layout.get_node(spot).position+Vector2(0,190 if spot == "Door1" else 0))
			await wait(0.4)
			await shot("%d_%s_%s" % [i+2,names[i],spot.to_lower()])
	for kind: String in ["rest","shop","treasure","event"]:
		enter(kind)
		place(room.layout.get_node("Station").position+Vector2(-60,170))
		await wait(0.5)
		await shot("6_"+kind)
	enter("mini")
	await wait(1.1)
	freeze()
	place(Vector2(640,480))
	await wait(0.4)
	await shot("7_rattenkoenig")
	enter("boss")
	await wait(1.4)
	freeze()
	place(Vector2(800,760))
	await wait(0.6)
	await shot("8_veit_auftritt")
	var boss := room.boss
	for phase: int in [1,2]:
		if phase == 2:
			boss.health.current = floori(boss.health.maximum*0.5)
			boss.pattern.update_phase(boss)
		var sequence := AttackPattern.acts(boss.data)[phase-1]
		for i: int in sequence.size():
			if phase == 2 and sequence[i] in ["smash","summon","toll"]:
				continue
			boss.position = Vector2(800,480)
			place(Vector2(860,800))
			boss.facing = boss.position.direction_to(room.hero.position)
			boss.pattern.index = i
			boss.state = Revenant.State.TELEGRAPH
			boss.timer = boss.data.warning
			boss.pattern.prepare(boss)
			await wait(0.8)
			await shot("9_%d_%s_warnung" % [phase,sequence[i]])
			await wait(0.62)
			await shot("9_%d_%s_treffer" % [phase,sequence[i]])
			await wait(0.5)
			boss.cancel_preview()
			boss.state = Revenant.State.IDLE
			boss.timer = 60
	boss.receive(99999,Vector2.ZERO)
	for unit: Revenant in room.enemies.duplicate():
		unit.health.immune = 0
		unit.receive(99999,Vector2.ZERO)
	await wait(1.5)
	await shot("99_sieg")
	get_tree().quit()
