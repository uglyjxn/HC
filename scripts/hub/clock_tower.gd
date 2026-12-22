extends Node2D

const GOLD := Color("e8c689")
const MINT := Color("77e1cc")
const WEAPON_LINES := {
	"sabre":"Jägersäbel   ·   Breite Hiebe und Rundumschlag",
	"spear":"Silberlanze   ·   Lange Stiche und Rückwurf",
	"gun":"Bockbüchse   ·   Zwei Läufe Silberschrot, gezielte Vollkugel",
	"door":"Domtür   ·   Schwere Stöße, gefangener Schaden kommt zurück"
}
const STATIONS := ["Talente","Waffen","Glockenschläge","Nacht beginnen"]
@onready var markers: Array[Marker2D] = [$Clock,$Rack,$Bells,$Gate]
@onready var hero: Hunter = $World/Hunter
const Art:=preload("res://scripts/hub/reliquary.gd")
const Brass:=preload("res://district/brass.gd")
var icon:=Art.new()
var buttons: Array[Button] = []
var panel := PanelContainer.new()
var list := VBoxContainer.new()
var nearest := 3
var screen := -1
var reset_pending := false
var view := WorldView.new()
# Grenzen des Laternenhofs inklusive Wandhöhe, für die Kamera.
var world_bounds := Rect2(-1160,-1163,2320,2132)
var overlay := Control.new()
var backdrop := Control.new()
var pause_menu := PauseMenu.new()

func _ready() -> void:
	if not GameState.loaded:
		GameState.load_profile()
	RunManager.leave()
	$Clock.position=Vector2(0,40)
	$Rack.position=Vector2(-360,-300)
	$Bells.position=Vector2(0,-442)
	$Gate.position=Vector2(360,-300)
	$World/Gargoyle3.queue_free()
	$World/Lamp1.position.x=-535
	$World/Lamp2.position.x=535
	$Ground.modulate=Color("abbfea")
	$World/Fountain1.plinth=0
	$World/Fountain1.get_child(1).queue_redraw()
	view.lookahead=0
	for i in 3:
		var pool:=CourtGlow.new()
		pool.radius=270
		pool.tint=Color(.19,.88,.92,.35) if i==0 else Color(1,.52,.15,.37)
		pool.position=markers[i].position-Vector2(0,83)
		pool.z_index=-2
		add_child(pool)
	for i in [1,2,3]:
		var station:=Art.new()
		station.kind=i
		station.scale.y=1.0/WorldView.PROJECTION
		station.position=markers[i].position-Vector2(0,63)
		station.viewer=hero
		if i==2:station.scale*=.87
		var body:=StaticBody2D.new()
		body.position=station.position
		var col:=CollisionShape2D.new()
		col.shape=RectangleShape2D.new()
		col.shape.size=Vector2(128,49)
		body.add_child(col)
		add_child(body)
		$World.add_child(station)
	hero.set_physics_process(false)
	GameState.apply_to(hero)
	DialogueHook.request(&"tower_arrival")
	for i: int in markers.size():
		var button := Button.new()
		button.position = markers[i].position - Vector2(104,0)
		button.size = Vector2(208,39)
		style(button)
		button.focus_mode = Control.FOCUS_NONE
		button.add_theme_font_size_override("font_size",18)
		button.pressed.connect(open.bind(i))
		$Interface.add_child(button)
		buttons.append(button)
	panel.position = Vector2(48,50)
	panel.custom_minimum_size = Vector2(1184,620)
	var skin:=StyleBoxFlat.new()
	skin.bg_color=Color("090f1af9")
	skin.border_color=Color("bd935c")
	skin.set_border_width_all(2)
	panel.add_theme_stylebox_override("panel",skin)
	panel.draw.connect(paint_menu)
	icon.illustration=true
	icon.position=Vector2(189,300)
	icon.scale=Vector2.ONE*1.35
	panel.add_child(icon)
	$Interface.add_child(panel)
	var margin := MarginContainer.new()
	for side: String in ["left","right","top","bottom"]:
		margin.add_theme_constant_override("margin_"+side,359 if side=="left" else 32)
	panel.add_child(margin)
	margin.add_child(list)
	list.add_theme_constant_override("separation",8)
	panel.hide()
	add_child(view)
	view.lookahead = 0
	view.setup(hero, world_bounds)
	for node: Node in get_tree().get_nodes_in_group(&"court_occluder"):
		if is_ancestor_of(node):
			node.viewer = hero
	var sky := CanvasLayer.new()
	sky.layer = -1
	add_child(sky)
	backdrop.set_anchors_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_IGNORE
	backdrop.draw.connect(draw_backdrop)
	sky.add_child(backdrop)
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	overlay.draw.connect(draw_overlay)
	$Interface.add_child(overlay)
	$Interface.move_child(overlay,0)
	pause_menu.hub = true
	pause_menu.quit.connect(func() -> void: get_tree().change_scene_to_file.call_deferred("res://scenes/title/title.tscn"))
	add_child(pause_menu)
	UiStyle.label($Interface,"Esc  ·  Menü","menu",17,GOLD,Vector2(1166,684))
	place_buttons()
	refresh()

