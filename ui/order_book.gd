class_name OrderBook
extends UnlockMenu

# Das Auftragsbuch im Bücherschrank: aufgeschlagen, links Aufträge, rechts was es für den Hof zu holen gibt.
# Über die Lesezeichen geht es ins Nachschlagewerk: Segen, Augments und Wesen, denen Elias begegnet ist.

const TABS: Array[String] = ["Aufträge", "Segen", "Augments", "Wesen"]
const LEAF := Rect2(98, 74, 536, 584)
const RIGHT := Rect2(646, 74, 536, 584)
const PAPER := Color("d8c39a")
const INK := Color("2a1c14")
const FADED := Color("6f563c")
const RED := Color("8c2532")
const GREEN := Color("2f6b57")
const TONES: Array[Color] = [Color("8c2532"), Color("2b5f78"), Color("7a5320"), Color("4d3a6b")]
const FOES: Array[Array] = [
	["Wiedergänger", "Irrlicht", "Grabwächter", "Alb", "Kirchengrimm", "Graf Severin von Rabenau"],
	["Aufhocker", "Nachzehrer", "Basilisk", "Weiße Frau", "Pestmaid", "Lehmgolem", "Rattenkönig", "Meister Veit, der Glockengießer"],
	["Ertrunkener", "Rotbauchunke", "Tatzelwurm", "Nixe", "Wasserross", "Kettenkrebs", "Der Hakenmann", "Der Wassermann"],
]
const LORE: Dictionary[String, String] = {
	"Wiedergänger": "Trägt seinen Sargdeckel mit. Für den Fall, dass es regnet.",
	"Irrlicht": "Zeigt dir den Weg. Nur nicht deinen.",
	"Grabwächter": "Pünktlich, gründlich, seit hundert Jahren tot.",
	"Alb": "Setzt sich nachts auf die Brust und morgens auf die Rechnung.",
	"Kirchengrimm": "Bewacht den Friedhof. Auch vor denen, die nur gießen wollen.",
	"Graf Severin von Rabenau": "Empfängt um Mitternacht. Garderobe erwünscht.",
	"Aufhocker": "Will nur ein Stück mitgenommen werden. Bis du umfällst.",
	"Nachzehrer": "Hat im Grab Hunger bekommen und mit dem Ärmel angefangen.",
	"Basilisk": "Aus einem Hahnenei, sagt er. Niemand fragt nach.",
	"Weiße Frau": "Kündigt Unglück an. Meistens ihr eigenes.",
	"Pestmaid": "Bringt Blumen mit. Riech nicht daran.",
	"Lehmgolem": "Tut genau, was man ihm sagt. Es ist lange keiner mehr da, der etwas sagt.",
	"Rattenkönig": "Viele Schwänze, eine Krone, keine Abstimmung.",
	"Meister Veit, der Glockengießer": "Er goss die dreizehnte Glocke und will sie zurück.",
	"Ertrunkener": "Trägt noch die Mütze. Die See behält nur den Rest.",
	"Rotbauchunke": "Quakt das Wetter von gestern an und hat trotzdem recht.",
	"Tatzelwurm": "Vorne Katze, hinten Ärger.",
	"Nixe": "Singt schön. Das ist der Plan.",
	"Wasserross": "Lässt jeden aufsteigen. Absteigen ist schwieriger.",
	"Kettenkrebs": "Von vorn Panzer, von hinten Abendessen.",
	"Der Hakenmann": "Er fischt, was am Rand steht.",
	"Der Wassermann": "Sammelt Seelen in Tassen. Bitte nicht umrühren.",
}

var tab := 0
var group := 0
# Alle Segen und Augments, einmal gelesen.
static var library: Array[BuildItem] = []
# Was gerade gekauft wurde: Das Buch klappt zu, der Hof zeigt es.
signal bought(id: String)

func open(_kind := 0) -> void:
	tab = 0
	group = 0
	super(3)

func close() -> void:
	held.clear()
	super()

static func shelf() -> Array[BuildItem]:
	if library.is_empty():
		for folder: String in ["res://data/blessings/", "res://data/augments/"]:
			var files := ResourceLoader.list_directory(folder)
			files.sort()
			for file: String in files:
				if file.ends_with(".tres"):
					library.append(load(folder + file) as BuildItem)
	return library

