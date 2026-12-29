extends Node2D

const GOLD := Color("e8c689")
const MINT := Color("77e1cc")
# Alle Stationen: Aufschrift und Standplatz davor. Zu sehen ist nur, was das Auftragsbuch schon gebracht hat.
const STATIONS: Dictionary[String,Array] = {
	"clock": ["Talente",Vector2(0,40)],
	"rack": ["Waffen",Vector2(-360,-300)],
	"bells": ["Glockenschläge",Vector2(0,-442)],
	"well": ["Münze werfen",Vector2(-350,235)],
	"coach": ["Kutsche",Vector2(590,150)],
	"book": ["Auftragsbuch",Vector2(262,330)],
	"gate": ["Nacht beginnen",Vector2(360,-300)],
}
# Bildmitte beim Enthüllen, wenn sie nicht am Standplatz liegt.
const HEARTS: Dictionary[String,Vector2] = {
	"rack": Vector2(-360,-400), "bells": Vector2(0,-540), "well": Vector2(-523,60), "coach": Vector2(714,20), "book": Vector2(357,330), "dummy": DUMMY
}
# Hier steht das Übungsskelett, mit freiem Platz ringsum.
const DUMMY := Vector2(-110,370)
# Etwas flotter als in der Nacht.
const PACE := 295.0
# Solange eine dieser Tasten nach einem Menü noch gedrückt ist, löst sie nichts aus.
const MOVES: Array[StringName] = [&"attack",&"special",&"dash",&"cast"]
@onready var hero: Hunter = $World/Hunter
const Art:=preload("res://scripts/hub/reliquary.gd")
var buttons: Dictionary[String,Button] = {}
var built: Dictionary[String,Node2D] = {}
# Menüs der Stationen, panel ist das zuletzt geöffnete.
var hall := UnlockMenu.new()
var menus: Dictionary[String,UnlockMenu] = {"clock":hall,"rack":hall,"bells":hall,"well":WellMenu.new(),"coach":CoachMenu.new(),"book":OrderBook.new()}
var panel := hall
var nearest := "gate"
var leaving := false
# Ein neues Stück wird gerade gezeigt. Solange steht Elias still.
var showing := false
var focus := Node2D.new()
var flare := Node2D.new()
var glare := 0.0
var news := Banner.new()
var view := WorldView.new()
# Nach einem Menü oder einem Klick auf ein Schild wartet Elias, bis alle Tasten los sind.
var waiting := false
var numbers := DamageNumbers.new()
var kick := Vector2.ZERO
var shake := 0.0
var shake_scale := 1.0
var hitstop := true
var overlay := Control.new()
var backdrop := Control.new()
var pause_menu := PauseMenu.new()
var balance := BalanceMenu.new()

func _ready() -> void:
	if not GameState.loaded:
		GameState.load_profile()
	Ledger.catch_up()
	RunManager.leave()
	# Der Hof ist ein gemalter Raum, sein Tor steht immer offen.
	$World/Court.viewer = hero
	view.lookahead=0
	add_child(focus)
	flare.z_index = 7
	flare.material = CourtGlow.shared_material()
	flare.draw.connect(draw_flare)
	add_child(flare)
	add_child(news)
	for id: String in STATIONS:
		if stands(id):
			place(id,1.0)
	if stands("dummy"):
		place("dummy",1.0)
	hero.set_physics_process(false)
	hero.stats.speed = PACE
	GameState.apply_to(hero)
	EventBus.hit.connect(land)
	EventBus.impact.connect(numbers.hit)
	read_settings()
	DialogueHook.request(&"tower_arrival")
	for id: String in STATIONS:
		var button := Button.new()
		button.size = Vector2(208,39)
		button.theme = UiStyle.theme()
		button.draw.connect(func() -> void: UiStyle.prompt(button,STATIONS[id][0],button.size*0.5,17,MINT,button.is_hovered()))
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(open.bind(id))
		$Interface.add_child(button)
		buttons[id] = button
	for id: String in menus:
		if menus[id].get_parent():
			continue
		menus[id].changed.connect(func() -> void: GameState.apply_to(hero))
		menus[id].closed.connect(func() -> void:
			waiting = true
			refresh())
		$Interface.add_child(menus[id])
	(menus.book as OrderBook).bought.connect(func(_id: String) -> void: present())
	(menus.coach as CoachMenu).departed.connect(depart)
	add_child(view)
	view.lookahead = 0
	view.setup(hero, $World/Court.camera_bounds())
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
	pause_menu.changed.connect(func() -> void:
		read_settings()
		waiting = true
		refresh()
		if not pause_menu.visible:
			present())
	add_child(pause_menu)
	balance.setup()
	balance.changed.connect(func() -> void:
		if not balance.visible:
			GameState.apply_to(hero)
		waiting = true
		refresh())
	add_child(balance)
	UiStyle.label(overlay,"Esc  ·  Menü","menu",17,GOLD,Vector2(1166,684))
	place_buttons()
	refresh()
	present()

