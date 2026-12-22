class_name UnlockMenu
extends Control

# Freischalt-Menü im Glockenturm: Talente (0) und Rüstkammer (1).
# Drei Gestaltungen zur Auswahl: 1 Turmuhr, 2 Schaukasten, 3 Schauraum.

signal closed

const Brass := preload("res://district/brass.gd")
const ART := "res://assets/unlock/"
const MINT := Color("77e1cc")
const INK := Color("2b1a1c")
const TALENTS: Array[String] = ["blood", "aim", "breath", "lore", "pocket", "shadow", "silver"]
const TALK: Dictionary[String, String] = {
	"blood": "Falkenbrücker Blut gerinnt schnell. Muss es auch.",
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
	"door": "Irgendwo in der Stadt zieht es jetzt.",
}
const USE: Dictionary[String, String] = {
	"sabre": "Breite Hiebe und Rundumschlag",
	"spear": "Lange Stiche und Rückwurf",
	"gun": "Zwei Läufe Silberschrot, gezielte Vollkugel",
	"door": "Schwere Stöße, gefangener Schaden kommt zurück",
}
# Bild, Drehung zum Aufhängen in Grad.
const ARMS: Dictionary[String, Array] = {
	"sabre": ["res://assets/unlock/sabre.png", -45.0], "spear": ["res://assets/unlock/spear.png", -45.0],
	"gun": ["res://assets/weapons/bockbuechse.png", -62.0], "door": ["res://assets/weapons/domtuer.png", 0.0],
}

var design := 1
var mode := 0
var chosen := "blood"
var spots: Dictionary[String, Button] = {}
var detail: Control
var held: Dictionary[String, Texture2D] = {}

func open(kind: int, focus := "") -> void:
	mode = kind
	size = Vector2(1280, 720)
	theme = UiStyle.theme()
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	chosen = focus if focus else (TALENTS[0] if mode == 0 else GameState.weapon)
	build()
	show()

func build() -> void:
	UiStyle.clear(self)
	spots.clear()
	UiStyle.veil(self, [0.0, 0.8, 0.72, 0.8][design])
	match design:
		1: build_clock()
		2: build_case()
		3: build_stage()
	detail = Control.new()
	detail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(detail)
	spots[chosen].grab_focus()
	pick(chosen)

func keys() -> Array[String]:
	var list: Array[String] = []
	list.assign(TALENTS + ["reset"] if mode == 0 else GameState.WEAPONS.keys())
	return list

func pick(key: String) -> void:
	chosen = key
	if detail == null:
		return
	UiStyle.clear(detail)
	match design:
		1: detail_clock()
		2: detail_case()
		3: detail_stage()
	for spot: Button in spots.values():
		spot.queue_redraw()
	queue_redraw()

func use() -> void:
	if mode == 1:
		if chosen in GameState.WEAPONS:
			GameState.select_weapon(chosen)
	elif chosen == "reset":
		GameState.refund()
	else:
		GameState.buy(chosen)
	build()

# ---------- Angaben ----------

# Hält die Bilder fest, denn draw() allein bewahrt keine Textur auf.
func hold(path: String) -> Texture2D:
	if not held.has(path):
		held[path] = load(path)
	return held[path]

func art(key: String) -> Texture2D:
	return hold(ARMS[key][0] if key in ARMS else ART + key + ".png")

func heading(key: String) -> String:
	if key == "reset":
		return "Zurückdrehen"
	return GameState.talents[key].title if mode == 0 else (load(GameState.WEAPONS[key]) as WeaponData).title

func full(key: String) -> bool:
	return GameState.level(key) >= GameState.talents[key].limit

func affordable(key: String) -> bool:
	return not full(key) and GameState.memories >= GameState.price(key)

# Wirkung bei einer Stufe: die erste Zahl der Beschreibung mal Stufe.
func effect(key: String, rank: int) -> String:
	var found := RegEx.create_from_string("\\d+").search(GameState.talents[key].detail)
	return GameState.talents[key].detail.replace(found.get_string(), str(int(found.get_string()) * rank)) if found else ""

# Schaden, Tempo, Reichweite von 0 bis 1.
func stats(key: String) -> Array[float]:
	var data := load(GameState.WEAPONS[key]) as WeaponData
	var hit := (data.damage[0] + data.damage[1] + data.damage[2]) / 3.0 * (5 if data.gun else 1)
	var pace := 3.0 / (data.recovery[0] + data.recovery[1] + data.recovery[2])
	var result: Array[float] = [clampf(hit / 40, 0, 1), clampf(pace / 3.4, 0, 1), clampf(data.reach[1] / 300, 0, 1)]
	return result

