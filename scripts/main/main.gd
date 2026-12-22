extends Node

const HUD := preload("res://ui/hud.gd")
const DEBUG := preload("res://ui/debug.gd")
var hud: CanvasLayer
var menu: CanvasLayer
var station: StationMenu
var builds: BuildMenu
var chart: CanvasLayer
var pause_menu: PauseMenu
var shake_scale := 1.0
# Hitstop läuft über Zeitlupe statt Pause, damit keine Eingaben verloren gehen.
const HITSTOP_SCALE := 0.02
var stop := 0.0
var last_tick := 0
var shake := 0.0
var hitstop_enabled := true
var shake_enabled := true
var view := WorldView.new()

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	$Room.process_mode = Node.PROCESS_MODE_PAUSABLE
	hud = HUD.new()
	add_child(hud)
	hud.setup($Room.hero)
	menu = DEBUG.new()
	add_child(menu)
	if $Room is OldTown:
		station = StationMenu.new()
		add_child(station)
		station.setup($Room)
		station.changed.connect(sync_pause)
		builds = BuildMenu.new()
		add_child(builds)
		builds.setup($Room.build)
		builds.visibility_updated.connect(sync_pause)
	menu.setup(self, $Room)
	pause_menu = PauseMenu.new()
	add_child(pause_menu)
	pause_menu.changed.connect(sync_pause)
	pause_menu.changed.connect(read_settings)
	pause_menu.give_up.connect(finish_run.bind(false))
	pause_menu.quit.connect(quit_run)
	read_settings()
	SettingsMenu.apply()
	if $Room is OldTown:
		chart = CanvasLayer.new()
		chart.layer = 3
		add_child(chart)
		chart.add_child(preload("res://ui/map.gd").new())
		chart.hide()
		$Room.completed.connect(end_town)
		hud.town = $Room
		$Room.remark.connect(func(text: String) -> void: hud.say(text,4))
	EventBus.finished.connect(end_duel)
	if $Room is OldTown:
		var bark := BossBark.new()
		add_child(bark)
		$Room.bark.connect(bark.say)
	EventBus.impact.connect(impact)
	add_child(view)
	view.setup($Room.hero, $Room.world_bounds)
	if $Room is OldTown:
		$Room.layout_changed.connect(reframe)

func read_settings() -> void:
	hitstop_enabled = SettingsMenu.value("hitstop")
	shake_scale = float(SettingsMenu.value("shake"))
	shake_enabled = shake_scale > 0

# Beim Raumwechsel neue Grenzen übernehmen und die Kamera auf Elias setzen.
func reframe() -> void:
	view.bounds = $Room.world_bounds
	view.snap()

func project_world(offset: Vector2) -> void:
	# Nur die Welt wird projiziert. Menüs bleiben pixelgenau.
	view.shake = offset
	view.apply()

func impact(_at: Vector2, _amount: int, heavy: bool, _friendly: bool) -> void:
	if hitstop_enabled:
		stop = maxf(stop, 0.065 if heavy else 0.035)
		Engine.time_scale = HITSTOP_SCALE
	if shake_enabled:
		shake = maxf(shake, (7 if heavy else 3) * shake_scale)

func sync_pause() -> void:
	if not is_inside_tree():
		return
	get_tree().paused = (station != null and station.visible) or (builds != null and builds.visible) or (chart != null and chart.visible) or menu.visible or $Result.visible or (pause_menu != null and pause_menu.visible)

func _process(_delta: float) -> void:
	# Echtzeit messen, weil delta während der Zeitlupe mitskaliert wird.
	var now := Time.get_ticks_usec()
	var real := minf(0.1, (now - last_tick) / 1000000.0) if last_tick > 0 else 0.0
	last_tick = now
	if stop > 0:
		stop = maxf(0, stop - real)
		if stop == 0:
			Engine.time_scale = 1.0
	if shake > 0:
		shake = maxf(0, shake - 45 * real)
		view.shake = Vector2.from_angle(RNG.cosmetic.randf() * TAU) * shake
	else:
		view.shake = Vector2.ZERO
	view.step(real)

func end_town() -> void:
	finish_run(true)

func end_duel() -> void:
	finish_run(false)

func finish_run(victory: bool) -> void:
	if $Result.visible:
		return
	if $Room is OldTown:
		var first := victory and GameState.wins == 0
		RunManager.finish(victory)
		$Result/Caption.hide()
		hud.hide()
		chart.hide()
		station.hide()
		builds.hide()
		var result := preload("res://ui/night_result.gd").new()
		$Result.add_child(result)
		result.present(victory,first,$Room.build)
	$Result.show()
	menu.hide()
	sync_pause.call_deferred()

# Beenden aus dem Pausemenü: die Nacht zählt als verloren, danach zum Glockenturm.
func quit_run() -> void:
	if $Room is OldTown:
		RunManager.finish(false)
		get_tree().paused = false
		get_tree().change_scene_to_file.call_deferred("res://scenes/hub/clock_tower.tscn")
	else:
		get_tree().quit()

func _input(event: InputEvent) -> void:
	if $Result.visible:
		return
	if builds and builds.visible:
		if builds.viewing and (event.is_action_pressed("toggle_build") or event.is_action_pressed("ui_cancel")):
			builds.close()
			get_viewport().set_input_as_handled()
		elif builds.pending and event.is_action_pressed("ui_cancel"):
			builds.back()
			get_viewport().set_input_as_handled()
		return
	if station and station.visible:
		return
	if pause_menu.visible:
		return
	if event.is_action_pressed("pause") and not $Result.visible and not (chart and chart.visible) and not menu.visible:
		pause_menu.can_give_up = $Room is OldTown
		pause_menu.open()
		get_viewport().set_input_as_handled()
		return
	if builds and event.is_action_pressed("toggle_build") and not chart.visible and not menu.visible and not $Result.visible:
		builds.overview()
		get_viewport().set_input_as_handled()
		return
	if chart and event.is_action_pressed("toggle_map") and not menu.visible and not $Result.visible:
		chart.visible = not chart.visible
		chart.get_child(0).queue_redraw()
		sync_pause()
		get_viewport().set_input_as_handled()
		return
	if chart and chart.visible:
		if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
			chart.hide()
			sync_pause()
			get_viewport().set_input_as_handled()
		return
	if OS.is_debug_build() and event.is_action_pressed("debug_toggle") and not $Result.visible:
		menu.visible = not menu.visible
		sync_pause()
		get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_restart") or ($Result.visible and (event.is_action_pressed("ui_accept") or event.is_action_pressed("interact"))):
		get_tree().paused = false
		if $Room is OldTown and $Result.visible:
			get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
		else:
			get_tree().reload_current_scene()

func _exit_tree() -> void:
	Engine.time_scale = 1.0
	get_tree().paused = false
	get_viewport().canvas_transform = Transform2D.IDENTITY