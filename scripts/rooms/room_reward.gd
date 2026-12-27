class_name RoomReward
extends Node2D

# Der Lohn eines Kampfraums. Er schwebt nach dem letzten Gegner in der Mitte des Raums, bis Elias ihn nimmt.
# Erst danach gehen die Türen auf (OldTown.take_reward).
const REACH := 120.0
const SIZE := 104.0
const RISE := 0.45
const INK := Color("0b0814")
const Seal := preload("res://district/seal.gd")

var stop: MapGenerator.Stop
var hero: Hunter
var time := 0.0

func _init() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS

func _process(delta: float) -> void:
	time += delta
	queue_redraw()

func near() -> bool:
	return is_instance_valid(hero) and hero.position.distance_to(position) <= REACH

func art() -> Texture2D:
	var god := DoorSign.god(stop)
	if god:
		return Seal.art(god)
	if stop.bonus == "Trophäe" and stop.champion():
		return stop.champion().trophy.icon
	return DoorSign.art(DoorSign.LOOT.get(stop.lure(),"boon"))

func tone() -> Color:
	var god := DoorSign.god(stop)
	return Seal.tone(god) if god else {"Herz":Color("ff7a78"),"Trophäe":Color("e58cff")}.get(stop.bonus,DoorSign.GLOW)

func _draw() -> void:
	draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
	var grown := minf(1.0,time/RISE)
	# Federt beim Erscheinen leicht über.
	var scale_now := 1.0+2.2*pow(grown-1.0,3)+1.2*pow(grown-1.0,2)
	var light := tone()
	var pulse := 0.5+0.5*sin(time*2.4)
	# Lichtkreis am Boden, gestaucht wie die Spielfläche.
	draw_set_transform(Vector2.ZERO,0,Vector2.ONE)
	for i: int in 9:
		draw_circle(Vector2.ZERO,(104-i*10+pulse*6)*grown,Color(light,0.045))
	draw_arc(Vector2.ZERO,(78+pulse*5)*grown,0,TAU,64,INK,9,true)
	draw_arc(Vector2.ZERO,(78+pulse*5)*grown,0,TAU,64,light,4,true)
	draw_circle(Vector2.ZERO,30-6*pulse,Color(INK,0.5))
	draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
	# Lichtsäule.
	for i: int in 4:
		var half := (52-i*11)*grown
		var top := Color(light,0)
		var foot := Color(light,0.10)
		draw_polygon(PackedVector2Array([Vector2(-half,0),Vector2(half,0),Vector2(half*0.8,-250),Vector2(-half*0.8,-250)]),PackedColorArray([foot,foot,top,top]))
	var at := Vector2(0,-88+sin(time*2.2)*6-40*(1.0-grown))
	var box := SIZE*scale_now
	var picture := art()
	var rect := Rect2(at-Vector2.ONE*box*0.5,Vector2.ONE*box)
	# Dicke schwarze Kontur wie bei Figuren und Effekten.
	for i: int in 12:
		draw_texture_rect(picture,Rect2(rect.position+Vector2.from_angle(i*TAU/12)*5.0,rect.size),false,Color(0,0,0,1))
	draw_texture_rect(picture,rect,false)
	if near():
		DoorSign.write(self,stop.prize(),UiStyle.font("menu_fett"),28,Vector2(0,-162),360,Color.WHITE,9)
		UiStyle.prompt(self,"Nehmen",Vector2(0,72),22)
