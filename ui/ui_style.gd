class_name UiStyle
extends RefCounted

# Gemeinsamer Stil der Oberfläche (Stil „Nach Hades“, eigene Ausführung).
# Alle Grafiken unter assets/ui/ sind mit tools/ui_forge in doppelter Größe gemalt
# und werden hier auf halbe Größe gezeichnet. Alle Menüs holen Schriften, Farben
# und Bilder nur über diese Klasse.

const UI := "res://assets/ui/"
const FONTS := "res://assets/fonts/"
const SCALE := 0.5
# Rand um jede Tafelgrafik für Rahmen und Zierwerk (in Bildschirmpixeln).
const PANEL_MARGIN := 70.0

const TEXT := Color("f0ebe2")
const SOFT := Color("bdb5a8")
const RED := Color("e0342c")
const MUTED := Color("7a7676")
const GOLD := Color("f3cf6a")
const BRASS := Color("c9a54a")
const BLUE := Color("8fd0ff")
const ORANGE := Color("ff9a5a")
const FOOTER := Color("1d1c1e")
const RARITY: Array[Color] = [Color("f2ede4"), Color("5fb0ff"), Color("c58bff"), Color("ffc564")]
const DUO := Color("d4f27a")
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
	"Attack": "Angriff", "Special": "Special", "Cast": "Silberkeil", "Dash": "Dash",
	"Ultimate": "Anrufung", "Passiv": "Passiv", "Duo": "Duo", "Relikt": "Relikt",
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
		result = variation
	cache[key] = result
	return result

static func tex(file: String) -> Texture2D:
	var key := "tex:" + file
	if not cache.has(key):
		cache[key] = load(UI + file + ".png") if ResourceLoader.exists(UI + file + ".png") else null
	return cache[key]

# Bild in halber Größe um einen Mittelpunkt.
static func sprite(parent: Node, file: String, center: Vector2, scale := SCALE) -> TextureRect:
	var image := TextureRect.new()
	image.texture = tex(file)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_SCALE
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if image.texture:
		image.size = image.texture.get_size() * scale
	image.position = center - image.size / 2
	parent.add_child(image)
	return image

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

# Gerahmte Tafel. rect ist die Innenfläche; der Rahmen ragt um PANEL_MARGIN darüber hinaus.
static func panel(parent: Node, kind: String, rect: Rect2) -> TextureRect:
	var image := TextureRect.new()
	image.texture = tex("tafel_" + kind)
	image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	image.stretch_mode = TextureRect.STRETCH_SCALE
	image.mouse_filter = Control.MOUSE_FILTER_IGNORE
	image.position = rect.position - Vector2.ONE * PANEL_MARGIN
	image.size = rect.size + Vector2.ONE * PANEL_MARGIN * 2
	parent.add_child(image)
	return image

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

# ---------- Segen und Götter ----------

static func god_of(patron: String) -> String:
	return patron.split(" + ")[0] if patron else ""

static func god_file(god: String) -> String:
	return god.to_lower().replace("í", "i")

static func god_color(patron: String) -> Color:
	return GODS.get(god_of(patron), BRASS)

static func rarity_color(entry: BuildManager.Entry) -> Color:
	if entry.item.slot == "Duo":
		return DUO
	return RARITY[clampi(entry.tier, 0, RARITY.size() - 1)]

static func relic_file(item: BuildItem) -> String:
	return "relikt_" + item.resource_path.get_file().get_basename()

# Bild für einen Segen oder ein Relikt (Raute bzw. Medaille).
static func entry_file(item: BuildItem) -> String:
	if item.slot == "Relikt":
		return relic_file(item) if tex(relic_file(item)) else "relikt_watch"
	var god := god_of(item.patron)
	return "slot_" + god_file(god) if god else "slot_leer"

# Raute eines Segens mit Seltenheitsstreifen.
static func slot_icon(parent: Node, entry: BuildManager.Entry, center: Vector2, scale := SCALE) -> TextureRect:
	if entry == null:
		return sprite(parent, "slot_leer", center, scale)
	var image := sprite(parent, entry_file(entry.item), center, scale)
	if entry.item.slot != "Relikt":
		var stripe := sprite(parent, "slot_seltenheit", center, scale)
		stripe.modulate = rarity_color(entry)
	return image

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
	var source := tex("slot_leer")
	var image: Image = source.get_image() if source else Image.create(22, 22, false, Image.FORMAT_RGBA8)
	image = image.duplicate()
	if image.is_compressed():
		image.decompress()
	image.resize(26, 26, Image.INTERPOLATE_LANCZOS)
	if lit:
		for y: int in image.get_height():
			for x: int in image.get_width():
				var c := image.get_pixel(x, y)
				image.set_pixel(x, y, Color(minf(1, c.r * 1.6 + 0.08), minf(1, c.g * 1.4 + 0.04), c.b, c.a))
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
