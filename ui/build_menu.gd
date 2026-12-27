class_name BuildMenu
extends CanvasLayer

const Seal := preload("res://district/seal.gd")

signal visibility_updated
var build: BuildManager
var page := Control.new()
# Wohin text() schreibt: auf die Seite oder auf die Karte, die gerade entsteht.
var sheet: Control = page
# Zeile unter den Karten, spricht nur über die gewählte.
var hint: Label
var viewing := false
var pending: BuildManager.Entry
var debug_choice := false

func setup(manager: BuildManager) -> void:
	layer = 6
	build = manager
	build.offer_ready.connect(offer)
	build.changed.connect(close)
	hide()
	add_child(page)

func clear(title: String) -> void:
	for child: Node in page.get_children():
		page.remove_child(child)
		child.queue_free()
	page.add_child(Backdrop.new(0.3))
	text(title,Vector2(70,50),Vector2(1140,60),32,"f4d293")
	show()
	visibility_updated.emit()

func text(value: String, at: Vector2, dimensions: Vector2, size: int, tint: String) -> Label:
	var label := Label.new()
	label.position = at
	label.size = dimensions
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_font_override("font",UiStyle.font("titel" if size >= 23 else "fett"))
	label.add_theme_color_override("font_color",Color(tint))
	sheet.add_child(label)
	return label

func button(title: String, at: Vector2, dimensions: Vector2, action: Callable) -> Button:
	var btn := Button.new()
	btn.text = title
	btn.position = at
	btn.size = dimensions
	btn.add_theme_font_size_override("font_size",19)
	btn.add_theme_font_override("font",UiStyle.font("menu"))
	btn.pressed.connect(action)
	page.add_child(btn)
	return btn

func skin(btn: Button, tone: Color) -> Button:
	for state in ["normal","hover","focus","pressed"]:
		var box := StyleBoxFlat.new()
		box.bg_color = tone.darkened(.81 if state == "normal" else .52)
		box.border_color = Color(tone,.45 if state == "normal" else 1.0)
		box.set_border_width_all(1 if state == "normal" else 3)
		btn.add_theme_stylebox_override(state,box)
	return btn

func close() -> void:
	viewing = false
	pending = null
	debug_choice = false
	hide()
	visibility_updated.emit()

func offer() -> void:
	if build.savor:
		build.hero.health.immune = maxf(build.hero.health.immune,1.0)
		await get_tree().create_timer(0.8,false,false,true).timeout
		if build.choices.is_empty() or build.hero.health.current <= 0:
			return
	viewing = false
	pending = null
	var kind := build.shelf(build.choices[0].item)
	var single := build.choices.size() == 1
	if single and heading() != STRONGER:
		clear("Ein Augment für dich" if kind == "Augment" else "Ein Segen für dich")
	else:
		clear("Der Amboss   /   Wähle ein Augment" if kind == "Augment" else heading())
	hint = text("",Vector2(140,664),Vector2(1000,30),17,"bdb5a8")
	var first: Button
	for i: int in build.choices.size():
		var entry := build.choices[i]
		var anchor := Vector2(650-build.choices.size()*194 + i*388,122)
		var old := build.conflict(entry.item)
		var sheet_of := card(entry,anchor,build.owned(entry.item),"Ersetzt "+old.item.title if old else "")
		var btn := skin(button("Verbessern" if build.owned(entry.item) else ("Nehmen" if single else "Wählen"),anchor+Vector2(0,FactCard.SIZE.y+12),Vector2(368,56),choose.bind(entry)),FactCard.rank_tone(entry))
		sheet_of.mouse_entered.connect(btn.grab_focus)
		btn.mouse_entered.connect(btn.grab_focus)
		btn.focus_entered.connect(light.bind(sheet_of,entry))
		if i == 0:
			first = btn
	first.grab_focus()
	if build.can_reroll():
		skin(button("Neu würfeln   ·   noch %d" % RunManager.count("dice"),Vector2(972,46),Vector2(240,48),build.reroll),UiStyle.Brass.GOLD)

const STRONGER := "Welcher Segen soll stärker werden?"
func heading() -> String:
	if not build.asked.is_empty() and build.asked[0] == "Stufe":
		return STRONGER
	var god: String = build.asked[1] if not build.asked.is_empty() else ""
	return god+"   /   Wähle einen Segen" if god else "Wähle einen Segen"

