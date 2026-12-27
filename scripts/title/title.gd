extends CanvasLayer

# Hauptmenü. Links Titel und Menüpunkte, dahinter das lebende Titelbild (TitleView).

const Brass := preload("res://district/brass.gd")
const TOWER := "res://scenes/hub/clock_tower.tscn"
const NIGHT := "res://scenes/main/old_town.tscn"
const LEFT := 92.0
const TOP := 306.0
const STEP := 46.0
const ASK := Rect2(390, 232, 500, 256)

@onready var view: TitleView = $View
var page: Control
var marker := Control.new()
var info: Label
var buttons: Array[Button] = []
var ask: Control
var curtain := ColorRect.new()
var settings := SettingsMenu.new()
var controls := PauseMenu.new()
var leaving := false
var time := 0.0
# Die gesicherte Nacht, leer ohne eine.
var night: Dictionary = {}

func _ready() -> void:
	get_tree().paused = false
	SettingsMenu.apply()
	GameState.load_profile()
	RunManager.leave()
	night = SaveManager.load_night()
	shade()
	page = UiStyle.root(self)
	build_title()
	add_child(settings)
	settings.closed.connect(back_to.bind("Einstellungen"))
	add_child(controls)
	controls.only_controls = true
	controls.changed.connect(func() -> void:
		if not controls.visible:
			back_to("Steuerung"))
	build_menu()
	var top := CanvasLayer.new()
	top.layer = 20
	add_child(top)
	curtain.color = Color("05050c")
	curtain.set_anchors_preset(Control.PRESET_FULL_RECT)
	curtain.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(curtain)
	create_tween().tween_property(curtain, "color:a", 0.0, 0.9)
	page.modulate.a = 0
	create_tween().tween_property(page, "modulate:a", 1.0, 0.8).set_delay(0.35)

# Dunkler Verlauf hinter der Schrift.
func shade() -> void:
	var ramp := Gradient.new()
	ramp.offsets = PackedFloat32Array([0, 0.45, 1])
	ramp.colors = PackedColorArray([Color("070716e6"), Color("070716a0"), Color("07071600")])
	var texture := GradientTexture2D.new()
	texture.gradient = ramp
	var rect := TextureRect.new()
	rect.texture = texture
	rect.size = Vector2(660, 720)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(rect)

func build_title() -> void:
	UiStyle.label(page, "DIE DREIZEHNTE", "titel", 46, UiStyle.TEXT, Vector2(LEFT, 74), 0, HORIZONTAL_ALIGNMENT_LEFT, 9)
	UiStyle.label(page, "STUNDE", "titel", 92, UiStyle.GOLD, Vector2(LEFT - 4, 112), 0, HORIZONTAL_ALIGNMENT_LEFT, 17)
	var line := Control.new()
	line.mouse_filter = Control.MOUSE_FILTER_IGNORE
	line.position = Vector2(LEFT, 246)
	line.draw.connect(func() -> void:
		line.draw_line(Vector2(12, 0), Vector2(452, 0), Color(Brass.GOLD, 0.7), 1.2, true)
		line.draw_line(Vector2(40, 5), Vector2(424, 5), Color(Brass.GOLD, 0.3), 1, true)
		# Dreizehn Stunden, die letzte leuchtet.
		for i: int in 13:
			Brass.point(line, Vector2(4 + i * 38, 0), 3.0 if i < 12 else 5.5, Brass.GOLD if i < 12 else Color("e2483c")))
	page.add_child(line)

func has_save() -> bool:
	return SaveManager.exists() or not night.is_empty()

# Wo „Fortsetzen“ hinführt.
func whereabouts() -> String:
	if night.is_empty():
		return "Zurück in den Glockenturm"
	var region := MapGenerator.AREAS[int(night.rows[0][0].area)]
	if int(night.current[0]) < 0:
		return "Kreuzgang, vor dem ersten Raum"
	return "%s, Raum %d von %d" % [region.name,int(night.current[0])+1,night.rows.size()]

func entries() -> Array[Array]:
	var list: Array[Array] = []
	if has_save():
		list.append(["Fortsetzen", whereabouts(), start])
	list.append(["Neues Spiel", "Ganz von vorn beginnen" if has_save() else "Die erste Nacht in der Domstadt", new_game])
	list.append(["Einstellungen", "Bild, Ton und Trefferpause", open_settings])
	list.append(["Steuerung", "Tasten und Knöpfe", open_controls])
	list.append(["Beenden", "Bis zur nächsten Nacht", quit])
	return list