# ---------- Einträge ----------

func keys() -> Array[String]:
	var list: Array[String] = []
	match tab:
		0:
			for id: String in Ledger.PIECES:
				if Ledger.offered(id):
					list.append(id)
		1, 2:
			for item: BuildItem in shelf():
				if belongs(item, group):
					list.append(BuildManager.key(item))
			list.sort_custom(func(a: String, b: String) -> bool:
				var known := Ledger.knows("item:" + a)
				return known if known != Ledger.knows("item:" + b) else find(a).title.naturalnocasecmp_to(find(b).title) < 0)
		3: list.assign(FOES[group])
	return list

func groups() -> Array[String]:
	var list: Array[String] = []
	match tab:
		1:
			list.assign(UiStyle.Seal.NAMES)
			list.append("Duos")
		2:
			for id: String in GameState.WEAPONS:
				list.append(GameState.weapon_named(id).title if GameState.carries(id) else "Noch unbekannt")
		3:
			for i: int in MapGenerator.AREAS.size():
				list.append(MapGenerator.AREAS[i].name if Ledger.reachable(i) else "Noch unbekannt")
	return list

func belongs(item: BuildItem, place: int) -> bool:
	if tab == 2:
		return item.slot == "Augment" and item.weapon == GameState.WEAPONS.keys()[place]
	if item.slot == "Augment":
		return false
	return item.slot == "Duo" if place >= UiStyle.Seal.NAMES.size() else item.patron == UiStyle.Seal.NAMES[place]

static func find(key: String) -> BuildItem:
	for item: BuildItem in shelf():
		if BuildManager.key(item) == key:
			return item
	return null

func knows(key: String) -> bool:
	return tab == 0 or Ledger.knows(("foe:" if tab == 3 else "item:") + key)

func tally(place: int) -> Vector2i:
	if tab == 3:
		return Vector2i(FOES[place].filter(func(title: String) -> bool: return Ledger.knows("foe:" + title)).size(), FOES[place].size())
	var all := shelf().filter(func(item: BuildItem) -> bool: return belongs(item, place))
	return Vector2i(all.filter(func(item: BuildItem) -> bool: return Ledger.knows("item:" + BuildManager.key(item))).size(), all.size())

func heading(key: String) -> String:
	if tab == 0:
		return Ledger.PIECES[key].title
	if not knows(key):
		return "Noch nicht begegnet"
	return key if tab == 3 else find(key).title

func art(key: String) -> Texture2D:
	if key in GameState.WEAPONS or key in GameState.FORMS:
		return (GameState.weapon_named(key) if key in GameState.WEAPONS else GameState.form_data(key)).picture
	return hold(ART + key + ".png")

func usable() -> bool:
	return tab == 0 and chosen != "" and Ledger.can_buy(chosen)

func verb() -> String:
	if Ledger.served():
		return "Erst nach der nächsten Nacht"
	return "In den Hof holen" if Ledger.place(chosen) != "rack" else "An den Ständer hängen"

func use() -> void:
	if usable() and Ledger.buy(chosen):
		var id := chosen
		Sound.play("pay")
		changed.emit()
		close()
		bought.emit(id)

func turn(to: int) -> void:
	tab = posmod(to, TABS.size())
	group = 0
	chosen = ""
	Sound.play("paper")
	build()

func browse(place: int) -> void:
	if building or group == place:
		return
	group = place
	chosen = ""
	Sound.play("paper")
	build()
	var picks := find_children("Gruppe*", "Button", false, false)
	if place < picks.size():
		(picks[place] as Button).grab_focus()

func _input(event: InputEvent) -> void:
	if not visible or not event is InputEventJoypadButton or not event.pressed:
		return
	var way: int = {JOY_BUTTON_LEFT_SHOULDER: -1, JOY_BUTTON_RIGHT_SHOULDER: 1}.get(event.button_index, 0)
	if way:
		turn(tab + way)
		get_viewport().set_input_as_handled()

# ---------- Aufbau ----------

