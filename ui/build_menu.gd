class_name BuildMenu
extends CanvasLayer

const Seal := preload("res://district/seal.gd")

signal visibility_updated
var build: BuildManager
var page := Control.new()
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
	var bg := ColorRect.new()
	bg.color = Color("090e19e6")
	bg.size = Vector2(1280,720)
	page.add_child(bg)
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
	page.add_child(label)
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
		box.border_color = tone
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
	if single:
		clear("Ein Augment für dich" if kind == "Augment" else "Ein Segen für dich")
	else:
		clear("Der Amboss   /   Wähle ein Augment" if kind == "Augment" else "Wähle einen Segen")
	for i: int in build.choices.size():
		var entry := build.choices[i]
		var anchor := Vector2(650-build.choices.size()*194 + i*388,122)
		card(entry,anchor,build.owned(entry.item))
		var old := build.conflict(entry.item)
		if old:
			text("Ersetzt " + old.item.title,anchor+Vector2(12,FactCard.SIZE.y-38),Vector2(344,30),16,"ffab91")
		var btn := skin(button("Verbessern" if build.owned(entry.item) else ("Nehmen" if single else "Wählen"),anchor+Vector2(0,FactCard.SIZE.y+12),Vector2(368,56),choose.bind(entry)),FactCard.rank_tone(entry))
		if i == 0:
			btn.grab_focus()
	legend()
	if build.can_reroll():
		skin(button("Neu würfeln   ·   noch %d" % RunManager.count("dice"),Vector2(972,46),Vector2(240,48),build.reroll),UiStyle.Brass.GOLD)

# Karte mit Seltenheit oben, dann Gott, Name, Wirkung und Zusatz.
func card(entry: BuildManager.Entry, anchor: Vector2, before: BuildManager.Entry = null) -> void:
	var item := entry.item
	var panel := FactCard.new()
	panel.position = anchor
	panel.patron = item.patron
	panel.icon = item.icon
	panel.entry = entry
	page.add_child(panel)
	var tone := Seal.tone(item.patron.split(" + ")[0]).to_html(false)
	text(FactCard.rank(entry),anchor+Vector2(12,9),Vector2(344,34),20,FactCard.rank_tone(entry).to_html(false))
	if item.slot == "Augment":
		text(GameState.form_name(item.weapon,item.form)+"   ·   "+FactCard.effort(entry),anchor+Vector2(12,163),Vector2(344,30),17,FactCard.effort_tone(entry).to_html(false))
	else:
		text(entry.origin(),anchor+Vector2(12,163),Vector2(344,30),17,tone)
	text(item.title,anchor+Vector2(12,184),Vector2(344,40),25,"fff1d2")
	if item.slot == "Augment":
		var row := KeyRow.new(item.combo)
		row.position = anchor+Vector2(14,234)
		page.add_child(row)
		text(entry.info(),anchor+Vector2(26,302),Vector2(316,104),17,"e2e8ef")
		var known := build.partners(item)
		var names: Array = (known if known else build.catalog.filter(func(other: BuildItem) -> bool: return BuildManager.key(other) in item.partners and other.fits(build.hero.attack.weapon))).map(func(other: BuildItem) -> String: return other.title)
		if known:
			text("Combo mit deinem Augment: "+", ".join(names),anchor+Vector2(20,412),Vector2(328,44),16,"ffd86b")
		elif names:
			text("Passt zu: "+", ".join(names),anchor+Vector2(20,412),Vector2(328,44),15,"a9a294")
		return
	var step := "Stufe %d" % entry.level
	if before:
		step = "Stufe %d → %d" % [before.level,entry.level]
		if before.tier != entry.tier:
			step += "   ·   %s → %s" % [BuildManager.TIERS[before.tier],BuildManager.TIERS[entry.tier]]
	text("%s   ·   %s" % [BuildManager.SLOT_NAMES.get(item.slot,item.slot),step],anchor+Vector2(12,229),Vector2(344,28),17,"b9f5c4" if before else "cfd5de")
	text(entry.info(before),anchor+Vector2(28,274),Vector2(312,120),18,"e2e8ef")
	if entry.gift():
		text("Geschenk: "+entry.gift(),anchor+Vector2(20,380),Vector2(328,44),16,"ffc564")

# Was die vier Seltenheiten bedeuten, immer unter der Auswahl.
func legend() -> void:
	for tier: int in BuildManager.TIERS.size():
		var value := "%s   %d %%" % [BuildManager.TIERS[tier],roundi(BuildManager.SCALE[tier]*100)]
		text(value+(" + Geschenk" if tier == 3 and build.choices.any(func(entry: BuildManager.Entry) -> bool: return entry.gift() != "" or entry.item.patron in BuildManager.GIFTS) else ""),Vector2(150+tier*230,672),Vector2(290 if tier == 3 else 220,28),16,UiStyle.RARITY[tier].to_html(false))

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear("%s ersetzen?" % BuildManager.SLOT_NAMES.get(entry.item.slot,entry.item.slot))
	for i: int in 2:
		var anchor := Vector2(178 + 556*i,122)
		card([old,entry][i],anchor)
		text("Bisher" if i == 0 else "Neu",anchor+Vector2(12,FactCard.SIZE.y-38),Vector2(344,30),17,"ffab91" if i == 0 else "b9f5c4")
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
		UiStyle.label(self,"%s   ·   %s" % ([entry.label(),FactCard.effort(entry)] if augment else [entry.item.patron,entry.label()]) if entry.item.slot != "Trophäe" else entry.label(),"menu",15,FactCard.rank_tone(entry),Vector2(600,12),420,HORIZONTAL_ALIGNMENT_RIGHT)
		var note := entry.info()
		if augment:
			note = entry.item.combo+".   "+note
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
