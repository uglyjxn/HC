class_name UnlockMenu
extends Control

# Menü der Hof-Stationen: links die Liste, rechts das gewählte Stück auf dem Sockel.
# Talente (0), Rüstkammer (1) und Glockenschläge (2), wie die Stationen im Glockenturm.
# Tastatur und Gamepad: Fokus wählt, Bestätigen löst aus. Maus: erster Klick wählt, zweiter löst aus.

# Etwas wurde gekauft, gewählt oder geschaltet.
signal changed
signal closed

const Brass := preload("res://district/brass.gd")
const ART := "res://assets/unlock/"
const MINT := Color("77e1cc")
const EDGE := Color("c99a52")
const BOARD := Rect2(44, 40, 1192, 632)
const STAGE := Rect2(562, 56, 658, 600)
const AXIS := 891.0
const LEFT := 611.0
const WIDE := 560.0
const TITLES: Array[String] = ["Das Uhrwerk", "Die Rüstkammer", "Das Geläut"]
const TALENTS: Array[String] = ["blood", "aim", "breath", "lore", "pocket", "shadow", "silver"]
const BELLS: Array[String] = ["cold", "hunger", "iron", "restless", "dance", "short", "wrath", "broken"]
# Siegel für einen Rekord ab 4, 12 und 20 Schlägen: Zinn, Silber, Gold.
const WAX: Array[Color] = [Color("8d8791"), Color("cfe0ee"), Color("ffcf5a")]
const WAX_NAMES: Array[String] = ["Zinn", "Silber", "Gold"]
const TALK: Dictionary[String, String] = {
	"blood": "In dieser Stadt gerinnt Blut schnell. Muss es auch.",
	"aim": "Die Hand zittert erst danach.",
	"breath": "Der Tod hat Elias notiert. Mit Bleistift.",
	"lore": "Steht alles in den Büchern. Auch, wie es ausgeht.",
	"pocket": "Drei Nähte, die noch kein Zöllner gefunden hat.",
	"shadow": "Manchmal kommt der Schatten zuerst an.",
	"silver": "Wer gezeichnet ist, den findet das Silber.",
	"reset": "Die Uhr läuft auch rückwärts. Sie knirscht nur dabei.",
	"sabre": "Geerbt, geschliffen, nie zurückgegeben.",
	"spear": "Drei Schritt Abstand sind Höflichkeit genug.",
	"gun": "Zwei Argumente, beide laut.",
	"door": "Im Dom zieht es jetzt. Durch ein rundes Loch.",
	"pair": "Die eine führt. Die andere hat Ideen.",
	"vane": "Der Küster sucht ihn noch.",
	"dragon": "Bitte nicht in Innenräumen verwenden.",
	"turnstile": "Frisch patentiert. Wer reingerät, fährt mit.",
	"cold": "Selbst die Götter haben heute kalte Finger.",
	"hunger": "Sie haben lange nichts Warmes gegessen.",
	"iron": "Wer hat den Toten den Schmied gezeigt?",
	"restless": "Einer steht auf, und schon will keiner liegen bleiben.",
	"dance": "Darf ich bitten? Er wartet die Antwort nicht ab.",
	"short": "Irgendwer hat an der Uhr gedreht.",
	"wrath": "Der Graf hat schlecht geschlafen. Und zwar lange.",
	"broken": "Nicht jede Nacht hat einen Morgen übrig.",
}
const USE: Dictionary[String, String] = {
	"sabre": "Breite Hiebe und Rundumschlag",
	"spear": "Lange Stiche und Rückwurf",
	"gun": "Zwei Läufe Silberschrot, gezielte Vollkugel",
	"door": "Halten deckt und stürmt an, der Wurf springt weiter",
	"pair": "Treffer geben Takt, der Totentanz gibt ihn aus",
	"vane": "Sprung über Gegner und Abgründe, harte Landung",
	"dragon": "Feuerstrahl, dazu Pech, das in Flammen aufgeht",
	"turnstile": "Dreht Gegner und Geschosse mit, wirft sie hinaus",
}

