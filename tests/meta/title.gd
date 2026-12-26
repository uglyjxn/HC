extends Node

# Hauptmenü: erster Start, Fortsetzen, Neues Spiel mit Rückfrage, Weg in den Hof und zurück.

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame

func press(action: StringName) -> void:
	for down: bool in [true,false]:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = down
		get_viewport().push_input(event)

func names(title: Node) -> Array:
	return title.buttons.map(func(b: Button) -> String: return b.text)

func open_title() -> Node:
	get_tree().change_scene_to_file("res://scenes/title/title.tscn")
	await get_tree().scene_changed
	await frames(2)
	return get_tree().current_scene

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		# Eigener Knoten unter root, damit der Szenenwechsel ihn nicht freigibt.
		var copy: Node = get_script().new()
		get_tree().root.add_child.call_deferred(copy)
		return
	assert(ProjectSettings.get_setting("application/run/main_scene") == "res://scenes/title/title.tscn")
	SaveManager.path = "res://.godot/title_test_%d.json" % OS.get_process_id()
	await get_tree().process_frame
	# Erster Start: kein Fortsetzen, Neues Spiel geht ohne Rückfrage los.
	var title := await open_title()
	assert(names(title) == ["Neues Spiel","Einstellungen","Steuerung","Beenden"])
	assert(title.buttons[0].has_focus())
	title.open_controls()
	assert(title.controls.visible and not title.page.visible)
	press(&"ui_cancel")
	assert(not title.controls.visible and title.page.visible and title.buttons[2].has_focus())
	title.open_settings()
	press(&"ui_cancel")
	assert(not title.settings.visible and title.buttons[1].has_focus())
	title.new_game()
	assert(title.leaving and title.ask == null)
	await get_tree().scene_changed
	assert(get_tree().current_scene.name == "ClockTower")
	GameState.memories = 77
	GameState.wins = 2
	GameState.persist()
	# Aus dem Hof über Esc zurück ins Hauptmenü.
	var tower := get_tree().current_scene
	await frames(2)
	press(&"pause")
	assert(tower.pause_menu.visible)
	press(&"pause")
	assert(not tower.pause_menu.visible)
	Ledger.open_all()
	GameState.fresh.clear()
	tower.place("clock",1.0)
	tower.open("clock")
	press(&"ui_cancel")
	assert(not tower.panel.visible and not tower.pause_menu.visible)
	press(&"pause")
	# Testhilfe im Menü: sofort gutgeschrieben und gespeichert.
	var before := GameState.memories
	tower.pause_menu.open()
	tower.pause_menu.choose(3)
	assert(GameState.memories == before + 100 and int(SaveManager.read_file(SaveManager.path).memories) == before + 100)
	GameState.memories = before
	GameState.persist()
	tower.pause_menu.choose(5)
	await get_tree().scene_changed
	await frames(2)
	title = get_tree().current_scene
	assert(title.name == "Title" and names(title)[0] == "Fortsetzen")
	# Rückfrage: abbrechen ändert nichts, bestätigen legt den alten Stand beiseite.
	title.new_game()
	assert(title.ask != null and not title.leaving)
	press(&"ui_cancel")
	assert(title.ask == null and GameState.memories == 77)
	title.new_game()
	title.confirm()
	assert(title.leaving and GameState.memories == 0 and GameState.wins == 0)
	var old := SaveManager.path.get_basename()+"_alt.json"
	assert(int(SaveManager.read_file(old).memories) == 77 and int(SaveManager.read_file(SaveManager.path).memories) == 0)
	await get_tree().scene_changed
	# Unlesbarer Stand: Warnung im Menü, Neues Spiel macht den Platz wieder frei.
	for suffix: String in ["",".bak"]:
		var file := FileAccess.open(SaveManager.path+suffix,FileAccess.WRITE)
		file.store_string("kaputt")
		file.close()
	title = await open_title()
	assert(SaveManager.blocked and title.record() == SaveManager.warning)
	title.new_game()
	title.confirm()
	assert(not SaveManager.blocked and SaveManager.warning.is_empty() and not SaveManager.read_file(SaveManager.path).is_empty())
	await get_tree().scene_changed
	for file: String in [SaveManager.path,SaveManager.path+".bak",old]:
		assert(DirAccess.remove_absolute(file) == OK)
	print("PASS: title first start continue new game archive hub menu broken save")
	get_tree().quit()
