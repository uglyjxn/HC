extends Node

# Spielt eine kurze Runde vor, damit man den Ton als Datei aufnehmen kann:
#   godot --path . --write-movie /tmp/ton.avi --fixed-fps 30 res://tools/capture_sound.tscn
# Mit "-- severin" am Ende entfallen die Waffen bis auf die Domtür.
# Ablauf: Titel, Hof, Kampf mit jeder Waffe, Raum frei, Severin in drei Akten, Pause, Niederlage.

func wait(seconds: float) -> void:
	for i: int in int(seconds*30):
		await get_tree().process_frame

func go(path: String) -> void:
	get_tree().change_scene_to_file(path)
	await get_tree().scene_changed

func mark(text: String) -> void:
	print("MARKE %.2f %s" % [Engine.get_process_frames()/30.0,text])

func fight(town: OldTown, seconds: float) -> void:
	for i: int in int(seconds*30):
		var foe: Revenant = town.enemies[0] if not town.enemies.is_empty() else null
		if foe:
			town.hero.facing = town.hero.position.direction_to(foe.position)
			town.hero.controls.mouse = false
			var way := town.hero.facing*(1.0 if town.hero.position.distance_to(foe.position) > 80 else 0.0)
			for pair: Array in [["move_right",way.x],["move_left",-way.x],["move_down",way.y],["move_up",-way.y]]:
				if pair[1] > 0.1:
					Input.action_press(pair[0],pair[1])
				else:
					Input.action_release(pair[0])
			if i % 14 == 0:
				Input.action_press("attack")
			elif i % 14 == 7:
				Input.action_release("attack")
			if i % 70 == 40:
				Input.action_press("dash")
			elif i % 70 == 42:
				Input.action_release("dash")
			if i % 90 == 60:
				Input.action_press("special")
			elif i % 90 == 80:
				Input.action_release("special")
			if i % 110 == 20:
				Input.action_press("cast")
			elif i % 110 == 22:
				Input.action_release("cast")
		await get_tree().process_frame
	for key: String in ["move_right","move_left","move_down","move_up","attack","dash","special","cast"]:
		Input.action_release(key)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		get_tree().root.add_child.call_deferred(get_script().new())
		return
	SaveManager.path = "res://.godot/capture_sound.json"
	SettingsMenu.values = SettingsMenu.DEFAULTS.duplicate()
	mark("Titel")
	await go("res://scenes/title/title.tscn")
	await wait(5)
	mark("Hof")
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.open_all()
	GameState.fresh.clear()
	await go("res://scenes/hub/clock_tower.tscn")
	Input.action_press("move_down")
	await wait(2)
	Input.action_release("move_down")
	await wait(5)
	for weapon: String in (["door"] if "severin" in OS.get_cmdline_user_args() else GameState.WEAPONS.keys()):
		mark("Kampf mit "+weapon)
		GameState.weapon = weapon
		RunManager.pending_seed = 7
		await go("res://scenes/main/old_town.tscn")
		var town: OldTown = Sound.town
		town.hero.health.maximum = 9999
		town.hero.health.current = 9999
		await fight(town,7)
	var town: OldTown = Sound.town
	mark("Raum frei")
	town.skip()
	await wait(1)
	# Die Segenswahl pausiert das Spiel, hier wird sie angenommen.
	town.build.equip(town.build.choices[0],true)
	await wait(3)
	mark("Severin")
	RunManager.cleared = false
	var boss := town.spawn("ancient_vampire",town.hero.position+Vector2(200,0))
	for act: int in 3:
		mark("Akt %d" % (act+1))
		boss.health.current = roundi(boss.health.maximum*[1.0,0.6,0.3][act])
		boss.health.immune = 0
		await fight(town,7)
		if not is_instance_valid(boss):
			break
	mark("Pause")
	get_tree().current_scene.pause_menu.open()
	await wait(2)
	get_tree().current_scene.pause_menu.close()
	mark("Niederlage")
	town.hero.health.immune = 0
	town.hero.health.lives = 0
	town.hero.health.hurt(99999,0)
	await wait(6)
	mark("Ende")
	for suffix: String in ["",".bak"]:
		DirAccess.remove_absolute(SaveManager.path+suffix)
	get_tree().quit()