func build() -> void:
	building = true
	UiStyle.clear(self)
	rows.clear()
	UiStyle.veil(self, 0.8)
	canvas(self, Vector2.ZERO, paint_book)
	for i: int in TABS.size():
		var mark := Button.new()
		mark.position = Vector2(118 + i * 128, 34)
		mark.size = Vector2(122, 44)
		mark.focus_mode = Control.FOCUS_NONE
		mark.draw.connect(paint_mark.bind(mark, i))
		mark.pressed.connect(turn.bind(i))
		add_child(mark)
	canvas(self, Vector2(1092, 52), func(c: Control) -> void: wisp(c, Vector2.ZERO, 13))
	UiStyle.label(self, str(GameState.memories), "zahl", 28, UiStyle.TEXT, Vector2(1110, 34))
	var back := UiStyle.button(self, "Zurück  ·  Esc / B", Vector2(1002, 680), 190, close, 17, HORIZONTAL_ALIGNMENT_RIGHT)
	back.focus_mode = Control.FOCUS_NONE
	UiStyle.label(self, SaveManager.warning, "menu", 16, UiStyle.ORANGE, Vector2(98, 684))
	detail = Control.new()
	detail.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(detail)
	var list := keys()
	if chosen not in list:
		chosen = list[0] if not list.is_empty() else ""
	if tab == 0:
		page_tasks()
		page_offers(list)
	else:
		page_groups()
		page_entries(list)
	if not rows.is_empty():
		rows[chosen].grab_focus()
	building = false
	show_detail()

func page_tasks() -> void:
	head(LEAF, "Aufträge")
	var y := LEAF.position.y + 72
	var seen := {}
	var shown := 0
	for id: String in Ledger.PIECES:
		var piece := Ledger.PIECES[id]
		# Was dahintersteckt, bleibt eine Überraschung.
		if Ledger.owns(id) or Ledger.offered(id) or Ledger.earned(id) or seen.has(piece.task) or not piece.after.all(Ledger.owns) or shown >= 5:
			continue
		seen[piece.task] = true
		shown += 1
		var rest := Ledger.late(id)
		var nights := "spätestens nach %d %s" % [rest, "Nacht" if rest == 1 else "Nächten"]
		if piece.has("held"):
			nights += " mit der Waffe"
		task(y, piece.task, "Bringt etwas Neues, " + nights, "", false)
		y += 58
	if shown == 0:
		ink(self, "Alles für den Hof ist erledigt.", "kursiv", 19, FADED, Vector2(LEAF.position.x + 40, y + 6), 440)
		y += 46
	y = maxf(y + 8, LEAF.end.y - 226)
	canvas(self, Vector2(LEAF.position.x + 40, y - 6), func(c: Control) -> void: c.draw_line(Vector2.ZERO, Vector2(456, 0), Color(FADED, 0.5), 1))
	for id: String in Ledger.TASKS:
		var entry := Ledger.TASKS[id]
		var ready := Ledger.done(id)
		var under := "Erledigt" if ready else ("%d von %d" % [Ledger.progress(id), entry.goal] if entry.goal > 1 else "Einmalig")
		task(y, entry.task, under, "+%d" % entry.pay, ready)
		y += 52

func task(y: float, text: String, under: String, pay: String, ready: bool) -> void:
	canvas(self, Vector2(LEAF.position.x + 50, y + 16), func(c: Control) -> void:
		c.draw_rect(Rect2(-9, -9, 18, 18), Color(INK, 0.75), false, 1.6)
		if ready:
			c.draw_polyline(PackedVector2Array([Vector2(-6, -1), Vector2(-1, 6), Vector2(11, -13)]), RED, 3, true))
	ink(self, text, "fett", 19, FADED if ready else INK, Vector2(LEAF.position.x + 74, y), 372)
	ink(self, under, "text", 15, GREEN if ready else FADED, Vector2(LEAF.position.x + 74, y + 23), 372)
	if pay:
		ink(self, pay, "zahl", 21, FADED if ready else INK, Vector2(LEAF.position.x + 424, y + 2), 50, HORIZONTAL_ALIGNMENT_RIGHT)
		canvas(self, Vector2(LEAF.position.x + 488, y + 17), func(c: Control) -> void: flame(c, 9))

