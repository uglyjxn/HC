extends CanvasLayer

var list := VBoxContainer.new()

func setup(main: Node, room: Node) -> void:
	hide()
	layer = 4
	var panel := PanelContainer.new()
	panel.position = Vector2(440,15)
	panel.custom_minimum_size.x = 400
	add_child(panel)
	panel.add_child(list)
	list.add_theme_constant_override("separation",2)
	var title := Label.new()
	title.text = "   ÜBUNGSHOF     /     Seed %d" % RNG.RUN_SEED
	list.add_child(title)
	if room is OldTown:
		title.text = "   NACHT     /     Seed %d" % RunManager.run_seed
		var field := LineEdit.new()
		field.text = str(RunManager.run_seed)
		field.max_length = 10
		field.placeholder_text = "Seed 0 bis 4294967295"
		list.add_child(field)
		button("Mit diesem Seed neu starten", func() -> void:
			if field.text.is_valid_int() and field.text.to_int() >= 0 and field.text.to_int() <= 4294967295:
				RunManager.pending_seed = field.text.to_int()
				RunManager.pending_porch = true
				get_tree().paused = false
				get_tree().reload_current_scene()
			else:
				field.clear())
		button("Balance einstellen    F2", func() -> void:
			hide()
			main.balance.open())
		button("Raum abschließen", room.skip)
		var quick := HBoxContainer.new()
		list.add_child(quick)
		for id: String in ["mini","boss","shop"]:
			var jump := Button.new()
			jump.text = {"mini":"Zwischenboss","boss":"Boss","shop":"Shop"}[id]
			jump.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			quick.add_child(jump)
			jump.pressed.connect(jump_to.bind(main,room,id))
		for depth: int in range(1,MapGenerator.AREAS.size()):
			var descend := Button.new()
			descend.text = MapGenerator.AREAS[depth].name
			descend.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			quick.add_child(descend)
			descend.pressed.connect(go_down.bind(main,room,depth))
		# Jede Begegnung direkt ansehen, egal ob sie auf dieser Karte liegt.
		var talks := OptionButton.new()
		talks.add_item("Begegnung")
		for entry: Dictionary in Encounters.LIST:
			talks.add_item(entry.title)
		talks.item_selected.connect(func(index: int) -> void:
			talks.selected = 0
			if index > 0:
				open_talk(main,room,index-1))
		var money := Button.new()
		money.text = "+100 Gold"
		quick.add_child(money)
		money.pressed.connect(func() -> void: RunManager.gold += 100)
		button("+100 Erinnerungen für diesen Lauf", func() -> void:
			RunManager.base_memories += 100
			title.text = "   Erinnerungen im Lauf   +%d" % RunManager.payout())
		button("Nacht beenden und abrechnen", main.end_duel)
		var picks := HBoxContainer.new()
		list.add_child(picks)
		picks.add_child(talks)
		var items := OptionButton.new()
		items.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		items.clip_text = true
		picks.add_child(items)
		for item: BuildItem in room.build.catalog:
			items.add_item(item.title+"   /   "+item.slot)
		button("Auswahl geben",func() -> void:
			var item: BuildItem = room.build.catalog[items.selected]
			if room.build.eligible(item):
				main.builds.debug_choice = true
				main.builds.choose(room.build.make_entry(item))
			else:
				title.text = "Fehlt oder bereits aktiv: " + item.patron)
		button("Anrufung aufladen",func() -> void: room.build.charge = 100)
	var hero: Hunter = room.hero
	toggle("Unverwundbar", hero.health, &"invincible")
	toggle("Unendlich Dash", hero.dash, &"infinite")
	toggle("Unendlich Silberkette", hero, &"infinite_cast")
	toggle("Hitstop", main, &"hitstop_enabled")
	toggle("Kamerawackeln", main, &"shake_enabled")
	button("Vollständig heilen", func() -> void: hero.health.current = hero.health.maximum)
	button("Gegner mit 50 Rüstung ausstatten", func() -> void:
		if is_instance_valid(room.foe):
			room.foe.health.setup(45,50,true))
	if not room is OldTown:
		button("Wandaufprall vorbereiten · RMT", func() -> void:
			if is_instance_valid(room.foe):
				hero.position = Vector2(1040,365)
				hero.push = Vector2.ZERO
				room.foe.position = Vector2(1150,365)
				room.foe.health.setup(100)
				room.foe.push = Vector2.ZERO
				room.foe.stagger(2.0))
	button("Gegner besiegen", func() -> void:
		if is_instance_valid(room.foe):
			room.foe.receive(9999,Vector2.ZERO))
	button("Weiter    F1", func() -> void:
		hide()
		main.sync_pause())

# Die Treppen hinab bis in dieses Gebiet, ohne die Bosse zu schlagen.
func go_down(main: Node, room: OldTown, depth := 1) -> void:
	if RunManager.area() >= depth:
		return
	while RunManager.area() < depth:
		descend()
	room.enter()
	hide()
	main.sync_pause()

func descend() -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "boss":
				RunManager.current = node
	RunManager.cleared = true
	RunManager.waiting = false
	RunManager.advance(RunManager.below())

func jump_to(main: Node, room: OldTown, kind: String) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == kind:
				RunManager.current = node
				node.visited = true
				RunManager.cleared = false
				room.enter()
				hide()
				main.sync_pause()
				return

func open_talk(main: Node, room: OldTown, event_id: int) -> void:
	for row: Array in RunManager.rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "event":
				node.event_id = event_id
				node.visited = true
				RunManager.current = node
				RunManager.cleared = false
				room.enter()
				hide()
				main.sync_pause()
				return

func toggle(title: String, obj: Object, key: StringName) -> void:
	var box := CheckButton.new()
	box.text = title
	box.button_pressed = obj.get(key)
	box.toggled.connect(func(active: bool) -> void: obj.set(key,active))
	list.add_child(box)

func button(title: String, action: Callable) -> void:
	var item := Button.new()
	item.text = title
	item.pressed.connect(action)
	list.add_child(item)