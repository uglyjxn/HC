extends CanvasLayer

# Kampf-HUD im Stil „Nach Hades“: Rautenleiste links, Leben unten links,
# Währungen unten rechts, Bossleiste oben. Alles klein, der Raum bleibt frei.

const SLOT_X := 33.0
const SLOT_Y := 192.0
const SLOT_STEP := 66.0
const BAR := Vector2(36, 671)
const BAR_WIDTH := 204.0

var town: OldTown
var player: Hunter
var page: Control
var slots: Control
var slot_key := ""
var ultimate: Control
var hp_clip := Control.new()
var armor_clip := Control.new()
var life_now: Label
var life_max: Label
var ammo_text: Label
var ammo_icon: TextureRect
var breaths := Control.new()
var breath_count := -1
var gold_row: Control
var gold_text: Label
var memory_row: Control
var memory_text: Label
var bells: Control
var bell_text: Label
var hint: Control
var boss: Control
var boss_name: Label
var boss_fill := ColorRect.new()
var boss_armor := ColorRect.new()
var subtitle: Control
var subtitle_text: Label
var subtitle_time := 0.0
var prompt_box: Control
var prompt_text: Label
var banner: Banner
var last_wave := -1
var last_stop: Object
var was_cleared := false
var had_boss := false
var known: Dictionary = {}
var primed := false

func setup(actor: Hunter) -> void:
	player = actor
	page = UiStyle.root(self)
	build_slots()
	build_life()
	build_currency()
	build_top()
	build_subtitle()
	banner = Banner.new()
	add_child(banner)

# ---------- Aufbau ----------

func build_slots() -> void:
	var strip := ColorRect.new()
	strip.position = Vector2(SLOT_X - 4, SLOT_Y - 12)
	strip.size = Vector2(8, SLOT_STEP * 4 + 24)
	strip.color = Color("0d0b0c")
	page.add_child(strip)
	for side: float in [0.0, 7.0]:
		var edge := ColorRect.new()
		edge.position = strip.position + Vector2(side, 0)
		edge.size = Vector2(1, strip.size.y)
		edge.color = Color("7d6a3c")
		page.add_child(edge)
	slots = Control.new()
	slots.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(slots)
	ultimate = Control.new()
	ultimate.mouse_filter = Control.MOUSE_FILTER_IGNORE
	ultimate.draw.connect(draw_charge)
	page.add_child(ultimate)

func build_life() -> void:
	UiStyle.sprite(page, "hp_rahmen", Vector2(31 + 107, 667 + 11))
	for clip: Control in [hp_clip, armor_clip]:
		clip.clip_contents = true
		clip.mouse_filter = Control.MOUSE_FILTER_IGNORE
		page.add_child(clip)
	hp_clip.position = BAR
	hp_clip.size = Vector2(BAR_WIDTH, 14)
	UiStyle.sprite(hp_clip, "hp_fuellung", Vector2(BAR_WIDTH / 2, 7)).name = "Fill"
	armor_clip.position = Vector2(BAR.x, 657)
	armor_clip.size = Vector2(BAR_WIDTH, 6)
	UiStyle.sprite(armor_clip, "ruestung_fuellung", Vector2(BAR_WIDTH / 2, 3)).name = "Fill"
	breaths.position = Vector2(BAR.x, 632)
	breaths.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(breaths)
	life_now = UiStyle.label(page, "", "zahl", 21, UiStyle.TEXT, Vector2(256, 663))
	life_max = UiStyle.label(page, "", "fett", 17, UiStyle.SOFT, Vector2(290, 667))
	ammo_icon = UiStyle.sprite(page, "silberkeil", Vector2(349 + 40, 678))
	ammo_text = UiStyle.label(page, "", "zahl", 20, UiStyle.TEXT, Vector2(368 + 40, 664))

func currency_row(icon: String, y: float) -> Array:
	var row := Control.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(row)
	UiStyle.sprite(row, icon, Vector2(1240, y), 0.62)
	var text := UiStyle.label(row, "", "zahl", 20, UiStyle.TEXT, Vector2(1020, y - 14), 198, HORIZONTAL_ALIGNMENT_RIGHT)
	text.autowrap_mode = TextServer.AUTOWRAP_OFF
	return [row, text]