func page_offers(list: Array[String]) -> void:
	head(RIGHT, "Für den Hof")
	if list.is_empty():
		var all := Ledger.PIECES.keys().all(Ledger.owns)
		ink(self, "Der Hof ist vollständig." if all else "Hier steht noch nichts.\nErfülle links einen Auftrag, dann füllt sich die Seite.", "kursiv", 20, FADED, Vector2(RIGHT.position.x + 60, 300), 416, HORIZONTAL_ALIGNMENT_CENTER)
		return
	var high := minf(58, 330.0 / list.size())
	for i: int in list.size():
		var row := Button.new()
		row.position = Vector2(RIGHT.position.x + 34, RIGHT.position.y + 72 + i * high)
		row.size = Vector2(468, high - 4)
		row.draw.connect(paint_offer.bind(row, list[i]))
		wire(row, list[i])

func page_groups() -> void:
	head(LEAF, TABS[tab])
	var names := groups()
	var total := Vector2i.ZERO
	for i: int in names.size():
		var known := tally(i)
		total += known
		var row := Button.new()
		row.name = "Gruppe%d" % i
		row.position = Vector2(LEAF.position.x + 34, LEAF.position.y + 72 + i * 58)
		row.size = Vector2(468, 52)
		row.draw.connect(paint_group.bind(row, i, names[i], known))
		row.mouse_entered.connect(row.queue_redraw)
		row.mouse_exited.connect(row.queue_redraw)
		row.focus_entered.connect(row.queue_redraw)
		row.focus_exited.connect(row.queue_redraw)
		row.pressed.connect(browse.bind(i))
		add_child(row)
	ink(self, "%d von %d gesammelt" % [total.x, total.y], "kursiv", 18, FADED, Vector2(LEAF.position.x, LEAF.end.y - 46), LEAF.size.x, HORIZONTAL_ALIGNMENT_CENTER)

func page_entries(list: Array[String]) -> void:
	head(RIGHT, groups()[group])
	for i: int in list.size():
		var half := ceili(list.size() / 2.0) if list.size() > 8 else list.size()
		var row := Button.new()
		row.position = Vector2(RIGHT.position.x + 34 + 236 * (i / half), RIGHT.position.y + 70 + (i % half) * 29)
		row.size = Vector2(232 if list.size() > 8 else 468, 27)
		row.draw.connect(paint_entry.bind(row, list[i]))
		wire(row, list[i])

func wire(row: Button, key: String) -> void:
	row.focus_entered.connect(focus_row.bind(key))
	row.mouse_entered.connect(row.queue_redraw if tab == 0 else row.grab_focus)
	row.mouse_exited.connect(row.queue_redraw)
	row.pressed.connect(press_row)
	add_child(row)
	rows[key] = row