# ---------- Bausteine ----------

func canvas(parent: Node, at: Vector2, extent: Vector2, painter: Callable) -> Control:
	var item := Control.new()
	item.position = at
	item.size = extent
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	item.draw.connect(painter.bind(item))
	parent.add_child(item)
	return item

func spot(key: String, rect: Rect2, painter: Callable) -> Button:
	var item := Button.new()
	item.position = rect.position
	item.size = rect.size
	item.draw.connect(painter.bind(item, key))
	item.focus_entered.connect(pick.bind(key))
	item.mouse_entered.connect(item.grab_focus)
	item.pressed.connect(use)
	add_child(item)
	spots[key] = item
	return item

static func picture(c: CanvasItem, tex: Texture2D, center: Vector2, longest: float, turn := 0.0, tint := Color.WHITE) -> void:
	var extent := tex.get_size() * longest / maxf(tex.get_width(), tex.get_height())
	c.draw_set_transform(center, deg_to_rad(turn))
	c.draw_texture_rect(tex, Rect2(-extent / 2, extent), false, tint)
	c.draw_set_transform(Vector2.ZERO)

static func glow(c: CanvasItem, center: Vector2, radius: float, tint: Color) -> void:
	for i: int in 14:
		c.draw_circle(center, radius * (1.0 - i / 14.0), Color(tint, tint.a / 14.0), true, -1, true)

static func gem(c: CanvasItem, p: Vector2, s: float, lit: bool, col := MINT, edge := Color("c99a52")) -> void:
	var shape := PackedVector2Array([p + Vector2(0, -s * 1.35), p + Vector2(s, 0), p + Vector2(0, s * 1.35), p + Vector2(-s, 0)])
	c.draw_colored_polygon(shape, col if lit else (Color("0c0d18") if edge.v > 0.5 else Color(edge, 0.22)))
	if lit:
		c.draw_colored_polygon(PackedVector2Array([shape[3], shape[0], p]), Color(1, 1, 1, 0.55))
	shape.append(shape[0])
	c.draw_polyline(shape, edge, 1.6, true)

func ranks(c: CanvasItem, key: String, at: Vector2, step: float, s: float, edge := Color("c99a52"), col := MINT) -> void:
	var limit := GameState.talents[key].limit
	for i: int in limit:
		gem(c, at + Vector2((i - (limit - 1) / 2.0) * step, 0), s, i < GameState.level(key), col, edge)

func lock(c: CanvasItem, p: Vector2, s: float, col := Color("c99a52")) -> void:
	c.draw_arc(p + Vector2(0, -s * 0.35), s * 0.55, PI, TAU, 16, col, s * 0.26, true)
	c.draw_rect(Rect2(p + Vector2(-s * 0.85, -s * 0.35), Vector2(s * 1.7, s * 1.3)), col)
	c.draw_circle(p + Vector2(0, s * 0.18), s * 0.24, Color("17121c"), true, -1, true)
	c.draw_rect(Rect2(p + Vector2(-s * 0.1, s * 0.2), Vector2(s * 0.2, s * 0.45)), Color("17121c"))

# Erinnerungen als kleine Flamme mit Zahl.
func wisp(c: CanvasItem, p: Vector2, s: float) -> void:
	glow(c, p, s * 1.9, Color(MINT, 0.3))
	c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s * 1.3), p + Vector2(s * 0.62, -s * 0.1), p + Vector2(s * 0.42, s * 0.65), p + Vector2(0, s * 0.85), p + Vector2(-s * 0.42, s * 0.65), p + Vector2(-s * 0.62, -s * 0.1)]), MINT)
	c.draw_colored_polygon(PackedVector2Array([p + Vector2(0, -s * 0.45), p + Vector2(s * 0.28, s * 0.2), p + Vector2(0, s * 0.62), p + Vector2(-s * 0.28, s * 0.2)]), Color("eafff8"))

func purse(at: Vector2) -> void:
	canvas(self, at, Vector2(40, 40), func(c: Control) -> void: wisp(c, Vector2(14, 20), 14))
	UiStyle.label(self, str(GameState.memories), "zahl", 30, UiStyle.TEXT, at + Vector2(36, -1))
	UiStyle.label(self, "Erinnerungen", "menu", 17, UiStyle.SOFT, at + Vector2(38, 32))

