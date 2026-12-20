extends Node2D

const GOLD := Color("e8c689")
const MINT := Color("77e1cc")
const STATIONS := ["Talente","Waffen","Glockenschläge","Nacht beginnen"]
@onready var markers: Array[Marker2D] = [$Clock,$Rack,$Bells,$Gate]
@onready var hero: Hunter = $Hunter
var buttons: Array[Button] = []
var panel := PanelContainer.new()
var list := VBoxContainer.new()
var nearest := 3
var screen := -1
var reset_pending := false

func _ready() -> void:
	if not GameState.loaded:
		GameState.load_profile()
	RunManager.leave()
	hero.set_physics_process(false)
	GameState.apply_to(hero)
	DialogueHook.request(&"tower_arrival")
	for i: int in markers.size():
		var button := Button.new()
		button.position = markers[i].position - Vector2(122,0)
		button.size = Vector2(244,46)
		button.focus_mode = Control.FOCUS_NONE
		button.add_theme_font_size_override("font_size",18)
		button.pressed.connect(open.bind(i))
		$Interface.add_child(button)
		buttons.append(button)
	panel.position = Vector2(250,55)
	panel.custom_minimum_size = Vector2(780,610)
	$Interface.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_"+side,24)
	panel.add_child(margin)
	margin.add_child(list)
	list.add_theme_constant_override("separation",8)
	panel.hide()
	refresh()

func refresh() -> void:
	for i: int in buttons.size():
		buttons[i].disabled = panel.visible
		buttons[i].text = ("E / A   ·   " if i == nearest else "") + STATIONS[i]
		buttons[i].modulate = MINT if i == nearest else Color.WHITE
	queue_redraw()

func _physics_process(dt: float) -> void:
	if panel.visible or screen == 3 or not is_inside_tree():
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	if movement.length() > 0:
		hero.facing = movement.normalized()
		hero.position = (hero.position+movement*295*dt).clamp(Vector2(155,225),Vector2(1125,588))
	var next := -1
	var closest := 155.0
	for i: int in markers.size():
		var distance := hero.position.distance_to(markers[i].position)
		if distance < closest:
			closest = distance
			next = i
	if next != nearest:
		nearest = next
		refresh()
	if nearest >= 0 and Input.is_action_just_pressed("interact"):
		open(nearest)

func _input(event: InputEvent) -> void:
	if panel.visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()

func close() -> void:
	screen = -1
	panel.hide()
	reset_pending = false
	refresh()

func line(value: String, size := 18) -> void:
	var label := Label.new()
	label.text = value
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.add_theme_font_size_override("font_size",size)
	label.add_theme_color_override("font_color",GOLD)
	list.add_child(label)

func action(value: String, handler: Callable, disabled := false) -> Button:
	var button := Button.new()
	button.text = value
	button.disabled = disabled
	button.custom_minimum_size.y = 42
	button.pressed.connect(handler)
	list.add_child(button)
	return button

func open(index: int, focus := 0) -> void:
	screen = index
	if index == 3:
		get_tree().change_scene_to_file.call_deferred("res://scenes/main/old_town.tscn")
		return
	for node: Node in list.get_children():
		list.remove_child(node)
		node.queue_free()
	panel.show()
	line(STATIONS[index].to_upper()+"     /     %d Erinnerungen" % GameState.memories,24)
	match index:
		0:
			line("Echos der Vergangenheit   ·   Wirkung je Stufe")
			for key: String in GameState.talents:
				var entry := GameState.talents[key]
				var rank := GameState.level(key)
				var price := GameState.price(key)
				var cost := "Maximum" if rank == entry.limit else "%d Erinnerungen" % price
				action("%s  %d/%d   ·   %s   ·   %s" % [entry.title,rank,entry.limit,entry.detail,cost],purchase.bind(key),rank == entry.limit or price > GameState.memories)
			var refund := GameState.refund_value()
			action(("Bestätigen" if reset_pending else "Alle Talente zurücksetzen")+"   ·   +%d Erinnerungen" % refund,reset_talents,refund == 0)
		1:
			line("Die Auswahl gilt ab der nächsten Nacht.")
			for id: String in ["sabre","spear"]:
				var title := "Jägersäbel   ·   Breite Hiebe und Rundumschlag" if id == "sabre" else "Silberlanze   ·   Lange Stiche und Rückwurf"
				action(("Aktiv   /   " if GameState.weapon == id else "")+title,select.bind(id))
		2:
			line("Bonus auf Erinnerungen   +%d %%" % (GameState.points()*10) if GameState.wins > 0 else "Nach dem ersten Sieg am Domtor verfügbar")
			for key: String in GameState.modifiers:
				var option := GameState.modifiers[key]
				var mark := "AN" if key in GameState.bells else "aus"
				action("%s    %s   ·   %s   (+%d)" % [mark,option.title,option.detail,option.points],ring.bind(key),not GameState.can_ring(key))
	if SaveManager.warning:
		line(SaveManager.warning,15)
	action("Zurück   ·   Esc / B",close)
	var available: Array[Button] = []
	for child: Node in list.get_children():
		if child is Button and not child.disabled:
			available.append(child)
	available[clampi(focus,0,available.size()-1)].grab_focus()
	refresh()