var mode := 0
var chosen := ""
var rows: Dictionary[String, Button] = {}
var detail: Control
var piece: Control
var note: Label
# Zweiter Druck auf „Zurückdrehen“ bestätigt.
var asking := false
# Falsch, solange der laufende Mausklick eine Zeile erst auswählt.
var armed := true
var building := false
var time := 0.0
var held: Dictionary[String, Texture2D] = {}

func _init() -> void:
	hide()

func _process(delta: float) -> void:
	if visible and is_instance_valid(piece):
		time += delta
		piece.position.y = (222 if mode < 2 else 262) + sin(time * 1.6) * 5

func open(kind: int) -> void:
	mode = kind
	asking = false
	size = Vector2(1280, 720)
	theme = UiStyle.theme()
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var list := keys()
	chosen = worn() if mode == 1 else (list[0] if not list.is_empty() else "")
	show()
	build()
	modulate.a = 0
	create_tween().tween_property(self, "modulate:a", 1.0, 0.14)

func close() -> void:
	if visible:
		hide()
		closed.emit()

func keys() -> Array[String]:
	var list: Array[String] = []
	match mode:
		0: list.assign(TALENTS + (["reset"] as Array[String]))
		1:
			# Unter jeder Waffe steht ihre Form. Was noch im Auftragsbuch wartet, hängt nicht am Ständer.
			for id: String in GameState.WEAPONS:
				if not GameState.carries(id):
					continue
				list.append(id)
				for other: String in GameState.FORMS:
					if GameState.form_data(other).family == id and GameState.carries(other):
						list.append(other)
		2: list.assign(BELLS)
	return list

func pick(key: String) -> void:
	if building:
		return
	if key != chosen:
		asking = false
	chosen = key
	show_detail()

# Löst das gewählte Stück aus: kaufen, zurückdrehen, ausrüsten oder läuten.
func use() -> void:
	if not usable():
		return
	match mode:
		0:
			if chosen == "reset":
				asking = not asking
				if asking:
					show_detail()
					return
				GameState.refund()
			else:
				GameState.buy(chosen)
			Sound.play("bell_small")
		1:
			if chosen in GameState.FORMS:
				GameState.select_form(chosen)
			else:
				GameState.select_weapon(chosen)
		2:
			GameState.toggle(chosen)
			if GameState.rung(chosen) > 0:
				Sound.play("bell_low")
	changed.emit()
	build()

func press_row() -> void:
	if armed:
		use()
	armed = true

func focus_row(key: String) -> void:
	armed = not Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)
	pick(key)

# ---------- Angaben ----------

# Hält die Bilder fest, denn draw() allein bewahrt keine Textur auf.
func hold(path: String) -> Texture2D:
	if not held.has(path):
		held[path] = load(path)
	return held[path]

func weapon(key: String) -> WeaponData:
	return GameState.weapon_named(key) if key in GameState.WEAPONS else GameState.form_data(key)

# Schlüssel der Zeile, die Elias gerade trägt.
func worn() -> String:
	return GameState.worn()

func art(key: String) -> Texture2D:
	if mode == 1:
		if not held.has(key):
			held[key] = weapon(key).picture
		return held[key]
	return hold(ART + key + ".png")

func heading(key: String) -> String:
	if key == "reset":
		return "Zurückdrehen"
	match mode:
		0: return GameState.talents[key].title
		1: return weapon(key).title
	return GameState.modifiers[key].title

func full(key: String) -> bool:
	return GameState.level(key) >= GameState.talents[key].limit

func affordable(key: String) -> bool:
	return not full(key) and GameState.memories >= GameState.price(key)

func usable() -> bool:
	match mode:
		0: return GameState.refund_value() > 0 if chosen == "reset" else affordable(chosen)
		1: return worn() != chosen
	return GameState.can_ring(chosen)