func keyhint(value: String, at: Vector2, width: float) -> void:
	UiStyle.label(self, value, "menu", 17, UiStyle.SOFT, at, width, HORIZONTAL_ALIGNMENT_CENTER)

func what() -> String:
	if mode == 1:
		return "Ausgerüstet" if GameState.weapon == chosen else "Ausrüsten"
	if chosen == "reset":
		return "Alles zurückholen"
	return "Vollendet" if full(chosen) else ("Freischalten" if GameState.level(chosen) == 0 else "Verstärken")

func ready_to_use() -> bool:
	if mode == 1:
		return GameState.weapon != chosen
	return GameState.refund_value() > 0 if chosen == "reset" else affordable(chosen)

# Handlungsknopf als gefülltes Messingschild mit Preis.
func deed(rect: Rect2) -> void:
	var able := ready_to_use()
	canvas(detail, rect.position, rect.size, func(c: Control) -> void:
		var r := Rect2(Vector2.ZERO, rect.size)
		var cut := 12.0
		var shape := PackedVector2Array([Vector2(cut, 0), Vector2(r.size.x - cut, 0), Vector2(r.size.x, r.size.y / 2), Vector2(r.size.x - cut, r.size.y), Vector2(cut, r.size.y), Vector2(0, r.size.y / 2)])
		c.draw_colored_polygon(shape, Color("7a2230") if able else Color("241f2b"))
		c.draw_colored_polygon(PackedVector2Array([shape[0], shape[1], shape[2], shape[5]]), Color(1, 0.8, 0.6, 0.12 if able else 0.04))
		shape.append(shape[0])
		c.draw_polyline(shape, Color("ffcf7a") if able else Color("6d6170"), 2.2, true)
		for x: float in [0.0, r.size.x]:
			Brass.point(c, Vector2(x, r.size.y / 2), 5, Color("dfa963") if able else Color("6d6170")))
	var paid := mode == 0 and (chosen == "reset" or not full(chosen))
	var words := UiStyle.label(detail, what(), "menu_fett", 24, UiStyle.TEXT if able else UiStyle.MUTED, rect.position + Vector2(28 if paid else 0, rect.size.y / 2 - 17), rect.size.x - (0 if not paid else 56), HORIZONTAL_ALIGNMENT_LEFT if paid else HORIZONTAL_ALIGNMENT_CENTER)
	words.autowrap_mode = TextServer.AUTOWRAP_OFF
	if paid:
		var price := "+%d" % GameState.refund_value() if chosen == "reset" else str(GameState.price(chosen))
		UiStyle.label(detail, price, "zahl", 25, (UiStyle.TEXT if able else UiStyle.RED), rect.position + Vector2(rect.size.x - 120, rect.size.y / 2 - 18), 62, HORIZONTAL_ALIGNMENT_RIGHT)
		canvas(detail, rect.position + Vector2(rect.size.x - 42, rect.size.y / 2), Vector2.ZERO, func(c: Control) -> void: wisp(c, Vector2.ZERO, 11))

# Jetzt und nächste Stufe untereinander.
func steps(at: Vector2, width: float, tone := UiStyle.SOFT, strong := UiStyle.TEXT) -> void:
	if chosen == "reset":
		UiStyle.label(detail, "Setzt alle Talente zurück und gibt dir jede Erinnerung wieder.", "text", 19, strong, at, width).size.x = width
		return
	var rank := GameState.level(chosen)
	var rows: Array[Array] = []
	if rank > 0:
		rows.append(["Jetzt", effect(chosen, rank), tone])
	if not full(chosen):
		rows.append(["Danach" if rank else "Wirkung", effect(chosen, rank + 1), strong])
	for i: int in rows.size():
		UiStyle.label(detail, rows[i][0], "menu", 17, tone, at + Vector2(0, i * 34 + 2))
		var item := UiStyle.label(detail, rows[i][1], "fett", 19, rows[i][2], at + Vector2(72, i * 34), width - 72)
		item.autowrap_mode = TextServer.AUTOWRAP_OFF

