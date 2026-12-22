extends Node

# Ton: alle genannten Klänge vorhanden, Spuren gleich lang, Musik folgt Titel, Hof, Kampf und Severin.

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().process_frame

func go(path: String) -> void:
	get_tree().change_scene_to_file(path)
	await get_tree().scene_changed
	await frames(4)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if get_tree().current_scene == self:
		get_tree().root.add_child.call_deferred(get_script().new())
		return
	SaveManager.path = "res://.godot/sound_test_%d.json" % OS.get_process_id()
	# Jeder Klang im Code hat eine Datei und jede Datei einen Pegel.
	for id: String in Sound.LEVEL:
		assert(Sound.clips.has(id) if not id.begins_with("sting") else ResourceLoader.exists(Sound.MUSIC+id+".ogg"),id)
	for id: String in Sound.clips:
		assert(Sound.LEVEL.has(id) or id.begins_with("amb"),id)
	for set: Array in Sound.SWINGS.values():
		assert(set.all(func(id: String) -> bool: return Sound.clips.has(id)))
	for id: String in Sound.ATTACKS.values():
		assert(id == "" or Sound.clips.has(id),id)
	for piece: String in ["court","night","severin"]:
		assert(absf(load(Sound.MUSIC+piece+"_a.ogg").get_length()-load(Sound.MUSIC+piece+"_b.ogg").get_length()) < 0.001)
	for bus: String in ["Music","Effects","Ambience"]:
		assert(AudioServer.get_bus_index(bus) > 0)
	await go("res://scenes/title/title.tscn")
	assert(Sound.music.piece == "court" and Sound.layer == 0 and Sound.ambience.piece == "amb_night")
	var player: AudioStreamPlayer = Sound.music.current()
	assert(player.playing)
	await go("res://scenes/hub/clock_tower.tscn")
	# Dasselbe Stück läuft weiter, nur die zweite Spur kommt dazu.
	assert(Sound.music.current() == player and Sound.music.piece == "court" and Sound.layer > 0)
	RunManager.pending_seed = 7
	await go("res://scenes/main/old_town.tscn")
	var town: OldTown = Sound.town
	assert(town != null and Sound.music.piece == "night" and Sound.hero == town.hero)
	town.delay = 0.01
	for i: int in 200:
		await get_tree().physics_frame
		if not town.enemies.is_empty():
			break
	await frames(3)
	assert(not Sound.foes.is_empty() and Sound.layer > 0.5)
	Sound.last_played.erase("hit")
	Sound.last_played.erase("hit_armor")
	town.enemies[0].receive(1,Vector2.ZERO)
	assert(Sound.last_played.has("hit") or Sound.last_played.has("hit_armor"))
	town.enemies[0].receive(99999,Vector2.ZERO)
	assert(Sound.last_played.has("enemy_die") or Sound.last_played.has("enemy_die_big"))
	town.skip()
	await frames(3)
	assert(Sound.last_played.has("gate"))
	# Severin: Orgel, mit den Akten kommen Chor und Trommeln dazu.
	var boss := town.spawn("ancient_vampire",town.hero.position+Vector2(200,0))
	await frames(3)
	assert(Sound.music.piece == "severin" and Sound.layer == 0)
	boss.pattern.phase = 3
	await frames(3)
	assert(Sound.layer > 0 and Sound.last_played.has("boss_phase"))
	SettingsMenu.values = SettingsMenu.DEFAULTS.duplicate()
	SettingsMenu.values["music"] = 0.0
	SettingsMenu.apply()
	assert(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")) < -70)
	assert(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Effects")) > -3)
	get_tree().change_scene_to_file("res://scenes/title/title.tscn")
	await get_tree().scene_changed
	await frames(3)
	assert(Sound.town == null and Sound.foes.is_empty() and Sound.music.piece == "court")
	for suffix: String in ["",".bak"]:
		if FileAccess.file_exists(SaveManager.path+suffix):
			DirAccess.remove_absolute(SaveManager.path+suffix)
	print("PASS: sound files levels layers scenes hits boss volume")
	get_tree().quit()
