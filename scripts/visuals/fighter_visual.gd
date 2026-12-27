extends Node2D

# Bodenanzeigen (Schatten, Reichweite) unter der Figur. Warnungen zeichnet DangerGround.
# Balken, Titel, Marken und Status liegen in einer eigenen Ebene über allen Figuren.
# Den Körper zeichnet das Sprite (HunterSprite bzw. EnemySprite).
@onready var actor := get_parent() as Fighter
var overlay := Node2D.new()
# Gift, Glut, Frost, Mal, Schwäche und Wut als Bilder aus tools/props/gods.py.
const MARKS: Dictionary[StringName,Texture2D] = {
	&"poison": preload("res://assets/states/poison.png"), &"burn": preload("res://assets/states/burn.png"), &"frost": preload("res://assets/states/frost.png"),
	&"vulnerable": preload("res://assets/states/vulnerable.png"), &"weak": preload("res://assets/states/weak.png"), &"rage": preload("res://assets/states/rage.png"),
}
const MARK := 30.0
# So lange steht der Name über einem neuen Gegner.
const INTRO := 2.6
var age := 0.0

func _ready() -> void:
	overlay.z_index = 1
	overlay.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	overlay.draw.connect(draw_overlay)
	add_child(overlay)

func _physics_process(_delta: float) -> void:
	actor.note()

func _process(delta: float) -> void:
	age += delta
	# Namen und Balken ragen bis zu 200 Pixel über die Figur hinaus.
	if actor is Hunter or get_viewport_rect().grow(200).has_point(get_global_transform_with_canvas().origin):
		queue_redraw()
		overlay.queue_redraw()

func head() -> float:
	var sprite := actor.get_node_or_null("Sprite")
	return sprite.head_height() if sprite and sprite.has_method("head_height") else 70.0

func tint() -> Color:
	if actor is Revenant:
		return actor.data.tint
	return Color("40e7ce")

func _draw() -> void:
	var hero := actor as Hunter
	draw_circle(Vector2.ZERO, 26, Color("00000070"))
	# Bei Gegnern zählt die Blickrichtung nur, wenn ihr Rücken offen ist.
	var pointed := true
	if actor is Revenant:
		var enemy := actor as Revenant
		pointed = enemy.data.shell > 0
		if enemy.data.elite:
			draw_circle(Vector2.ZERO, 40, Color("f1ca76"), false, 3)
	var front := actor.facing
	var side := front.orthogonal()
	if pointed:
		draw_colored_polygon(PackedVector2Array([front*38, front*24+side*6, front*24-side*6]), Color("fff3db99"))
	if hero:
		var spear := hero.attack.weapon.returning
		if hero.attack.windup > 0:
			if spear:
				draw_line(Vector2.ZERO,front*hero.attack.weapon.reach[3],Color("7ef6d4"),2)
			else:
				draw_circle(Vector2.ZERO, 154, Color("7ef6d4"), false, 2)
		var gun := hero.attack.gun
		if hero.attack.weapon.gun and gun.aiming >= 0:
			# Die Kimme verengt sich, bis die Vollkugel voll geladen ist.
			var ready := gun.focus()
			var line := Color("bcd8ff").lerp(Color("ffcf6b"),float(ready >= 1.0))
			var far := lerpf(260,560,ready)
			var rim := PackedVector2Array()
			for edge: int in [-1,1]:
				var ray := front.rotated(edge*(1.0-ready)*0.3)
				var shift := front.orthogonal()*-edge*9
				rim.append_array([ray*50+shift,ray*far+shift])
				draw_polyline_colors([ray*50+shift,ray*far+shift],[Color(line,0.95),Color(line,0.1)],3.0,true)
			var glow := Color(line,0.22+0.25*ready)
			draw_polygon([rim[0],rim[1],rim[3],rim[2]],[glow,Color(line,0),Color(line,0),glow])

		var door := hero.attack.door
		if hero.attack.weapon.door and door.bracing >= 0:
			# Vor Elias der Bogen der Deckung, dahinter wächst die Bahn des Ansturms mit der Ladung.
			var ready := door.focus()
			var rage := float(door.stored)/CathedralDoor.STORE
			var line := Color("d79a5b").lerp(Color("ffd24a"),float(ready >= 1.0))
			var far := CathedralDoor.BULL_SPEED*lerpf(CathedralDoor.BULL_TIME[0],CathedralDoor.BULL_TIME[1],ready)+CathedralDoor.BULL_AHEAD
			var rim := front.orthogonal()*CathedralDoor.BULL_WIDTH*0.5
			var glow := Color(line,0.16+0.14*ready+0.2*rage)
			draw_polygon(PackedVector2Array([front*56-rim,front*far-rim,front*(far+34),front*far+rim,front*56+rim]),[Color(line,0),glow,glow,glow,Color(line,0)])
			draw_polyline_colors([front*56-rim,front*far-rim,front*(far+34),front*far+rim,front*56+rim],[Color(line,0),Color(line,0.9),Color(line,0.9),Color(line,0.9),Color(line,0)],2.5,true)
			draw_arc(Vector2.ZERO,60,front.angle()-CathedralDoor.COVER,front.angle()+CathedralDoor.COVER,28,Color(line,0.55),3,true)