func bars(at: Vector2, width: float, tone := UiStyle.SOFT, trough := Color("0b0c16"), fill := Color("dfa963")) -> void:
	var values := stats(chosen)
	for i: int in 3:
		var y := at.y + i * 28
		UiStyle.label(detail, ["Schaden", "Tempo", "Reichweite"][i], "menu", 18, tone, Vector2(at.x, y - 3))
		canvas(detail, Vector2(at.x + 104, y + 4), Vector2(width - 104, 11), func(c: Control) -> void:
			var count := 10
			var w := c.size.x / count
			for j: int in count:
				var r := Rect2(j * w, 0, w - 4, 11)
				c.draw_rect(r, fill if j < roundi(values[i] * count) else trough)
				c.draw_rect(r, Color(fill, 0.55), false, 1))

# ---------- Design 1: Turmuhr ----------

const MID := Vector2(344, 362)

func build_clock() -> void:
	canvas(self, Vector2.ZERO, size, func(c: Control) -> void:
		glow(c, MID, 420, Color(0.35, 0.55, 1, 0.22))
		var tex: Texture2D = hold(ART + ("dial.png" if mode == 0 else "quarters.png"))
		c.draw_texture_rect(tex, Rect2(MID - Vector2(328, 328), Vector2(656, 656)), false)
		for i: int in 40:
			c.draw_rect(Rect2(690 + i * 5, 0, 5, 720), Color(0.03, 0.03, 0.08, i / 40.0 * 0.55))
		c.draw_rect(Rect2(890, 0, 390, 720), Color(0.03, 0.03, 0.08, 0.55)))
	var list := keys()
	if mode == 0:
		for i: int in list.size():
			var p := MID + Vector2.from_angle(-PI / 2 + i * TAU / 8) * 205
			spot(list[i], Rect2(p - Vector2(62, 62), Vector2(124, 124)), paint_hour)
	else:
		for i: int in 4:
			var a := -PI / 2 + i * TAU / 4
			for side: int in [-1, 1]:
				var q := MID + Vector2.from_angle(a + side * 0.57) * 214
				canvas(self, q - Vector2(38, 38), Vector2(76, 76), paint_form.bind(list[i]))
			var p := MID + Vector2.from_angle(a) * 204
			spot(list[i], Rect2(p - Vector2(68, 68), Vector2(136, 136)), paint_hour)
	# Zeiger und Mitte
	canvas(self, MID, Vector2.ZERO, func(c: Control) -> void:
		var i := list.find(chosen)
		var v := Vector2.from_angle(-PI / 2 + i * TAU / list.size())
		var u := v.orthogonal()
		var tip := PackedVector2Array([v * 138, v * 112 + u * 15, v * 90 + u * 5, v * 90 - u * 5, v * 112 - u * 15])
		c.draw_colored_polygon(tip, Color("ffcf7a"))
		c.draw_colored_polygon(PackedVector2Array([v * 138, v * 112 + u * 15, v * 90 + u * 5, v * 90]), Color("a86a1e"))
		tip.append(tip[0])
		c.draw_polyline(tip, Color("100f18"), 2.5, true)
		wisp(c, Vector2(0, -40), 19))
	UiStyle.label(self, str(GameState.memories), "zahl", 50, UiStyle.TEXT, MID + Vector2(-90, -26), 180, HORIZONTAL_ALIGNMENT_CENTER)
	UiStyle.label(self, "Erinnerungen", "menu", 18, UiStyle.SOFT, MID + Vector2(-90, 32), 180, HORIZONTAL_ALIGNMENT_CENTER)
	keyhint("Esc  ·  Zurück", Vector2(1130, 684), 130)

func paint_hour(c: Button, key: String) -> void:
	var lit := chosen == key
	var p := c.size / 2
	var r := c.size.x / 2
	if lit:
		glow(c, p, r * 1.35, Color(1, 0.75, 0.35, 0.8))
	c.draw_texture_rect(hold(ART + "socket.png"), Rect2(p - Vector2(r, r) * 1.08, Vector2(r, r) * 2.16), false, Color.WHITE if lit else Color(0.82, 0.82, 0.9))
	if mode == 1:
		picture(c, art(key), p, r * 1.55 if key != "door" else r * 1.35)
		if GameState.weapon == key:
			gem(c, p + Vector2(0, r * 0.92), 9, true, Color("ffcf7a"), Color("4a2a10"))
		return
	var idle := key != "reset" and GameState.level(key) == 0
	picture(c, art(key), p + Vector2(0, -4), r * 1.22, 0, Color(0.5, 0.52, 0.68) if idle and not lit else Color.WHITE)
	if key != "reset":
		var limit := GameState.talents[key].limit
		var plate := Vector2(limit * 15 + 14, 20)
		c.draw_style_box(plaque(), Rect2(p + Vector2(-plate.x / 2, r * 0.76), plate))
		ranks(c, key, p + Vector2(0, r * 0.76 + 10), 15, 5)

