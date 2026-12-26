class_name WellMenu
extends UnlockMenu

# Der Brunnen: eine Münze für einen Gott. Die erste Segensauswahl der nächsten Nacht kommt nur von ihm.

const RECT := Rect2(104, 96, 1072, 528)
const WHAT: Dictionary[String, String] = {
	"Wodan": "Tempo, Wind und weite Würfe",
	"Perun": "Blitze, Wucht und kreisende Äxte",
	"Morrígan": "Krähen, Flüche und das Ende der Schwachen",
	"Perchta": "Frost, Eis und stehende Zeit",
	"Veles": "Gift, Pranken und Wurzeln",
	"Brigid": "Feuer, Funken und Heilung",
}

func open(_kind := 0) -> void:
	super(4)

func keys() -> Array[String]:
	var list: Array[String] = []
	list.assign(UiStyle.Seal.NAMES)
	return list

func usable() -> bool:
	return true

func use() -> void:
	GameState.patron = "" if GameState.patron == chosen else chosen
	GameState.persist()
	Sound.play("coins" if GameState.patron else "ui_back")
	changed.emit()
	build()

func build() -> void:
	building = true
	if GameState.patron and rows.is_empty():
		chosen = GameState.patron
	UiStyle.clear(self)
	rows.clear()
	UiStyle.veil(self, 0.72)
	UiStyle.panel(self, "segen", RECT, MINT)
	UiStyle.title(self, "Eine Münze für einen Gott", 32, Vector2(RECT.position.x, RECT.position.y + 26), RECT.size.x)
	UiStyle.label(self, "Dein erster Segen der Nacht kommt sicher von ihm. Die Münze gilt für eine Nacht.", "text", 19, UiStyle.SOFT, Vector2(RECT.position.x, RECT.position.y + 80), RECT.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	var list := keys()
	for i: int in list.size():
		var card := Button.new()
		card.position = Vector2(RECT.position.x + 38 + i * 168, RECT.position.y + 132)
		card.size = Vector2(156, 316)
		card.draw.connect(paint_card.bind(card, list[i]))
		card.focus_entered.connect(focus_row.bind(list[i]))
		card.mouse_entered.connect(card.queue_redraw)
		card.mouse_exited.connect(card.queue_redraw)
		card.pressed.connect(use)
		add_child(card)
		rows[list[i]] = card
		var words := UiStyle.label(card, WHAT[list[i]], "text", 17, UiStyle.SOFT, Vector2(12, 204), 132, HORIZONTAL_ALIGNMENT_CENTER)
		words.mouse_filter = Control.MOUSE_FILTER_IGNORE
	detail = Control.new()
	add_child(detail)
	UiStyle.footer(self, RECT, "Es liegt eine Münze für %s im Wasser" % GameState.patron if GameState.patron else "Noch liegt keine Münze im Wasser")
	var back := UiStyle.button(self, "Zurück  ·  Esc / B", Vector2(986, 634), 190, close, 17, HORIZONTAL_ALIGNMENT_RIGHT)
	back.focus_mode = Control.FOCUS_NONE
	rows[chosen].grab_focus()
	building = false

func show_detail() -> void:
	for card: Button in rows.values():
		card.queue_redraw()

func close() -> void:
	rows.clear()
	super()

func paint_card(c: Button, god: String) -> void:
	var tone := UiStyle.Seal.tone(god)
	var picked := GameState.patron == god
	var lit := chosen == god or c.is_hovered()
	var r := Rect2(Vector2.ZERO, c.size)
	c.draw_rect(r, Color("111828"))
	for i: int in 24:
		c.draw_rect(Rect2(0, i * 9, r.size.x, 9), Color(tone, (0.24 if lit or picked else 0.12) * pow(1 - i / 24.0, 2)))
	c.draw_rect(r, Color(tone, 1.0 if lit else 0.45), false, 2.6 if lit else 1.2)
	var at := Vector2(78, 88)
	glow(c, at, 62, Color(tone, 0.55 if picked else 0.25))
	c.draw_circle(at, 42, Color("0c1019"), true, -1, true)
	c.draw_arc(at, 42, 0, TAU, 48, tone, 2, true)
	UiStyle.Seal.glyph(c, god, at, 2.0, tone)
	c.draw_string(UiStyle.font("menu_fett"), Vector2(0, 176), god, HORIZONTAL_ALIGNMENT_CENTER, 156, 24, UiStyle.TEXT)
	c.draw_string(UiStyle.font("menu"), Vector2(0, 298), "Münze liegt drin" if picked else "Münze werfen", HORIZONTAL_ALIGNMENT_CENTER, 156, 17, Color("ffcf7a") if picked else (UiStyle.TEXT if lit else UiStyle.MUTED))
