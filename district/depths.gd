extends Node2D
# Tiefe unter dem Raum: gestaffelte Schattenrisse, nach unten hin dunkler. Einmal gezeichnet, dann steht das Bild.
const LOOK := {
	"town": ["0c0d1e","2c3a68","15142c","f0a040"],
	"crypt": ["0b080e","3a2a30","150f16","e07a30"],
	"siel": ["04090e","14444a","07161c","58d8a8"],
}
const PITCH := 210.0
var area := Rect2()
var kind := "town"
var rng := RandomNumberGenerator.new()

func _draw() -> void:
	rng.seed = roundi(area.size.x*7+area.size.y)
	var look: Array = LOOK[kind]
	var box := area.grow_individual(700,900,700,1100)
	draw_rect(box,Color(look[0]))
	var rows := ceili(box.size.y/PITCH)
	for row: int in rows:
		var t := float(row)/rows
		var tone := Color(look[1]).lerp(Color(look[2]),clampf(t*1.25,0,1))
		var x := box.position.x-rng.randf_range(0,160)
		var base := box.position.y+row*PITCH
		while x < box.end.x:
			x += call(kind,x,base,tone,Color(look[3]))

func shape(points: Array, color: Color) -> void:
	draw_colored_polygon(PackedVector2Array(points),color)

# Dächer der Stadt, ab und zu ein Turm, wenige warme Fenster.
func town(x: float, y: float, tone: Color, light: Color) -> float:
	var tower := rng.randf() < 0.13
	var w := rng.randf_range(70,100) if tower else rng.randf_range(130,250)
	var h := rng.randf_range(300,420) if tower else rng.randf_range(90,190)
	var eave := y-h*(0.45 if tower else 0.35)
	var peak := x+w*(0.5 if tower else rng.randf_range(0.3,0.7))
	shape([Vector2(x,y+PITCH*1.6),Vector2(x,eave),Vector2(x+w,eave),Vector2(x+w,y+PITCH*1.6)],tone.darkened(0.34))
	shape([Vector2(x-10,eave),Vector2(peak,y-h),Vector2(peak,eave)],tone.lightened(0.13))
	shape([Vector2(peak,eave),Vector2(peak,y-h),Vector2(x+w+10,eave)],tone)
	if not tower and rng.randf() < 0.5:
		var c := x+w*rng.randf_range(0.15,0.8)
		shape([Vector2(c,eave-6),Vector2(c,y-h),Vector2(c+18,y-h),Vector2(c+18,eave-6)],tone.darkened(0.1))
	if rng.randf() < 0.22:
		var c := x+w*rng.randf_range(0.25,0.65)
		shape([Vector2(c,eave+40),Vector2(c,eave+22),Vector2(c+4,eave+14),Vector2(c+8,eave+22),Vector2(c+8,eave+40)],Color(light,0.42))
	return w*rng.randf_range(0.8,1.0)

# Bögen und Tropfsteine, tief unten einzelne Glut.
func crypt(x: float, y: float, tone: Color, light: Color) -> float:
	var w := rng.randf_range(150,230)
	shape([Vector2(x,y+PITCH*1.4),Vector2(x,y-60),Vector2(x+w,y-60),Vector2(x+w,y+PITCH*1.4)],tone)
	shape([Vector2(x+w*0.2,y+PITCH*1.4),Vector2(x+w*0.2,y+50),Vector2(x+w*0.5,y-20),Vector2(x+w*0.8,y+50),Vector2(x+w*0.8,y+PITCH*1.4)],tone.darkened(0.4))
	for i: int in 2:
		var c := x+rng.randf_range(0,w)
		shape([Vector2(c-16,y-60),Vector2(c+4,y-60-rng.randf_range(50,130)),Vector2(c+20,y-60)],tone)
	if rng.randf() < 0.18:
		shape([Vector2(x+w*0.42,y+110),Vector2(x+w*0.5,y+60),Vector2(x+w*0.58,y+110)],Color(light,0.3))
	return w

# Kanalbögen, aus manchen stürzt Wasser.
func siel(x: float, y: float, tone: Color, light: Color) -> float:
	var w := crypt(x,y,tone,Color(light,0))
	if rng.randf() < 0.4:
		for i: int in 3:
			var c := x+w*(0.32+i*0.13)
			shape([Vector2(c,y+66),Vector2(c+w*0.1,y+60),Vector2(c+w*0.12,y+PITCH*1.4),Vector2(c-w*0.02,y+PITCH*1.4)],Color(light.darkened(0.25*i),0.24))
	return w
