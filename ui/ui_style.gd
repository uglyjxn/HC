class_name UiStyle
extends RefCounted

# Gemeinsamer Stil der Oberfläche (Stil „Nach Hades“, eigene Ausführung).
# Rahmen und Zeichen kommen aus dem Grafik-Overhaul (district/brass.gd, district/seal.gd).
# Alle neuen Menüs holen Schriften, Farben und Rahmen nur über diese Klasse.

const Brass := preload("res://district/brass.gd")
const Seal := preload("res://district/seal.gd")
const PANEL_TINTS: Dictionary = {"pause": Color("dfa963"), "einstellungen": Color("b8c4d0"), "steuerung": Color("b8c4d0"), "segen": Color("dfa963"), "inventar": Color("e0b070")}
const FONTS := "res://assets/fonts/"

const TEXT := Color("f0ebe2")
const SOFT := Color("bdb5a8")
const RED := Color("e0342c")
const MUTED := Color("7a7676")
const GOLD := Color("f3cf6a")
const BRASS := Color("c9a54a")
const BLUE := Color("8fd0ff")
const ORANGE := Color("ff9a5a")
const FOOTER := Color("1d1c1e")
const RARITY: Array[Color] = [Color("b9bec8"), Color("5fb0ff"), Color("c58bff"), Color("ffc564")]
const DUO := Color("d4f27a")
# Trophäen besiegter Eliten, derselbe Ton wie die Elite auf der Karte.
const TROPHY := Color("ff9a6e")
const GODS: Dictionary[String, Color] = {
	"Perun": Color("e8b93a"), "Brigid": Color("e2622a"), "Morrígan": Color("b0263e"),
	"Perchta": Color("9fd8ee"), "Veles": Color("4f9a52"), "Wodan": Color("7d9cc4"),
}
const QUOTES: Dictionary[String, String] = {
	"Perun": "„Wer im Gewitter jagt, braucht keine Laterne.“",
	"Brigid": "„Ein Funke genügt, Jäger. Den Rest erledigt die Nacht.“",
	"Morrígan": "„Ich sehe, wie das endet. Mach es wenigstens schön.“",
	"Perchta": "„Halte still. Der Frost ist geduldiger als du.“",
	"Veles": "„Unter jeder Stadt liegt ein Sumpf. Ich wohne gern dort.“",
	"Wodan": "„Ein Auge für die Welt, eins für dich. Nimm das.“",
}
const SLOT_ORDER: Array[String] = ["Attack", "Special", "Cast", "Dash", "Ultimate"]
const SLOT_NAMES: Dictionary[String, String] = {
	"Attack": "Angriff", "Special": "Spezial", "Cast": "Silberkette", "Dash": "Dash",
	"Ultimate": "Anrufung", "Passiv": "Passiv", "Duo": "Duo", "Augment": "Augment", "Trophäe": "Trophäe",
}
const SLOT_ICONS: Dictionary[String, String] = {
	"Attack": "angriff", "Special": "special", "Cast": "silberkeil", "Dash": "dash", "Ultimate": "ultimate",
}
const FONT_FILES: Dictionary[String, String] = {
	"zahl": "AlegreyaSans-ExtraBold.ttf", "fett": "AlegreyaSans-Bold.ttf", "text": "AlegreyaSans-Medium.ttf",
	"kursiv": "AlegreyaSans-Italic.ttf", "menu": "AlegreyaSansSC-Medium.ttf", "menu_fett": "AlegreyaSansSC-Bold.ttf",
	"titel": "CormorantGaramond.ttf",
}

static var cache: Dictionary = {}
static var shared_theme: Theme

# ---------- Schriften und Bilder ----------

