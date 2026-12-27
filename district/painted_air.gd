class_name PaintedAir
extends Node2D

# Wetter und Luft der gemalten Räume: Schnee über der Altstadt, Staub und Glut in den Katakomben,
# Dunst und Tropfen in den Sielen. Weiche Punkte gibt es nicht, alles sind kurze Tuschestriche.
const TONES := {"old_town": Color(0.80,0.90,1.0), "catacombs": Color(1.0,0.72,0.42), "sewers": Color(0.62,1.0,0.84)}
var region := "old_town"
var time := randf()*50.0
var box := Rect2()
var outline := PackedVector2Array()

# Dichte wie in den alten kleinen Räumen, gedeckelt fürs Tempo.
var plenty := 1.0

func _ready() -> void:
	z_index = 8
	var room := get_parent() as RoomLayout
	box = room.camera_bounds()
	outline = room.outline
	plenty = clampf(box.get_area()/5.0e6,1.0,2.4)

func _process(delta: float) -> void:
	time += delta
	queue_redraw()

# Ausschnitt des Raums, den die Kamera gerade zeigt.
func sight() -> Rect2:
	return (get_global_transform_with_canvas().affine_inverse()*get_viewport_rect()).grow(20)

func _draw() -> void:
	var tone: Color = TONES.get(region,Color.WHITE)
	if region == "old_town":
		snow(tone)
		return
	motes(tone,roundi((120 if region == "catacombs" else 70)*plenty))
	drips(Color(0.62,0.92,0.88),roundi((8 if region == "catacombs" else 26)*plenty))

# Drei Ebenen: ferne Körner, Flocken und wenige große ganz vorn.
func snow(tone: Color) -> void:
	var view := sight()
	var gust := 0.5+0.5*sin(time*0.23)+0.3*sin(time*0.71)
	for i: int in roundi(420*plenty):
		var near := 0 if i % 21 < 13 else (1 if i % 21 < 20 else 2)
		var pace: float = [62.0,118.0,230.0][near]
		# Die Höhe zuerst: Sie ist billig und sortiert die meisten Flocken außerhalb des Bilds aus.
		var y := box.position.y+fposmod(543.17*i+pace*time,box.size.y)
		if y < view.position.y or y > view.end.y:
			continue
		var x := box.position.x+fposmod(313.71*i-pace*(0.35+0.4*gust)*0.35*time+18*sin(time*1.1+i),box.size.x)
		if x < view.position.x or x > view.end.x:
			continue
		var size: float = [1.9,3.4,6.0][near]*(0.7+0.6*fposmod(i*0.618,1.0))
		var turn := time*(0.8+0.4*sin(i))+i
		var way := Vector2(cos(turn),0.55*sin(turn)+0.7).normalized()*size
		draw_line(Vector2(x,y)-way,Vector2(x,y)+way,Color(tone,[0.42,0.75,0.40][near]),size*0.95)

# Staub steigt im Licht und blinkt auf, wenn er sich dreht.
func motes(tone: Color, count: int) -> void:
	var view := sight()
	for i: int in count:
		var size := 0.8+1.5*fposmod(i*0.618,1.0)
		var y := box.position.y+fposmod(543.17*i-15*time*size,box.size.y)
		if y < view.position.y or y > view.end.y:
			continue
		var x := box.position.x+fposmod(313.71*i+8*time*size+26*sin(time*0.5+i),box.size.x)
		if x < view.position.x or x > view.end.x:
			continue
		var shine := pow(0.5+0.5*sin(time*1.4+i*2.1),3.0)
		var way := Vector2.from_angle(time*0.7+i)*size
		draw_line(Vector2(x,y)-way,Vector2(x,y)+way,Color(tone,0.10+0.5*shine),size)

# Tropfen fallen als Strich und zerspringen auf dem Boden zu einem flachen Ring.
func drips(tone: Color, count: int) -> void:
	for i: int in count:
		var clock := time*0.6+i*0.37
		var t := fposmod(clock,1.0)
		var turn := floori(clock)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		if not Geometry2D.is_point_in_polygon(at,outline):
			continue
		if t < 0.4:
			var high := (0.4-t)*1500
			draw_line(at-Vector2(0,high+30),at-Vector2(0,high),Color(tone,0.45),1.8)
		else:
			var ring := (t-0.4)/0.6
			for k: int in 3:
				draw_arc(at,4+ring*28,k*TAU/3+i,k*TAU/3+i+1.5,8,Color(tone,0.5*(1-ring)),1.8)
