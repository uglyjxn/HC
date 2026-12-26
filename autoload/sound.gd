extends Node

# Aller Ton des Spiels: Geräusche, Umgebung und Musik.
# Der Knoten beobachtet das Spiel nur. Er hängt sich an Signale und liest Zustände aus,
# die Spielregeln wissen nichts von ihm. Direkt gerufen wird er nur aus effect_executor.gd,
# weil Segen keine Signale senden.
# Neue Geräusche: Datei nach assets/sound legen (Varianten als name_1, name_2 …), Pegel in LEVEL.

const SOUNDS := "res://assets/sound/"
const MUSIC := "res://assets/music/"
# Pegel in dB. Alle Dateien sind gleich laut ausgesteuert, gemischt wird nur hier.
const LEVEL: Dictionary[String,float] = {
	"sabre":-13, "sabre_spin":-10, "spear":-13, "spear_throw":-11, "heavy_swing":-10,
	"door_slam":-7, "door_guard":-8, "gun_shot":-6, "gun_slug":-4, "gun_reload":-13, "gun_aim":-15,
	"cast":-13, "pickup":-17, "dash":-12, "hurt":-6, "death":-4, "second_breath":-7, "heal":-14,
	"ultimate":-4, "heartbeat":-12, "step":-27,
	"hit":-10, "hit_heavy":-7, "hit_armor":-12, "armor_break":-8, "crit":-15, "wall_slam":-6,
	"enemy_die":-12, "enemy_die_big":-5, "enemy_fall":-10, "spawn":-13, "warn":-17, "warn_heavy":-12,
	"enemy_swing":-13, "bite":-12, "howl":-10, "charge":-9, "shot":-14, "summon":-12, "blink":-12,
	"blast":-9, "boss_phase":-4, "toll":-7, "hands":-8, "bark":-9,
	"lightning":-11, "wave":-12, "freeze":-12, "frost":-19, "burn":-18, "poison":-19, "curse":-19,
	"flood":-7, "flood_warn":-9, "splash":-9, "croak":-9, "siren":-12, "porcelain":-10,
	"riders":-9, "stasis":-9,
	"gate":-10, "enter":-13, "gas_warn":-20, "gas_burst":-11, "coins":-15, "pay":-14,
	"bell_low":-10, "bell_small":-12, "tick":-19,
	"ui_move":-20, "ui_press":-13, "ui_back":-14, "paper":-16, "chalk":-16,
	"far_bell":-20, "far_owl":-22, "far_dog":-24, "far_creak":-24,
	"sting_clear":-5, "sting_boon":-4, "sting_victory":0, "sting_defeat":0, "sting_boss":0
}
# Mindestabstand in Millisekunden, damit Flächentreffer nicht zum Brei werden.
const GAP: Dictionary[String,int] = {
	"hit":35, "hit_armor":50, "enemy_die":60, "lightning":70, "blast":60, "shot":55, "wave":90,
	"frost":180, "burn":180, "poison":180, "curse":180, "crit":80, "warn":90, "spawn":120,
	"ui_move":45, "chalk":120, "coins":150
}
# Klang je Schlagstufe (drei Hiebe, Spezial, Dash-Hieb), Schlüssel ist der Dateiname der Waffe.
const SWINGS: Dictionary[String,Array] = {
	"hunter_sabre":["sabre","sabre","sabre_spin","sabre_spin","sabre"],
	"silver_spear":["spear","spear","spear","spear_throw","spear"],
	"twin_sabres":["sabre","sabre","sabre_spin","sabre","sabre_spin"],
	"weathercock":["spear","spear","heavy_swing","spear_throw","spear"],
	"pitch_dragon":["burn","burn","burn","gas_burst","gas_burst"],
	"revolving_door":["heavy_swing","heavy_swing","heavy_swing","door_slam","heavy_swing"]
}
# Klang beim Ausführen eines Gegnerangriffs. Geschosse und fallende Glocken melden sich selbst.
const ATTACKS: Dictionary[String,String] = {
	"bite":"bite", "howl":"howl", "smash":"blast", "charge":"charge", "blink":"blink",
	"swarm":"blast", "blasts":"blast", "summon":"summon", "waltz":"blink", "hands":"hands",
	"shot":"", "fan":"", "spiral":"", "toll":"", "bells":"", "pour":"gas_burst",
	"croak":"croak", "stomp":"splash", "song":"siren", "hook":"spear_throw", "tide":"door_slam", "cups":"porcelain", "flood":"flood",
	"knell":"blast", "volley":"", "whirl":"wave", "lid":"", "haunt":""
}
const HEAVY := ["smash","charge","blasts","howl","swarm","claws","summon","waltz","hands","toll","bells","pour","stomp","croak","hook","tide","cups","flood","knell","whirl","lid","haunt"]
const FAR := ["far_bell","far_owl","far_owl","far_dog","far_creak"]
# Hebt alle Geräusche gegenüber der Musik an.
const LIFT := 4.0
const STRIDE := 92.0
const SILENT := -60.0
const OPEN_HZ := 20000.0
const MUFFLED_HZ := 750.0

