class_name SkittleTrial
extends RoomTrial

# Alle neune: Jeder Treffer mit der Waffe schickt den Schädel dorthin, wohin Elias schaut. Drei Würfe.
const THROWS := 3
const GOLD := 10
const SPEED := 1050.0
const DRAG := 520.0
const GAP := 74.0
# Abstand, in dem der Schädel einen Kegel umwirft, und ein fallender Kegel den nächsten.
const TOUCH := 42.0
const FALL := 46.0
var ball: Revenant
var skull: Skull
var pins: Array[Pin] = []
var start := Vector2.ZERO
var rolling := false
var speed := Vector2.ZERO
var thrown := 0
var rest := 0.0
var best := 0

func begin(room: OldTown) -> void:
	super.begin(room)
	start = marker("Station")+Vector2(-190,170)
	var center := marker("Station")+Vector2(170,-140)
	var way := start.direction_to(center)
	var side := way.orthogonal()
	# Raute wie auf der Kegelbahn, der König steht in der Mitte.
	for row: int in 5:
		var width: int = [1,2,3,2,1][row]
		for i: int in width:
			var pin := Pin.new()
			pin.king = row == 2 and i == 1
			pin.position = center+way*(row-2)*GAP*0.8+side*(i-(width-1)*0.5)*GAP
			town.get_node("Entities").add_child(pin)
			pins.append(pin)
	var data := EnemyData.new()
	data.title = "Der Schwager"
	data.life = 9999999
	data.speed = 0
	data.reach = 50
	data.warning = 1
	data.elite = true
	data.tint = Color("8ff0c0")
	ball = body(data,start)
	ball.collision_mask = 1 | AbyssPit.LAYER
	ball.get_node("Sprite").process_mode = Node.PROCESS_MODE_DISABLED
	ball.get_node("Sprite").hide()
	ball.get_node("Visual").process_mode = Node.PROCESS_MODE_DISABLED
	ball.get_node("Visual").hide()
	skull = Skull.new()
	ball.add_child(skull)
	ball.errand = roll
	ball.struck.connect(hit)
	town.remark.emit("Stell dich hinter den Schädel und hau drauf. Er rollt dorthin, wohin du schaust.")

func down() -> int:
	return pins.filter(func(pin: Pin) -> bool: return pin.fallen).size()

func status() -> String:
	return "Wurf %d / %d   ·   %d von 9 Kegeln" % [mini(thrown+int(not rolling),THROWS),THROWS,down()]

func hit(_impulse: Vector2, _grade: int) -> void:
	if rolling or over or rest > 0:
		return
	rolling = true
	thrown += 1
	speed = town.hero.facing.normalized()*SPEED
	ball.health.immune = 99
	Ink.spawn(ball.get_parent(),ball.position,"ring",Color("bffff0"),80,.35)

func roll(unit: Revenant, dt: float) -> Vector2:
	unit.push = Vector2.ZERO
	unit.stats.speed = 0
	if not rolling:
		return Vector2.ZERO
	# Von der Wand prallt er ab, verliert dabei aber Schwung.
	for i: int in unit.get_slide_collision_count():
		var normal := unit.get_slide_collision(i).get_normal()
		if speed.dot(normal) < 0:
			speed = speed.bounce(normal)*0.6
			break
	speed = speed.move_toward(Vector2.ZERO,DRAG*dt)
	skull.spin += speed.x*dt/Skull.RADIUS
	return speed

func tick(dt: float) -> void:
	if rolling:
		for pin: Pin in pins:
			if not pin.fallen and pin.position.distance_to(ball.position) < TOUCH:
				var away := ball.position.direction_to(pin.position)
				pin.topple((away+speed.normalized()).normalized()*speed.length()*0.55)
				speed = speed*0.93-away*40
	for pin: Pin in pins:
		if pin.fallen and pin.speed.length() > 120:
			for other: Pin in pins:
				if not other.fallen and other.position.distance_to(pin.position) < FALL:
					other.topple((pin.position.direction_to(other.position)+pin.speed.normalized()).normalized()*pin.speed.length()*0.55)
	if rolling and speed.length() < 25:
		rolling = false
		rest = 0.9
	if rest > 0:
		rest -= dt
		if rest <= 0:
			settle()