func show_detail() -> void:
	UiStyle.clear(detail)
	for row: Button in rows.values():
		row.queue_redraw()
	if chosen == "":
		return
	var x := RIGHT.position.x + 40
	var y := RIGHT.end.y - 170
	canvas(detail, Vector2(x, y - 6), func(c: Control) -> void: c.draw_line(Vector2.ZERO, Vector2(456, 0), Color(FADED, 0.5), 1))
	if tab == 0:
		ink(detail, Ledger.PIECES[chosen].use, "text", 19, INK, Vector2(x, y + 8), 456, HORIZONTAL_ALIGNMENT_CENTER)
		deed(Rect2(x + 38, y + 84, 380, 50), str(Ledger.PIECES[chosen].cost))
	elif not knows(chosen):
		ink(detail, "Diese Seite ist noch leer.", "kursiv", 20, FADED, Vector2(x, y + 54), 456, HORIZONTAL_ALIGNMENT_CENTER)
	elif tab == 3:
		canvas(detail, Vector2(LEAF.get_center().x, LEAF.end.y - 190), func(c: Control) -> void:
			glow(c, Vector2.ZERO, 150, Color(1, 0.95, 0.8, 0.5))
			picture(c, hold(ART + "wesen/%s.png" % EnemySprite.MODELS[chosen]), Vector2.ZERO, 236))
		ink(detail, chosen, "menu_fett", 23, INK, Vector2(x, y + 6), 456, HORIZONTAL_ALIGNMENT_CENTER)
		ink(detail, "„%s“" % LORE[chosen], "kursiv", 20, FADED, Vector2(x + 30, y + 44), 396, HORIZONTAL_ALIGNMENT_CENTER)
		var count: int = GameState.codex.get("foe:" + chosen, 0)
		ink(detail, "%d besiegt" % count if count else "Noch nie besiegt", "fett", 18, GREEN, Vector2(x, y + 112), 456, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		var item := find(chosen)
		var entry := BuildManager.Entry.new()
		entry.item = item
		canvas(detail, Vector2(x + 44, y + 58), paint_seal.bind(item, 40.0))
		ink(detail, item.title, "menu_fett", 22, INK, Vector2(x + 104, y + 2), 352)
		var kind: String = GameState.form_name(item.weapon, item.form) if item.slot == "Augment" else item.patron + "  ·  " + BuildManager.SLOT_NAMES.get(item.slot, item.slot)
		ink(detail, kind, "fett", 15, RED, Vector2(x + 104, y + 31), 352)
		ink(detail, entry.info(), "text", 17, INK, Vector2(x + 104, y + 53), 356)

# ---------- Zeichnen ----------

func head(page: Rect2, value: String) -> void:
	ink(self, value, "titel", 34, RED, Vector2(page.position.x, page.position.y + 14), page.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	canvas(self, Vector2(page.get_center().x, page.position.y + 62), func(c: Control) -> void:
		for side: int in [-1, 1]:
			c.draw_line(Vector2(12 * side, 0), Vector2(150 * side, 0), Color(FADED, 0.7), 1.2, true)
		Brass.point(c, Vector2.ZERO, 5, RED))

# Schrift auf Papier, ohne den Schatten der übrigen Oberfläche.
func ink(parent: Node, value: String, kind: String, extent: int, tone: Color, at: Vector2, width := 0.0, align := HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var item := UiStyle.label(parent, value, kind, extent, tone, at, width, align)
	item.add_theme_color_override("font_shadow_color", Color.TRANSPARENT)
	if width > 0:
		item.size.x = width
	return item

func paint_book(c: Control) -> void:
	c.draw_rect(Rect2(82, 62, 1116, 612), Color(0, 0, 0, 0.45))
	c.draw_rect(Rect2(78, 56, 1124, 614), Color("3b1c1c"))
	c.draw_rect(Rect2(78, 56, 1124, 614), Color("8a6234"), false, 2)
	Brass.frame(c, Rect2(78, 56, 1124, 614), 1.4, Brass.GOLD)
	for page: Rect2 in [LEAF, RIGHT]:
		# Ein paar Blätter Rand, dann die Seite. Zum Falz hin wird sie dunkler.
		for i: int in 4:
			c.draw_rect(Rect2(page.position + Vector2(-6 + i * 1.5 if page == LEAF else 6 - i * 1.5, 6 - i * 1.5), page.size), Color("a88d5f").darkened(0.25 - i * 0.05))
		c.draw_rect(page, PAPER)
		for i: int in 40:
			var x := page.end.x - 80 + i * 2 if page == LEAF else page.position.x + 78 - i * 2
			c.draw_rect(Rect2(x, page.position.y, 2, page.size.y), Color(0.24, 0.14, 0.07, 0.4 * pow(i / 40.0, 2)))
		for i: int in 30:
			c.draw_rect(page.grow(-i), Color(0.35, 0.2, 0.08, 0.10 * pow(1 - i / 30.0, 2)), false, 1)
		c.draw_rect(page.grow(-14), Color(FADED, 0.35), false, 1)

func paint_mark(c: Button, i: int) -> void:
	var lit := tab == i
	var y := 0.0 if lit else 8.0
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, 44), Vector2(0, y + 8), Vector2(8, y), Vector2(114, y), Vector2(122, y + 8), Vector2(122, 44)]), TONES[i] if lit or c.is_hovered() else TONES[i].darkened(0.35))
	c.draw_string(UiStyle.font("menu_fett"), Vector2(0, y + 26), TABS[i], HORIZONTAL_ALIGNMENT_CENTER, 122, 19, Color("f6e6c4") if lit else Color("c9b48f"))

func shade(c: Button, lit: bool) -> void:
	if lit:
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(RED, 0.16))
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(RED, 0.8), false, 1.6)
	elif c.is_hovered():
		c.draw_rect(Rect2(Vector2.ZERO, c.size), Color(INK, 0.07))

