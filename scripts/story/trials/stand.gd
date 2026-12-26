class_name StandTrial
extends RoomTrial

# Marta braucht Hilfe: Wiedergänger gehen auf ihren Stand los. Wen Elias trifft, der nimmt sich lieber ihn vor.
const TIME := 40.0
const LIFE := 300
const CROWD := 7
const PAUSE := 2.3
var left := TIME
var life := LIFE
var wait := 0.4
var sent := 0
var shake := 0.0
# Gegner, deren laufender Biss schon gezählt ist.
var biting: Array[Revenant] = []
var shown := 1.0
# Der Balken liegt über allen Figuren.
var gauge := Node2D.new()

func begin(room: OldTown) -> void:
	super.begin(room)
	position = marker("Station")
	gauge.z_index = 2
	gauge.draw.connect(paint)
	add_child(gauge)
	town.remark.emit("Marta: „Lock sie weg von den Flaschen! Wen du haust, der hat nur noch Augen für dich.“")

func stays() -> bool:
	return life > 0

func status() -> String:
	return "Martas Stand %d %%   ·   noch %d s" % [ceili(100.0*life/LIFE),ceili(left)]

func tick(dt: float) -> void:
	left -= dt
	wait -= dt
	shake = maxf(0,shake-dt)
	if left <= 0:
		RunManager.favour = true
		complete("","Halbe Preise","Marta: „Alle Flaschen noch da! Heute Nacht zahlst du bei mir nur die Hälfte.“",true)
		return
	if wait <= 0 and town.enemies.size() < CROWD:
		# Zwei auf einmal, reihum aus den vier Ecken des Platzes.
		wait = PAUSE
		for i: int in 2:
			var unit := town.spawn("revenant",marker("Spawn%d" % (sent % 4)))
			unit.quarry = self
			sent += 1
	for unit: Revenant in town.enemies:
		var bites := is_instance_valid(unit.quarry) and unit.state == Revenant.State.ATTACK
		if bites and unit not in biting:
			biting.append(unit)
			hurt(unit)
		elif not bites:
			biting.erase(unit)

func hurt(unit: Revenant) -> void:
	life = maxi(0,life-unit.data.damage)
	shake = 0.25
	Ink.spawn(unit.get_parent(),position+Vector2(0,-30),"hit",Color("9ff0b8"),60,.3)
	if life == 0:
		Ink.spawn(unit.get_parent(),position,"ring",Color("ffb26a"),200,.7)
		complete("","Der Stand ist hin","Marta: „Das war der gute Äther! Macht nichts. Ich wollte ohnehin renovieren.“")

func fell(enemy: Revenant) -> void:
	biting.erase(enemy)

func _process(dt: float) -> void:
	shown = move_toward(shown,float(life)/LIFE,dt*0.8)
	gauge.visible = not over
	gauge.queue_redraw()

func paint() -> void:
	gauge.draw_set_transform(Vector2(randf_range(-4,4) if shake > 0 else 0.0,0),0,Vector2(1,1.0/WorldView.PROJECTION))
	var box := Rect2(-95,-290,190,12)
	gauge.draw_rect(box.grow(4),Color("0b0814e0"))
	gauge.draw_rect(box,Color("3a2a34"))
	gauge.draw_rect(Rect2(box.position,Vector2(box.size.x*shown,12)),Color("ffd9a0"))
	gauge.draw_rect(Rect2(box.position,Vector2(box.size.x*life/LIFE,12)),Color("6fd58d") if life > LIFE*0.35 else Color("ff6a5a"))
	gauge.draw_string_outline(UiStyle.font("menu_fett"),Vector2(-95,-298),"Martas Stand",HORIZONTAL_ALIGNMENT_CENTER,190,18,6,Color("0b0814"))
	gauge.draw_string(UiStyle.font("menu_fett"),Vector2(-95,-298),"Martas Stand",HORIZONTAL_ALIGNMENT_CENTER,190,18,Color("ffeccb"))