func verb() -> String:
	if mode == 1:
		return "Ausgerüstet" if worn() == chosen else "Ausrüsten"
	if mode == 2:
		if not GameState.can_ring(chosen):
			return "Braucht Letzter Atemzug"
		var strokes := GameState.rung(chosen)
		return "Verstummen lassen" if strokes == GameState.most(chosen) else ["Einmal läuten", "Zweimal läuten", "Dreimal läuten"][strokes]
	if chosen == "reset":
		return "Wirklich alles?" if asking else "Alles zurückholen"
	return "Vollendet" if full(chosen) else ("Freischalten" if GameState.level(chosen) == 0 else "Verstärken")

# Wirkung bei einer Stufe: die erste Zahl der Beschreibung mal Stufe.
func effect(key: String, rank: int) -> String:
	var text := GameState.talents[key].detail
	var found := RegEx.create_from_string("\\d+").search(text)
	if found == null:
		return text
	return text.substr(0, found.get_start()) + str(int(found.get_string()) * rank) + text.substr(found.get_end())

# Schaden (fünf Schrotkugeln je Schuss), Tempo und Reichweite der drei Hiebe, je von 0 bis 1.
func stats(key: String) -> Array[float]:
	var data := weapon(key)
	var hit := (data.damage[0] + data.damage[1] + data.damage[2]) / 3.0 * (5 if data.gun else 1)
	var pace := 3.0 / (data.recovery[0] + data.recovery[1] + data.recovery[2])
	return [clampf(hit / 40, 0, 1), clampf(pace / 3.4, 0, 1), clampf(data.reach[1] / 300, 0, 1)]

# ---------- Aufbau ----------