func plaque(col := Color("120f1b"), edge := Color("c99a52")) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.bg_color = col
	box.border_color = edge
	box.set_border_width_all(1)
	box.set_corner_radius_all(5)
	return box

func paint_form(c: Control, key: String) -> void:
	c.draw_texture_rect(hold(ART + "socket.png"), Rect2(Vector2(-3, -3), c.size + Vector2(6, 6)), false, Color(0.6, 0.6, 0.72))
	picture(c, art(key), c.size / 2, 46, 0, Color(0.02, 0.02, 0.07, 0.85))
	lock(c, c.size / 2 + Vector2(0, 2), 11)

func detail_clock() -> void:
	var x := 730.0
	var w := 480.0
	UiStyle.label(detail, "Das Uhrwerk" if mode == 0 else "Die Rüstkammer", "menu", 22, Color("dfa963"), Vector2(x, 66), w, HORIZONTAL_ALIGNMENT_CENTER, 2)
	canvas(detail, Vector2(x, 230), Vector2(w, 10), func(c: Control) -> void:
		glow(c, Vector2(w / 2, 0), 150, Color(MINT, 0.22) if mode == 0 else Color(1, 0.7, 0.35, 0.3))
		picture(c, art(chosen), Vector2(w / 2, 0), 214 if mode == 0 else 270))
	UiStyle.title(detail, heading(chosen), 37, Vector2(x - 20, 356), w + 40)
	UiStyle.label(detail, "„%s“" % TALK[chosen], "kursiv", 20, UiStyle.SOFT, Vector2(x, 410), w, HORIZONTAL_ALIGNMENT_CENTER)
	canvas(detail, Vector2(x + w / 2, 450), Vector2.ZERO, divider.bind(190.0))
	if mode == 0:
		steps(Vector2(x + 62, 478), w - 80)
		deed(Rect2(x + 60, 584, w - 120, 54))
	else:
		UiStyle.label(detail, USE[chosen], "fett", 19, UiStyle.TEXT, Vector2(x, 468), w, HORIZONTAL_ALIGNMENT_CENTER)
		bars(Vector2(x + 62, 506), w - 124)
		deed(Rect2(x + 60, 610, w - 120, 52))

func divider(c: Control, half: float) -> void:
	c.draw_line(Vector2(-half, 0), Vector2(half, 0), Color("dfa96399"), 1.2, true)
	for s: float in [-half, half]:
		Brass.point(c, Vector2(s, 0), 3)
	Brass.point(c, Vector2.ZERO, 6)

# ---------- Design 2: Schaukasten ----------

func build_case() -> void:
	var tex: Texture2D = hold(ART + ("cabinet.png" if mode == 0 else "rackwall.png"))
	var scale_by := 1.0
	var extent := tex.get_size() / 2 * scale_by
	var center := Vector2(414 if mode == 0 else 420, 392)
	canvas(self, Vector2.ZERO, size, func(c: Control) -> void:
		for i: int in 60:
			c.draw_rect(Rect2(0, i * 3, 1280, 3), Color(0.04, 0.02, 0.06, 0.75 * (1 - i / 60.0)))
		glow(c, center, 560, Color(1, 0.62, 0.3, 0.2))
		c.draw_rect(Rect2(center - extent / 2 + Vector2(14, 20), extent - Vector2(28, 14)), Color(0, 0, 0, 0.5))
		c.draw_texture_rect(tex, Rect2(center - extent / 2, extent), false))
	UiStyle.title(self, "Das Uhrwerk" if mode == 0 else "Die Rüstkammer", 38, Vector2(center.x - 330, 70 if mode == 0 else 76), 660, Color("f3d59a"))
	var unit := 13.6 if mode == 0 else 11.8
	var list := keys()
	if mode == 0:
		var cell := Vector2(12.6, 13.0) * unit
		for i: int in 8:
			var at := center + Vector2((i % 4 - 2) * cell.x, (i / 4 - 1) * cell.y)
			spot(list[i], Rect2(at + Vector2(8, 8), cell - Vector2(16, 16)), paint_cell)
	else:
		var cell := Vector2(15.2, 21.0) * unit
		var low := 7.6 * unit
		for i: int in 4:
			var at := center + Vector2((i - 2) * cell.x, -(cell.y + low) / 2)
			spot(list[i], Rect2(at + Vector2(8, 8), cell - Vector2(16, 16)), paint_cell)
			for j: int in 2:
				var box := Vector2(cell.x / 2, low)
				canvas(self, at + Vector2(j * box.x, cell.y) + Vector2(7, 7), box - Vector2(14, 14), paint_drawer.bind(list[i]))
	purse(Vector2(1110, 32))
	keyhint("Esc  ·  Zurück", Vector2(1130, 684), 130)