# Hebt eine Karte hervor, die anderen treten zurück.
func light(chosen: Control, entry: BuildManager.Entry) -> void:
	for other: Node in page.get_children():
		if other.has_meta("card"):
			other.get_meta("card").lit = other == chosen
			other.modulate = Color.WHITE if other == chosen else Color(0.82,0.82,0.86)
	hint.text = pairs(entry.item)

# Augments, die zu diesem passen und noch fehlen.
func pairs(item: BuildItem) -> String:
	if item.slot != "Augment" or build.partners(item):
		return ""
	var names: Array = build.catalog.filter(func(other: BuildItem) -> bool: return BuildManager.key(other) in item.partners and other.fits(build.hero.attack.weapon)).map(func(other: BuildItem) -> String: return other.title)
	return "Stapelt gut mit: "+", ".join(names) if names else ""

# Karte von oben nach unten: Seltenheit, Bild, Name, eine Zeile zur Art, Wirkung. foot steht ganz unten.
func card(entry: BuildManager.Entry, anchor: Vector2, before: BuildManager.Entry = null, foot := "", foot_tint := "ffab91") -> Control:
	var item := entry.item
	var panel := FactCard.new()
	panel.patron = item.patron
	panel.icon = item.icon
	panel.entry = entry
	sheet = Control.new()
	sheet.position = anchor
	sheet.size = FactCard.SIZE
	sheet.set_meta("card",panel)
	page.add_child(sheet)
	sheet.add_child(panel)
	var rank := FactCard.rank(entry)
	if before and before.tier != entry.tier:
		rank = BuildManager.TIERS[before.tier]+" → "+rank
	text(rank,Vector2(12,6),Vector2(344,30),20,FactCard.rank_tone(entry).to_html(false))
	text(item.title,Vector2(12,184),Vector2(344,40),29,"fff1d2")
	var augment := item.slot == "Augment"
	var kind: Array = [FactCard.nature(entry)] if augment else [entry.origin()]
	if not augment and item.slot not in ["Duo","Trophäe"]:
		kind.append(BuildManager.SLOT_NAMES.get(item.slot,item.slot))
	if before and not augment:
		kind.append("Stufe %d → %d" % [before.level,entry.level])
	elif entry.level > 1 and not augment:
		kind.append("Stufe %d" % entry.level)
	var tone := FactCard.nature_tone(entry) if augment else Seal.tone(item.patron.split(" + ")[0])
	text("   ·   ".join(kind),Vector2(12,226),Vector2(344,28),17,tone.lerp(UiStyle.SOFT,0.35).to_html(false))
	if augment:
		var row := KeyRow.new(item.part)
		row.position = Vector2(14,258)
		sheet.add_child(row)
	var effect := entry.info(before)
	var info := UiStyle.rich_label(sheet,effect,Vector2(28,318 if augment else 272),312,18 if effect.length() > 130 else 20,Color("d8d2c8"))
	# Zahl und Einheit bleiben in einer Zeile.
	info.text = "[center]"+UiStyle.rich(RegEx.create_from_string("(\\d) (%|s\\b)").sub(effect,"$1\u00a0$2",true)).replace("font_size=19","font_size=21")+"[/center]"
	var known: Array = build.partners(item) if augment else []
	if known:
		text("Stapelt mit "+", ".join(known.map(func(other: BuildItem) -> String: return other.title)),Vector2(20,418),Vector2(328,40),16,"ffd86b")
	elif entry.gift():
		text("Geschenk: "+entry.gift(),Vector2(20,384),Vector2(328,40),16,"ffc564")
	if foot:
		text(foot,Vector2(12,FactCard.SIZE.y-36),Vector2(344,28),16,foot_tint)
	var made := sheet
	sheet = page
	return made

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear("%s ersetzen?" % BuildManager.SLOT_NAMES.get(entry.item.slot,entry.item.slot))
	for i: int in 2:
		var anchor := Vector2(178 + 556*i,122)
		card([old,entry][i],anchor,null,"Bisher" if i == 0 else "Neu","ffab91" if i == 0 else "b9f5c4")
	var arrow := text("»",Vector2(560,300),Vector2(160,80),54,"dfa963")
	arrow.add_theme_font_override("font",UiStyle.font("titel"))
	skin(button("Zurück",Vector2(260,606),Vector2(320,56),back),UiStyle.Brass.GOLD).grab_focus()
	skin(button("Ersetzen",Vector2(700,606),Vector2(320,56),confirm),Seal.tone(entry.item.patron.split(" + ")[0]))

