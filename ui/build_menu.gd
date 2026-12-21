class_name BuildMenu
extends CanvasLayer

# Segenswahl, Ersetzen-Abfrage und Inventar im Stil „Nach Hades“.

signal visibility_updated
const OFFER := Rect2(430, 110, 800, 500)
const INVENTORY := Rect2(80, 66, 1120, 588)
var build: BuildManager
var page: Control
var viewing := false
var pending: BuildManager.Entry
var debug_choice := false

func setup(manager: BuildManager) -> void:
	layer = 6
	build = manager
	build.offer_ready.connect(offer)
	build.changed.connect(close)
	page = UiStyle.root(self)
	hide()

func clear() -> void:
	UiStyle.clear(page)
	UiStyle.veil(page, 0.78)
	show()
	visibility_updated.emit()

func close() -> void:
	viewing = false
	pending = null
	debug_choice = false
	hide()
	visibility_updated.emit()

func tags(entry: BuildManager.Entry) -> String:
	if entry.item.slot == "Relikt":
		return "Relikt"
	var parts := PackedStringArray([BuildManager.TIERS[entry.tier], UiStyle.SLOT_NAMES.get(entry.item.slot, entry.item.slot)])
	if entry.level > 1:
		parts.append("Stufe %d" % entry.level)
	return "  ·  ".join(parts).to_upper()

# Eine Segenszeile: Streifen in Seltenheitsfarbe, Raute, Name, Merkmale, Beschreibung.
func row(parent: Control, entry: BuildManager.Entry, at: Vector2, width: float, height: float, note := "") -> void:
	var color := UiStyle.rarity_color(entry)
	var stripe := ColorRect.new()
	stripe.color = color
	stripe.position = at + Vector2(0, 6)
	stripe.size = Vector2(3, height - 12)
	stripe.mouse_filter = Control.MOUSE_FILTER_IGNORE
	parent.add_child(stripe)
	var center := at + Vector2(48, height / 2)
	if entry.item.slot == "Relikt":
		UiStyle.sprite(parent, UiStyle.relic_file(entry.item), center, 0.7)
	else:
		UiStyle.slot_icon(parent, entry, center, 0.66)
	var name := UiStyle.label(parent, entry.item.title, "menu_fett", 23, color, at + Vector2(96, 8))
	name.autowrap_mode = TextServer.AUTOWRAP_OFF
	var tag := UiStyle.label(parent, tags(entry), "menu_fett", 13, UiStyle.SOFT, at + Vector2(width - 330, 15), 312, HORIZONTAL_ALIGNMENT_RIGHT, 1)
	tag.autowrap_mode = TextServer.AUTOWRAP_OFF
	UiStyle.rich_label(parent, entry.info(), at + Vector2(96, 42), width - 116, 17)
	if note:
		UiStyle.label(parent, note, "menu_fett", 14, UiStyle.ORANGE, at + Vector2(width - 330, 33), 312, HORIZONTAL_ALIGNMENT_RIGHT).autowrap_mode = TextServer.AUTOWRAP_OFF

func row_button(at: Vector2, size: Vector2, action: Callable) -> Button:
	var button := Button.new()
	button.position = at
	button.size = size
	button.focus_mode = Control.FOCUS_ALL
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(1, 1, 1, 0.035)
	var lit := StyleBoxFlat.new()
	lit.bg_color = Color(1, 1, 1, 0.09)
	lit.border_color = Color(UiStyle.BRASS, 0.9)
	lit.set_border_width_all(1)
	button.add_theme_stylebox_override("normal", normal)
	button.add_theme_stylebox_override("hover", lit)
	button.add_theme_stylebox_override("focus", lit)
	button.add_theme_stylebox_override("pressed", lit)
	button.pressed.connect(action)
	button.mouse_entered.connect(button.grab_focus)
	page.add_child(button)
	return button

