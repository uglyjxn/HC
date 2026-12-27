extends Node

# Übungsskelett: Im Hof wirken alle Waffen und Formen, es hält stand, und Menüs nehmen Elias die Waffe aus der Hand.
class ErrorCount extends Logger:
	var count := 0
	func _log_error(_function: String, _file: String, _line: int, _code: String, _rationale: String, _editor_notify: bool, error_type: int, _backtraces: Array[ScriptBacktrace]) -> void:
		if error_type != ERROR_TYPE_WARNING:
			count += 1

var tower: Node
var hero: Hunter

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func tap(action: String, hold := 3) -> void:
	Input.action_press(action)
	await frames(hold)
	Input.action_release(action)

func hof() -> void:
	get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
	await get_tree().scene_changed
	tower = get_tree().current_scene
	hero = tower.hero
	await frames(3)

# Neben dem Skelett, mit Blick darauf.
func stand(away := Vector2(-95,0)) -> void:
	await frames(40)
	hero.position = tower.DUMMY+away
	hero.controls.mouse = false
	hero.facing = -away.normalized()
	hero.dash.charges = hero.dash.maximum
	hero.attack.gun.shells = DoubleGun.SHELLS
	hero.attack.gun.reload = 0
	await frames(2)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		var copy: Node = get_script().new()
		get_tree().root.add_child.call_deferred(copy)
		return
	var errors := ErrorCount.new()
	OS.add_logger(errors)
	SaveManager.path = "res://.godot/dummy_test_%d.json" % OS.get_process_id()
	GameState.load_profile()
	# Am ersten Abend steht nur das Tor da, kämpfen kann Elias trotzdem.
	await hof()
	assert(not tower.built.has("dummy"))
	var swings := [0]
	hero.attack.struck.connect(func(_index: int) -> void: swings[0] += 1)
	await tap("attack")
	assert(swings[0] == 1)
	# Nach der ersten Nacht stellt es sich vor.
	GameState.settle(0,false)
	assert(GameState.fresh == ["clock","dummy"])
	await hof()
	while tower.showing:
		await frames(5)
	assert(tower.built.has("dummy") and GameState.fresh.is_empty())
	# Ein Spielstand von früher findet es einfach vor.
	GameState.pieces.erase("dummy")
	await hof()
	assert(tower.built.has("dummy") and not tower.showing)
	Ledger.open_all()
	GameState.fresh.clear()
	await hof()
	var dummy := tower.built.dummy as TrainingDummy
	# -- dragon prüft nur diese Form.
	var only := OS.get_cmdline_user_args()
	for id: String in GameState.WEAPONS.keys()+GameState.FORMS.keys():
		if not only.is_empty() and id not in only:
			continue
		if id in GameState.FORMS:
			GameState.select_form(id)
		else:
			GameState.select_weapon(id)
		GameState.apply_to(hero)
		for move: String in ["attack","special","dash","cast"]:
			# Der Pechdrache wirft sein Pech immer gleich weit, brennen tut es erst durch den Strahl.
			var far := move in ["dash","cast"] or move == "special" and id == "dragon"
			await stand(Vector2(-240,0) if far else Vector2(-95,0))
			dummy.total = 0
			dummy.last = -9
			# Gehalten springt der Wetterhahn weit über das Skelett hinweg.
			await tap(move,45 if move == "attack" or move == "special" and id != "vane" else 3)
			if move == "dash":
				await frames(6)
				await tap("attack")
			elif move == "special" and id == "dragon":
				await tap("attack",20)
			await frames(60)
			print("%s %s: %d Schaden" % [id,move,dummy.total])
			assert(dummy.total > 0,"%s %s trifft nicht" % [id,move])
			assert(dummy.position == tower.DUMMY and dummy.health.current == dummy.health.maximum)
			assert(hero.position.is_finite() and Footing.open(hero,hero.position))
	# Offenes Menü: Elias rührt sich nicht. Wer es mit der Angriffstaste schließt, schlägt nicht zu.
	await stand()
	swings[0] = 0
	hero.attack.struck.connect(func(_index: int) -> void: swings[0] += 1)
	tower.open("rack")
	await tap("attack")
	assert(swings[0] == 0 and not hero.is_physics_processing())
	Input.action_press("attack")
	await frames(1)
	tower.close()
	await frames(4)
	assert(swings[0] == 0)
	Input.action_release("attack")
	await frames(3)
	await tap("attack")
	await frames(20)
	assert(swings[0] > 0)
	assert(errors.count == 0)
	for file: String in [SaveManager.path,SaveManager.path+".bak"]:
		if FileAccess.file_exists(file):
			DirAccess.remove_absolute(file)
	print("PASS: dummy weapons forms menus old saves")
	get_tree().quit()