func build() -> void:
	building = true
	UiStyle.clear(self)
	rows.clear()
	UiStyle.veil(self, 0.8)
	UiStyle.panel(self, "segen", BOARD, Brass.GOLD)
	canvas(self, Vector2.ZERO, paint_stage)
	UiStyle.label(self, TITLES[mode], "titel", 34, Color("f3d59a"), Vector2(76, 66), 0, HORIZONTAL_ALIGNMENT_LEFT, 5)
	if mode == 2:
		UiStyle.label(self, "%d Schläge  ·  +%d %% Erinnerungen" % [GameState.points(), GameState.points() * 5], "menu_fett", 17, MINT, Vector2(270, 83), 278, HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		canvas(self, Vector2(470, 90), func(c: Control) -> void: wisp(c, Vector2.ZERO, 13))
		UiStyle.label(self, str(GameState.memories), "zahl", 28, UiStyle.TEXT, Vector2(488, 72))
	var list := keys()
	var high := 65.0
	for i: int in list.size():
		var key := list[i]
		var row := Button.new()
		row.position = Vector2(66, 122 + i * high)
		row.size = Vector2(482, high - 6)
		row.draw.connect(([paint_talent, paint_weapon, paint_bell][mode] as Callable).bind(row, key))
		row.focus_entered.connect(focus_row.bind(key))
		row.mouse_entered.connect(row.queue_redraw)
		row.mouse_exited.connect(row.queue_redraw)
		row.pressed.connect(press_row)
		add_child(row)
		rows[key] = row
	UiStyle.label(self, SaveManager.warning, "menu", 16, UiStyle.ORANGE, Vector2(48, 684))
	var back := UiStyle.button(self, "Zurück  ·  Esc / B", Vector2(1046, 680), 190, close, 17, HORIZONTAL_ALIGNMENT_RIGHT)
	back.focus_mode = Control.FOCUS_NONE
	detail = Control.new()
	detail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(detail)
	rows[chosen].grab_focus()
	building = false
	show_detail()

func show_detail() -> void:
	UiStyle.clear(detail)
	if mode == 2:
		canvas(detail, Vector2.ZERO, paint_gifts)
		canvas(detail, Vector2.ZERO, paint_records)
	piece = canvas(detail, Vector2(AXIS, 222), func(c: Control) -> void:
		glow(c, Vector2.ZERO, 170, Color(1, 0.7, 0.35, 0.32) if mode == 1 else Color(MINT, 0.28))
		picture(c, art(chosen), Vector2.ZERO, 286 if mode == 1 else 212 if mode == 0 else 168))
	UiStyle.title(detail, heading(chosen), 36 if heading(chosen).length() < 13 else 30 if heading(chosen).length() < 17 else 25, Vector2(LEFT - 40, 436), WIDE + 80)
	UiStyle.label(detail, "„%s“" % TALK[chosen], "kursiv", 19, UiStyle.SOFT, Vector2(LEFT, 487), WIDE, HORIZONTAL_ALIGNMENT_CENTER)
	match mode:
		0: detail_talent()
		1: detail_weapon()
		2: detail_bell()
	for row: Button in rows.values():
		row.queue_redraw()

func detail_talent() -> void:
	var cost := ""
	if chosen == "reset":
		center("Setzt alle Talente zurück und gibt dir jede Erinnerung wieder.", 534)
		cost = "+%d" % GameState.refund_value()
	else:
		var rank := GameState.level(chosen)
		var lines: Array[Array] = []
		if rank > 0:
			lines.append(["Jetzt", effect(chosen, rank), UiStyle.SOFT])
		if not full(chosen):
			lines.append(["Danach" if rank else "Wirkung", effect(chosen, rank + 1), UiStyle.TEXT])
			cost = str(GameState.price(chosen))
		for i: int in lines.size():
			var y := 522 + i * 34 + (17 if lines.size() == 1 else 0)
			UiStyle.label(detail, lines[i][0], "menu", 17, UiStyle.SOFT, Vector2(LEFT + 100, y + 2))
			UiStyle.label(detail, lines[i][1], "fett", 19, lines[i][2], Vector2(LEFT + 172, y))
	deed(Rect2(LEFT + 90, 592, WIDE - 180, 50), cost)

func detail_weapon() -> void:
	var values := stats(chosen)
	for i: int in 3:
		var y := 528 + i * 28
		UiStyle.label(detail, ["Schaden", "Tempo", "Reichweite"][i], "menu", 18, UiStyle.SOFT, Vector2(LEFT + 6, y - 3))
		var bar := canvas(detail, Vector2(LEFT + 110, y + 4), func(c: Control) -> void:
			for j: int in 10:
				var r := Rect2(j * 16.6, 0, 12.6, 11)
				c.draw_rect(r, Brass.GOLD if j < roundi(values[i] * 10) else Color("0b0c16"))
				c.draw_rect(r, Color(Brass.GOLD, 0.55), false, 1))
		bar.name = "Wert%d" % i
	var words := UiStyle.label(detail, USE[chosen], "fett", 18, UiStyle.TEXT, Vector2(LEFT + 304, 526), 250, HORIZONTAL_ALIGNMENT_CENTER)
	words.size.x = 250
	deed(Rect2(LEFT + 298, 580, 264, 48))

func detail_bell() -> void:
	var option := GameState.modifiers[chosen]
	center(option.detail, 516, 18, UiStyle.SOFT)
	canvas(detail, Vector2.ZERO, paint_strokes)
	deed(Rect2(LEFT + 90, 592, WIDE - 180, 50))

func center(value: String, y: float, extent := 19, tone := UiStyle.TEXT) -> void:
	UiStyle.label(detail, value, "fett", extent, tone, Vector2(LEFT, y), WIDE, HORIZONTAL_ALIGNMENT_CENTER)

# Handlungsknopf als gefülltes Schild, rechts der Preis.
func deed(rect: Rect2, cost := "") -> void:
	var able := usable()
	var item := Button.new()
	item.position = rect.position
	item.size = rect.size
	item.focus_mode = Control.FOCUS_NONE
	item.disabled = not able
	item.pressed.connect(use)
	item.draw.connect(func() -> void:
		var w := rect.size.x
		var h := rect.size.y
		var shape := PackedVector2Array([Vector2(12, 0), Vector2(w - 12, 0), Vector2(w, h / 2), Vector2(w - 12, h), Vector2(12, h), Vector2(0, h / 2)])
		item.draw_colored_polygon(shape, Color("241f2b") if not able else Color("9a2c3c") if item.is_hovered() else Color("7a2230"))
		item.draw_colored_polygon(PackedVector2Array([shape[0], shape[1], shape[2], shape[5]]), Color(1, 0.8, 0.6, 0.12 if able else 0.04))
		shape.append(shape[0])
		item.draw_polyline(shape, Color("ffcf7a") if able else Color("6d6170"), 2.2, true)
		for x: float in [0.0, w]:
			Brass.point(item, Vector2(x, h / 2), 5, Brass.GOLD if able else Color("6d6170"))
		if cost:
			wisp(item, Vector2(w - 42, h / 2), 11))
	detail.add_child(item)
	var left := HORIZONTAL_ALIGNMENT_LEFT if cost else HORIZONTAL_ALIGNMENT_CENTER
	UiStyle.label(item, verb(), "menu_fett", 24 if rect.size.x > 300 else 20 if cost else 23, UiStyle.TEXT if able else UiStyle.MUTED, Vector2(28 if cost else 0, rect.size.y / 2 - (17 if rect.size.x > 300 or not cost else 15)), rect.size.x - (56 if cost else 0), left).autowrap_mode = TextServer.AUTOWRAP_OFF
	if cost:
		UiStyle.label(item, cost, "zahl", 25, UiStyle.TEXT if able else Color("e06a5c"), Vector2(rect.size.x - 130, rect.size.y / 2 - 18), 72, HORIZONTAL_ALIGNMENT_RIGHT)

# ---------- Zeichnen ----------

func canvas(parent: Node, at: Vector2, painter: Callable) -> Control:
	var item := Control.new()
	item.position = at
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	item.draw.connect(painter.bind(item))
	parent.add_child(item)
	return item

static func picture(c: CanvasItem, tex: Texture2D, middle: Vector2, longest: float, tint := Color.WHITE) -> void:
	var extent := tex.get_size() * longest / maxf(tex.get_width(), tex.get_height())
	c.draw_texture_rect(tex, Rect2(middle - extent / 2, extent), false, tint)

static func glow(c: CanvasItem, middle: Vector2, radius: float, tint: Color) -> void:
	for i: int in 14:
		c.draw_circle(middle, radius * (1.0 - i / 14.0), Color(tint, tint.a / 14.0), true, -1, true)

static func gem(c: CanvasItem, p: Vector2, s: float, lit: bool, tone := MINT) -> void:
	var shape := PackedVector2Array([p + Vector2(0, -s * 1.35), p + Vector2(s, 0), p + Vector2(0, s * 1.35), p + Vector2(-s, 0)])
	c.draw_colored_polygon(shape, tone if lit else Color("0c0d18"))
	if lit:
		c.draw_colored_polygon(PackedVector2Array([shape[3], shape[0], p]), Color(1, 1, 1, 0.55))
	shape.append(shape[0])
	c.draw_polyline(shape, EDGE, 1.6, true)

# Eine Erinnerung: kleine Geisterflamme.
static func wisp(c: CanvasItem, p: Vector2, s: float) -> void:
	glow(c, p, s * 1.9, Color(MINT, 0.3))
	c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s * 1.3), p + Vector2(s * 0.62, -s * 0.1), p + Vector2(s * 0.42, s * 0.65), p + Vector2(0, s * 0.85), p + Vector2(-s * 0.42, s * 0.65), p + Vector2(-s * 0.62, -s * 0.1)]), MINT)
	c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s * 0.45), p + Vector2(s * 0.28, s * 0.2), p + Vector2(0, s * 0.62), p + Vector2(-s * 0.28, s * 0.2)]), Color("eafff8"))