func build_currency() -> void:
	var gold := currency_row("waehrung_gold", 689)
	gold_row = gold[0]
	gold_text = gold[1]
	var memory := currency_row("waehrung_erinnerung", 657)
	memory_row = memory[0]
	memory_text = memory[1]

func build_top() -> void:
	bells = Control.new()
	bells.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(bells)
	UiStyle.sprite(bells, "waehrung_erinnerung", Vector2(30, 28), 0.55)
	bell_text = UiStyle.label(bells, "", "zahl", 17, UiStyle.TEXT, Vector2(48, 16))
	hint = Control.new()
	hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(hint)
	var outline := Control.new()
	outline.draw.connect(func() -> void:
		var d := PackedVector2Array([Vector2(9, 0), Vector2(18, 9), Vector2(9, 18), Vector2(0, 9), Vector2(9, 0)])
		outline.draw_polyline(d, Color(1, 1, 1, 0.85), 1.5, true))
	outline.position = Vector2(108, 19)
	hint.add_child(outline)
	UiStyle.label(hint, "Drücke  B  für Segen-Info", "menu_fett", 15, UiStyle.TEXT, Vector2(134, 17))
	boss = Control.new()
	boss.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(boss)
	boss_name = UiStyle.label(boss, "", "menu_fett", 18, UiStyle.TEXT, Vector2(340, 26), 600, HORIZONTAL_ALIGNMENT_CENTER, 1)
	UiStyle.sprite(boss, "bossleiste", Vector2(640, 62))
	boss_fill.position = Vector2(392, 60)
	boss_fill.size = Vector2(496, 4)
	boss_fill.color = Color("c5312e")
	boss.add_child(boss_fill)
	boss_armor.position = Vector2(392, 54)
	boss_armor.size = Vector2(496, 3)
	boss_armor.color = Color("e8eef4")
	boss.add_child(boss_armor)
	boss.hide()

func build_subtitle() -> void:
	subtitle = Control.new()
	subtitle.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(subtitle)
	var back := ColorRect.new()
	back.color = Color(0, 0, 0, 0.72)
	back.position = Vector2(240, 560)
	back.size = Vector2(800, 40)
	subtitle.add_child(back)
	subtitle_text = UiStyle.label(subtitle, "", "fett", 19, Color.WHITE, Vector2(250, 568), 780, HORIZONTAL_ALIGNMENT_CENTER)
	subtitle.hide()
	prompt_box = Control.new()
	prompt_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	page.add_child(prompt_box)
	var plate := ColorRect.new()
	plate.color = Color("1a1719e6")
	plate.position = Vector2(560, 500)
	plate.size = Vector2(160, 34)
	prompt_box.add_child(plate)
	UiStyle.sprite(prompt_box, "taste", Vector2(578, 517))
	prompt_text = UiStyle.label(prompt_box, "", "menu_fett", 17, UiStyle.TEXT, Vector2(600, 506))
	prompt_box.hide()

# ---------- Öffentliche Hooks ----------

# Untertitel für Dialoge, z. B. über DialogueHook.
func say(text: String, seconds := 3.0) -> void:
	subtitle_text.text = text
	subtitle_time = seconds
	subtitle.show()

# Hinweis zum Benutzen, z. B. „Tür öffnen“. Leerer Text blendet ihn aus.
func prompt(text: String) -> void:
	prompt_box.visible = text != ""
	prompt_text.text = text

# ---------- Rautenleiste ----------

func slot_entries() -> Dictionary:
	var result: Dictionary = {}
	if not town:
		return result
	for entry: BuildManager.Entry in town.build.active:
		result.get_or_add(entry.item.slot, []).append(entry)
	return result