# Steht die Station im Hof? Was noch gezeigt werden soll, zählt erst danach.
func stands(id: String) -> bool:
	if id == "gate":
		return true
	return GameState.pieces.any(func(piece: String) -> bool: return Ledger.place(piece) == id and piece not in GameState.fresh)

# Alle Stationen, die Elias gerade benutzen kann.
func stations() -> Array[String]:
	var list: Array[String] = []
	list.assign(STATIONS.keys().filter(func(id: String) -> bool: return id == "gate" or built.has(id)))
	return list

# Stellt eine Station in den Hof. amount blendet sie ein.
func place(id: String, amount: float) -> void:
	if id == "gate":
		return
	if id in $World/Court.stages:
		built[id] = $World/Court
		$World/Court.show_stage(id,amount)
		return
	if id == "dummy":
		if not built.has(id):
			var dummy := preload("res://scenes/hub/training_dummy.tscn").instantiate() as TrainingDummy
			dummy.position = DUMMY
			$World.add_child(dummy)
			built[id] = dummy
			if amount == 1.0:
				dummy.settled()
		built[id].modulate.a = amount
		return
	if not built.has(id):
		var station := Art.new()
		station.kind = 1 if id == "rack" else 2
		station.scale.y = 1.0/WorldView.PROJECTION
		station.position = STATIONS[id][1]-Vector2(0,63)
		station.viewer = hero
		var body := StaticBody2D.new()
		body.position = station.position
		var col := CollisionShape2D.new()
		col.shape = RectangleShape2D.new()
		col.shape.size = Vector2(128,49)
		body.add_child(col)
		add_child(body)
		$World.add_child(station)
		built[id] = station
	built[id].self_modulate.a = amount

# Zeigt nacheinander alles, was seit dem letzten Mal dazugekommen ist: Kamera hin, Licht, Glockenschlag.
func present() -> void:
	if showing or GameState.fresh.is_empty():
		return
	showing = true
	refresh()
	while not GameState.fresh.is_empty():
		var piece := GameState.fresh[0]
		var id := Ledger.place(piece)
		focus.position = HEARTS[id] if HEARTS.has(id) else STATIONS[id][1]
		view.target = focus
		await pause(0.75)
		Sound.play("bell_low")
		flare.position = focus.position
		var tween := create_tween().set_parallel()
		tween.tween_method(func(value: float) -> void:
			glare = value
			flare.queue_redraw(),0.0,1.0,1.7)
		if not built.has(id):
			tween.tween_method(func(value: float) -> void: place(id,value),0.0,1.0,0.6).set_delay(0.25)
		news.announce(Ledger.PIECES[piece].title,Ledger.PIECES[piece].use,"",1.6)
		await pause(2.2)
		GameState.fresh.erase(piece)
	GameState.persist()
	view.target = hero
	showing = false
	refresh()