func paint_cell(c: Button, key: String) -> void:
	var lit := chosen == key
	var p := c.size / 2
	if lit:
		glow(c, p, c.size.x * 0.72, Color(1, 0.8, 0.42, 0.75))
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color("ffd88a"), false, 3)
	if mode == 1:
		var length: float = {"sabre": 224, "spear": 222, "gun": 222, "door": 200}[key]
		picture(c, art(key), p + Vector2(5, 9), length, ARMS[key][1], Color(0, 0, 0, 0.45))
		picture(c, art(key), p, length, ARMS[key][1])
		if GameState.weapon == key:
			c.draw_style_box(plaque(Color("7a2230"), Color("ffcf7a")), Rect2(p.x - 50, -11, 100, 22))
			c.draw_string(UiStyle.font("menu_fett"), Vector2(p.x - 50, 5), "In der Hand", HORIZONTAL_ALIGNMENT_CENTER, 100, 15, UiStyle.TEXT)
		return
	var idle := key != "reset" and GameState.level(key) == 0
	var q := p - Vector2(0, 13)
	picture(c, art(key), q + Vector2(5, 7), 112, 0, Color(0, 0, 0, 0.45))
	picture(c, art(key), q, 112, 0, Color(0.42, 0.36, 0.5) if idle and not lit else Color.WHITE)
	if key == "reset":
		return
	# Papierschildchen mit Stufen
	var tag := Rect2(p.x - 48, c.size.y - 26, 96, 21)
	c.draw_rect(Rect2(tag.position + Vector2(2, 3), tag.size), Color(0, 0, 0, 0.4))
	c.draw_rect(tag, Color("e9d8b4") if not idle else Color("a8977f"))
	c.draw_rect(tag, Color("7c5a38"), false, 1)
	ranks(c, key, tag.get_center(), 15, 5, Color("5a3a22"), Color("b3283a"))

func paint_drawer(c: Control, key: String) -> void:
	picture(c, art(key), c.size / 2, 66, 0, Color(0.02, 0.02, 0.07, 0.8))
	lock(c, c.size / 2, 11)

func detail_case() -> void:
	var r := Rect2(858, 138, 366, 506)
	canvas(detail, r.position, r.size, func(c: Control) -> void:
		var w := r.size.x
		var h := r.size.y
		c.draw_set_transform(Vector2(6, 10), 0.012)
		c.draw_rect(Rect2(0, 0, w, h), Color(0, 0, 0, 0.45))
		c.draw_set_transform(Vector2.ZERO)
		c.draw_rect(Rect2(0, 0, w, h), Color("e6d3ab"))
		for i: int in 18:
			c.draw_rect(Rect2(i, i, w - 2 * i, h - 2 * i), Color(0.45, 0.27, 0.12, 0.10 * (1 - i / 18.0)), false, 1)
		for i: int in 60:
			var q := Vector2(fposmod(i * 137.5, w - 20) + 10, fposmod(i * 71.3, h - 20) + 10)
			c.draw_circle(q, 1.0 + i % 3 * 0.6, Color(0.45, 0.28, 0.14, 0.10))
		c.draw_rect(Rect2(12, 12, w - 24, h - 24), Color("7c4a2c"), false, 1.5)
		c.draw_rect(Rect2(17, 17, w - 34, h - 34), Color("7c4a2c88"), false, 1)
		# Reißnagel
		c.draw_circle(Vector2(w / 2 + 1, 4), 10, Color(0, 0, 0, 0.35), true, -1, true)
		c.draw_circle(Vector2(w / 2, 0), 9, Color("a86a1e"), true, -1, true)
		c.draw_circle(Vector2(w / 2 - 2, -2), 5, Color("ffdc80"), true, -1, true))
	var x := r.position.x + 34
	var w := r.size.x - 68
	var name_tag := ink("%s" % ["Fundstück Nr. %d" % (keys().find(chosen) + 1) if mode == 0 else "Waffe Nr. %d" % (keys().find(chosen) + 1)], "menu", 17, Color("8a5a38"), Vector2(x, 164), w)
	name_tag.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	ink(heading(chosen), "titel", 40, INK, Vector2(x - 20, 186), w + 40).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	canvas(detail, Vector2(x + w / 2, 246), Vector2.ZERO, func(c: Control) -> void:
		c.draw_line(Vector2(-120, 0), Vector2(120, 0), Color("7c4a2c"), 1.4, true)
		gem(c, Vector2.ZERO, 6, true, Color("b3283a"), Color("5a3a22")))
	ink("„%s“" % TALK[chosen], "kursiv", 21, Color("5c3a2a"), Vector2(x, 262), w).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	if mode == 0:
		if chosen == "reset":
			ink("Setzt alle Talente zurück und gibt dir jede Erinnerung wieder.", "text", 20, INK, Vector2(x, 350), w)
		else:
			var rank := GameState.level(chosen)
			canvas(detail, Vector2(x + w / 2, 350), Vector2.ZERO, func(c: Control) -> void: ranks(c, chosen, Vector2.ZERO, 34, 11, Color("5a3a22"), Color("b3283a")))
			var y := 386.0
			if rank:
				ink("Jetzt", "menu", 17, Color("8a5a38"), Vector2(x, y), w)
				ink(effect(chosen, rank), "text", 20, INK, Vector2(x, y + 19), w)
				y += 62
			if not full(chosen):
				ink("Nächste Stufe" if rank else "Wirkung", "menu", 17, Color("8a5a38"), Vector2(x, y), w)
				ink(effect(chosen, rank + 1), "fett", 21, Color("8c1c2c"), Vector2(x, y + 19), w)
	else:
		ink(USE[chosen], "fett", 20, INK, Vector2(x, 330), w).horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		bars(Vector2(x, 400), w, INK, Color("cdb688"), Color("8c1c2c"))
		for label: Node in detail.get_children():
			if label is Label:
				label.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	deed(Rect2(x, 556, w, 54))