func rebuild_slots(entries: Dictionary) -> void:
	UiStyle.clear(slots)
	for i: int in UiStyle.SLOT_ORDER.size():
		var key := UiStyle.SLOT_ORDER[i]
		var center := Vector2(SLOT_X, SLOT_Y + SLOT_STEP * i)
		var list: Array = entries.get(key, [])
		var main: BuildManager.Entry = list[0] if list.size() > 0 else null
		var image: TextureRect
		if main:
			image = UiStyle.slot_icon(slots, main, center)
			if main.level > 1:
				var plate := UiStyle.label(slots, "Stufe %d" % main.level, "menu_fett", 12, UiStyle.TEXT, center + Vector2(-26, 22), 52, HORIZONTAL_ALIGNMENT_CENTER)
				plate.autowrap_mode = TextServer.AUTOWRAP_OFF
		else:
			image = UiStyle.sprite(slots, "slot_leer_" + UiStyle.SLOT_ICONS[key], center)
		image.name = key
	# Duos und Passive als „+N“ neben der Leiste, Duos als kleine Raute.
	var extra: Array = entries.get("Duo", [])
	for j: int in extra.size():
		UiStyle.slot_icon(slots, extra[j], Vector2(SLOT_X + 40, SLOT_Y + 26 + SLOT_STEP * j), 0.36)
	var passive: Array = entries.get("Passiv", [])
	if passive.size() > 0:
		var mark := Control.new()
		mark.position = Vector2(SLOT_X + 4, SLOT_Y + SLOT_STEP * 4 + 46)
		mark.draw.connect(func() -> void:
			var d := PackedVector2Array([Vector2(16, 0), Vector2(32, 16), Vector2(16, 32), Vector2(0, 16), Vector2(16, 0)])
			mark.draw_polyline(d, Color(1, 1, 1, 0.8), 1.2, true))
		slots.add_child(mark)
		UiStyle.label(slots, "+%d" % passive.size(), "zahl", 15, UiStyle.TEXT, mark.position + Vector2(5, 5), 22, HORIZONTAL_ALIGNMENT_CENTER).autowrap_mode = TextServer.AUTOWRAP_OFF
	var relics: Array = entries.get("Relikt", [])
	if relics.size() > 0:
		var at := Vector2(SLOT_X, SLOT_Y + SLOT_STEP * 4 + 104 + (0 if passive.is_empty() else 20))
		UiStyle.sprite(slots, UiStyle.relic_file(relics[0].item), at, 0.5)
		if relics.size() > 1:
			UiStyle.label(slots, "+%d" % (relics.size() - 1), "zahl", 14, UiStyle.SOFT, at + Vector2(22, 8))

func draw_charge() -> void:
	if not town:
		return
	var charge := clampf(town.build.charge / 100.0, 0.0, 1.0)
	if charge <= 0:
		return
	var center := Vector2(SLOT_X, SLOT_Y + SLOT_STEP * 4)
	var r := 25.0
	var diamond := PackedVector2Array([center + Vector2(0, -r), center + Vector2(r, 0), center + Vector2(0, r), center + Vector2(-r, 0)])
	var top := center.y + r - 2 * r * charge
	var cut := PackedVector2Array([Vector2(0, top), Vector2(80, top), Vector2(80, 720), Vector2(0, 720)])
	var pulse := 0.55 + 0.25 * sin(Time.get_ticks_msec() / 160.0) if charge >= 1.0 else 0.7
	for part: PackedVector2Array in Geometry2D.intersect_polygons(diamond, cut):
		ultimate.draw_colored_polygon(part, Color(UiStyle.GOLD, pulse))
	if charge >= 1.0:
		var ring := diamond.duplicate()
		ring.append(diamond[0])
		ultimate.draw_polyline(ring, Color(1, 0.92, 0.6, pulse + 0.3), 2.0, true)

# ---------- Laufend ----------

func set_fill(clip: Control, ratio: float) -> void:
	ratio = clampf(ratio, 0.0, 1.0)
	clip.size.x = BAR_WIDTH * ratio
	var fill: Control = clip.get_node("Fill")
	fill.position.x = clip.size.x - fill.size.x

