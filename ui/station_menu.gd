class_name StationMenu
extends CanvasLayer

signal changed
var art:=preload("res://ui/engraving.gd").new()
var town: OldTown
var list := VBoxContainer.new()
var actions: Dictionary = {}
var last := ""
# Begegnungen laufen als Gespräch statt als Liste.
var talk := EncounterTalk.new()

func setup(room: OldTown) -> void:
	town = room
	layer = 5
	hide()
	var veil := ColorRect.new()
	veil.size = Vector2(1280,720)
	veil.color = Color("080c17ad")
	add_child(veil)
	add_child(art)
	list.position = Vector2(530,125)
	list.custom_minimum_size.x = 608
	list.add_theme_constant_override("separation",12)
	add_child(list)
	add_child(talk)
	talk.finished.connect(conclude)
	room.station_requested.connect(open)
	room.parley_requested.connect(parley)
	room.build.changed.connect(resume)

func resume() -> void:
	if visible and not talk.visible:
		refresh()

func open() -> void:
	if RunManager.cleared:
		return
	last = ""
	var event := RunManager.current.kind == "event"
	art.visible = not event
	list.visible = not event
	talk.visible = false
	if event:
		show()
		talk.open(town)
		changed.emit()
		return
	art.kind=RunManager.current.kind
	list.position.y=117 if art.kind=="shop" else 190
	show()
	refresh()
	changed.emit()

# Wortwechsel vor dem Kampf gegen Severin, ohne Auswahl.
func parley(lines: Array) -> void:
	art.hide()
	list.hide()
	show()
	talk.parley(town,Encounters.by_id("severin"),lines)
	changed.emit()

func line(value: String, size := 18) -> void:
	var label := Label.new()
	label.text = value
	label.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	label.custom_minimum_size.x=608
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",Color("f4d293"))
	list.add_child(label)

func option(id: String, title: String, price := 0, enabled := true) -> void:
	price = ceili(price*town.build.multiplier("market"))
	var button := Button.new()
	var sold := id in town.stock
	button.text = title + ("   ·   Ausverkauft" if sold else ("   /   %d Gold" % price if price else ""))
	button.disabled = sold or price > RunManager.gold or not enabled
	button.custom_minimum_size.y = 48
	button.add_theme_font_size_override("font_size",18)
	for state in ["normal","disabled","focus","pressed","hover"]:
		var panel:=StyleBoxFlat.new()
		panel.set_border_width_all(1)
		panel.border_width_left=4
		panel.border_color=Color("4a4b53") if state=="disabled" else Color("c29a62")
		panel.bg_color=Color("473528") if state in ["focus","pressed","hover"] else Color("1b2230")
		button.add_theme_stylebox_override(state,panel)
	button.add_theme_color_override("font_disabled_color",Color("95959d"))
	list.add_child(button)
	if not button.disabled:
		if actions.is_empty():
			button.grab_focus()
		actions[id] = price
		button.pressed.connect(choose.bind(id))

func refresh() -> void:
	for child: Node in list.get_children():
		list.remove_child(child)
		child.queue_free()
	actions.clear()
	var hp := town.hero.health
	line(RunManager.current.title().to_upper(),30)
	line("%d Gold     /     %d von %d LP" % [RunManager.gold,hp.current,hp.maximum])
	match RunManager.current.kind:
		"shop":
			line("Marta, Nachtapothekerin   ·   Jede Ware einmal pro Besuch.")
			var free := town.build.stat("sampler") > 0
			option("tonic","Nachtelixier   +35 LP" + ("   ·   Gratis" if free else ""),0 if free else 25,hp.current < hp.maximum)
			option("power","Silberschliff   +15 % Schaden",45)
			option("blessing","Segen auswählen",55)
			option("relic","Relikt auswählen",75,available_relics() >= 3)
			option("leave","Weiterziehen")
		"rest":
			line("Im Licht der letzten Kerze   ·   Eine Wahl")
			option("rest","50 % der maximalen LP heilen",0,hp.current < hp.maximum)
			option("upgrade","Einen Segen verbessern oder neu wählen")
		"treasure":
			line("Der vergessene Koffer   ·   Eine Wahl")
			option("relic","Relikt auswählen",0,available_relics() >= 3)
			option("coins","80 Gold nehmen")
	if last:
		line(last)

func available_relics() -> int:
	var count := 0
	for item: BuildItem in town.build.catalog:
		if item.slot == "Relikt" and town.build.eligible(item):
			count += 1
	return count

# Das Gespräch ist zu Ende: Raum abschließen oder das Duell beginnen.
func conclude(result: Dictionary) -> void:
	talk.hide()
	hide()
	if result.has("parley"):
		town.feud.ready_to_fight()
	elif result.has("duel"):
		town.start_duel()
	else:
		town.service_result = "Entscheidung"
		town.finish_room(result.get("offer",""))
	changed.emit()

func choose(id: String) -> void:
	if talk.visible:
		talk.choose(id)
		return
	if not visible or not actions.has(id) or town.build.choices.size() > 0 or RunManager.cleared:
		return
	var price: int = actions[id]
	if price > RunManager.gold:
		return
	actions.clear()
	RunManager.gold -= price
	var hp := town.hero.health
	var offer := ""
	last = ""
	match id:
		"tonic","rest":
			var amount := 35 if id == "tonic" else ceili(hp.maximum*0.5*town.build.multiplier("mending"))
			var before := hp.current
			hp.current = mini(hp.maximum,hp.current+amount)
			last = "+%d LP" % (hp.current-before)
		"power":
			town.hero.stats.power += 0.15
			last = "+15 % Schaden"
		"coins":
			RunManager.gold += 80
			last = "+80 Gold"
		"upgrade": offer = "Stufe"
		"blessing": offer = "Segen"
		"relic": offer = "Relikt"
	if RunManager.current.kind == "shop" and id != "leave":
		town.stock.append(id)
		refresh()
		if offer:
			town.build.offer(offer)
		town.checkpoint()
		return
	town.service_result = offer if offer else (last if last else "Weg frei")
	hide()
	town.finish_room(offer)
	changed.emit()