# Gezeichnet in Bildschirmpixeln, damit Schrift und Balken nicht gestaucht werden.
func draw_overlay() -> void:
	# Während Godot auf nachgeladene Bilder wartet, zeichnet es schon, bevor die Figur fertig ist.
	if actor.status == null:
		return
	if actor is Revenant and age < EnemySprite.RISE:
		return
	overlay.draw_set_transform(Vector2.ZERO, 0, Vector2(1, 1/WorldView.PROJECTION))
	var top := -head() - 8
	var color := tint()
	if actor.flash > 0:
		color = Color.WHITE
	if actor.build and actor.build.town:
		if actor is Revenant and not actor.data.second.is_empty():return
		if actor is Hunter:
			gear(top)
			combo_pips(top)
			return
	elif actor is Hunter and actor.health.current == actor.health.maximum:
		# Im Hof, wo ihm nichts geschieht.
		gear(top)
		return
	var marked := marks()
	if actor is Revenant:
		var data: EnemyData = actor.data
		# Eliten tragen ihren Namen dauerhaft, alle anderen stellen sich nur kurz vor.
		var shown := 1.0 if data.elite else clampf((INTRO-age)*2.0,0,1)
		if shown > 0 and (data.title != "Wiedergänger" or data.elite):
			var title := data.alias if data.alias else data.title
			if data.elite and data.second.is_empty():
				title = "Elite · "+title
			write(title,top-(32 if marked.is_empty() else 50),20 if data.elite else 17,Color("ffd77a") if data.elite else data.tint.lightened(0.45),shown)
	for i: int in actor.status.count(&"mark"):
		overlay.draw_circle(Vector2(-10+i*10,top-15),4,Color("ffe7a2"))
	if not marked.is_empty():
		show_marks(marked,top-24)
	var hp := actor.health
	var wide := 92.0 if actor is Revenant and actor.data.alias else 46.0
	bar(top, float(hp.current)/hp.maximum, color, wide)
	if hp.max_armor > 0:
		bar(top-7, float(hp.armor)/hp.max_armor, Color("ffce68"), wide)

# Was die Waffe gerade bereithält.
func gear(top: float) -> void:
	shells(top)
	retribution(top)
	pressure(top)

# Zählstand eines Augments über der Kapuze, etwa Rausch oder Nähmaschine.
func combo_pips(top: float) -> void:
	var state := actor.build.combos.pips()
	if state.is_empty():
		return
	for i: int in state[1]:
		var v := Vector2((i-(state[1]-1)*0.5)*13,top-24)
		overlay.draw_circle(v,5.5,Color("0c0d13"))
		overlay.draw_circle(v,4,Color("ffcf6b") if i < state[0] else Color("4a4650"))

# Zustände der Figur mit ihrer Stärke.
func marks() -> Array[Array]:
	var list: Array[Array] = []
	for kind: StringName in MARKS:
		var n := actor.status.count(kind)
		if n > 0:
			list.append([MARKS[kind],str(n)])
	return list

func show_marks(list: Array[Array], y: float) -> void:
	var font := UiStyle.font("zahl")
	var wide := 0.0
	for mark: Array in list:
		mark.append(MARK+2+font.get_string_size(mark[1],HORIZONTAL_ALIGNMENT_LEFT,-1,19).x+7)
		wide += mark[2]
	var x := (7-wide)*0.5
	for mark: Array in list:
		overlay.draw_texture_rect(mark[0],Rect2(x,y-MARK*0.5,MARK,MARK),false)
		overlay.draw_string_outline(font,Vector2(x+MARK+1,y+7),mark[1],HORIZONTAL_ALIGNMENT_LEFT,-1,19,6,Color("0b0814"))
		overlay.draw_string(font,Vector2(x+MARK+1,y+7),mark[1],HORIZONTAL_ALIGNMENT_LEFT,-1,19,Color("fff1d2"))
		x += mark[2]

