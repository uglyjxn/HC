class_name CoachMenu
extends UnlockMenu

# Die Kutsche: beginnt die Nacht in einem Gebiet, das Elias schon erreicht hat.

const RECT := Rect2(104, 84, 1072, 552)

signal departed(area: int)

func open(_kind := 0) -> void:
	super(5)

func keys() -> Array[String]:
	var list: Array[String] = []
	for area: int in range(1, MapGenerator.AREAS.size()):
		if Ledger.reachable(area):
			list.append(str(area))
	return list

func usable() -> bool:
	return true

func use() -> void:
	var area := int(chosen)
	close()
	departed.emit(area)

func build() -> void:
	building = true
	UiStyle.clear(self)
	rows.clear()
	UiStyle.veil(self, 0.72)
	UiStyle.panel(self, "segen", RECT, Brass.GOLD)
	UiStyle.title(self, "Wohin soll es gehen?", 32, Vector2(RECT.position.x, RECT.position.y + 26), RECT.size.x)
	var words := UiStyle.label(self, "Die Kutsche fährt an den Räumen davor vorbei. Unterwegs wählst du ihre Segen und Augments, Gold, LP und Schaden steigen mit ein. Nur Erinnerungen gibt es für sie nicht.", "text", 18, UiStyle.SOFT, Vector2(RECT.position.x + 120, RECT.position.y + 78), RECT.size.x - 240, HORIZONTAL_ALIGNMENT_CENTER)
	words.size.x = RECT.size.x - 240
	var list := keys()
	var wide := 420.0
	var left := 640.0 - (list.size() * wide + (list.size() - 1) * 28) * 0.5
	for i: int in list.size():
		var card := Button.new()
		card.position = Vector2(left + i * (wide + 28), RECT.position.y + 146)
		card.size = Vector2(wide, 334)
		card.draw.connect(paint_card.bind(card, int(list[i])))
		card.focus_entered.connect(focus_row.bind(list[i]))
		card.mouse_entered.connect(card.grab_focus)
		card.pressed.connect(use)
		add_child(card)
		rows[list[i]] = card
	detail = Control.new()
	add_child(detail)
	UiStyle.footer(self, RECT, "Die Nacht beginnt sofort" if list.size() + 1 == MapGenerator.AREAS.size() else "Weiter fährt er nur, wo du selbst schon warst")
	var back := UiStyle.button(self, "Zurück  ·  Esc / B", Vector2(986, 646), 190, close, 17, HORIZONTAL_ALIGNMENT_RIGHT)
	back.focus_mode = Control.FOCUS_NONE
	rows[chosen].grab_focus()
	building = false

func show_detail() -> void:
	for card: Button in rows.values():
		card.queue_redraw()

func paint_card(c: Button, area: int) -> void:
	var lit := chosen == str(area)
	var r := Rect2(Vector2.ZERO, c.size)
	var region := MapGenerator.AREAS[area]
	c.draw_rect(r, Color("111828"))
	c.draw_texture_rect(hold(ART + "fahrt_%d.webp" % area), Rect2(4, 4, r.size.x - 8, 250), false, Color(1.25, 1.25, 1.25) if lit else Color(0.7, 0.7, 0.75))
	for i: int in 40:
		c.draw_rect(Rect2(4, 174 + i * 2, r.size.x - 8, 2), Color(0.066, 0.094, 0.157, i / 40.0))
	c.draw_rect(r, Color("ffcf7a") if lit else Color(Brass.GOLD, 0.4), false, 2.6 if lit else 1.2)
	c.draw_string(UiStyle.font("menu_fett"), Vector2(0, 268), region.name, HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 28, UiStyle.TEXT)
	c.draw_string(UiStyle.font("text"), Vector2(0, 298), "%d Räume übersprungen" % MapGenerator.offset(area), HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, UiStyle.SOFT)
	c.draw_string(UiStyle.font("menu_fett"), Vector2(0, 324), "Einsteigen", HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 18, Color("ffcf7a") if lit else UiStyle.MUTED)
