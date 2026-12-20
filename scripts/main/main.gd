extends Node

const HUD := preload("res://ui/hud.gd")
const DEBUG := preload("res://ui/debug.gd")
var hud: CanvasLayer
var menu: CanvasLayer
var builds: BuildMenu
var chart: CanvasLayer
var stop := 0.0
var shake := 0.0
var hitstop_enabled := true
var shake_enabled := true

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	$Room.process_mode = Node.PROCESS_MODE_PAUSABLE
	hud = HUD.new()
	add_child(hud)
	hud.setup($Room.hero)
	menu = DEBUG.new()
	add_child(menu)
	if $Room is OldTown:
		builds = BuildMenu.new()
		add_child(builds)
		builds.setup($Room.build)
		builds.visibility_updated.connect(sync_pause)
	menu.setup(self, $Room)
	if $Room is OldTown:
		chart = CanvasLayer.new()
		chart.layer = 3
		add_child(chart)
		chart.add_child(preload("res://ui/map.gd").new())
		chart.hide()
		$Room.completed.connect(end_town)
		hud.town = $Room
	EventBus.finished.connect(end_duel)
	EventBus.impact.connect(impact)
	project_world(Vector2.ZERO)

func project_world(offset: Vector2) -> void:
	# Nur die Welt wird projiziert. Menüs bleiben pixelgenau.
	get_viewport().canvas_transform = Transform2D(Vector2.RIGHT, Vector2(0,0.78), Vector2(0,80) + offset)

func impact(_at: Vector2, _amount: int, heavy: bool, _friendly: bool) -> void:
	if hitstop_enabled:
		stop = maxf(stop, 0.065 if heavy else 0.035)
		sync_pause.call_deferred()
	if shake_enabled:
		shake = maxf(shake, 7 if heavy else 3)

func sync_pause() -> void:
	get_tree().paused = stop > 0 or (builds != null and builds.visible) or (chart != null and chart.visible) or menu.visible or $Result.visible

func _process(delta: float) -> void:
	if stop > 0:
		stop = maxf(0, stop - delta)
		if stop == 0:
			sync_pause()
	if shake > 0:
		shake = maxf(0, shake - 45 * delta)
		project_world(Vector2.from_angle(RNG.cosmetic.randf() * TAU) * shake)

func end_town() -> void:
	$Result/Caption.text = "03:00   ·   Das Domtor ist frei.\n%d Stationen   /   %d Gold   /   Seed %d\n\nEnter oder A   ·   Neue Nacht" % [RunManager.rows.size(),RunManager.gold,RunManager.run_seed]
	end_duel()

func end_duel() -> void:
	$Result.show()
	menu.hide()
	sync_pause.call_deferred()

func _input(event: InputEvent) -> void:
	if builds and builds.visible:
		if builds.viewing and (event.is_action_pressed("toggle_build") or event.is_action_pressed("ui_cancel")):
			builds.close()
			get_viewport().set_input_as_handled()
		elif builds.pending and event.is_action_pressed("ui_cancel"):
			builds.back()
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
		return
	if OS.is_debug_build() and event.is_action_pressed("debug_toggle") and not $Result.visible:
		menu.visible = not menu.visible
		sync_pause()
		get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_restart") or ($Result.visible and (event.is_action_pressed("ui_accept") or event.is_action_pressed("interact"))):
		get_tree().paused = false
		get_tree().reload_current_scene()

func _exit_tree() -> void:
	get_tree().paused = false
	get_viewport().canvas_transform = Transform2D.IDENTITY