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
# Nachtmarkt und Martas Stand in der Zuflucht. page: leer = Auslage, sonst die Ware, die noch nach etwas fragt.
var board := MarketBoard.new(self)
var market := false
var page := ""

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
	add_child(board)
	add_child(talk)
	talk.finished.connect(conclude)
	room.station_requested.connect(open)
	room.stall_requested.connect(open_market)
	room.parley_requested.connect(parley)
	room.build.changed.connect(resume)

func resume() -> void:
	if visible and not talk.visible:
		refresh()

func open() -> void:
	if RunManager.cleared:
		return
	last = ""
	if RunManager.current.kind == "shop":
		open_market()
		return
	market = false
	board.hide()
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
	list.position.y=190
	show()
	refresh()
	changed.emit()

func open_market() -> void:
	market = true
	page = ""
	last = ""
	board.kept = ""
	art.hide()
	list.hide()
	talk.hide()
	show()
	refresh()
	changed.emit()

# B oder Esc: von einer Unterseite zur Auslage, vom kleinen Stand zurück in den Raum. Den Markt beendet nur „Weiterziehen“.
func _unhandled_input(event: InputEvent) -> void:
	if visible and market and town.build.choices.is_empty() and event.is_action_pressed("ui_cancel"):
		if page:
			choose("back")
		elif RunManager.current.kind != "shop":
			choose("leave")
		get_viewport().set_input_as_handled()

# Wortwechsel vor dem Kampf gegen Severin, ohne Auswahl.
func parley(lines: Array) -> void:
	market = false
	board.hide()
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
	price = RunManager.price(price)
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
	if market:
		actions.clear()
		match page:
			"letter": board.gods()
			"polish","mirror": board.finds(page)
			_: board.shelf(last if last else "„%s“" % Market.hello(RunManager.current))
		return
	for child: Node in list.get_children():
		list.remove_child(child)
		child.queue_free()
	actions.clear()
	var hp := town.hero.health
	line(RunManager.current.title().to_upper(),30)
	line("%d Gold     /     %d von %d LP" % [RunManager.gold,hp.current,hp.maximum])
	match RunManager.current.kind:
		"rest":
			line("Im Licht der letzten Kerze   ·   Eine Wahl")
			option("rest","50 % der maximalen LP heilen",0,hp.current < hp.maximum)
			option("upgrade","Einen Segen verbessern oder neu wählen")
		"treasure":
			line("Der vergessene Koffer   ·   Eine Wahl")
			option("augment","Augment auswählen",0,town.build.can_forge())
			option("coins","80 Gold nehmen")
	if last:
		line(last)

# Das Gespräch ist zu Ende: Raum abschließen oder das Duell beginnen.
func conclude(result: Dictionary) -> void:
	talk.hide()
	hide()
	if result.has("parley"):
		town.feud.ready_to_fight()
	elif result.has("duel"):
		town.start_duel()
	elif result.has("trial"):
		town.start_trial(result.trial)
	else:
		town.service_result = "Entscheidung"
		town.finish_room(result.get("offer",""))
	changed.emit()

func choose(id: String) -> void:
	if talk.visible:
		talk.choose(id)
		return
	if not visible or not actions.has(id) or town.build.choices.size() > 0:
		return
	if market:
		trade(id)
		return
	if RunManager.cleared:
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
		"rest":
			var amount := ceili(hp.maximum*0.5)
			var before := hp.current
			hp.current = mini(hp.maximum,hp.current+amount)
			last = "+%d LP" % (hp.current-before)
		"coins":
			RunManager.gold += 80
			last = "+80 Gold"
		"upgrade": offer = "Stufe"
		"augment": offer = "Augment"
	town.service_result = offer if offer else (last if last else "Weg frei")
	hide()
	town.finish_room(offer)
	changed.emit()

# Eine Karte auf der Auslage oder einer ihrer Unterseiten.
func trade(id: String) -> void:
	match id:
		"leave":
			hide()
			board.hide()
			if RunManager.current.kind == "shop":
				town.service_result = "Handel"
				town.finish_room()
			changed.emit()
		"back":
			page = ""
			refresh()
		"letter","polish","mirror":
			# Bezahlt wird erst mit der Wahl.
			page = id
			refresh()
		_:
			var ware := page if page else id
			page = ""
			if RunManager.gold < Market.price(ware):
				refresh()
				return
			RunManager.gold -= Market.price(ware)
			if ware not in town.stock:
				town.stock.append(ware)
			last = "„%s“   %s" % [Market.WARES[ware].say,hand_over(ware,id.get_slice(":",1))]
			refresh()
			town.checkpoint()

# Gibt die Ware heraus. pick: gewählter Gott oder Platz des Funds. Zurück kommt, was es gebracht hat.
func hand_over(ware: String, pick: String) -> String:
	var hero := town.hero
	var hp := hero.health
	var build := town.build
	match ware:
		"tonic":
			var before := hp.current
			hp.current = mini(hp.maximum,hp.current+35)
			return "+%d LP" % (hp.current-before)
		"power":
			hero.stats.power += 0.15
			return "+15 % Schaden"
		"heart":
			hp.maximum += 25
			hp.current += 25
			return "+25 maximale LP"
		"candle":
			hp.lives += 1
			return "+1 Leben"
		"fuse","tooth":
			RunManager.add(ware,1)
		"hook":
			RunManager.add("hook",1)
			hero.ammo += 1
		"heel":
			RunManager.add("heel",1)
			build.rebuild()
		"dice": RunManager.add("dice",Market.REROLLS)
		"crackers": RunManager.add("crackers",Market.BANG_FIGHTS)
		"letter":
			RunManager.pen = pick
			RunManager.add("letters",Market.LETTERS)
			return "Post an %s" % pick
		"polish":
			RunManager.add("polish",1)
			build.shine(build.active[int(pick)])
		"mirror": build.double(build.active[int(pick)])
		"blessing": build.offer("Segen",Market.patron(RunManager.current))
		"augment": build.offer("Augment")
		"seal": build.offer("Segen","",BuildManager.TIERS.size()-1)
		"duo": build.offer_duos()
	return ""