# kind: zahl, fett, text, kursiv, menu, menu_fett, titel. spacing sperrt die Buchstaben.
static func font(kind: String, spacing := 0) -> Font:
	var key := "font:%s:%d" % [kind, spacing]
	if cache.has(key):
		return cache[key]
	var base: Font = load(FONTS + FONT_FILES[kind])
	var result: Font = base
	if kind == "titel" or spacing != 0:
		var variation := FontVariation.new()
		variation.base_font = base
		if kind == "titel":
			variation.variation_opentype = {"wght": 560}
		variation.spacing_glyph = spacing
		if spacing > 0:
			# Gesperrte Schrift ohne verschmolzene Buchstaben (TT, ff).
			variation.opentype_features = {"liga": 0, "dlig": 0, "clig": 0}
		result = variation
	cache[key] = result
	return result

static func label(parent: Node, value: String, kind: String, size: int, color: Color, at := Vector2.ZERO, width := 0.0, align := HORIZONTAL_ALIGNMENT_LEFT, spacing := 0) -> Label:
	var item := Label.new()
	item.text = value
	item.position = at
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	item.add_theme_font_override("font", font(kind, spacing))
	item.add_theme_font_size_override("font_size", size)
	item.add_theme_color_override("font_color", color)
	item.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85))
	item.add_theme_constant_override("shadow_offset_x", 0)
	item.add_theme_constant_override("shadow_offset_y", 1 if size < 24 else 2)
	item.horizontal_alignment = align
	if width > 0:
		item.size.x = width
		item.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	if parent:
		parent.add_child(item)
	return item

# Großer gesperrter Titel in Versalien.
static func title(parent: Node, value: String, size: int, at: Vector2, width: float, color := TEXT) -> Label:
	return label(parent, value.to_upper(), "titel", size, color, at, width, HORIZONTAL_ALIGNMENT_CENTER, roundi(size * 0.42))

# Gerahmte Tafel im Messing-Stil des Grafik-Overhauls. rect ist die Innenfläche.
static func panel(parent: Node, kind: String, rect: Rect2, tint := Color.TRANSPARENT) -> Control:
	var hue: Color = tint if tint.a > 0 else PANEL_TINTS.get(kind, Brass.GOLD)
	var board := Control.new()
	board.mouse_filter = Control.MOUSE_FILTER_IGNORE
	board.position = rect.position
	board.size = rect.size
	board.draw.connect(func() -> void:
		var r := Rect2(Vector2.ZERO, rect.size)
		board.draw_rect(r, Color("0d121ef7"))
		for i: int in 24:
			board.draw_rect(Rect2(0, i * 6, r.size.x, 6), Color(hue, 0.05 * pow(1.0 - i / 24.0, 2)))
		board.draw_rect(r, Color(hue, 0.85), false, 1.5)
		board.draw_rect(r.grow(-6), Color(hue, 0.3), false, 1)
		Brass.frame(board, r, 1.9, hue)
		for x: float in [r.size.x * 0.5 - 60, r.size.x * 0.5 + 60]:
			Brass.point(board, Vector2(x, 0), 4, hue)
		Brass.point(board, Vector2(r.size.x * 0.5, 0), 7, hue))
	parent.add_child(board)
	return board

static func veil(parent: Node, alpha := 0.72) -> ColorRect:
	var shade := ColorRect.new()
	shade.color = Color("120a18", alpha)
	shade.size = Vector2(1280, 720)
	shade.mouse_filter = Control.MOUSE_FILTER_STOP
	parent.add_child(shade)
	return shade

# Fußleiste einer Tafel mit kurzer Erklärung.
static func footer(parent: Node, rect: Rect2, value := "") -> Label:
	var bar := ColorRect.new()
	bar.color = FOOTER
	bar.position = Vector2(rect.position.x + 4, rect.end.y - 46)
	bar.size = Vector2(rect.size.x - 8, 34)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(bar)
	var item := label(parent, value.to_upper(), "menu_fett", 13, SOFT, bar.position + Vector2(16, 8), bar.size.x - 32, HORIZONTAL_ALIGNMENT_CENTER, 1)
	item.autowrap_mode = TextServer.AUTOWRAP_OFF
	item.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	return item

