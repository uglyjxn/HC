extends Node

const HUD := preload("res://ui/hud.gd")
const DEBUG := preload("res://ui/debug.gd")
var hud: CanvasLayer
var menu: CanvasLayer
var station: StationMenu
var builds: BuildMenu
var chart: CanvasLayer
var pause_menu: PauseMenu
var balance: BalanceMenu
var shake_scale := 1.0
# Hitstop läuft über Zeitlupe statt Pause, damit keine Eingaben verloren gehen.
const HITSTOP_SCALE := 0.02
var stop := 0.0
# Ein langsames Bild beim Treffer darf die Trefferpause nicht verschlucken.
var fresh := false
var last_tick := 0
var shake := 0.0
# Stoß der Kamera in Schlagrichtung und kurzer Zoom, beide klingen in Echtzeit ab.
var kick := Vector2.ZERO
var punch := 0.0
# Zeitlupe nach dem letzten Gegner eines Raums.
var slow := 0.0
var rest := 1.0
# Echtzeit seit dem letzten leichten Treffer.
var lull := 1.0
var hitstop_enabled := true
var shake_enabled := true
var view := WorldView.new()
var curtain: ColorRect

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	$Room.process_mode = Node.PROCESS_MODE_PAUSABLE
	hud = HUD.new()
	add_child(hud)
	hud.setup($Room.hero)
	if $Room is OldTown:
		# Unter den Anzeigen, über dem Raum.
		curtain = ColorRect.new()
		curtain.color = Color("05050c")
		curtain.set_anchors_preset(Control.PRESET_FULL_RECT)
		curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
		hud.add_child(curtain)
		hud.move_child(curtain,0)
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
	if OS.is_debug_build() and $Room is OldTown:
		balance = BalanceMenu.new()
		add_child(balance)
		balance.setup($Room)
		balance.changed.connect(sync_pause)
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
	EventBus.hit.connect(land)
	add_child(view)
	view.stiffness = 9.0
	view.lead = 0.42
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

func land(target: Fighter, impulse: Vector2, grade: int) -> void:
	var hurt := target is Hunter
	# Der letzte Gegner des Raums: on_kill lief schon, der Raum gilt als geschafft.
	var last := grade == HitFeel.KILL and not hurt and $Room is OldTown and RunManager.cleared
	if hitstop_enabled:
		var hold: float = 0.14 if last else (0.07 if hurt else HitFeel.STOP[grade])
		# Leichte Treffer halten nur die Beteiligten an, der Rest des Raums läuft weiter.
		var local := grade == HitFeel.LIGHT and not last
		# Bei Trefferhagel bleibt das Spiel flüssig: Folgetreffer halten nur kurz an.
		if minf(rest,lull) < 0.1 and grade == HitFeel.LIGHT:
			hold *= 0.4
		# Flammen treffen viermal je Sekunde und drücken kaum, sie halten nichts an.
		if grade == HitFeel.LIGHT and impulse != Vector2.ZERO and impulse.length() < 40:
			hold = 0
		if local:
			if hold > 0:
				lull = 0.0
				if hurt:
					(target as Hunter).freeze(hold)
				else:
					target.hold = maxf(target.hold,hold)
					if $Room.hero.struck_at < 0.12:
						$Room.hero.freeze(hold*0.7)
		else:
			stop = maxf(stop, hold)
			fresh = true
		if last:
			slow = HitFeel.SLOW
		if stop > 0:
			Engine.time_scale = HITSTOP_SCALE
	if shake_enabled:
		shake = maxf(shake, (7.0 if hurt else HitFeel.SHAKE[grade]) * shake_scale)
		kick = (kick + HitFeel.screen(impulse) * HitFeel.KICK[grade] * shake_scale).limit_length(16.0 * shake_scale)
		punch = maxf(punch, (0.06 if last else HitFeel.PUNCH[grade]) * shake_scale)

func sync_pause() -> void:
	if not is_inside_tree():
		return
	# Gespräche und Karten zeigen selbst, was man dafür wissen muss.
	hud.visible = not (station != null and station.visible and station.talk.visible) and not (builds != null and builds.visible) and not $Result.visible
	get_tree().paused = (station != null and station.visible) or (builds != null and builds.visible) or (chart != null and chart.visible) or menu.visible or $Result.visible or (pause_menu != null and pause_menu.visible) or (balance != null and balance.visible)

