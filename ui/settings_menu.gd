class_name SettingsMenu
extends CanvasLayer

# Einstellungen in derselben Tafel wie das Pausemenü. Gespeichert in user://settings.cfg.

signal closed
const PATH := "user://settings.cfg"
const DEFAULTS: Dictionary[String, Variant] = {
	"fullscreen": false, "shake": 1.0, "hitstop": true, "volume": 0.8, "music": 0.75, "effects": 0.9, "fps": false,
}
const ROWS := [
	["fullscreen", "Vollbild", "Spiel im Vollbild oder im Fenster"],
	["shake", "Bildschirmwackeln", "Stärke des Wackelns bei Treffern"],
	["hitstop", "Trefferpause", "Kurze Zeitlupe bei harten Treffern"],
	["volume", "Lautstärke", "Alles zusammen"],
	["music", "Musik", "Nur die Musik"],
	["effects", "Geräusche", "Treffer, Schritte, Wind und Glocken"],
	["fps", "FPS anzeigen", "Bilder pro Sekunde oben links"],
]
const RECT := Rect2(340, 66, 600, 569)

static var values: Dictionary = {}
var page: Control
var info: Label
var controls: Array[Control] = []

static func value(key: String) -> Variant:
	if values.is_empty():
		load_settings()
	return values.get(key, DEFAULTS[key])

static func load_settings() -> void:
	values = DEFAULTS.duplicate()
	var file := ConfigFile.new()
	if file.load(PATH) == OK:
		for key: String in DEFAULTS:
			values[key] = file.get_value("spiel", key, DEFAULTS[key])

static func store(key: String, setting: Variant) -> void:
	if values.is_empty():
		load_settings()
	values[key] = setting
	var file := ConfigFile.new()
	for k: String in values:
		file.set_value("spiel", k, values[k])
	file.save(PATH)
	apply()

static func apply() -> void:
	var window := DisplayServer.WINDOW_MODE_FULLSCREEN if value("fullscreen") else DisplayServer.WINDOW_MODE_WINDOWED
	if DisplayServer.get_name() != "headless" and DisplayServer.window_get_mode() != window:
		DisplayServer.window_set_mode(window)
	for pair: Array in [["Master", "volume"], ["Music", "music"], ["Effects", "effects"], ["Ambience", "effects"]]:
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(pair[0]), linear_to_db(maxf(0.0001, float(value(pair[1])))))

func _ready() -> void:
	layer = 9
	process_mode = Node.PROCESS_MODE_ALWAYS
	hide()

func open() -> void:
	if page:
		page.queue_free()
	page = UiStyle.root(self)
	UiStyle.veil(page, 0.5)
	UiStyle.panel(page, "einstellungen", RECT)
	UiStyle.title(page, "Einstellungen", 32, Vector2(RECT.position.x, RECT.position.y + 38), RECT.size.x)
	controls.clear()
	for i: int in ROWS.size():
		var row: Array = ROWS[i]
		var y := RECT.position.y + 120 + i * 49
		var name := UiStyle.button(page, row[1], Vector2(RECT.position.x + 40, y), 250, toggle.bind(row[0]), 22, HORIZONTAL_ALIGNMENT_LEFT)
		name.focus_entered.connect(func() -> void: info.text = str(row[2]).to_upper())
		name.mouse_entered.connect(name.grab_focus)
		controls.append(name)
		if DEFAULTS[row[0]] is bool:
			var state := UiStyle.label(page, "", "menu_fett", 20, UiStyle.GOLD, Vector2(RECT.position.x + 330, y + 6), 220, HORIZONTAL_ALIGNMENT_CENTER)
			state.name = "State_" + row[0]
		else:
			var slider := HSlider.new()
			slider.name = "Slider_" + row[0]
			slider.min_value = 0
			slider.max_value = 1
			slider.step = 0.05
			slider.focus_mode = Control.FOCUS_NONE
			slider.position = Vector2(RECT.position.x + 340, y + 12)
			slider.size = Vector2(200, 16)
			slider.value = float(value(row[0]))
			slider.value_changed.connect(func(v: float) -> void: store(row[0], v))
			page.add_child(slider)
	UiStyle.button(page, "Zurück", Vector2(RECT.position.x, RECT.end.y - 104), RECT.size.x, close, 22)
	info = UiStyle.footer(page, RECT)
	refresh()
	show()
	controls[0].grab_focus()

func refresh() -> void:
	for row: Array in ROWS:
		var state: Label = page.get_node_or_null("State_" + row[0])
		if state:
			state.text = "An" if value(row[0]) else "Aus"

func toggle(key: String) -> void:
	if DEFAULTS[key] is bool:
		store(key, not value(key))
		refresh()

func close() -> void:
	hide()
	closed.emit()

func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("ui_cancel") or event.is_action_pressed("pause"):
		close()
		get_viewport().set_input_as_handled()
		return
	var focus := get_viewport().gui_get_focus_owner()
	var index := controls.find(focus)
	if index < 0:
		return
	var key: String = ROWS[index][0]
	var step := 0.0
	if event.is_action_pressed("ui_left"):
		step = -0.1
	elif event.is_action_pressed("ui_right"):
		step = 0.1
	if step != 0.0:
		if DEFAULTS[key] is bool:
			toggle(key)
		else:
			var slider: HSlider = page.get_node("Slider_" + key)
			slider.value = clampf(slider.value + step, 0, 1)
		get_viewport().set_input_as_handled()
