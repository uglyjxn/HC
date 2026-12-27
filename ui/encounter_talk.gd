class_name EncounterTalk
extends Control

# Gespräch einer Begegnung: links das Gegenüber, rechts Elias, unten der Text.
# Texte und Wirkungen stehen in scripts/story/encounters.gd.
signal finished(result: Dictionary)

enum Mode { LINES, CHOICES, DONE }
const LETTERS := 62.0
const BOX := Rect2(28,510,1224,172)
const FACE := Vector2(492,510)
const LEFT := Vector2(28,34)
const RIGHT := Vector2(760,34)
# Wer zuhört, tritt als dunkle Gestalt zurück.
const DIM := Color(0.24,0.25,0.34)
const HERO_TINT := Color("7fd8cc")

var town: OldTown
var entry: Dictionary
var mode := Mode.DONE
var lines: Array = []
var pending: Dictionary = {}
var asked: Array[Dictionary] = []
var offered: Array[Dictionary] = []
var letters := 0.0
var time := 0.0
var speaker := ""
var backdrop := Backdrop.new(0.75)
var shine := Color.TRANSPARENT
var spot := Vector2.ZERO
var guest := TextureRect.new()
var hero := TextureRect.new()
var board := Control.new()
var caption: Label
var body: Label
var options := Control.new()

func _init() -> void:
	size = Vector2(1280,720)
	mouse_filter = MOUSE_FILTER_IGNORE
	theme = UiStyle.theme()
	texture_filter = TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	add_child(backdrop)
	for face: TextureRect in [guest,hero]:
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		face.size = FACE
		face.mouse_filter = MOUSE_FILTER_IGNORE
		add_child(face)
	guest.position = LEFT
	hero.position = RIGHT
	# Elias schaut zu seinem Gegenüber.
	hero.flip_h = true
	hero.texture = Encounters.portrait("elias")
	board.mouse_filter = MOUSE_FILTER_IGNORE
	board.draw.connect(paint)
	add_child(board)
	caption = UiStyle.label(self,"","titel",25,UiStyle.GOLD,BOX.position+Vector2(34,-22),500,HORIZONTAL_ALIGNMENT_CENTER,1)
	caption.autowrap_mode = TextServer.AUTOWRAP_OFF
	body = UiStyle.label(self,"","text",25,UiStyle.TEXT,BOX.position+Vector2(48,32),BOX.size.x-96)
	body.visible_characters_behavior = TextServer.VC_CHARS_AFTER_SHAPING
	options.mouse_filter = MOUSE_FILTER_IGNORE
	add_child(options)
	hide()

func open(room: OldTown) -> void:
	town = room
	entry = Encounters.at(RunManager.current.event_id)
	guest.texture = Encounters.portrait(entry.portrait)
	pending = {}
	asked = []
	show()
	play(Encounters.greet(entry))

# Reiner Wortwechsel: Nach der letzten Zeile ist Schluss, es gibt keine Wahl.
func parley(room: OldTown, who: Dictionary, text: Array) -> void:
	town = room
	entry = who
	guest.texture = Encounters.portrait(entry.portrait)
	pending = {"parley": true}
	asked = []
	show()
	play(text)

func play(text: Array) -> void:
	lines = text.duplicate()
	mode = Mode.LINES
	UiStyle.clear(options)
	next()

func next() -> void:
	if lines.is_empty():
		after_lines()
		return
	var line: Array = lines.pop_front()
	speaker = line[0]
	var own := speaker == Encounters.HERO
	caption.text = "Elias Dorn" if own else entry.speakers[speaker]
	caption.add_theme_color_override("font_color",HERO_TINT if own else entry.tint)
	caption.size.x = 0
	caption.size.x = caption.get_minimum_size().x
	caption.position.x = BOX.end.x-52-caption.size.x if own else BOX.position.x+52
	body.text = line[1]
	letters = 0
	body.visible_characters = 0
	board.queue_redraw()

func after_lines() -> void:
	if not asked.is_empty():
		ask(asked)
	elif pending.is_empty():
		ask(Encounters.choices(entry,town))
	else:
		mode = Mode.DONE
		finished.emit(pending)