func paint_offer(c: Button, id: String) -> void:
	var y := c.size.y / 2
	shade(c, chosen == id)
	picture(c, art(id), Vector2(42, y), c.size.y * 1.15)
	write(c, heading(id), "menu_fett", 21 if heading(id).length() < 26 else 18, INK, Vector2(82, y + 7), 300)
	write(c, str(Ledger.PIECES[id].cost), "zahl", 23, INK if GameState.memories >= Ledger.PIECES[id].cost else RED, Vector2(360, y + 8), 66, HORIZONTAL_ALIGNMENT_RIGHT)
	c.draw_set_transform(Vector2(444, y))
	flame(c, 10)
	c.draw_set_transform(Vector2.ZERO)

# Eine Erinnerung auf Papier: die Flamme mit Tintenrand, sonst ginge sie im Hellen unter.
static func flame(c: CanvasItem, s: float) -> void:
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, -s * 1.65), Vector2(s * 0.95, -s * 0.15), Vector2(s * 0.7, s * 0.9), Vector2(0, s * 1.15), Vector2(-s * 0.7, s * 0.9), Vector2(-s * 0.95, -s * 0.15)]), Color("17463f"))
	c.draw_colored_polygon(PackedVector2Array([Vector2(0, -s * 1.2), Vector2(s * 0.62, -s * 0.1), Vector2(s * 0.42, s * 0.65), Vector2(0, s * 0.85), Vector2(-s * 0.42, s * 0.65), Vector2(-s * 0.62, -s * 0.1)]), MINT)

func paint_group(c: Button, i: int, title: String, known: Vector2i) -> void:
	var y := c.size.y / 2
	shade(c, group == i or c.has_focus())
	var at := Vector2(36, y)
	if tab == 1 and i < UiStyle.Seal.NAMES.size():
		c.draw_circle(at, 21, Color("17202c"), true, -1, true)
		UiStyle.Seal.glyph(c, title, at, 1.05, UiStyle.Seal.tone(title))
	elif tab == 1:
		c.draw_circle(at, 21, Color("17202c"), true, -1, true)
		gem(c, at, 8, true, UiStyle.DUO)
	elif tab == 2 and GameState.carries(GameState.WEAPONS.keys()[i]):
		picture(c, GameState.weapon_named(GameState.WEAPONS.keys()[i]).picture, at, 54)
	elif tab == 3:
		gem(c, at, 9, Ledger.reachable(i), RED)
	write(c, title, "menu_fett", 22, FADED if title == "Noch unbekannt" else INK, Vector2(72, y + 7))
	write(c, "%d / %d" % [known.x, known.y], "zahl", 19, GREEN if known.x == known.y else FADED, Vector2(360, y + 7), 92, HORIZONTAL_ALIGNMENT_RIGHT)

func paint_entry(c: Button, key: String) -> void:
	var known := knows(key)
	shade(c, chosen == key)
	if known and tab < 3:
		c.draw_set_transform(Vector2(15, c.size.y / 2), 0, Vector2(0.3, 0.3))
		paint_seal(c, find(key), 40.0)
		c.draw_set_transform(Vector2.ZERO)
	elif known:
		gem(c, Vector2(15, c.size.y / 2), 5, true, RED)
	write(c, heading(key) if known else "· · ·", "fett", 17 if heading(key).length() < 22 or not known else 15, INK if known else Color(FADED, 0.7), Vector2(34, c.size.y / 2 + 6), c.size.x - 38)

static func paint_seal(c: CanvasItem, item: BuildItem, radius: float) -> void:
	c.draw_circle(Vector2.ZERO, radius, Color("17202c"), true, -1, true)
	c.draw_arc(Vector2.ZERO, radius, 0, TAU, 40, Color("8a6234"), 2.4, true)
	if item.icon:
		picture(c, item.icon, Vector2.ZERO, radius * 1.7)
		return
	var gods := item.patron.split(" + ")
	for i: int in gods.size():
		var shift := Vector2.ZERO if gods.size() == 1 else Vector2(-0.3 + i * 0.6, -0.22 + i * 0.44) * radius
		UiStyle.Seal.glyph(c, gods[i], shift, radius / (21.0 if gods.size() == 1 else 34.0), UiStyle.Seal.tone(gods[i]))