# Nische mit Lichtkegel und Sockel.
func paint_stage(c: Control) -> void:
	c.draw_rect(STAGE, Color("0a0b16"))
	# Beim Geläut stehen oben die Geschenke und an den Seiten die Rekorde, der Bogen ist dort kleiner.
	var edge := 92 if mode == 2 else 0
	var rise := 150 if mode == 2 else 226
	var arch := PackedVector2Array([Vector2(640 + edge, 656)])
	for side: int in 2:
		for i: int in 49:
			var t := i / 48.0 if side == 0 else 1 - i / 48.0
			var reach := (251 - edge) * sin(t * PI / 2) * t
			arch.append(Vector2(640 + edge + reach if side == 0 else 1142 - edge - reach, 300 - rise * sin(t * PI / 2)))
	arch.append(Vector2(1142 - edge, 656))
	c.draw_colored_polygon(arch, Color("151a33"))
	for i: int in 5:
		var w := 46.0 + i * 34
		c.draw_colored_polygon(PackedVector2Array([Vector2(AXIS - w * 0.25, 302 - rise), Vector2(AXIS + w * 0.25, 302 - rise), Vector2(AXIS + w, 420), Vector2(AXIS - w, 420)]), Color(0.65, 0.85, 1, 0.035))
	c.draw_polyline(arch, Brass.GOLD, 3, true)
	c.draw_line(STAGE.position, Vector2(STAGE.position.x, STAGE.end.y), Color(Brass.GOLD, 0.4), 1)
	c.draw_texture_rect(hold(ART + "plinth.png"), Rect2(AXIS - 170, 292, 340, 160), false)
	for i: int in 120:
		c.draw_rect(Rect2(STAGE.position.x + 2, 416 + i * 2, STAGE.size.x - 2, 2), Color(0.04, 0.045, 0.09, minf(1, i / 34.0) * 0.98))

