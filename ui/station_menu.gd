class_name StationMenu
extends CanvasLayer

signal changed
var town: OldTown
var list := VBoxContainer.new()
var actions: Dictionary = {}
var last := ""

func setup(room: OldTown) -> void:
	town = room
	layer = 5
	hide()
	var page := UiStyle.root(self)
	UiStyle.veil(page, 0.78)
	UiStyle.panel(page, "einstellungen", Rect2(340,70,600,580))
	list.position = Vector2(370,100)
	list.custom_minimum_size.x = 540
	list.add_theme_constant_override("separation",6)
	page.add_child(list)
	room.station_requested.connect(open)
	room.build.changed.connect(resume)

func resume() -> void:
	if visible:
		refresh()

func open() -> void:
	if RunManager.cleared:
		return
	last = ""
	show()
	refresh()
	changed.emit()

func line(value: String, size := 18) -> void:
	var label: Label
	if size >= 28:
		label = UiStyle.title(null, value, 30, Vector2.ZERO, 0)
		label.custom_minimum_size.y = 56
	else:
		label = UiStyle.label(null, value, "kursiv", 17, UiStyle.SOFT if size < 18 else UiStyle.GOLD)
		label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		label.custom_minimum_size.x = 540
	list.add_child(label)

func option(id: String, title: String, price := 0, enabled := true) -> void:
	var button := Button.new()
	var sold := id in town.stock
	button.text = title + ("   ·   Ausverkauft" if sold else ("   /   %d Gold" % price if price else ""))
	button.disabled = sold or price > RunManager.gold or not enabled
	button.custom_minimum_size.y = 42
	button.add_theme_font_size_override("font_size",21)
	button.mouse_entered.connect(func() -> void:
		if not button.disabled:
			button.grab_focus())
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
			option("tonic","Nachtelixier   +35 LP",25,hp.current < hp.maximum)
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
		"event":
			if RunManager.current.event_id == 0:
				line("Der Blutpfand   ·   Eine Stimme aus dem Brunnen bietet einen Handel an.")
				option("blood","20 LP für eine Segensauswahl opfern",0,hp.current > 20)
				option("leave","Den Brunnen umgehen")
			else:
				line("Die blinde Münzerin   ·   Sie bietet dir ihren letzten Dukaten an.")
				option("bargain","10 maximale LP gegen 100 Gold tauschen",0,hp.maximum > 10)
				option("gift","Das Wechselgeld behalten   +15 Gold")
	if last:
		line(last)

func available_relics() -> int:
	var count := 0
	for item: BuildItem in town.build.catalog:
		if item.slot == "Relikt" and town.build.eligible(item):
			count += 1
	return count

func choose(id: String) -> void:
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
			var amount := 35 if id == "tonic" else ceili(hp.maximum*0.5)
			var before := hp.current
			hp.current = mini(hp.maximum,hp.current+amount)
			last = "+%d LP" % (hp.current-before)
		"power":
			town.hero.stats.power += 0.15
			last = "+15 % Schaden"
		"blood":
			hp.current -= 20
			offer = "Segen"
		"bargain":
			hp.maximum -= 10
			hp.current = mini(hp.current,hp.maximum)
			RunManager.gold += 100
			last = "+100 Gold"
		"gift","coins":
			var amount := 15 if id == "gift" else 80
			RunManager.gold += amount
			last = "+%d Gold" % amount
		"upgrade": offer = "Stufe"
		"blessing": offer = "Segen"
		"relic": offer = "Relikt"
	if RunManager.current.kind == "shop" and id != "leave":
		town.stock.append(id)
		refresh()
		if offer:
			town.build.offer(offer)
		return
	town.service_result = offer if offer else (last if last else "Weg frei")
	hide()
	town.finish_room(offer)
	changed.emit()