func offer() -> void:
	viewing = false
	pending = null
	clear()
	var relic := build.choices[0].item.slot == "Relikt"
	var gods: Dictionary = {}
	for entry: BuildManager.Entry in build.choices:
		gods[UiStyle.god_of(entry.item.patron)] = true
	var god := UiStyle.god_of(build.choices[0].item.patron)
	if relic:
		UiStyle.sprite(page, "orb_relikt", Vector2(232, 340), 0.95)
	elif UiStyle.tex("emblem_" + UiStyle.god_file(god)):
		UiStyle.sprite(page, "emblem_" + UiStyle.god_file(god), Vector2(232, 350), 0.5)
	UiStyle.panel(page, "segen", OFFER)
	var heading := "Ein Relikt" if relic else (god if gods.size() == 1 and god else "Die alten Mächte")
	UiStyle.title(page, heading, 34, Vector2(OFFER.position.x, OFFER.position.y + 30), OFFER.size.x)
	var quote: String = "„Etwas Vergessenes, das noch wirkt.“" if relic else (UiStyle.QUOTES.get(god, "") if gods.size() == 1 else "„Die Nacht hat viele Patrone, und alle sehen zu.“")
	UiStyle.label(page, quote, "kursiv", 17, UiStyle.SOFT, Vector2(OFFER.position.x + 40, OFFER.position.y + 84), OFFER.size.x - 80, HORIZONTAL_ALIGNMENT_CENTER)
	var count := build.choices.size()
	var height := 104.0 if count <= 3 else 80.0
	for i: int in count:
		var entry := build.choices[i]
		var at := Vector2(OFFER.position.x + 30, OFFER.position.y + 128 + i * (height + 8))
		var button := row_button(at, Vector2(OFFER.size.x - 60, height), choose.bind(entry))
		var old := build.conflict(entry.item)
		row(page, entry, at, OFFER.size.x - 60, height, ("Ersetzt " + old.item.title) if old else ("Verbessern" if build.owned(entry.item) else ""))
		if i == 0:
			button.grab_focus()

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear()
	UiStyle.panel(page, "segen", OFFER)
	UiStyle.title(page, "Segen ersetzen?", 32, Vector2(OFFER.position.x, OFFER.position.y + 30), OFFER.size.x)
	UiStyle.label(page, "Im Slot %s ist nur Platz für einen." % UiStyle.SLOT_NAMES.get(entry.item.slot, entry.item.slot), "kursiv", 17, UiStyle.SOFT, Vector2(OFFER.position.x, OFFER.position.y + 84), OFFER.size.x, HORIZONTAL_ALIGNMENT_CENTER)
	for i: int in 2:
		var candidate: BuildManager.Entry = [old, entry][i]
		var at := Vector2(OFFER.position.x + 30, OFFER.position.y + 140 + i * 128)
		UiStyle.label(page, "Bisher" if i == 0 else "Neu", "menu_fett", 15, UiStyle.GOLD, at + Vector2(0, -22), 0, HORIZONTAL_ALIGNMENT_LEFT, 2)
		var plate := ColorRect.new()
		plate.color = Color(1, 1, 1, 0.035)
		plate.position = at
		plate.size = Vector2(OFFER.size.x - 60, 98)
		page.add_child(plate)
		row(page, candidate, at, OFFER.size.x - 60, 98)
	UiStyle.button(page, "Zurück", Vector2(OFFER.position.x + 80, OFFER.end.y - 74), 260, back, 24).grab_focus()
	UiStyle.button(page, "Ersetzen", Vector2(OFFER.end.x - 340, OFFER.end.y - 74), 260, confirm, 24)

func back() -> void:
	if debug_choice:
		close()
	else:
		offer()

func confirm() -> void:
	build.equip(pending, true)