func ink(value: String, kind: String, extent: int, col: Color, at: Vector2, width: float) -> Label:
	var item := UiStyle.label(detail, value, kind, extent, col, at, width)
	item.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	item.size.x = width
	return item

# ---------- Design 3: Schauraum ----------

const BOARD := Rect2(44, 40, 1192, 632)

func build_stage() -> void:
	UiStyle.panel(self, "segen", BOARD, Color("dfa963"))
	canvas(self, Vector2.ZERO, size, func(c: Control) -> void:
		# Nische mit Lichtkegel
		var r := Rect2(562, 56, 658, 600)
		c.draw_rect(r, Color("0a0b16"))
		var arch := PackedVector2Array([Vector2(640, 656)])
		for i: int in 49:
			var t := i / 48.0
			arch.append(Vector2(640 + 251 * sin(t * PI / 2) * t, 300 - 226 * sin(t * PI / 2)))
		for i: int in 49:
			var t := 1 - i / 48.0
			arch.append(Vector2(1142 - 251 * sin(t * PI / 2) * t, 300 - 226 * sin(t * PI / 2)))
		arch.append(Vector2(1142, 656))
		c.draw_colored_polygon(arch, Color("151a33"))
		for i: int in 5:
			var w := 46.0 + i * 34
			c.draw_colored_polygon(PackedVector2Array([Vector2(891 - w * 0.25, 76), Vector2(891 + w * 0.25, 76), Vector2(891 + w, 420), Vector2(891 - w, 420)]), Color(0.65, 0.85, 1, 0.035))
		c.draw_polyline(arch, Color("dfa963"), 3, true)
		c.draw_line(Vector2(562, 56), Vector2(562, 656), Color("dfa96366"), 1)
		var tex: Texture2D = hold(ART + "plinth.png")
		c.draw_texture_rect(tex, Rect2(891 - 180, 306, 360, 169), false)
		for i: int in 120:
			c.draw_rect(Rect2(564, 416 + i * 2, 656, 2), Color(0.04, 0.045, 0.09, minf(1, i / 34.0) * 0.98)))
	UiStyle.label(self, "Das Uhrwerk" if mode == 0 else "Die Rüstkammer", "titel", 34, Color("f3d59a"), Vector2(76, 66), 0, HORIZONTAL_ALIGNMENT_LEFT, 5)
	canvas(self, Vector2(470, 90), Vector2.ZERO, func(c: Control) -> void: wisp(c, Vector2.ZERO, 13))
	UiStyle.label(self, str(GameState.memories), "zahl", 28, UiStyle.TEXT, Vector2(488, 72))
	var list := keys()
	var high := 65.0 if mode == 0 else 128.0
	for i: int in list.size():
		spot(list[i], Rect2(66, 122 + i * high, 482, high - 6), paint_row)
	keyhint("Esc  ·  Zurück", Vector2(1130, 684), 130)

