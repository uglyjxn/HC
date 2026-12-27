class_name PauseMenu
extends CanvasLayer

# Pausemenü: gerahmte Tafel in der Mitte, HUD bleibt sichtbar.

signal changed
signal give_up
signal quit
const RECT := Rect2(458, 128, 364, 440)
const ITEMS := [
	["Fortsetzen", "Zurück in die Nacht"],
	["Einstellungen", "Bild, Ton und Trefferpause"],
	["Steuerung", "Tasten und Knöpfe"],
	["+100 Erinnerungen", "Zum Testen, sofort im Glockenturm nutzbar"],
	["Aufgeben", "Die Nacht endet wie ein Tod"],
	["Beenden", "Zurück zum Glockenturm"],
	["Hof freischalten", "Zum Testen, alle Stationen und Waffen auf einmal"],
]
const CONTROLS := [
	["Bewegen", "WASD  ·  linker Stick"], ["Zielen", "Maus  ·  rechter Stick"],
	["Angriff", "Linke Maustaste  ·  RB"], ["Spezial", "Rechte Maustaste  ·  RT"], ["Silberkette", "Q  ·  LB"],
	["Dash", "Leertaste  ·  LT"], ["Anrufung", "F  ·  Y"], ["Benutzen", "E  ·  A"], ["Karte", "Tab  ·  Ansicht"], ["Segen", "B  ·  X"],
]

var page: Control
var info: Label
var settings: SettingsMenu
var can_give_up := true
# Im Glockenturm: kein Aufgeben, Beenden führt ins Hauptmenü.
var hub := false
# In einer gesicherten Nacht: Beenden führt ins Hauptmenü, die Zeile sagt, wo es weitergeht.
var leave_note := ""
# Im Hauptmenü wird nur die Tastenübersicht gebraucht.
var only_controls := false

func _ready() -> void:
	layer = 8
	process_mode = Node.PROCESS_MODE_ALWAYS
	settings = SettingsMenu.new()
	add_child(settings)
	settings.closed.connect(func() -> void: open(1))
	hide()

func open(focus := 0) -> void:
	if page:
		page.queue_free()
	page = UiStyle.root(self)
	UiStyle.veil(page)
	UiStyle.panel(page, "pause", RECT)
	UiStyle.title(page, "Pause", 34, Vector2(RECT.position.x, RECT.position.y + 40), RECT.size.x)
	var buttons: Array[Button] = []
	for i: int in ITEMS.size():
		var item: Array = ITEMS[i]
		if hub and i == 4:
			continue
		if hub and i == 5:
			item = ["Hauptmenü", "Der Fortschritt ist gespeichert"]
		if leave_note and i == 5:
			item = ["Hauptmenü", leave_note]
		if hub and i == 0:
			item = ["Fortsetzen", "Zurück in den Hof"]
		# Testhilfe, fehlt im fertig exportierten Spiel.
		if i in [3,6] and not OS.is_debug_build() or i == 6 and not hub:
			continue
		var button := UiStyle.button(page, item[0], Vector2(RECT.position.x, RECT.position.y + 104 + (i - 1 if hub and i > 4 else i) * 44), RECT.size.x, choose.bind(i), 25)
		button.disabled = i == 4 and not can_give_up
		button.focus_entered.connect(func() -> void: info.text = str(item[1]).to_upper())
		button.mouse_entered.connect(func() -> void:
			if not button.disabled:
				button.grab_focus())
		buttons.append(button)
	info = UiStyle.footer(page, RECT)
	show()
	changed.emit()
	var index := clampi(focus, 0, buttons.size() - 1)
	buttons[index].grab_focus()

func show_controls() -> void:
	if page:
		page.queue_free()
	show()
	page = UiStyle.root(self)
	UiStyle.veil(page)
	var rect := Rect2(390, 92, 500, 540)
	UiStyle.panel(page, "steuerung", rect)
	UiStyle.title(page, "Steuerung", 32, Vector2(rect.position.x, rect.position.y + 38), rect.size.x)
	for i: int in CONTROLS.size():
		var y := rect.position.y + 104 + i * 34
		UiStyle.label(page, CONTROLS[i][0], "menu_fett", 19, UiStyle.TEXT, Vector2(rect.position.x + 50, y))
		UiStyle.label(page, CONTROLS[i][1], "fett", 18, UiStyle.GOLD, Vector2(rect.position.x + 200, y + 1), 260, HORIZONTAL_ALIGNMENT_RIGHT).autowrap_mode = TextServer.AUTOWRAP_OFF
	UiStyle.button(page, "Zurück", Vector2(rect.position.x, rect.end.y - 92), rect.size.x, leave_controls, 22).grab_focus()
	info = UiStyle.footer(page, rect, "Esc  ·  zurück")

func leave_controls() -> void:
	if only_controls:
		close()
	else:
		open(2)

func close() -> void:
	settings.hide()
	hide()
	changed.emit()

func choose(index: int) -> void:
	match index:
		0: close()
		1:
			page.queue_free()
			page = null
			settings.open()
		2: show_controls()
		3:
			GameState.memories += 100
			GameState.persist()
			info.text = ("Du hast jetzt %d Erinnerungen" % GameState.memories).to_upper()
			changed.emit()
		4:
			close()
			give_up.emit()
		5:
			close()
			quit.emit()
		6:
			Ledger.open_all()
			close()

func _input(event: InputEvent) -> void:
	if not visible or settings.visible:
		return
	if event.is_action_pressed("pause") or event.is_action_pressed("ui_cancel"):
		if info and info.text.begins_with("ESC"):
			leave_controls()
		else:
			close()
		get_viewport().set_input_as_handled()