func compact(entry: BuildManager.Entry, at: Vector2, width: float) -> void:
	var color := UiStyle.rarity_color(entry)
	UiStyle.slot_icon(page, entry, at + Vector2(30, 32), 0.52)
	var name := UiStyle.label(page, entry.item.title, "menu_fett", 20, color, at + Vector2(70, 2))
	name.autowrap_mode = TextServer.AUTOWRAP_OFF
	var tag := UiStyle.label(page, tags(entry), "menu_fett", 12, UiStyle.SOFT, at + Vector2(width - 260, 8), 250, HORIZONTAL_ALIGNMENT_RIGHT, 1)
	tag.autowrap_mode = TextServer.AUTOWRAP_OFF
	var text := UiStyle.rich_label(page, entry.info(), at + Vector2(70, 30), width - 80, 15)
	text.custom_minimum_size.y = 0
	text.clip_contents = true
	text.fit_content = false
	text.size.y = 40

func overview() -> void:
	viewing = true
	clear()
	UiStyle.panel(page, "inventar", INVENTORY)
	UiStyle.title(page, "Segen", 34, Vector2(INVENTORY.position.x, INVENTORY.position.y + 28), INVENTORY.size.x)
	var by_slot: Dictionary = {}
	var extra: Array[BuildManager.Entry] = []
	var relics: Array[BuildManager.Entry] = []
	for entry: BuildManager.Entry in build.active:
		match entry.item.slot:
			"Relikt": relics.append(entry)
			"Passiv", "Duo": extra.append(entry)
			_: by_slot[entry.item.slot] = entry
	var left := INVENTORY.position + Vector2(40, 92)
	var width := 500.0
	for i: int in UiStyle.SLOT_ORDER.size():
		var key := UiStyle.SLOT_ORDER[i]
		var at := left + Vector2(0, i * 74)
		if by_slot.has(key):
			compact(by_slot[key], at, width)
		else:
			UiStyle.sprite(page, "slot_leer_" + UiStyle.SLOT_ICONS[key], at + Vector2(30, 32), 0.52)
			UiStyle.label(page, UiStyle.SLOT_NAMES[key], "menu_fett", 20, UiStyle.MUTED, at + Vector2(70, 2))
			UiStyle.label(page, "Noch kein Segen", "kursiv", 15, UiStyle.MUTED, at + Vector2(70, 30))
	var right := INVENTORY.position + Vector2(580, 120)
	UiStyle.label(page, "Passive und Duos", "menu_fett", 15, UiStyle.GOLD, right + Vector2(0, -26), 0, HORIZONTAL_ALIGNMENT_LEFT, 2)
	if extra.is_empty():
		UiStyle.label(page, "Noch keine.", "kursiv", 16, UiStyle.MUTED, right + Vector2(0, 4))
	for i: int in mini(extra.size(), 5):
		compact(extra[i], right + Vector2(0, 6 + i * 74), width)
	if extra.size() > 5:
		UiStyle.label(page, "+%d weitere" % (extra.size() - 5), "menu_fett", 15, UiStyle.SOFT, right + Vector2(0, 6 + 5 * 70))
	var shelf := INVENTORY.position + Vector2(40, 470)
	UiStyle.label(page, "Relikte", "menu_fett", 15, UiStyle.GOLD, shelf, 0, HORIZONTAL_ALIGNMENT_LEFT, 2)
	if relics.is_empty():
		UiStyle.label(page, "Noch keine.", "kursiv", 16, UiStyle.MUTED, shelf + Vector2(110, 0))
	for i: int in mini(relics.size(), 5):
		var at := shelf + Vector2(i * 208, 26)
		UiStyle.sprite(page, UiStyle.relic_file(relics[i].item), at + Vector2(22, 22), 0.5)
		UiStyle.label(page, relics[i].item.title, "menu_fett", 15, UiStyle.TEXT, at + Vector2(48, 12), 156).autowrap_mode = TextServer.AUTOWRAP_OFF
	var hero := build.hero
	var status := ""
	if hero:
		status = "Leben %d / %d   ·   Rüstung %d   ·   Schaden +%d %%" % [hero.health.current, hero.health.maximum, hero.health.armor, roundi((hero.stats.power - 1) * 100)]
	UiStyle.footer(page, INVENTORY, status)
	UiStyle.button(page, "Zurück  ·  B", Vector2(INVENTORY.end.x - 190, INVENTORY.end.y - 48), 170, close, 17).grab_focus()