func write(value: String, y: float, size: int, color: Color, alpha := 1.0) -> void:
	var font := UiStyle.font("menu_fett")
	overlay.draw_string_outline(font,Vector2(-150,y),value,HORIZONTAL_ALIGNMENT_CENTER,300,size,6,Color(0.04,0.03,0.07,0.9*alpha))
	overlay.draw_string(font,Vector2(-150,y),value,HORIZONTAL_ALIGNMENT_CENTER,300,size,Color(color,alpha))

# Zwei Patronen über der Kapuze, beim Nachladen füllen sie sich.
func shells(top: float) -> void:
	var attack := (actor as Hunter).attack
	if not attack.weapon.gun:
		return
	var gun := attack.gun
	for i: int in gun.capacity():
		var box := Rect2(-6*gun.capacity()+2+i*12,top-8,8,15)
		overlay.draw_rect(box.grow(2),Color("0c0d13"))
		if i < gun.shells and gun.reload <= 0:
			overlay.draw_rect(box,Color("d8323f"))
			overlay.draw_rect(Rect2(box.position+Vector2(0,10),Vector2(8,5)),Color("ffce68"))
			overlay.draw_rect(Rect2(box.position+Vector2(1,1),Vector2(2,8)),Color("ff8d7a"))
		elif gun.reload > 0:
			var part := gun.ready()
			overlay.draw_rect(Rect2(box.position+Vector2(0,15*(1-part)),Vector2(8,15*part)),Color("8a8fa8"))

	if gun.reload > 0 and attack.forge.has("knack"):
		# Handgriff: Klick, sobald die Kerbe durch das helle Feld läuft.
		var strip := Rect2(-30,top+11,60,6)
		overlay.draw_rect(strip.grow(2),Color("0c0d13"))
		overlay.draw_rect(Rect2(strip.position+Vector2(60*DoubleGun.KNACK.x,0),Vector2(60*(DoubleGun.KNACK.y-DoubleGun.KNACK.x),6)),Color("8a6a3a") if gun.tried else Color("ffce68"))
		overlay.draw_rect(Rect2(strip.position+Vector2(60*gun.ready()-1.5,-3),Vector2(3,12)),Color.WHITE)

# Kessel des Pechdrachen: wird heller, bis er überhitzt.
func pressure(top: float) -> void:
	var form := (actor as Hunter).attack.form
	if form == null or form.gauge() < 0:
		return
	var frame := Rect2(-26,top-6,52,7)
	overlay.draw_rect(frame.grow(2),Color("0c0d13"))
	overlay.draw_rect(Rect2(frame.position,Vector2(52*minf(1,form.gauge()),7)),Color("7f8aa5") if form.get("hot") else Color("d8391c").lerp(Color("ffe08a"),form.gauge()))

# Domschild beim Decken: Die Rose glüht, über der Kapuze füllt sich der Speicher.
func retribution(top: float) -> void:
	var attack := (actor as Hunter).attack
	if not attack.weapon.door or (attack.door.bracing < 0 and attack.door.stored == 0):
		return
	var rage := float(attack.door.stored)/CathedralDoor.STORE
	var rose := DoorBlast.rose(actor)*Vector2(1,WorldView.PROJECTION)
	var pulse := 0.85+0.15*sin(maxf(0,attack.door.bracing)*14)
	for i: int in 5:
		overlay.draw_circle(rose,(15+17*rage-i*(3+3*rage))*pulse,Color(1,0.66-0.2*rage,0.2,0.04+0.07*rage))
	var frame := Rect2(-31,top-10,62,9)
	overlay.draw_rect(frame.grow(1),Color("0c0d13"))
	overlay.draw_rect(frame,Color("8a6236"),false,1)
	if rage > 0:
		overlay.draw_rect(Rect2(frame.position+Vector2(2,2),Vector2(58*rage,5)),Color("ffb63c").lerp(Color("ff4a32"),rage))
		overlay.draw_string(UiStyle.font("zahl"),Vector2(-60,top-15),"+%d" % attack.door.stored,HORIZONTAL_ALIGNMENT_CENTER,120,17,Color("ffe3a0"))

func bar(y: float, ratio: float, color: Color, wide := 46.0) -> void:
	overlay.draw_rect(Rect2(-wide*0.5,y,wide,5),Color("0c0d13"))
	if ratio > 0:
		overlay.draw_rect(Rect2(1-wide*0.5,y+1,(wide-2)*ratio,3),color)