func purchase(key: String) -> void:
	GameState.buy(key)
	reset_pending = false
	GameState.apply_to(hero)
	open(0)

func reset_talents() -> void:
	if reset_pending:
		GameState.refund()
		GameState.apply_to(hero)
	reset_pending = not reset_pending
	open(0)
	if reset_pending:
		list.get_child(2+GameState.talents.size()).grab_focus()

func select(id: String) -> void:
	GameState.select_weapon(id)
	GameState.apply_to(hero)
	open(1,int(id == "spear"))

func ring(key: String) -> void:
	GameState.toggle(key)
	open(2)
	list.get_child(2+GameState.modifiers.keys().find(key)).grab_focus()

func caption(at: Vector2, value: String, size: int, tint: Color) -> void:
	draw_string(ThemeDB.fallback_font,at,value,HORIZONTAL_ALIGNMENT_LEFT,-1,size,tint)

func _draw() -> void:
	draw_rect(Rect2(0,0,1280,720),Color("0d1220"))
	draw_rect(Rect2(86,104,1108,508),Color("1b2132"))
	for x: int in range(110,1190,54):
		draw_line(Vector2(x,105),Vector2(x,612),Color("25293a"),1)
	for radius: int in [173,185,305]:
		draw_arc(Vector2(640,370),radius,0,TAU,96,Color("524639"),2,true)
	for x: int in [124,1156]:
		draw_line(Vector2(x,115),Vector2(x,605),Color("786047"),5)
		for y: int in [165,535]:
			draw_circle(Vector2(x,y),38,Color("ffb05016"))
			draw_circle(Vector2(x,y),9,GOLD)
	var center := Vector2(640,164)
	draw_circle(center,71,Color("101423"))
	draw_circle(center,71,GOLD,false,3,true)
	for i: int in 12:
		var ray := Vector2.from_angle(i*TAU/12)
		draw_line(center+ray*53,center+ray*63,GOLD,3)
	draw_line(center,center+Vector2(0,-48),MINT,4)
	draw_line(center,center+Vector2(30,-17),GOLD,5)
	for x: int in [990,1030]:
		draw_line(Vector2(x,110),Vector2(x,336),GOLD,3)
		draw_circle(Vector2(x,340),10,GOLD)
	draw_line(Vector2(228,361),Vector2(308,260),GOLD,6)
	draw_line(Vector2(228,280),Vector2(308,361),MINT,5)
	caption(Vector2(86,54),"DER STILLE GLOCKENTURM",26,GOLD)
	caption(Vector2(804,54),"%d Erinnerungen   ·   %d Siege   ·   %d Nächte" % [GameState.memories,GameState.wins,GameState.runs],19,MINT)
	caption(Vector2(90,650),"%s    /    %d LP    /    %d Dash    /    %d Atemzüge    /    %d Glockenschläge" % [hero.attack.weapon.title,hero.health.maximum,hero.dash.maximum,hero.health.lives,GameState.points()],18,GOLD)
	caption(Vector2(90,692),SaveManager.warning if SaveManager.warning else "WASD oder Stick   ·   E / A zum Benutzen   ·   Stationen auch direkt anklickbar",17,MINT)