func place_buttons() -> void:
	for i: int in buttons.size():
		var pos:=view.to_screen(markers[i].position)-Vector2(104,0)
		var body:=Rect2(view.to_screen(hero.position)-Vector2(42,112),Vector2(84,123))
		if Rect2(pos,Vector2(208,39)).intersects(body):pos.y=body.position.y-47
		buttons[i].position=pos

func refresh() -> void:
	for i: int in buttons.size():
		buttons[i].visible = not panel.visible
		buttons[i].text = ("E / A   ·   " if i == nearest else "") + STATIONS[i]
		buttons[i].modulate = MINT if i == nearest else Color.WHITE
	overlay.queue_redraw()

func _physics_process(dt: float) -> void:
	if panel.visible or pause_menu.visible or screen == 3 or not is_inside_tree():
		return
	var movement := Input.get_vector("move_left","move_right","move_up","move_down")
	# Wände, Gitter und Requisiten begrenzen den Hof über ihre Kollisionen.
	hero.facing = hero.controls.aim(hero)
	hero.velocity = movement*295
	hero.move_and_slide()
	var next := -1
	var closest := 155.0
	for i: int in markers.size():
		var distance := hero.position.distance_to(markers[i].position)
		if distance < closest:
			closest = distance
			next = i
	view.step(dt)
	place_buttons()
	backdrop.queue_redraw()
	if next != nearest:
		nearest = next
		refresh()
	if nearest >= 0 and Input.is_action_just_pressed("interact"):
		open(nearest)

func _input(event: InputEvent) -> void:
	if pause_menu.visible:
		return
	if event.is_action_pressed("pause") and not panel.visible and screen != 3:
		pause_menu.open()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and not panel.visible:
		if event.keycode in [KEY_1,KEY_2,KEY_3,KEY_4]:
			open(event.keycode-KEY_1)
			get_viewport().set_input_as_handled()
			return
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
	style(button)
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
	icon.kind=index
	icon.picture=GameState.weapon_data().picture if index==1 else null
	panel.queue_redraw()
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
			for id: String in GameState.WEAPONS:
				action(("Aktiv   /   " if GameState.weapon == id else "")+String(WEAPON_LINES[id]),select.bind(id))
		2:
			line("Bonus auf Erinnerungen   +%d %%" % (GameState.points()*10) if GameState.wins > 0 else "Verfügbar, sobald du eine ganze Nacht gewinnst")
			for key: String in GameState.modifiers:
				var option := GameState.modifiers[key]
				var mark := "AN" if key in GameState.bells else "aus"
				action("%s    %s   ·   %s   (+%d)" % [mark,option.title,option.detail,option.points],ring.bind(key),not GameState.can_ring(key))
	if SaveManager.warning:
		line(SaveManager.warning,15)
	action("Zurück   ·   Esc / B",close)
	margin_top(index)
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
	open(1,GameState.WEAPONS.keys().find(id))

func ring(key: String) -> void:
	GameState.toggle(key)
	open(2)
	list.get_child(2+GameState.modifiers.keys().find(key)).grab_focus()

func caption(at: Vector2, value: String, size: int, tint: Color) -> void:
	overlay.draw_string(ThemeDB.fallback_font,at,value,HORIZONTAL_ALIGNMENT_LEFT,-1,size,tint)