func ask(list: Array[Dictionary]) -> void:
	mode = Mode.CHOICES
	offered = list
	asked = []
	UiStyle.clear(options)
	var height := 84.0
	var top := 478-list.size()*(height+12)
	UiStyle.title(options,entry.title,26,Vector2(520,top-58),690,entry.tint)
	var first: Button
	for i: int in list.size():
		var button := ChoiceButton.new(list[i],entry.tint)
		button.position = Vector2(540,top+i*(height+12))
		button.size = Vector2(650,height)
		options.add_child(button)
		button.pressed.connect(choose.bind(list[i].id))
		if first == null and not button.disabled:
			first = button
	first.grab_focus()

# Wählt eine Möglichkeit. Tests dürfen das auch, während der Text noch läuft.
func choose(id: String) -> void:
	if mode == Mode.LINES:
		if not pending.is_empty():
			return
		skip()
	if mode != Mode.CHOICES or not offered.any(func(o: Dictionary) -> bool: return o.id == id and o.enabled):
		return
	var result := Encounters.resolve(id,town)
	if result.has("ask"):
		asked = result.ask
	else:
		pending = result
		pending.id = id
	play(entry.after[result.get("say",id)])

# Überspringt den Rest des laufenden Gesprächs.
func skip() -> void:
	if mode == Mode.LINES:
		# Der letzte Satz bleibt stehen, er führt zur Wahl.
		if not lines.is_empty():
			lines = [lines.back()]
			next()
		letters = body.text.length()
		body.visible_characters = -1
		after_lines()

func advance() -> void:
	if body.visible_characters >= 0 and letters < body.text.length():
		letters = body.text.length()
		body.visible_characters = -1
	else:
		next()

func _process(delta: float) -> void:
	if not is_visible_in_tree() or entry.is_empty():
		return
	time += delta
	if letters < body.text.length():
		letters += delta*LETTERS
		body.visible_characters = -1 if letters >= body.text.length() else int(letters)
	var choosing := mode == Mode.CHOICES
	var own := speaker == Encounters.HERO
	var blend := 1.0-exp(-delta*12)
	guest.modulate = guest.modulate.lerp(DIM if own and not choosing else Color.WHITE,blend)
	hero.modulate = hero.modulate.lerp(Color(DIM,0) if choosing else (Color.WHITE if own else DIM),blend)
	guest.position.y = LEFT.y+(0.0 if own and not choosing else -8.0)+sin(time*1.6)*2
	hero.position.y = RIGHT.y+(-8.0 if own else 0.0)+sin(time*1.6+2)*2
	# Der Schein steht hinter dem, der spricht.
	var lit := hero if own and not choosing else guest
	shine = shine.lerp(Color(HERO_TINT if lit == hero else entry.tint,0.2),blend)
	spot = spot.lerp(lit.position+FACE*0.5,blend)
	backdrop.shine(shine,spot)
	board.queue_redraw()

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree() or mode == Mode.DONE or event.is_echo():
		return
	var click: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed
	if mode == Mode.LINES:
		if click or event.is_action_pressed("interact") or event.is_action_pressed("ui_accept"):
			get_viewport().set_input_as_handled()
			advance()
		elif event.is_action_pressed("ui_cancel"):
			get_viewport().set_input_as_handled()
			skip()
		return
	# E und W/S sollen in der Auswahl genauso funktionieren wie Enter und die Pfeiltasten.
	var focus := get_viewport().gui_get_focus_owner()
	if focus == null or not options.is_ancestor_of(focus):
		return
	if event.is_action_pressed("interact") and not event.is_action_pressed("ui_accept"):
		get_viewport().set_input_as_handled()
		focus.pressed.emit()
	elif event is InputEventKey:
		for pair: Array in [["move_up",SIDE_TOP],["move_down",SIDE_BOTTOM]]:
			if event.is_action_pressed(pair[0]):
				get_viewport().set_input_as_handled()
				var other := focus.find_valid_focus_neighbor(pair[1])
				if other:
					other.grab_focus()

# Kante wie mit dem Pinsel gezogen: unregelmäßig, an den Ecken ausgefranst.
static func ragged(r: Rect2, wild: float, seed: int) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var line := PackedVector2Array()
	for side: Array in [[r.position,Vector2(r.end.x,r.position.y)],[Vector2(r.end.x,r.position.y),r.end],[r.end,Vector2(r.position.x,r.end.y)],[Vector2(r.position.x,r.end.y),r.position]]:
		var n := maxi(2,int(side[0].distance_to(side[1])/34))
		var out: Vector2 = side[0].direction_to(side[1]).orthogonal()
		for i: int in n:
			line.append(side[0].lerp(side[1],float(i)/n)+out*rng.randf_range(-wild,wild)+Vector2(rng.randf_range(-3,3),0))
	return line