var clips: Dictionary[String,Array] = {}
var last_played: Dictionary[String,int] = {}
var last_pick: Dictionary[String,int] = {}
var flat: Array[AudioStreamPlayer] = []
var placed: Array[AudioStreamPlayer2D] = []
var music := Channel.new()
var ambience := Channel.new()
var signal_player := AudioStreamPlayer.new()
# Zweite Spur des Musikstücks: Kampf, zweite Phase oder volle Besetzung im Hof.
var layer := 0.0
var muffle := 0.0
# Eigener Zufall, der Lauf bleibt davon unberührt.
var dice := RandomNumberGenerator.new()

var scene: Node
var town: OldTown
var hero: Hunter
var foes: Dictionary[Revenant,Dictionary] = {}
var seen: Dictionary = {}
var won := false
var walked := 0.0
var beat := 0.0
var far := 12.0
var pressed_at := 0
# Kurz nach Raum- und Szenenwechsel zählen geänderte Werte nicht als Ereignis.
var settle := 0.0

# Zwei Abspieler im Wechsel, damit Stücke ineinander blenden.
class Channel:
	var players: Array[AudioStreamPlayer] = []
	var active := 0
	var piece := ""
	var tween: Tween

	func setup(parent: Node, bus: StringName) -> void:
		for i: int in 2:
			var player := AudioStreamPlayer.new()
			player.bus = bus
			player.volume_db = SILENT
			parent.add_child(player)
			players.append(player)

	func current() -> AudioStreamPlayer:
		return players[active]

	func swap(next: String, stream: AudioStream, level: float, fade: float) -> void:
		piece = next
		if tween:
			tween.kill()
		var old := current()
		active = 1-active
		var player := current()
		player.stop()
		tween = player.create_tween().set_parallel().set_ignore_time_scale()
		if old.playing:
			tween.tween_property(old,"volume_db",SILENT,fade).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
			tween.tween_callback(old.stop).set_delay(fade)
		if stream:
			player.stream = stream
			player.volume_db = -30
			player.play()
			tween.tween_property(player,"volume_db",level,fade*0.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	dice.randomize()
	for file: String in ResourceLoader.list_directory(SOUNDS):
		if file.get_extension() not in ["wav","ogg"]:
			continue
		var id := file.get_basename()
		var tail := id.get_slice("_",id.get_slice_count("_")-1)
		if tail.is_valid_int():
			id = id.trim_suffix("_"+tail)
		if not clips.has(id):
			clips[id] = []
		clips[id].append(load(SOUNDS+file))
	for i: int in 10:
		var player := AudioStreamPlayer.new()
		player.bus = &"Effects"
		add_child(player)
		flat.append(player)
	for i: int in 24:
		var player := AudioStreamPlayer2D.new()
		player.bus = &"Effects"
		player.panning_strength = 0.7
		add_child(player)
		placed.append(player)
	signal_player.bus = &"Music"
	add_child(signal_player)
	music.setup(self,&"Music")
	ambience.setup(self,&"Ambience")
	get_tree().node_added.connect(notice)
	EventBus.impact.connect(impact)
	EventBus.wall_slam.connect(func(at: Vector2) -> void: play("wall_slam",at))

# Beim Beenden loslassen, sonst meldet Godot noch benutzte Klänge.
func _exit_tree() -> void:
	for player: Node in get_children():
		player.stop()
		player.stream = null

# --- Abspielen ---------------------------------------------------------------

func play(id: String, at := Vector2.INF, boost := 0.0) -> void:
	if not clips.has(id):
		return
	var now := Time.get_ticks_msec()
	if now-last_played.get(id,-1000) < GAP.get(id,20):
		return
	last_played[id] = now
	var takes: Array = clips[id]
	var pick := dice.randi() % takes.size()
	if takes.size() > 1 and pick == last_pick.get(id,-1):
		pick = (pick+1) % takes.size()
	last_pick[id] = pick
	var level: float = LEVEL.get(id,-12.0)+LIFT+boost
	# Glocken und Fernes bleiben in Stimmung, alles andere schwankt leicht.
	var pitch := 1.0 if id.begins_with("bell") or id.begins_with("ui") else dice.randf_range(0.95,1.05)
	if at.is_finite():
		var player := free_placed()
		player.global_position = at
		player.stream = takes[pick]
		player.volume_db = level
		player.pitch_scale = pitch
		player.play()
	else:
		var player := free_flat()
		player.stream = takes[pick]
		player.volume_db = level
		player.pitch_scale = pitch
		player.play()

# Am Ort eines Knotens, der seine Position gerade erst bekommt.
func play_late(id: String, who: int) -> void:
	var node := instance_from_id(who) as Node2D
	if node and node.is_inside_tree():
		play(id,node.global_position)

# Freier Abspieler, sonst der am längsten laufende.
func free_flat() -> AudioStreamPlayer:
	var oldest := flat[0]
	for player: AudioStreamPlayer in flat:
		if not player.playing:
			return player
		if player.get_playback_position() > oldest.get_playback_position():
			oldest = player
	return oldest

func free_placed() -> AudioStreamPlayer2D:
	var oldest := placed[0]
	for player: AudioStreamPlayer2D in placed:
		if not player.playing:
			return player
		if player.get_playback_position() > oldest.get_playback_position():
			oldest = player
	return oldest

func signal_tune(id: String) -> void:
	signal_player.stream = load(MUSIC+id+".ogg")
	signal_player.volume_db = LEVEL[id]
	signal_player.play()

# --- Musik und Umgebung ------------------------------------------------------

func layered(piece: String) -> AudioStreamSynchronized:
	var sync := AudioStreamSynchronized.new()
	sync.stream_count = 2
	for i: int in 2:
		var stream := load(MUSIC+piece+["_a","_b"][i]+".ogg") as AudioStreamOggVorbis
		stream.loop = true
		sync.set_sync_stream(i,stream)
	sync.set_sync_stream_volume(1,layer_db())
	return sync

func layer_db() -> float:
	return linear_to_db(maxf(0.001,layer))

# Was gerade laufen soll: [Stück, zweite Spur, Umgebung].
func score() -> Array:
	if scene == null:
		return ["",0.0,""]
	match scene.scene_file_path:
		"res://scenes/title/title.tscn": return ["court",0.0,"amb_night"]
		"res://scenes/hub/clock_tower.tscn": return ["court",1.0,"amb_court"]
	if town:
		if result_shown() or hero_dead():
			return ["",0.0,"amb_night"]
		if is_instance_valid(town.boss):
			# Zweiter Akt halb, dritter Akt volle Besetzung. Gilt auch fürs Duell an der Tafel.
			var acts := maxi(1,AttackPattern.acts(town.boss.data).size()-1)
			var fury: float = [0.0,0.55,1.0][clampi(town.boss.pattern.phase-1,0,2)] if acts > 1 else float(town.boss.pattern.phase > 1)
			return ["severin",fury,"amb_cathedral"]
		if RunManager.current and RunManager.current.kind == "boss":
			# Vor dem Boss nur Raumton und Glocke, die Orgel setzt mit ihm ein.
			return [music.piece if music.piece == "severin" else "",layer,"amb_cathedral"]
		var fight := RunManager.current != null and not RunManager.current.peaceful() and not RunManager.cleared
		# Unter der Erde ruft keine Eule.
		return ["night",1.0 if fight else 0.0,"amb_cathedral" if RunManager.area() > 0 else "amb_night"]
	if hero and scene.has_node("Room"):
		return ["" if hero_dead() else "night",1.0,"amb_night"]
	return ["",0.0,""]

func conduct(dt: float) -> void:
	var want := score()
	# Kampf setzt schnell ein und klingt langsam aus.
	layer = move_toward(layer,want[1],dt*(1.8 if want[1] > layer else 0.4))
	if want[0] != music.piece:
		layer = want[1]
		music.swap(want[0],layered(want[0]) if want[0] else null,0.0,2.4 if want[0] else 1.2)
	elif music.piece:
		(music.current().stream as AudioStreamSynchronized).set_sync_stream_volume(1,layer_db())
	if want[2] != ambience.piece:
		var bed: AudioStreamOggVorbis = clips[want[2]][0] if want[2] else null
		if bed:
			bed.loop = true
		ambience.swap(want[2],bed,-3.0,3.0)
	# In Menüs klingt die Musik wie hinter einer Tür.
	muffle = move_toward(muffle,1.0 if town and get_tree().paused and not result_shown() else 0.0,dt*3.5)
	var filter := AudioServer.get_bus_effect(AudioServer.get_bus_index(&"Music"),0) as AudioEffectLowPassFilter
	filter.cutoff_hz = OPEN_HZ*pow(MUFFLED_HZ/OPEN_HZ,muffle)
	if want[2] and want[2] != "amb_cathedral":
		far -= dt
		if far <= 0:
			far = dice.randf_range(11,26)
			play(FAR[dice.randi() % FAR.size()])

# --- Beobachten --------------------------------------------------------------

func notice(node: Node) -> void:
	if node is BaseButton:
		node.focus_entered.connect(func() -> void:
			if Time.get_ticks_msec()-pressed_at > 120:
				play("ui_move"))
		node.pressed.connect(func() -> void:
			pressed_at = Time.get_ticks_msec()
			play("ui_back" if node is Button and node.text.begins_with("Zurück") else "ui_press"))
	elif node is Slider:
		node.value_changed.connect(func(_value: float) -> void: play("ui_move",Vector2.INF,8.0))
	elif node is Hunter:
		node.ready.connect(follow_hero.bind(node),CONNECT_ONE_SHOT)
	elif node is Revenant:
		node.ready.connect(follow_foe.bind(node),CONNECT_ONE_SHOT)
	elif node is OldTown:
		node.ready.connect(follow_town.bind(node),CONNECT_ONE_SHOT)
	elif node is TollBell:
		node.tree_exiting.connect(func() -> void:
			var first: bool = is_instance_valid(node.actor) and node.actor.state == Revenant.State.ATTACK
			if first or node.age >= node.fuse:
				play("toll",node.global_position))
	elif node is BellWave:
		play("bell_low")
	elif node is EnemyProjectile:
		# Die Position steht erst nach launch().
		play_late.call_deferred("shot",node.get_instance_id())

func follow_hero(actor: Hunter) -> void:
	hero = actor
	walked = 0
	actor.attack.struck.connect(swing)
	actor.attack.gun.fired.connect(func(clip: String) -> void: play("gun_slug" if clip == "slug" else "gun_shot"))
	actor.attack.gun.reloading.connect(func(_seconds: float) -> void: play("gun_reload"))
	actor.attack.door.swung.connect(func(clip: String, _seconds: float) -> void: play({"release":"door_slam","throw":"spear_throw","catch":"door_guard"}.get(clip,"heavy_swing")))
	actor.attack.door.absorbed.connect(func(_amount: int) -> void: play("door_guard"))
	actor.cast_fired.connect(func() -> void: play("cast"))
	actor.ultimate_called.connect(func() -> void: play("ultimate"))
	actor.health.died.connect(func() -> void: play("death"))
	seen.clear()

func swing(index: int) -> void:
	if not is_instance_valid(hero) or hero.attack.weapon.gun or hero.attack.weapon.door:
		return
	var set: Array = SWINGS.get(hero.attack.weapon.resource_path.get_file().get_basename(),[])
	play(set[index] if index < set.size() else "heavy_swing")

func follow_town(room: OldTown) -> void:
	town = room
	won = false
	room.completed.connect(func() -> void: won = true)
	room.layout_changed.connect(entered)
	room.bark.connect(func(_text: String) -> void: play("bark"))
	room.build.offer_ready.connect(func() -> void: play("paper"))
	# Die Nacht beginnt mit einem Glockenschlag.
	play("bell_low")
	seen.clear()
	settle = 0.4

func entered() -> void:
	settle = 0.4
	play("enter")
	if RunManager.current.kind == "boss":
		signal_tune("sting_boss")

func follow_foe(foe: Revenant) -> void:
	foes[foe] = {"state":foe.state,"armor":-1,"phase":1,"remaining":0}
	foe.health.died.connect(func() -> void:
		var pit := AbyssPit.swallows(foe)
		var big := foe.data.elite or not foe.data.second.is_empty()
		play("enemy_fall" if pit else ("enemy_die_big" if big else "enemy_die"),foe.global_position))
	foe.tree_exiting.connect(func() -> void: foes.erase(foe))
	play_late.call_deferred("spawn",foe.get_instance_id())

func impact(at: Vector2, _amount: int, heavy: bool, friendly: bool) -> void:
	if friendly:
		play("hurt")
		return
	# Das Signal nennt kein Ziel: Es ist der Gegner an genau dieser Stelle.
	var foe: Revenant
	for unit: Revenant in foes:
		if unit.global_position.distance_to(at) < 2:
			foe = unit
			break
	var before: int = foes[foe].armor if foe else 0
	if foe and before > 0:
		foes[foe].armor = foe.health.armor
		play("armor_break" if foe.health.armor == 0 else "hit_armor",at)
	else:
		play("hit_heavy" if heavy else "hit",at)
	if is_instance_valid(hero) and hero.stats.critical:
		play("crit",at)

func hero_dead() -> bool:
	return is_instance_valid(hero) and hero.is_node_ready() and hero.health.current <= 0

func result_shown() -> bool:
	return scene != null and scene.has_node("Result") and scene.get_node("Result").visible

# Meldet, ob sich ein Wert geändert hat, und liefert den Unterschied. Der erste Blick zählt nicht.
func change(key: String, value: float) -> float:
	var before: float = seen.get(key,value)
	seen[key] = value
	return value-before

func _process(delta: float) -> void:
	var now := get_tree().current_scene
	if now != scene:
		if now and scene and signal_player.playing:
			var fade := create_tween()
			fade.tween_property(signal_player,"volume_db",SILENT,1.5)
			fade.tween_callback(signal_player.stop)
		scene = now
		seen.clear()
	if not is_instance_valid(town) or not town.is_inside_tree():
		town = null
	if not is_instance_valid(hero) or not hero.is_inside_tree():
		hero = null
	# Die Zeitlupe bei Treffern soll Musik und Blenden nicht anhalten.
	var real := minf(0.1,delta/maxf(0.001,Engine.time_scale))
	settle = maxf(0,settle-real)
	conduct(real)
	if hero:
		watch_hero(real,delta)
	if town:
		watch_town()
	watch_foes()
	watch_scene()

func watch_hero(real: float, delta: float) -> void:
	if change("dash",hero.dash.remaining) > 0:
		play("dash")
	if change("aim",float(hero.attack.gun.aiming >= 0)) > 0:
		play("gun_aim")
	if change("brace",float(hero.attack.door.bracing >= 0)) > 0:
		play("gun_aim")
	var ammo := change("ammo",hero.ammo)
	var healed := change("health",hero.health.current)
	if change("lives",hero.health.lives) < 0 and settle == 0:
		play("second_breath")
	elif healed > 0 and settle == 0 and scene.scene_file_path != "res://scenes/hub/clock_tower.tscn":
		play("heal")
	if ammo > 0 and settle == 0:
		play("pickup")
	if hero.dash.remaining <= 0 and hero.velocity.length() > 40 and not get_tree().paused:
		walked += minf(hero.velocity.length(),320)*delta
		if walked >= STRIDE:
			walked = 0
			play("step")
	# Unter einem Viertel Leben schlägt das Herz hörbar.
	if town and hero.health.current > 0 and hero.health.current*4 < hero.health.maximum and not get_tree().paused:
		beat -= real
		if beat <= 0:
			beat = 1.05
			play("heartbeat")

func watch_town() -> void:
	if change("cleared",float(RunManager.cleared)) > 0 and not won:
		play("gate")
		signal_tune("sting_clear")
	var gold := change("gold",RunManager.gold)
	if gold != 0 and settle == 0:
		play("coins" if gold > 0 else "pay")
	var found := 0
	for entry: BuildManager.Entry in town.build.active:
		found += entry.level
	if change("finds",found) > 0:
		signal_tune("sting_boon")
	if change("chalk",RunManager.chalk.size()+RunManager.marked.size()) > 0:
		play("chalk")
	if change("stasis",float(town.build.executor.stasis > 0)) > 0:
		play("stasis")
	if is_instance_valid(town.lamp) and town.lamp.lit:
		var timer := change("lamp",town.lamp.timer)
		if timer > 0.5 and settle == 0:
			play("gas_burst",town.lamp.global_position)
		if change("hiss",float(town.lamp.timer < 1.1)) > 0:
			play("gas_warn",town.lamp.global_position)

	var channel := town.layout.channel
	if channel:
		var turn := change("tide",channel.tide)
		if turn > 0:
			play("flood" if channel.flooding() else "flood_warn")

func watch_foes() -> void:
	for unit: Revenant in foes:
		var memory: Dictionary = foes[unit]
		memory.armor = unit.health.armor
		var pattern := unit.pattern
		if pattern.phase > memory.phase:
			play("boss_phase")
		memory.phase = pattern.phase
		if unit.state != memory.state:
			memory.state = unit.state
			if unit.state == Revenant.State.TELEGRAPH:
				play("warn_heavy" if pattern.kind in HEAVY else "warn",unit.global_position)
			elif unit.state == Revenant.State.ATTACK:
				var id: String = ATTACKS.get(pattern.kind,"enemy_swing")
				if id:
					play(id,unit.global_position)
		elif pattern.kind in ["claws","waltz"] and pattern.remaining < memory.remaining:
			play("enemy_swing" if pattern.kind == "claws" else "blink",unit.global_position)
		memory.remaining = pattern.remaining

func watch_scene() -> void:
	if scene == null:
		return
	if result_shown():
		if change("result",1.0) > 0:
			signal_tune("sting_victory" if won else "sting_defeat")
	else:
		change("result",0.0)
	# Die Karte gehört zu main.gd.
	var chart: Variant = scene.get("chart")
	if chart is CanvasLayer and change("chart",float(chart.visible)) != 0:
		play("paper")
	if scene.scene_file_path == "res://scenes/title/title.tscn":
		var view: TitleView = scene.view
		if change("tick",view.tick) != 0 and not view.striking:
			play("tick")
		if change("striking",float(view.striking)) > 0:
			play("bell_low",Vector2.INF,4.0)
	# Glockenschläge im Hof an- und ausschalten, Talente kaufen.
	if change("bells",GameState.bells.size()) > 0:
		play("bell_small")
	if change("memories",GameState.memories) < 0:
		play("pay")