func paint_row(c: Button, key: String) -> void:
	var lit := chosen == key
	var h := c.size.y
	if lit:
		c.draw_rect(Rect2(0, 0, c.size.x, h), Color("5a2030"))
		for i: int in 20:
			c.draw_rect(Rect2(i * 12, 0, 12, h), Color(1, 0.6, 0.3, 0.16 * (1 - i / 20.0)))
		c.draw_rect(Rect2(0, 0, c.size.x, h), Color("ffcf7a"), false, 2)
		Brass.point(c, Vector2(0, h / 2), 7, Color("ffcf7a"))
	else:
		c.draw_rect(Rect2(0, 0, c.size.x, h), Color(1, 1, 1, 0.035))
		c.draw_line(Vector2(0, h), Vector2(c.size.x, h), Color("dfa96340"), 1)
	var fat := UiStyle.font("menu_fett")
	if mode == 1:
		picture(c, art(key), Vector2(78, h / 2), 124 if key != "door" else 108)
		c.draw_string(fat, Vector2(164, 42), heading(key), HORIZONTAL_ALIGNMENT_LEFT, -1, 27, UiStyle.TEXT)
		if GameState.weapon == key:
			c.draw_string(UiStyle.font("menu"), Vector2(330, 41), "ausgerüstet", HORIZONTAL_ALIGNMENT_RIGHT, 136, 17, Color("ffcf7a"))
		for j: int in 3:
			var p := Vector2(188 + j * 62, 82)
			c.draw_texture_rect(hold(ART + "socket.png"), Rect2(p - Vector2(27, 27), Vector2(54, 54)), false, Color.WHITE if j == 0 else Color(0.55, 0.55, 0.66))
			if j == 0:
				picture(c, art(key), p, 38)
			else:
				lock(c, p, 9)
		return
	var idle := key != "reset" and GameState.level(key) == 0
	picture(c, art(key), Vector2(44, h / 2), 54, 0, Color(0.5, 0.5, 0.65) if idle and not lit else Color.WHITE)
	c.draw_string(fat, Vector2(88, h / 2 + 8), heading(key), HORIZONTAL_ALIGNMENT_LEFT, -1, 23, UiStyle.SOFT if idle and not lit else UiStyle.TEXT)
	var price := ""
	var can := true
	if key == "reset":
		price = "+%d" % GameState.refund_value()
	else:
		for i: int in GameState.talents[key].limit:
			gem(c, Vector2(306 + i * 17, h / 2), 6, i < GameState.level(key))
		price = "voll" if full(key) else str(GameState.price(key))
		can = affordable(key) or full(key)
	c.draw_string(UiStyle.font("zahl"), Vector2(382, h / 2 + 8), price, HORIZONTAL_ALIGNMENT_RIGHT, 62, 22, UiStyle.TEXT if can else Color("e06a5c"))
	wisp(c, Vector2(460, h / 2), 9)

func detail_stage() -> void:
	var x := 611.0
	var w := 560.0
	canvas(detail, Vector2(891, 222), Vector2.ZERO, func(c: Control) -> void:
		glow(c, Vector2.ZERO, 170, Color(MINT, 0.28) if mode == 0 else Color(1, 0.7, 0.35, 0.32))
		picture(c, art(chosen), Vector2.ZERO, 212 if mode == 0 else 286))
	UiStyle.title(detail, heading(chosen), 36, Vector2(x - 20, 436), w + 40)
	UiStyle.label(detail, "„%s“" % TALK[chosen], "kursiv", 19, UiStyle.SOFT, Vector2(x, 487), w, HORIZONTAL_ALIGNMENT_CENTER)
	if mode == 0:
		steps(Vector2(x + 100, 522), w - 150)
		deed(Rect2(x + 90, 592, w - 180, 50))
	else:
		bars(Vector2(x + 6, 528), 270)
		var words := UiStyle.label(detail, USE[chosen], "fett", 18, UiStyle.TEXT, Vector2(x + 304, 526), 250, HORIZONTAL_ALIGNMENT_CENTER)
		words.size.x = 250
		deed(Rect2(x + 310, 580, 240, 48))