# Taste als kleines Messingplättchen, round für die Knöpfe am Gamepad.
static func keycap(c: CanvasItem, key: String, middle: Vector2, size: float, tint := Brass.GOLD, round := false) -> void:
	if round:
		c.draw_circle(middle + Vector2(0, size * 0.07), size * 0.6, Color("05060d"), true, -1, true)
		c.draw_circle(middle, size * 0.58, Color("26303f"), true, -1, true)
		c.draw_arc(middle, size * 0.58, 0, TAU, 32, tint, maxf(1.0, size * 0.075), true)
	else:
		var box := Rect2(middle - Vector2(size, size) * 0.58, Vector2(size, size) * 1.16)
		c.draw_rect(box.grow_side(SIDE_BOTTOM, size * 0.16), Color("05060d"))
		c.draw_rect(box, Color("26303f"))
		c.draw_rect(box, tint, false, maxf(1.0, size * 0.075))
	c.draw_string(font("zahl"), middle + Vector2(-size, size * 0.33), key, HORIZONTAL_ALIGNMENT_CENTER, size * 2, roundi(size * 0.92), Color("fff1d2"))

static func prompt_width(verb: String, size: int) -> float:
	return font("menu_fett").get_string_size(verb, HORIZONTAL_ALIGNMENT_LEFT, -1, size).x + size * 4.6

# Hinweis an allem, was sich benutzen lässt: Tasten und Tat auf einem Schild. Ein Aussehen für Tore, Gaben, Stationen und Hof.
static func prompt(c: CanvasItem, verb: String, middle: Vector2, size: int, tint := Brass.GOLD, lit := false) -> void:
	var half := Vector2(prompt_width(verb, size) * 0.5, size * 0.98)
	var tip := half.y * 0.75
	var edge := PackedVector2Array([Vector2(-half.x, 0), Vector2(tip - half.x, -half.y), Vector2(half.x - tip, -half.y), Vector2(half.x, 0), Vector2(half.x - tip, half.y), Vector2(tip - half.x, half.y)])
	for i: int in edge.size():
		edge[i] += middle
	c.draw_colored_polygon(edge, Color("3a2430f2") if lit else Color("0d101de6"))
	edge.append(edge[0])
	c.draw_polyline(edge, Color(tint, 1.0 if lit else 0.8), size * 0.08, true)
	for side: int in [-1, 1]:
		Brass.point(c, middle + Vector2(half.x * side, 0), size * 0.19, tint)
	var x := middle.x - half.x + size * 1.45
	keycap(c, "E", Vector2(x, middle.y), size * 0.92, tint)
	keycap(c, "A", Vector2(x + size * 1.3, middle.y), size * 0.92, tint, true)
	c.draw_string(font("menu_fett"), Vector2(x + size * 2.25, middle.y + size * 0.32), verb, HORIZONTAL_ALIGNMENT_LEFT, -1, size, TEXT)

# ---------- Segen und Götter ----------

static func god_of(patron: String) -> String:
	return patron.split(" + ")[0] if patron else ""

static func god_file(god: String) -> String:
	return god.to_lower().replace("í", "i")

static func god_color(patron: String) -> Color:
	return Seal.tone(god_of(patron)) if patron else Brass.GOLD

static func rarity_color(entry: BuildManager.Entry) -> Color:
	if entry.item.slot == "Trophäe":
		return TROPHY
	if entry.item.slot == "Duo":
		return DUO
	return RARITY[clampi(entry.tier, 0, RARITY.size() - 1)]

# Beschreibung mit hervorgehobenen Zahlen als BBCode.
static func rich(value: String) -> String:
	var pattern := RegEx.create_from_string("([+−-]?\\d+(?:[.,]\\d+)?\\s?%?)")
	return pattern.sub(value.replace("[", "(").replace("]", ")"), "[color=#ffffff][font_size=19]$1[/font_size][/color]", true)