func build_menu(focus := "") -> void:
	for old: Button in buttons:
		old.queue_free()
	buttons.clear()
	if info == null:
		marker.mouse_filter = Control.MOUSE_FILTER_IGNORE
		marker.draw.connect(paint_marker)
		page.add_child(marker)
		info = UiStyle.label(page, "", "kursiv", 19, UiStyle.SOFT, Vector2(LEFT, 0))
		UiStyle.label(page, record(), "menu", 17, UiStyle.SOFT, Vector2(LEFT, 664))
	var list := entries()
	for i: int in list.size():
		var item: Array = list[i]
		var button := UiStyle.button(page, item[0], Vector2(LEFT, TOP + i * STEP), 330, item[2], 30, HORIZONTAL_ALIGNMENT_LEFT)
		for state: String in ["font_hover_color", "font_focus_color", "font_pressed_color", "font_hover_pressed_color"]:
			button.add_theme_color_override(state, UiStyle.GOLD)
		button.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
		button.add_theme_constant_override("shadow_offset_y", 2)
		button.focus_entered.connect(select.bind(button, item[1]))
		button.mouse_entered.connect(button.grab_focus)
		buttons.append(button)
	info.position.y = TOP + list.size() * STEP + 14
	# Die Liste läuft oben und unten herum.
	for i: int in buttons.size():
		var above := buttons[(i - 1 + buttons.size()) % buttons.size()].get_path()
		var below := buttons[(i + 1) % buttons.size()].get_path()
		buttons[i].focus_neighbor_top = above
		buttons[i].focus_neighbor_bottom = below
		buttons[i].focus_previous = above
		buttons[i].focus_next = below
	back_to(focus)

func record() -> String:
	if SaveManager.warning:
		return SaveManager.warning
	if not has_save():
		return ""
	return "Nächte  %d     ·     Siege  %d     ·     Erinnerungen  %d" % [GameState.runs, GameState.wins, GameState.memories]

func select(button: Button, hint: String) -> void:
	info.text = hint
	marker.position = button.position + Vector2(0, button.size.y * 0.5)
	marker.queue_redraw()

func paint_marker() -> void:
	for i: int in 24:
		marker.draw_rect(Rect2(-14 + i * 15, -20, 15, 40), Color(Brass.GOLD, 0.17 * pow(1.0 - i / 24.0, 1.5)))
	marker.draw_line(Vector2(-14, 20), Vector2(250, 20), Color(Brass.GOLD, 0.35), 1, true)
	Brass.point(marker, Vector2(-22, 0), 6 + sin(time * 3.0) * 0.8, Brass.GOLD)

func _process(dt: float) -> void:
	time += dt
	marker.queue_redraw()

func back_to(title: String) -> void:
	page.show()
	for button: Button in buttons:
		if button.text == title:
			button.grab_focus()
			return
	buttons[0].grab_focus()

func open_settings() -> void:
	if not leaving:
		page.hide()
		settings.open()

func open_controls() -> void:
	if not leaving:
		page.hide()
		controls.show_controls()

func quit() -> void:
	if not leaving:
		get_tree().quit()

func new_game() -> void:
	if leaving:
		return
	if not has_save():
		start()
		return
	page.hide()
	ask = UiStyle.root(self)
	UiStyle.veil(ask, 0.55)
	UiStyle.panel(ask, "pause", ASK)
	UiStyle.title(ask, "Von vorn?", 30, Vector2(ASK.position.x, ASK.position.y + 30), ASK.size.x)
	UiStyle.label(ask, "Erinnerungen, Talente und Siege beginnen bei null." if night.is_empty() else "Dein Fortschritt und diese Nacht enden hier.", "text", 19, UiStyle.SOFT, ASK.position + Vector2(40, 92), ASK.size.x - 80, HORIZONTAL_ALIGNMENT_CENTER)
	var no := UiStyle.button(ask, "Lieber nicht", ASK.position + Vector2(20, 142), 230, cancel, 24)
	var yes := UiStyle.button(ask, "Neu beginnen", ASK.position + Vector2(250, 142), 230, confirm, 24)
	for button: Button in [no, yes]:
		button.mouse_entered.connect(button.grab_focus)
	no.focus_neighbor_right = yes.get_path()
	yes.focus_neighbor_left = no.get_path()
	UiStyle.footer(ask, ASK, "Der alte Stand bleibt als Datei erhalten")
	no.grab_focus()

func cancel() -> void:
	ask.queue_free()
	ask = null
	back_to("Neues Spiel")

func confirm() -> void:
	if GameState.start_over():
		night = {}
		ask.queue_free()
		ask = null
		page.show()
		start()
	else:
		cancel()
		info.text = SaveManager.warning

func start() -> void:
	if leaving:
		return
	leaving = true
	for button: Button in buttons:
		button.disabled = true
	view.strike(0.9)
	create_tween().tween_property(page, "modulate:a", 0.0, 0.4)
	var tween := create_tween()
	tween.tween_property(curtain, "color:a", 1.0, 0.6).set_delay(0.6)
	tween.tween_callback(func() -> void: get_tree().change_scene_to_file(NIGHT if RunManager.resume() else TOWER))

func _input(event: InputEvent) -> void:
	if ask and (event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause")):
		cancel()
		get_viewport().set_input_as_handled()