# Hintergrund hinter dem Hof: Dächer der Domstadt mit leichter Parallaxe.
func draw_backdrop() -> void:
	var cam := WorldView.project(view.focus)
	backdrop.draw_rect(Rect2(0,0,1280,720),Color("0c0b18"))
	for j: int in 40:
		var x := fposmod(j*44 - cam.x*0.25, 1760.0) - 240
		var y := 145 + sin(j*8)*102 - cam.y*0.24 - 150
		var roof := PackedVector2Array([Vector2(x-31,720),Vector2(x-31,y),Vector2(x,y-58-(j%4)*19),Vector2(x+31,y),Vector2(x+31,720)])
		backdrop.draw_colored_polygon(roof, Color("17192a") if j % 3 == 0 else Color("131423"))
		for k: int in 4:
			backdrop.draw_rect(Rect2(x-14+9*k,y+16,3,13),Color("efaa4b66"))

func margin_top(i:int)->void:
	var m:=list.get_parent() as MarginContainer
	m.add_theme_constant_override("margin_top",180 if i==1 else 43)
	panel.reset_size()

func style(btn:Button)->void:
	btn.add_theme_font_size_override("font_size",16)
	btn.add_theme_color_override("font_color",Color("f1debb"))
	btn.add_theme_color_override("font_disabled_color",Color("93919c"))
	for key in ["normal","focus","pressed","hover","disabled"]:
		var box:=StyleBoxFlat.new()
		var lit:bool=key in ["focus","pressed","hover"]
		box.bg_color=Color("4e3527") if lit else Color("101928f5")
		box.border_color=Color("ffcc75") if lit else Color("484455" if key=="disabled" else "886644")
		box.set_border_width_all(1)
		box.border_width_left=5 if lit else 2
		box.set_corner_radius_all(4)
		btn.add_theme_stylebox_override(key,box)

func paint_menu()->void:
	Brass.frame(panel,Rect2(Vector2.ZERO,panel.size),2.3)
	var p:=Vector2(189,300)
	for r in [139,148,155]:
		panel.draw_arc(p,r,0,TAU,104,Color("947247"),1.4,true)
	for j in 60:
		var v:=Vector2.from_angle(j*TAU/60)
		panel.draw_line(p+v*141,p+v*(153 if j%5==0 else 145),GOLD,1.3,true)
		if j%5==0:Brass.point(panel,p+v*156,3,MINT)
	if screen in [0,1,2]:
		var tag:String=["DAS UHRWERK","DIE RÜSTKAMMER","DAS GELÄUT"][screen]
		panel.draw_string(ThemeDB.fallback_font,Vector2(37,103),tag,HORIZONTAL_ALIGNMENT_CENTER,304,18,GOLD)
		var lower:String=["%d Erinnerungen gebunden"%GameState.refund_value(),GameState.weapon_data().title,"%d Glockenschläge"%GameState.points()][screen]
		panel.draw_string(ThemeDB.fallback_font,Vector2(35,516),lower,HORIZONTAL_ALIGNMENT_CENTER,308,17,MINT)

func draw_overlay()->void:
	if panel.visible:
		overlay.draw_rect(Rect2(0,0,1280,720),Color("040916aa"))
		return
	for rect in [Rect2(23,18,383,59),Rect2(861,18,396,59),Rect2(135,632,1010,73)]:
		overlay.draw_rect(rect,Color("09101cef"))
		overlay.draw_rect(rect,Color("997041"),false,1)
		Brass.frame(overlay,rect,1.1)
	caption(Vector2(51,55),"DER STILLE GLOCKENTURM",23,GOLD)
	caption(Vector2(893,54),"%d Erinnerungen   ·   Siege %d   ·   Nächte %d"%[GameState.memories,GameState.wins,GameState.runs],16,MINT)
	overlay.draw_string(ThemeDB.fallback_font,Vector2(150,662),"%s     /     %d LP     /     %d Dash     /     %d Extraleben     /     %d Glockenschläge"%[hero.attack.weapon.title,hero.health.maximum,hero.dash.maximum,hero.health.lives,GameState.points()],HORIZONTAL_ALIGNMENT_CENTER,980,17,GOLD)
	overlay.draw_string(ThemeDB.fallback_font,Vector2(150,689),SaveManager.warning if SaveManager.warning else "WASD   Bewegen      E   Benutzen      1   Talente      2   Waffen      3   Glockenschläge      4   Nacht beginnen",HORIZONTAL_ALIGNMENT_CENTER,980,15,MINT)