static func rich_label(parent: Node, value: String, at: Vector2, width: float, size := 17, color := SOFT) -> RichTextLabel:
	var item := RichTextLabel.new()
	item.bbcode_enabled = true
	item.fit_content = true
	item.scroll_active = false
	item.mouse_filter = Control.MOUSE_FILTER_IGNORE
	item.position = at
	item.size = Vector2(width, 10)
	item.add_theme_font_override("normal_font", font("text"))
	item.add_theme_font_size_override("normal_font_size", size)
	item.add_theme_color_override("default_color", color)
	item.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.8))
	item.add_theme_constant_override("shadow_offset_y", 1)
	item.text = rich(value)
	parent.add_child(item)
	return item

# ---------- Theme ----------

static func theme() -> Theme:
	if shared_theme:
		return shared_theme
	var t := Theme.new()
	t.default_font = font("text")
	t.default_font_size = 19
	t.set_color("font_color", "Label", TEXT)
	var none := StyleBoxEmpty.new()
	for state: String in ["normal", "hover", "pressed", "focus", "disabled", "hover_pressed"]:
		t.set_stylebox(state, "Button", none)
	t.set_font("font", "Button", font("menu"))
	t.set_font_size("font_size", "Button", 24)
	t.set_color("font_color", "Button", TEXT)
	t.set_color("font_hover_color", "Button", RED)
	t.set_color("font_focus_color", "Button", RED)
	t.set_color("font_pressed_color", "Button", RED)
	t.set_color("font_hover_pressed_color", "Button", RED)
	t.set_color("font_disabled_color", "Button", MUTED)
	t.set_color("font_outline_color", "Button", Color(0, 0, 0, 0.6))
	t.set_constant("outline_size", "Button", 0)
	# Regler: dunkle Rinne, Goldfüllung, kleine Raute als Griff.
	var groove := StyleBoxFlat.new()
	groove.bg_color = Color("0b090a")
	groove.border_color = Color("6b5520")
	groove.set_border_width_all(1)
	groove.content_margin_top = 4
	groove.content_margin_bottom = 4
	var filled := StyleBoxFlat.new()
	filled.bg_color = BRASS
	filled.border_color = Color("6b5520")
	filled.set_border_width_all(1)
	t.set_stylebox("slider", "HSlider", groove)
	t.set_stylebox("grabber_area", "HSlider", filled)
	t.set_stylebox("grabber_area_highlight", "HSlider", filled)
	var knob := knob_texture(false)
	t.set_icon("grabber", "HSlider", knob)
	t.set_icon("grabber_highlight", "HSlider", knob_texture(true))
	t.set_icon("grabber_disabled", "HSlider", knob)
	var bar := StyleBoxFlat.new()
	bar.bg_color = Color("0b090a")
	t.set_stylebox("panel", "PanelContainer", StyleBoxEmpty.new())
	t.set_stylebox("panel", "ScrollContainer", StyleBoxEmpty.new())
	shared_theme = t
	return t

static func knob_texture(lit: bool) -> Texture2D:
	var image := Image.create(22, 22, false, Image.FORMAT_RGBA8)
	var col := Color("ffe7aa") if lit else Color("dfa963")
	for y: int in 22:
		for x: int in 22:
			var d := absf(x - 10.5) + absf(y - 10.5)
			if d <= 10.5:
				image.set_pixel(x, y, Color("100f18") if d > 8.5 else col)
	return ImageTexture.create_from_image(image)

# Wurzel für eine Menüebene: volle Fläche, Theme gesetzt, Texturen weich gefiltert.
static func root(parent: Node) -> Control:
	var page := Control.new()
	page.size = Vector2(1280, 720)
	page.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.theme = theme()
	page.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	parent.add_child(page)
	return page

static func clear(node: Node) -> void:
	for child: Node in node.get_children():
		node.remove_child(child)
		child.queue_free()

# Menüpunkt: Text-Button ohne Kasten, Fokus färbt rot.
static func button(parent: Node, value: String, at: Vector2, width: float, action: Callable, size := 24, align := HORIZONTAL_ALIGNMENT_CENTER) -> Button:
	var item := Button.new()
	item.text = value
	item.position = at
	item.size = Vector2(width, size * 1.6)
	item.alignment = align
	item.add_theme_font_size_override("font_size", size)
	item.pressed.connect(action)
	parent.add_child(item)
	return item
