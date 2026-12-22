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
	clear("Wähle ein Relikt" if build.choices[0].item.slot == "Relikt" else "Wähle einen Segen")
	var colors := ["d2d7de","81cbff","d3a2ff","ffc564"]
	for i: int in build.choices.size():
		var entry := build.choices[i]
		var item := entry.item
		var anchor := Vector2(68 + i*388,155)
		var panel := preload("res://district/seal.gd").new()
		panel.position = anchor
		panel.patron=item.patron
		panel.icon=item.icon
		var tone:=panel.tone(item.patron.split(" + ")[0]).to_html(false)
		page.add_child(panel)
		text(item.patron if item.patron else "Fundstück",anchor+Vector2(12,136),Vector2(344,42),18,tone)
		text(item.title,anchor+Vector2(12,167),Vector2(344,72),23,"fff1d2")
		text(entry.label(),anchor+Vector2(12,219),Vector2(344,50),17,colors[entry.tier])
		text(entry.info(),anchor+Vector2(30,263),Vector2(308,114),18,"e2e8ef")
		var old := build.conflict(item)
		if old:
			text("Ersetzt " + old.item.title,anchor+Vector2(12,372),Vector2(344,48),16,"ffab91")
		var btn := skin(button("Verbessern" if build.owned(item) else "Wählen",anchor+Vector2(0,432),Vector2(368,56),choose.bind(entry)),Color(tone))
		if i == 0:
			btn.grab_focus()

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear("Segen im Slot %s ersetzen?" % BuildManager.SLOT_NAMES.get(entry.item.slot,entry.item.slot))
	var colors := ["d2d7de","81cbff","d3a2ff","ffc564"]
	for i: int in 2:
		var candidate: BuildManager.Entry = [old,entry][i]
		var anchor := Vector2(178 + 556*i,130)
		var card := preload("res://district/seal.gd").new()
		card.position = anchor
		card.patron = candidate.item.patron
		page.add_child(card)
		var tone := Seal.tone(candidate.item.patron.split(" + ")[0]).to_html(false)
		text("Bisher" if i == 0 else "Neu",anchor+Vector2(12,14),Vector2(344,34),17,"ffab91" if i == 0 else "b9f5c4")
		text(candidate.item.patron if candidate.item.patron else "Fundstück",anchor+Vector2(12,136),Vector2(344,42),18,tone)
		text(candidate.item.title,anchor+Vector2(12,167),Vector2(344,72),23,"fff1d2")
		text(candidate.label(),anchor+Vector2(12,219),Vector2(344,50),17,colors[candidate.tier])
		text(candidate.info(),anchor+Vector2(30,263),Vector2(308,140),18,"e2e8ef")
	var arrow := text("»",Vector2(560,300),Vector2(160,80),54,"dfa963")
	arrow.add_theme_font_override("font",UiStyle.font("titel"))
	var gold := UiStyle.Brass.GOLD
	skin(button("Zurück",Vector2(260,590),Vector2(320,56),back),gold).grab_focus()
	skin(button("Ersetzen",Vector2(700,590),Vector2(320,56),confirm),Seal.tone(entry.item.patron.split(" + ")[0]))

func back() -> void:
	if debug_choice:
		close()
	else:
		offer()

func confirm() -> void:
	build.equip(pending,true)

func overview() -> void:
	viewing = true
	clear("Elias Dorn   /   Segen und Relikte")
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
		list.add_child(OverviewRow.new(entry))
	skin(button("Zurück   ·   B",Vector2(470,622),Vector2(340,55),close),UiStyle.Brass.GOLD).grab_focus()

class OverviewRow extends Control:
	var entry: BuildManager.Entry
	func _init(e: BuildManager.Entry) -> void:
		entry = e
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
		custom_minimum_size = Vector2(1036,84)
		var ids := entry.item.patron.split(" + ")
		var tone := Seal.tone(ids[0])
		UiStyle.label(self,entry.item.title,"titel",24,Color("fff1d2"),Vector2(96,4),560)
		var who := entry.item.patron if entry.item.patron else "Fundstück"
		UiStyle.label(self,"%s   ·   %s" % [who,entry.label()],"menu",15,tone,Vector2(660,12),360,HORIZONTAL_ALIGNMENT_RIGHT)
		var info := UiStyle.label(self,entry.info(),"text",16,Color("dce2f3"),Vector2(96,40),920)
		info.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	func _draw() -> void:
		var ids := entry.item.patron.split(" + ")
		var tone := Seal.tone(ids[0])
		draw_rect(Rect2(0,0,size.x,size.y),Color("0d121e"))
		draw_rect(Rect2(0,0,size.x,size.y),Color(tone,.07))
		draw_rect(Rect2(0,size.y-1,size.x,1),Color(tone,.35))
		draw_rect(Rect2(0,0,3,size.y),Color(tone,.8))
		for j in ids.size():
			var c := Vector2(44 + j*12 - (ids.size()-1)*6,42)
			var col := Seal.tone(ids[j])
			draw_circle(c,24 - j*4,Color("090d17"))
			draw_arc(c,24 - j*4,0,TAU,40,Color(col,.8),1.5,true)
			if entry.item.icon:
				draw_texture_rect(entry.item.icon,Rect2(c-Vector2(22,22),Vector2(44,44)),false)
			else:
				Seal.glyph(self,ids[j] if entry.item.patron else "",c,1.1 - j*.25,col)