func back() -> void:
	if debug_choice:
		close()
	else:
		offer()

func confirm() -> void:
	build.equip(pending,true)

func overview() -> void:
	viewing = true
	clear("Elias Dorn   /   Segen, Augments und Trophäen")
	# Was die Seltenheiten bedeuten, steht nur hier und nicht unter jeder Auswahl.
	var scale: Array = range(BuildManager.TIERS.size()).map(func(tier: int) -> String: return "%s %d %%" % [BuildManager.TIERS[tier],roundi(BuildManager.SCALE[tier]*100)])
	text("Stärke:   "+"   ·   ".join(scale),Vector2(84,690),Vector2(1112,24),15,"8d877d")
	UiStyle.panel(page,"inventar",Rect2(84,118,1112,480))
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(110,140)
	scroll.size = Vector2(1060,436)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	page.add_child(scroll)
	var list := VBoxContainer.new()
	list.add_theme_constant_override("separation",6)
	scroll.add_child(list)
	if build.active.is_empty():
		text("Noch keine Funde in dieser Nacht.",Vector2(100,320),Vector2(1080,80),23,"dce2f3")
	for entry: BuildManager.Entry in build.active:
		list.add_child(OverviewRow.new(entry,build.collected(entry.item)))
	skin(button("Zurück   ·   B",Vector2(470,622),Vector2(340,55),close),UiStyle.Brass.GOLD).grab_focus()

class OverviewRow extends Control:
	var entry: BuildManager.Entry
	func _init(e: BuildManager.Entry, collected: String) -> void:
		entry = e
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		custom_minimum_size = Vector2(1036,84)
		var ids := entry.item.patron.split(" + ")
		var tone := Seal.tone(ids[0])
		UiStyle.label(self,entry.item.title,"titel",24,Color("fff1d2"),Vector2(96,4),560)
		var augment := entry.item.slot == "Augment"
		UiStyle.label(self,"%s   ·   %s" % ([entry.label(),FactCard.nature(entry)] if augment else [entry.item.patron,entry.label()]) if entry.item.slot != "Trophäe" else entry.label(),"menu",15,FactCard.rank_tone(entry),Vector2(600,12),420,HORIZONTAL_ALIGNMENT_RIGHT)
		var note := entry.info()
		if augment:
			note = entry.item.part+".   "+note
		elif entry.gift():
			note += "   Geschenk: "+entry.gift()+"."
		if collected:
			note += "   "+collected+"."
		var info := UiStyle.label(self,note,"text",16,Color("dce2f3"),Vector2(96,40),920)
		info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		# Die Zeile ist vor dem Umbruch schon auf Textbreite gewachsen.
		info.set_deferred("size",Vector2(920,40))
	func _draw() -> void:
		var ids := entry.item.patron.split(" + ")
		var tone := Seal.tone(ids[0])
		draw_rect(Rect2(0,0,size.x,size.y),Color("0d121e"))
		draw_rect(Rect2(0,0,size.x,size.y),Color(tone,.07))
		draw_rect(Rect2(0,size.y-1,size.x,1),Color(tone,.35))
		draw_rect(Rect2(0,0,4,size.y),FactCard.rank_tone(entry))
		for j in ids.size():
			var c := Vector2(44 + j*12 - (ids.size()-1)*6,42)
			var col := Seal.tone(ids[j])
			draw_circle(c,24 - j*4,Color("090d17"))
			draw_arc(c,24 - j*4,0,TAU,40,Color(col,.8),1.5,true)
			if entry.item.icon:
				draw_texture_rect(entry.item.icon,Rect2(c-Vector2(22,22),Vector2(44,44)),false)
			else:
				Seal.glyph(self,ids[j] if entry.item.patron else "",c,1.1 - j*.25,col)
