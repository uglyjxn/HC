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
	list.position = Vector2(540,158)
	list.custom_minimum_size.x = 608
	list.theme = UiStyle.theme()
	list.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	list.add_theme_constant_override("separation",10)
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
	art.open(RunManager.current.kind,RunManager.area())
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

# Zeile über der Wahl. kind: Schrift aus UiStyle.
func line(value: String, kind: String, size: int, tint: Color, spacing := 0) -> void:
	var label := UiStyle.label(list,value,kind,size,tint,Vector2.ZERO,608,HORIZONTAL_ALIGNMENT_CENTER,spacing)
	label.custom_minimum_size.x = 608

# Leben und Gold mit ihren Bildern.
func purse() -> void:
	var hp := town.hero.health
	var row := Control.new()
	row.custom_minimum_size = Vector2(608,46)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.draw.connect(func() -> void:
		var font := UiStyle.font("zahl")
		for part: Array in [["life",150,"%d / %d" % [hp.current,hp.maximum]],["gold",350,"%d Gold" % RunManager.gold]]:
			DoorSign.put(row,part[0],Vector2(part[1],22),Color.WHITE,34)
			row.draw_string(font,Vector2(part[1]+26,30),part[2],HORIZONTAL_ALIGNMENT_LEFT,-1,22,UiStyle.TEXT))
	list.add_child(row)

# Karte zur Wahl: Bild aus assets/signs, Tat und Folge.
func option(id: String, sign: String, title: String, note: String, enabled := true) -> void:
	var button := Button.new()
	button.custom_minimum_size = Vector2(608,104)
	button.disabled = not enabled
	button.focus_mode = Control.FOCUS_ALL if enabled else Control.FOCUS_NONE
	button.mouse_entered.connect(func() -> void:
		if enabled:
			button.grab_focus())
	button.draw.connect(paint_option.bind(button,sign))
	UiStyle.label(button,title,"menu_fett",26,UiStyle.TEXT if enabled else UiStyle.MUTED,Vector2(122,18),470)
	UiStyle.label(button,note,"text",18,UiStyle.SOFT if enabled else UiStyle.MUTED,Vector2(122,55),470)
	list.add_child(button)
	if enabled:
		if actions.is_empty():
			button.grab_focus()
		actions[id] = 0
		button.pressed.connect(choose.bind(id))

func paint_option(c: Button, sign: String) -> void:
	var lit := c.has_focus()
	var hue: Color = art.tone()
	var box := Rect2(Vector2.ZERO,c.size)
	c.draw_rect(box,Color("5a2030") if lit else Color("171d2e"))
	if lit:
		for i: int in 60:
			c.draw_rect(Rect2(i*5,0,5,box.size.y),Color(1,0.6,0.3,0.16*(1-i/60.0)))
	c.draw_rect(box,Color("ffcf7a") if lit else Color(hue,0.12 if c.disabled else 0.35),false,2.0 if lit else 1.0)
	var at := Vector2(62,box.size.y*0.5)
	c.draw_circle(at,41,Color("0a0b16"),true,-1,true)
	c.draw_arc(at,41,0,TAU,64,Color("ffcf7a") if lit else Color(UiStyle.BRASS,0.35 if c.disabled else 0.8),1.8,true)
	DoorSign.put(c,sign,at,Color(0.42,0.42,0.52) if c.disabled else Color.WHITE,62)
	if lit:
		UiStyle.Brass.point(c,Vector2(0,at.y),8,Color("ffcf7a"))
		UiStyle.Brass.point(c,Vector2(box.size.x,at.y),8,Color("ffcf7a"))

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
	var rest := RunManager.current.kind == "rest"
	line(RunManager.current.title().to_upper(),"titel",36,Color("fff1d2"),12)
	line(["Im Licht der letzten Kerze","Am Altar der letzten Kerzen","Am warmen Kessel"][RunManager.area()] if rest else "Eine vergessene Truhe","kursiv",20,UiStyle.SOFT)
	purse()
	if rest:
		var gain := mini(ceili(hp.maximum*0.5),hp.maximum-hp.current)
		option("rest","life","Ausruhen","Heilt %d LP, danach hast du %d von %d" % [gain,hp.current+gain,hp.maximum] if gain > 0 else "Du bist unverletzt",gain > 0)
		option("upgrade","step","Segen stärken","Einer deiner Segen steigt eine Stufe" if not town.build.improvable().is_empty() else "Du trägst noch keinen, also wählst du einen")
	else:
		var forge := town.build.can_forge()
		option("augment","anvil","Augment wählen","Eins von drei für deine Waffe" if forge else "Für deine Waffe ist keins mehr übrig",forge)
		option("coins","gold","80 Gold nehmen","Danach hast du %d Gold" % (RunManager.gold+80))
	line("Eine Wahl   ·   Enter / A","menu",17,UiStyle.SOFT)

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