func pause(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout

# Lichtsäule und Ring um das neue Stück.
func draw_flare() -> void:
	if glare <= 0.0 or glare >= 1.0:
		return
	var rise := smoothstep(0.0,0.18,glare)*(1.0-smoothstep(0.35,1.0,glare))
	for i: int in 12:
		var wide := 150.0*(1.0-i/12.0)
		# Unten rund, wie ein Lichtkegel auf dem Pflaster.
		var cone := PackedVector2Array([Vector2(-wide*0.55,-1100),Vector2(wide*0.55,-1100)])
		for k: int in 17:
			cone.append(Vector2.from_angle(PI*k/16)*wide)
		flare.draw_colored_polygon(cone,Color(1.0,0.84,0.52,0.055*rise))
	for i: int in 3:
		var reach := 330.0*ease(clampf(glare*1.25-i*0.1,0,1),0.4)
		flare.draw_arc(Vector2.ZERO,reach,0,TAU,72,Color(1.0,0.86,0.58,0.6*(1.0-glare)),7.0-i*2,true)
	for i: int in 26:
		var way := Vector2.from_angle(i*2.4)*(70+(i*37)%130)
		var up := (90+(i*53)%240)*glare
		flare.draw_circle(way-Vector2(0,up*1.5),3.2,Color(1,0.9,0.6,rise))

func place_buttons() -> void:
	for i: String in buttons:
		var pos:=view.to_screen(STATIONS[i][1])-Vector2(104,0)
		var body:=Rect2(view.to_screen(hero.position)-Vector2(42,112)*WorldView.ZOOM,Vector2(84,123)*WorldView.ZOOM)
		if Rect2(pos,Vector2(208,39)).intersects(body):pos.y=body.position.y-47
		buttons[i].position=pos

func refresh() -> void:
	for id: String in buttons:
		# Schild nur an der Station in Reichweite, die Zifferntasten gehen immer.
		buttons[id].visible = not panel.visible and not balance.visible and not showing and id == nearest
	overlay.visible = not panel.visible
	overlay.queue_redraw()

# Zahlen, Kamera und Schilder laufen mit dem Bild, nicht mit der Physik.
func _process(dt: float) -> void:
	HitFeel.real = HitFeel.fixed if HitFeel.fixed > 0 else minf(0.1,dt)
	numbers.step(dt)
	kick *= exp(-15.0*dt)
	shake = maxf(0,shake-45*dt)
	overlay.queue_redraw()
	if panel.visible or pause_menu.visible or balance.visible or leaving:
		return
	view.shake = kick+(Vector2.from_angle(RNG.cosmetic.randf()*TAU)*shake if shake > 0 else Vector2.ZERO)
	view.step(dt)
	backdrop.queue_redraw()
	if not showing:
		place_buttons()

func read_settings() -> void:
	hitstop = SettingsMenu.value("hitstop")
	shake_scale = float(SettingsMenu.value("shake"))

# Treffer am Übungsskelett: kurz anhalten und die Kamera anstoßen. Zeitlupe gibt es im Hof nicht.
func land(target: Fighter, impulse: Vector2, grade: int) -> void:
	# Flammen drücken kaum, sie halten nichts an (wie in main.gd).
	if impulse != Vector2.ZERO and impulse.length() < 40:
		return
	if hitstop:
		target.hold = maxf(target.hold,HitFeel.STOP[grade])
		if hero.struck_at < 0.12:
			hero.freeze(HitFeel.STOP[grade]*0.7)
	shake = maxf(shake,HitFeel.SHAKE[grade]*shake_scale)
	kick = (kick+HitFeel.screen(impulse)*HitFeel.KICK[grade]*shake_scale).limit_length(16.0*shake_scale)

# Elias steht still, solange ein Menü offen ist oder ein Klick einem Schild gilt.
func steer() -> void:
	if waiting:
		waiting = MOVES.any(func(move: StringName) -> bool: return Input.is_action_pressed(move) or Input.is_action_just_pressed(move))
	elif Input.is_action_just_pressed("attack") and buttons.values().any(func(button: Button) -> bool: return button.visible and button.is_hovered()):
		waiting = true
	var free := not (panel.visible or pause_menu.visible or balance.visible or leaving or showing or waiting)
	if hero.is_physics_processing() and not free:
		halt()
	hero.set_physics_process(free)

# Bricht jeden Angriff und jeden Schwung ab.
func halt() -> void:
	hero.attack.refresh()
	hero.dash.remaining = 0
	hero.reeling = 0
	hero.push = Vector2.ZERO
	hero.drive = Vector2.ZERO
	hero.velocity = Vector2.ZERO

func _physics_process(_dt: float) -> void:
	if not is_inside_tree():
		return
	steer()
	if panel.visible or pause_menu.visible or balance.visible or leaving or showing:
		return
	var next := ""
	var closest := 155.0
	for id: String in stations():
		var distance := hero.position.distance_to(STATIONS[id][1])
		if distance < closest:
			closest = distance
			next = id
	if next != nearest:
		nearest = next
		refresh()
	if nearest and Input.is_action_just_pressed("interact"):
		open(nearest)

func _input(event: InputEvent) -> void:
	if pause_menu.visible or balance.visible or showing:
		return
	if OS.is_debug_build() and event is InputEventKey and event.pressed and not event.echo and event.physical_keycode == KEY_F2 and not panel.visible and not leaving:
		balance.open()
		get_viewport().set_input_as_handled()
		return
	if event.is_action_pressed("pause") and not panel.visible and not leaving:
		pause_menu.open()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventKey and event.pressed and not event.echo and not panel.visible:
		var list := stations()
		if event.keycode >= KEY_1 and event.keycode < KEY_1+list.size():
			open(list[event.keycode-KEY_1])
			get_viewport().set_input_as_handled()
			return
	if panel.visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()

func close() -> void:
	panel.close()

func open(id: String) -> void:
	if id not in stations() or leaving or showing:
		return
	if id == "gate":
		depart()
		return
	panel = menus[id]
	panel.open(["clock","rack","bells"].find(id))
	refresh()

# Hinaus in die Nacht, zu Fuß in die Altstadt oder mit der Kutsche tiefer.
func depart(area := 0) -> void:
	leaving = true
	RunManager.pending_area = area
	RunManager.pending_porch = true
	get_tree().change_scene_to_file.call_deferred("res://scenes/main/old_town.tscn")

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

func draw_overlay()->void:
	numbers.paint(overlay,view)
	for i: int in 24:
		overlay.draw_rect(Rect2(0,720-i*2,1280,2),Color(.02,.03,.06,.6*(1.0-i/24.0)))
	if GameState.patron:
		hint(60,"Münze für %s" % GameState.patron,15,UiStyle.Seal.tone(GameState.patron),HORIZONTAL_ALIGNMENT_RIGHT)
	hint(36,"%d Erinnerungen"%GameState.memories,16,MINT,HORIZONTAL_ALIGNMENT_RIGHT)
	hint(704,SaveManager.warning if SaveManager.warning else "WASD   Bewegen      Maus   Kämpfen      E   Benutzen"+("      1 bis %d   Stationen" % stations().size() if stations().size() > 1 else ""),14,GOLD,HORIZONTAL_ALIGNMENT_CENTER)

func hint(y: float, value: String, size: int, tint: Color, align: HorizontalAlignment) -> void:
	overlay.draw_string_outline(UiStyle.font("menu_fett"),Vector2(28,y),value,align,1224,size,5,Color(0,0,0,.8))
	overlay.draw_string(UiStyle.font("menu_fett"),Vector2(28,y),value,align,1224,size,tint)
