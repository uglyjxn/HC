extends Node

# Screenshots des dritten Gebiets nach art_preview_ingame/siele/.
# Aufruf (mit Fenster, nicht headless):  <godot> --path . res://tools/capture_sewers.tscn
# Nutzt ein Wegwerf-Profil, die echte Spielstand-Datei bleibt unberührt.
const OUT := "res://art_preview_ingame/siele/"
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
	main.menu.go_down(main,room,2)
	await wait(1.2)
	await shot("0_ankunft")
	main.chart.show()
	await wait(0.3)
	await shot("1_karte")
	main.chart.hide()
	var names := ["schleusenkammer","kahnfahrt","rohrgewirr","porzellan"]
	for i: int in 4:
		enter("fight",i)
		room.clear_warnings()
		room.delay = 0
		room.wave = 1
		var pool: Array = MapGenerator.AREAS[2].pool
		for slot: int in 4:
			room.spawn(pool[(i+slot*2+slot/3) % pool.size()],room.layout.get_node("Spawn%d" % slot).position)
		freeze()
		await wait(0.4)
		for spot: String in ["PlayerStart","Lamp","Door1"]:
			place(room.layout.get_node(spot).position+Vector2(0,190 if spot == "Door1" else 0))
			await wait(0.4)
			await shot("%d_%s_%s" % [i+2,names[i],spot.to_lower()])
		var channel := room.layout.channel
		if channel:
			# Flut: Schwimmer in der Rinne, danach gestrandet.
			place(channel.middle(room.layout.get_node("PlayerStart").position.x)+Vector2(0,channel.width*0.5+70))
			var swimmers := room.enemies.filter(func(u: Revenant) -> bool: return u.data.swims)
			for slot: int in swimmers.size():
				swimmers[slot].position = channel.middle(room.hero.position.x-330+slot*220)
				swimmers[slot].timer = 60
			channel.tide = SluiceChannel.Tide.SURGE
			channel.clock = 0.8
			await wait(0.4)
			await shot("%d_%s_grollen" % [i+2,names[i]])
			await wait(2.2)
			await shot("%d_%s_flut" % [i+2,names[i]])
			await wait(3.0)
			await shot("%d_%s_ebbe" % [i+2,names[i]])
	for kind: String in ["rest","shop","treasure","event"]:
		enter(kind)
		place(room.layout.get_node("Station").position+Vector2(-60,170))
		await wait(0.5)
		await shot("6_"+kind)
	for kind: String in ["mini","boss"]:
		enter(kind)
		await wait(1.4)
		freeze()
		var middle := Vector2(640,430) if kind == "mini" else Vector2(800,480)
		place(middle+Vector2(60,290))
		room.boss.position = middle
		await wait(0.6)
		await shot("7_"+kind)
		var boss := room.boss
		var acts := AttackPattern.acts(boss.data)
		var seen: Array[String] = []
		for phase: int in range(1,acts.size()+1):
			if phase > 1:
				boss.health.immune = 0
				boss.health.current = floori(boss.health.maximum*(1.0-phase/float(acts.size()+1)))
				boss.pattern.update_phase(boss)
				await wait(2)
			for i: int in acts[phase-1].size():
				var id: String = acts[phase-1][i]
				if id in seen:
					continue
				seen.append(id)
				boss.position = middle
				place(middle+Vector2(60,300))
				boss.facing = boss.position.direction_to(room.hero.position)
				boss.pattern.index = i
				boss.state = Revenant.State.TELEGRAPH
				boss.timer = boss.data.warning
				boss.pattern.prepare(boss)
				await wait(boss.data.warning*0.8)
				await shot("8_%s_%s_warnung" % [kind,id])
				await wait(boss.data.warning*0.2+(2.6 if id in ["cups","tide"] else (3.0 if id == "flood" else 0.35)))
				await shot("8_%s_%s_treffer" % [kind,id])
				await wait(1.0)
				boss.cancel_preview()
				boss.state = Revenant.State.IDLE
				boss.timer = 60
	room.boss.health.immune = 0
	room.boss.receive(99999,Vector2.ZERO)
	for unit: Revenant in room.enemies.duplicate():
		unit.health.immune = 0
		unit.receive(99999,Vector2.ZERO)
	await wait(1.5)
	await shot("99_sieg")
	get_tree().quit()