func settle() -> void:
	var count := down()
	if count == 9 or thrown >= THROWS:
		RunManager.gold += count*GOLD
		if count == 9:
			complete("Augment","Alle neune","Der Kegelbruder: „Alle neune! Dreihundert Jahre!“ Die Kugel: „Mein Kopf.“",true)
		else:
			complete("","%d Kegel" % count if count != 1 else "Ein Kegel","Die Kugel: „%d. Es lag an mir. Es liegt immer an mir.“" % count if count else "Der Kegelbruder: „Null. Das ist auch selten. Schwager, schreib es auf.“")
		skull.hide()
		return
	Ink.spawn(ball.get_parent(),ball.position,"hit",Color("bffff0"),60,.3)
	ball.position = start
	ball.health.immune = 0
	ball.health.current = ball.health.maximum
	Ink.spawn(ball.get_parent(),start,"ring",Color("bffff0"),70,.35)

# Der Schädel: Bild mit eigener Drehung, darunter der Schatten.
class Skull extends Node2D:
	const RADIUS := 27.0
	const ART := "res://assets/crypt/skittle_skull.png"
	var spin := 0.0
	var time := 0.0
	var art: Texture2D = load(ART)

	func _process(dt: float) -> void:
		time += dt
		queue_redraw()

	func _draw() -> void:
		draw_circle(Vector2.ZERO,28,Color("00000080"))
		var still: bool = not (get_parent() as Revenant).velocity.length() > 5
		if still:
			draw_arc(Vector2.ZERO,42+3*sin(time*4),0,TAU,48,Color(0.56,0.94,0.75,0.6),3,true)
		draw_set_transform(Vector2(0,-RADIUS/WorldView.PROJECTION),spin,Vector2(1,1.0/WorldView.PROJECTION))
		draw_texture_rect(art,Rect2(Vector2.ONE*-RADIUS*1.15,Vector2.ONE*RADIUS*2.3),false)

# Ein Kegel aus Knochen. Fällt in die Richtung, in die er gestoßen wird, und rutscht noch ein Stück.
class Pin extends Node2D:
	const ART := "res://assets/crypt/skittle_pin.png"
	const HEIGHT := 92.0
	var king := false
	var fallen := false
	var speed := Vector2.ZERO
	var tilt := 0.0
	var goal := 0.0
	var wobble := 0.0
	var art: Texture2D = load(ART)

	func topple(push: Vector2) -> void:
		fallen = true
		speed = push
		goal = (1.0 if push.x >= 0 else -1.0)*randf_range(1.35,1.75)
		preload("res://district/ink.gd").spawn(get_parent(),position+Vector2(0,-30),"hit",Color("d8ffe9"),46,.25)

	func _physics_process(dt: float) -> void:
		if fallen:
			position += speed*dt
			speed = speed.move_toward(Vector2.ZERO,900*dt)
			tilt = lerpf(tilt,goal,1.0-exp(-dt*11))
			queue_redraw()

	func _draw() -> void:
		var wide := HEIGHT*art.get_width()/art.get_height()
		draw_circle(Vector2.ZERO,16,Color("00000070"))
		draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
		draw_set_transform_matrix(Transform2D(0,Vector2(1,1.0/WorldView.PROJECTION),0,Vector2.ZERO)*Transform2D(tilt,Vector2.ZERO))
		draw_texture_rect(art,Rect2(-wide*0.5,6-HEIGHT,wide,HEIGHT),false,Color(1.0,0.86,0.5) if king else (Color.WHITE if not fallen else Color(0.75,0.78,0.85)))