func _process(_delta: float) -> void:
	# Echtzeit messen, weil delta während der Zeitlupe mitskaliert wird.
	var now := Time.get_ticks_usec()
	var real := minf(0.1, (now - last_tick) / 1000000.0) if last_tick > 0 else 0.0
	last_tick = now
	if HitFeel.fixed > 0:
		real = HitFeel.fixed
	HitFeel.real = real
	lull += real
	if stop > 0:
		stop = maxf(0, stop - (minf(real,1.0/60.0) if fresh else real))
		fresh = false
		rest = 0.0
		if stop == 0:
			Engine.time_scale = 1.0
	else:
		rest += real
		if slow > 0:
			# Erst fast stehen, dann weich zurück auf volles Tempo.
			slow = maxf(0, slow - real)
			Engine.time_scale = lerpf(1.0, 0.18, smoothstep(0.0, 0.7, slow / HitFeel.SLOW))
	kick *= exp(-15.0 * real)
	punch *= exp(-9.0 * real)
	shake = maxf(0, shake - 45 * real)
	view.shake = kick + (Vector2.from_angle(RNG.cosmetic.randf() * TAU) * shake if shake > 0 else Vector2.ZERO)
	view.punch = punch
	if curtain:
		curtain.color.a = $Room.dimness()
	view.step(real)

func end_town() -> void:
	# Der letzte Schlag gegen den Endgegner darf wirken, bevor das Ergebnis kommt.
	if $Room.build.savor:
		$Room.hero.health.immune = 10
		await get_tree().create_timer(1.5,false,false,true).timeout
	finish_run(true)

func end_duel() -> void:
	finish_run(false)

func finish_run(victory: bool) -> void:
	if $Result.visible:
		return
	if $Room is OldTown:
		RunManager.finish(victory)
		$Result/Caption.hide()
		hud.hide()
		chart.hide()
		station.hide()
		builds.hide()
		var result := preload("res://ui/night_result.gd").new()
		$Result.add_child(result)
		result.present(victory,$Room.build)
	$Result.show()
	menu.hide()
	sync_pause.call_deferred()

# Aus dem Pausemenü ins Hauptmenü, die Nacht wartet dort. Lässt sie sich nicht sichern, zählt sie als verloren.
func quit_run() -> void:
	if $Room is OldTown:
		if RunManager.cleared and $Room.doors.is_empty():
			# Der letzte Gegner ist gefallen, nur das Ergebnis steht noch aus.
			finish_run(true)
			return
		var kept: bool = $Room.keep()
		if not kept:
			RunManager.finish(false)
		get_tree().paused = false
		get_tree().change_scene_to_file.call_deferred("res://scenes/title/title.tscn" if kept else "res://scenes/hub/clock_tower.tscn")
	else:
		get_tree().quit()

func _input(event: InputEvent) -> void:
	if $Result.visible or balance and balance.visible:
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
		pause_menu.leave_note = ""
		if $Room is OldTown and $Room.keep():
			pause_menu.leave_note = "Später geht es genau hier weiter" if $Room.steady() else "Dieser Raum beginnt dann von vorn"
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
	if balance and event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_F2:
		menu.hide()
		balance.open()
		get_viewport().set_input_as_handled()
		return
	if OS.is_debug_build() and event.is_action_pressed("debug_toggle") and not $Result.visible:
		menu.visible = not menu.visible
		sync_pause()
		get_viewport().set_input_as_handled()

func _unhandled_input(event: InputEvent) -> void:
	if (OS.is_debug_build() and event.is_action_pressed("debug_restart")) or ($Result.visible and (event.is_action_pressed("ui_accept") or event.is_action_pressed("interact"))):
		get_tree().paused = false
		if $Room is OldTown and $Result.visible:
			get_tree().change_scene_to_file("res://scenes/hub/clock_tower.tscn")
		else:
			get_tree().reload_current_scene()

func _exit_tree() -> void:
	Engine.time_scale = 1.0
	get_tree().paused = false
	get_viewport().canvas_transform = Transform2D.IDENTITY