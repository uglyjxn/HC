class_name BuildMenu
extends CanvasLayer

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
	label.add_theme_color_override("font_color",Color(tint))
	page.add_child(label)
	return label

func button(title: String, at: Vector2, dimensions: Vector2, action: Callable) -> Button:
	var btn := Button.new()
	btn.text = title
	btn.position = at
	btn.size = dimensions
	btn.add_theme_font_size_override("font_size",19)
	btn.pressed.connect(action)
	page.add_child(btn)
	return btn

func close() -> void:
	viewing = false
	pending = null
	debug_choice = false
	hide()
	visibility_updated.emit()

func offer() -> void:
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
		var btn := button("Verbessern" if build.owned(item) else "Wählen",anchor+Vector2(0,432),Vector2(368,56),choose.bind(entry))
		for state in ["normal","hover","focus","pressed"]:
			var skin:=StyleBoxFlat.new()
			skin.bg_color=Color(tone).darkened(.81 if state=="normal" else .52)
			skin.border_color=Color(tone)
			skin.set_border_width_all(1 if state=="normal" else 3)
			btn.add_theme_stylebox_override(state,skin)
		if i == 0:
			btn.grab_focus()

func choose(entry: BuildManager.Entry) -> void:
	var old := build.conflict(entry.item)
	if not old:
		build.equip(entry)
		return
	pending = entry
	clear("Segen im Slot %s ersetzen?" % entry.item.slot)
	for i: int in 2:
		var candidate: BuildManager.Entry = [old,entry][i]
		var x := 100 + 560*i
		text("Bisher" if i == 0 else "Neu",Vector2(x,180),Vector2(520,50),19,"81d9c6")
		text(candidate.item.title,Vector2(x,230),Vector2(520,70),26,"f5d894")
		text(candidate.label()+"\n\n"+candidate.info(),Vector2(x,310),Vector2(520,185),20,"dce2f3")
	button("Zurück",Vector2(200,535),Vector2(320,56),back).grab_focus()
	button("Ersetzen",Vector2(760,535),Vector2(320,56),confirm)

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
	var scroll := ScrollContainer.new()
	scroll.position = Vector2(104,132)
	scroll.size = Vector2(1072,455)
	page.add_child(scroll)
	var list := VBoxContainer.new()
	scroll.add_child(list)
	if build.active.is_empty():
		text("Noch keine Funde in dieser Nacht.",Vector2(100,300),Vector2(1080,80),23,"dce2f3")
	for entry: BuildManager.Entry in build.active:
		var row := Label.new()
		row.custom_minimum_size = Vector2(1030,82)
		row.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.text = "%s   /   %s   ·   %s\n%s" % [entry.item.title,entry.item.patron,entry.label(),entry.info()]
		row.add_theme_font_size_override("font_size",18)
		list.add_child(row)
	button("Zurück   ·   B",Vector2(470,615),Vector2(340,55),close).grab_focus()