func paint() -> void:
	if entry.is_empty():
		return
	var own := speaker == Encounters.HERO
	var hue: Color = HERO_TINT if own else entry.tint
	var wild := 5.0
	var shape := ragged(BOX,wild,5)
	var back := ragged(BOX.grow(7),wild*1.3,9)
	board.draw_colored_polygon(back,Color("04050c"))
	board.draw_colored_polygon(shape,Color("10142a"))
	var wash := ragged(Rect2(BOX.position+Vector2(5,5),Vector2(BOX.size.x-10,46)),wild*1.5,3)
	board.draw_colored_polygon(wash,Color(hue,0.07))
	shape.append(shape[0])
	board.draw_polyline(shape,Color(hue,0.45),1.5,true)
	var plate := Rect2(caption.position.x-26,BOX.position.y-26,caption.size.x+52,46)
	board.draw_colored_polygon(ragged(plate.grow(5),wild*0.7,2),Color("04050c"))
	board.draw_colored_polygon(ragged(plate,wild*0.7,6),Color("1a1f3a").lerp(hue,0.12))
	var rim := ragged(plate,wild*0.7,6)
	rim.append(rim[0])
	board.draw_polyline(rim,Color(hue,0.7),1.5,true)
	if mode == Mode.CHOICES:
		purse()
	if mode == Mode.LINES:
		var ready := letters >= body.text.length()
		UiStyle.Brass.point(board,Vector2(BOX.end.x-44,BOX.end.y-30),7,hue if ready else Color(hue,0.3))
		board.draw_string(UiStyle.font("menu"),Vector2(BOX.end.x-330,BOX.end.y-22),"E / A   Weiter     Esc   Überspringen",HORIZONTAL_ALIGNMENT_RIGHT,262,15,Color(UiStyle.SOFT,0.75))

# Leben und Gold für die Wahl, die Anzeige des Spiels ist im Gespräch aus.
func purse() -> void:
	var hp := town.hero.health
	var x := BOX.end.x-34
	for part: Array in [["gold",str(RunManager.gold)],["life","%d / %d" % [hp.current,hp.maximum]]]:
		var wide := UiStyle.font("zahl").get_string_size(part[1],HORIZONTAL_ALIGNMENT_LEFT,-1,20).x
		board.draw_string(UiStyle.font("zahl"),Vector2(x-wide,BOX.end.y-22),part[1],HORIZONTAL_ALIGNMENT_LEFT,-1,20,UiStyle.TEXT)
		DoorSign.put(board,part[0],Vector2(x-wide-22,BOX.end.y-29),Color.WHITE,30)
		x -= wide+70

# Eine Wahlmöglichkeit: oben die Tat, darunter die Folge.
class ChoiceButton extends Button:
	var tint: Color

	func _init(option: Dictionary, hue: Color) -> void:
		tint = hue
		disabled = not option.enabled
		focus_mode = FOCUS_NONE if disabled else FOCUS_ALL
		UiStyle.label(self,option.title,"menu_fett",23,UiStyle.MUTED if disabled else UiStyle.TEXT,Vector2(30,9),590)
		var note := UiStyle.label(self,option.note,"text",17,UiStyle.MUTED if disabled else UiStyle.SOFT,Vector2(30,40),596)
		note.add_theme_constant_override("line_spacing",-3)
		note.max_lines_visible = 2
		note.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
		# Lange Texte sind vor dem Umbruch schon über den Rand gewachsen.
		note.set_deferred("size",Vector2(596,40))
		mouse_entered.connect(func() -> void:
			if not disabled:
				grab_focus())

	func _draw() -> void:
		var box := Rect2(Vector2.ZERO,size)
		var lit := has_focus()
		var edge := EncounterTalk.ragged(box,2.5,int(position.y))
		draw_colored_polygon(EncounterTalk.ragged(box.grow(4),3.0,3),Color("04050c"))
		draw_colored_polygon(edge,Color("2c1f36") if lit else Color("10142a"))
		edge.append(edge[0])
		draw_polyline(edge,Color(tint,0.95 if lit else (0.12 if disabled else 0.25)),2.5 if lit else 1.5,true)
		draw_rect(Rect2(3,8,4,size.y-16),Color(tint,1.0 if lit else 0.35))
		if lit:
			UiStyle.Brass.point(self,Vector2(0,size.y*0.5),9,tint)