# Grund einer Zeile und Bild links. Gibt zurück, ob die Zeile gewählt ist.
func paint_row(c: Button, key: String, at: Vector2, extent: float, faded := false) -> bool:
	var lit := chosen == key
	var h := c.size.y
	if lit:
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color("5a2030"))
		for i: int in 60:
			c.draw_rect(Rect2(i * 4, 0, 4, h), Color(1, 0.6, 0.3, 0.16 * (1 - i / 60.0)))
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color("ffcf7a"), false, 2)
		Brass.point(c, Vector2(0, h / 2), 7, Color("ffcf7a"))
	else:
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(1, 1, 1, 0.09 if c.is_hovered() else 0.035))
		c.draw_line(Vector2(0, h), Vector2(c.size.x, h), Color(Brass.GOLD, 0.25), 1)
	picture(c, art(key), at, extent, Color(0.5, 0.5, 0.65) if faded and not lit else Color.WHITE)
	return lit

func write(c: Button, value: String, kind: String, extent: int, tone: Color, at: Vector2, width := -1.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> void:
	c.draw_string(UiStyle.font(kind), at, value, align, width, extent, tone)

func paint_talent(c: Button, key: String) -> void:
	var y := c.size.y / 2
	var idle := key != "reset" and GameState.level(key) == 0
	var lit := paint_row(c, key, Vector2(44, y), 54, idle)
	write(c, heading(key), "menu_fett", 23, UiStyle.SOFT if idle and not lit else UiStyle.TEXT, Vector2(88, y + 8))
	if key == "reset":
		write(c, "+%d" % GameState.refund_value(), "zahl", 22, UiStyle.TEXT, Vector2(372, y + 8), 72, HORIZONTAL_ALIGNMENT_RIGHT)
	else:
		for i: int in GameState.talents[key].limit:
			gem(c, Vector2(306 + i * 17, y), 6, i < GameState.level(key))
		if full(key):
			write(c, "voll", "menu_fett", 20, MINT, Vector2(400, y + 7), 68, HORIZONTAL_ALIGNMENT_RIGHT)
			return
		write(c, str(GameState.price(key)), "zahl", 22, UiStyle.TEXT if affordable(key) else Color("e06a5c"), Vector2(382, y + 8), 62, HORIZONTAL_ALIGNMENT_RIGHT)
	wisp(c, Vector2(460, y), 9)

func paint_weapon(c: Button, key: String) -> void:
	var y := c.size.y / 2
	var variant := key in GameState.FORMS
	var shift := 44.0 if variant else 0.0
	paint_row(c, key, Vector2(48 + shift, y), 56 if variant else 66)
	if variant:
		# Winkel zur Waffe darüber.
		c.draw_polyline(PackedVector2Array([Vector2(30, 0), Vector2(30, y), Vector2(50, y)]), Color(EDGE, 0.7), 2)
	write(c, heading(key), "menu_fett", 23 if variant else 26, UiStyle.TEXT, Vector2(96 + shift, y + 8))
	if worn() == key:
		gem(c, Vector2(324, y), 6, true, Color("ffcf7a"))
		write(c, "ausgerüstet", "menu", 18, Color("ffcf7a"), Vector2(338, y + 6))
	# Das Siegel für den Rekord dieser Form hängt neben ihr am Ständer.
	var strokes: int = GameState.records.get(key, 0)
	if GameState.seal(strokes) > 0:
		seal(c, Vector2(454, y), 13, strokes)

func paint_bell(c: Button, key: String) -> void:
	var y := c.size.y / 2
	var on := GameState.rung(key) > 0
	var shut := not GameState.can_ring(key)
	var lit := paint_row(c, key, Vector2(44, y), 54, shut)
	write(c, heading(key), "menu_fett", 23, UiStyle.SOFT if shut and not lit else UiStyle.TEXT, Vector2(88, y + 8))
	write(c, GameState.modifiers[key].strokes[GameState.rung(key) - 1] if on else "stumm", "menu", 16, Color("ffcf7a") if on else UiStyle.MUTED, Vector2(268, y + 6), 130, HORIZONTAL_ALIGNMENT_RIGHT)
	for i: int in 3:
		gem(c, Vector2(420 + i * 22, y), 8, i < GameState.rung(key), Color("ffcf7a") if i < GameState.most(key) else UiStyle.MUTED)

# Die drei Schläge der gewählten Glocke nebeneinander, die geläuteten leuchten.
func paint_strokes(c: Control) -> void:
	var strokes := GameState.modifiers[chosen].strokes
	var wide := WIDE / 3
	for i: int in strokes.size():
		var lit := GameState.rung(chosen) == i + 1
		var box := Rect2(LEFT + i * wide + 4, 543, wide - 8, 40)
		c.draw_rect(box, Color("5a2030") if lit else Color(1, 1, 1, 0.04))
		c.draw_rect(box, Color("ffcf7a") if lit else Color(EDGE, 0.35), false, 1.6 if lit else 1.0)
		c.draw_string(UiStyle.font("fett"), Vector2(box.position.x + 4, 568), strokes[i], HORIZONTAL_ALIGNMENT_CENTER, box.size.x - 8, 15, UiStyle.TEXT if lit else UiStyle.SOFT if i < GameState.most(chosen) else UiStyle.MUTED)

# Leiter der Geschenke: Je mehr Schläge, desto stärker beginnt Elias die Nacht.
func paint_gifts(c: Control) -> void:
	var total := GameState.points()
	var from := Vector2(LEFT + 36, 92)
	var step := (WIDE - 72) / (RunManager.GIFTS.size() - 1)
	c.draw_line(from, from + Vector2(WIDE - 72, 0), Color("4c4350"), 3)
	var reach := clampf((total - 4) / 16.0, 0, 1) * (WIDE - 72)
	if total >= 4:
		c.draw_line(from, from + Vector2(reach, 0), Color("ffcf7a"), 3)
	for i: int in RunManager.GIFTS.size():
		var gift: Array = RunManager.GIFTS[i]
		var at := from + Vector2(i * step, 0)
		var lit: bool = total >= gift[0]
		if lit:
			glow(c, at, 30, Color(1, 0.8, 0.4, 0.5))
		c.draw_circle(at, 17, Color("5a2030") if lit else Color("0c0d18"), true, -1, true)
		c.draw_arc(at, 17, 0, TAU, 40, Color("ffcf7a") if lit else EDGE, 2, true)
		c.draw_string(UiStyle.font("zahl"), at + Vector2(-20, 7), str(gift[0]), HORIZONTAL_ALIGNMENT_CENTER, 40, 18, UiStyle.TEXT if lit else UiStyle.SOFT)
		c.draw_string_outline(UiStyle.font("fett"), at + Vector2(-62, 36), gift[2], HORIZONTAL_ALIGNMENT_CENTER, 124, 13, 4, Color("0a0b16"))
		c.draw_string(UiStyle.font("fett"), at + Vector2(-62, 36), gift[2], HORIZONTAL_ALIGNMENT_CENTER, 124, 13, Color("ffe2a8") if lit else UiStyle.SOFT)

# Rekord jeder Waffenform, vier links und vier rechts der Glocke. Was Elias noch nicht hat, bleibt ein Schatten.
func paint_records(c: Control) -> void:
	var forms: Array[String] = []
	for id: String in GameState.WEAPONS:
		forms.append(id)
		forms.append(GameState.FORMS.keys().filter(func(other: String) -> bool: return GameState.form_data(other).family == id)[0])
	for i: int in forms.size():
		var side := i % 2
		var at := Vector2(LEFT + 48 if side == 0 else LEFT + WIDE - 48, 172 + i / 2 * 66)
		var known := GameState.carries(forms[i])
		if GameState.worn() == forms[i]:
			c.draw_circle(at, 29, Color("ffcf7a", 0.16), true, -1, true)
			c.draw_arc(at, 29, 0, TAU, 48, Color("ffcf7a", 0.8), 1.5, true)
		if not held.has("record_" + forms[i]):
			held["record_" + forms[i]] = weapon(forms[i]).picture
		picture(c, held["record_" + forms[i]], at, 52, Color.WHITE if known else Color(0.12, 0.12, 0.2))
		var best: int = GameState.records.get(forms[i], 0)
		var mark := at + Vector2(50 if side == 0 else -50, 0)
		if best > 0:
			seal(c, mark, 14, best)
		elif known:
			c.draw_string(UiStyle.font("zahl"), mark + Vector2(-16, 6), "–", HORIZONTAL_ALIGNMENT_CENTER, 32, 18, UiStyle.MUTED)

# Siegel mit der Zahl der Schläge. Unter vier Schlägen ist es nur ein leerer Ring.
static func seal(c: CanvasItem, at: Vector2, s: float, strokes: int) -> void:
	var rank := GameState.seal(strokes)
	if rank > 0:
		var tone := WAX[rank - 1]
		var edge := PackedVector2Array()
		for i: int in 48:
			edge.append(at + Vector2.from_angle(i * TAU / 48) * s * (1.12 + 0.09 * sin(i * TAU / 48 * 9)))
		c.draw_colored_polygon(edge, tone.darkened(0.35))
		c.draw_circle(at, s * 0.92, tone, true, -1, true)
		c.draw_arc(at, s * 0.74, PI * 1.05, PI * 1.6, 16, Color(1, 1, 1, 0.75), 1.6, true)
	else:
		c.draw_arc(at, s, 0, TAU, 40, EDGE, 1.5, true)
	c.draw_string(UiStyle.font("zahl"), at + Vector2(-s * 1.4, s * 0.42), str(strokes), HORIZONTAL_ALIGNMENT_CENTER, s * 2.8, roundi(s * 1.15), Color("1a1220") if rank else UiStyle.TEXT)