func _process(delta: float) -> void:
	var health := player.health
	set_fill(hp_clip, float(health.current) / maxf(1, health.maximum))
	armor_clip.visible = health.armor > 0
	set_fill(armor_clip, float(health.armor) / maxf(1, health.max_armor))
	life_now.text = str(health.current)
	life_now.size.x = 0
	life_max.text = "/ %d" % health.maximum
	life_max.position.x = life_now.position.x + life_now.get_combined_minimum_size().x + 5
	ammo_text.text = "∞" if player.infinite_cast else "%d / %d" % [player.ammo, player.max_ammo]
	ammo_icon.position.x = life_max.position.x + life_max.get_combined_minimum_size().x + 22
	ammo_text.position.x = ammo_icon.position.x + ammo_icon.size.x - 4
	if health.lives != breath_count:
		breath_count = health.lives
		UiStyle.clear(breaths)
		for i: int in breath_count:
			UiStyle.sprite(breaths, "atemzug", Vector2(7 + i * 19, 7))
	if subtitle_time > 0:
		subtitle_time -= delta
		subtitle.visible = subtitle_time > 0
	var entries := slot_entries()
	var key := ""
	for slot: String in entries:
		for entry: BuildManager.Entry in entries[slot]:
			key += "%s:%d:%d;" % [entry.item.title, entry.tier, entry.level]
	if key != slot_key or slots.get_child_count() == 0:
		slot_key = key
		rebuild_slots(entries)
	var dash_slot: Control = slots.get_node_or_null("Dash")
	if dash_slot:
		var missing := not player.dash.infinite and player.dash.charges < player.dash.maximum
		dash_slot.modulate = Color(0.5, 0.5, 0.5) if missing else Color.WHITE
	ultimate.queue_redraw()
	gold_row.visible = town != null and RunManager.gold > 0
	memory_row.visible = town != null and RunManager.payout() > 0
	if town:
		gold_text.text = str(RunManager.gold)
		memory_text.text = str(RunManager.payout())
	var strikes := GameState.points()
	bells.visible = strikes > 0 or (town != null and "short" in GameState.bells)
	bell_text.text = str(strikes)
	if town and "short" in GameState.bells:
		bell_text.text += "    %02d:%02d" % [floori(RunManager.remaining / 60.0), int(RunManager.remaining) % 60]
	hint.visible = town != null and RunManager.current != null and RunManager.current.depth < 3 and not get_tree().paused
	hint.position.x = 0.0 if not bells.visible else 40.0
	update_boss()
	if town:
		watch_room()

func update_boss() -> void:
	var foe: Node = town.boss if town else null
	boss.visible = is_instance_valid(foe)
	if not boss.visible:
		had_boss = false
		return
	var hp := (foe as Node).get("health") as HealthComponent
	boss_name.text = "%s   ·   Phase %d" % [foe.data.title, foe.pattern.phase]
	boss_fill.size.x = 496 * clampf(float(hp.current) / maxf(1, hp.maximum), 0, 1)
	boss_armor.visible = hp.armor > 0
	boss_armor.size.x = 496 * clampf(float(hp.armor) / maxf(1, hp.max_armor), 0, 1)
	if not had_boss:
		had_boss = true
		banner.announce(foe.data.title, "Der Herr der dreizehnten Stunde")

# Banner für Wellen, geschaffte Räume, neue Relikte und verstärkte Segen.
func watch_room() -> void:
	var stop: Object = RunManager.current
	if stop != last_stop:
		last_stop = stop
		last_wave = -1
		was_cleared = RunManager.cleared
	if stop == null:
		return
	var node := RunManager.current
	if not node.peaceful() and node.waves.size() > 1 and town.wave != last_wave and town.wave > 0 and not RunManager.cleared:
		last_wave = town.wave
		banner.announce("Welle %d von %d" % [mini(town.wave, node.waves.size()), node.waves.size()], node.title())
	if RunManager.cleared and not was_cleared:
		was_cleared = true
		if not node.peaceful():
			banner.announce("Raum befreit", RunManager.receipt)
	elif not RunManager.cleared:
		was_cleared = false
	var now: Dictionary = {}
	for entry: BuildManager.Entry in town.build.active:
		now[entry.item.title] = entry.level
		if not primed:
			continue
		if not known.has(entry.item.title):
			if entry.item.slot == "Relikt":
				banner.announce("Neues Relikt", entry.item.title, UiStyle.relic_file(entry.item))
		elif entry.level > known[entry.item.title]:
			banner.announce("Segen verstärkt", "%s   ·   Stufe %d" % [entry.item.title, entry.level], UiStyle.entry_file(entry.item))
	known = now
	primed = true
