class_name ClockHands
extends Node2D

# Zwei Uhrzeiger kreisen um Severin, der lange schneller und gegenläufig zum kurzen.
const LONG := 560.0
const SHORT := 300.0
const LONG_SPEED := 1.35
const SHORT_SPEED := 0.8
const WIDTH := 15.0
# Direkt an Severin greifen die Zeiger nicht.
const HUB := 34.0

var actor: Revenant
var turn := 1.0
var preview := false
var age := 0.0
var minute := 0.0
var hour := 0.0

func setup(source: Revenant, direction: float, only_preview: bool) -> void:
	actor = source
	turn = direction
	preview = only_preview
	position = source.position
	z_index = -1
	# Beide Zeiger starten neben Elias und laufen nacheinander auf ihn zu.
	var base := source.facing.angle()
	minute = base-turn*1.1
	hour = base+turn*1.7

func sweep(dt: float) -> float:
	age += dt
	minute += turn*LONG_SPEED*dt
	hour -= turn*SHORT_SPEED*dt
	return age

func covers(at: Vector2, angle: float, length: float) -> bool:
	var local := (at-position).rotated(-angle)
	return local.x > HUB and local.x < length and absf(local.y) < WIDTH+10

func touches(at: Vector2) -> bool:
	return covers(at,minute,LONG) or covers(at,hour,SHORT)

# Stoß in Laufrichtung des Zeigers, der gerade trifft.
func shove(at: Vector2) -> Vector2:
	var along := turn if covers(at,minute,LONG) else -turn
	return position.direction_to(at).orthogonal()*-along

func _process(_dt: float) -> void:
	queue_redraw()

func blade(angle: float, length: float, width: float, direction: float) -> void:
	var d := Vector2.from_angle(angle)
	var n := d.orthogonal()
	if preview:
		# Bogen und Pfeilspitze zeigen, wohin der Zeiger läuft.
		var progress := clampf(1.0-actor.timer/maxf(0.01,actor.data.warning),0,1) if is_instance_valid(actor) else 1.0
		draw_line(d*HUB,d*length,Color(1,0.27,0.33,0.25+0.4*progress),2+width*progress,true)
		var reach := direction*0.5*progress
		draw_arc(Vector2.ZERO,length*0.72,angle,angle+reach,24,Color("ffad78"),3,true)
		var tip := Vector2.from_angle(angle+reach)*length*0.72
		var ahead := Vector2.from_angle(angle+reach).orthogonal()*-direction
		draw_colored_polygon(PackedVector2Array([tip+ahead*20,tip+ahead.orthogonal()*10,tip-ahead.orthogonal()*10]),Color("ffad78"))
		return
	# Nachzug hinter der Klinge
	for i: int in 9:
		var back := Vector2.from_angle(angle-direction*(i+1)*0.035)
		draw_line(back*HUB,back*length*0.97,Color(1,0.2,0.3,0.2*(1.0-i/9.0)),width*1.1)
	var body := PackedVector2Array([d*HUB,d*length*0.16+n*width*1.2,d*length*0.8+n*width*0.7,d*length,d*length*0.8-n*width*0.7,d*length*0.16-n*width*1.2])
	draw_colored_polygon(body,Color("3a0d1c"))
	body.append(body[0])
	draw_polyline(body,Color("ff4a56"),4,true)
	draw_line(d*(HUB+12),d*length*0.94,Color("ffe2aa"),3,true)
	var ring := d*length*0.62
	draw_circle(ring,width*1.25,Color("3a0d1c"))
	draw_arc(ring,width*1.25,0,TAU,28,Color("ffc861"),3,true)

func _draw() -> void:
	var glow := 0.35 if preview else 0.75
	for r: float in [SHORT+18,SHORT+30]:
		draw_arc(Vector2.ZERO,r,0,TAU,96,Color(1,0.78,0.38,glow*0.6),2,true)
	# Dreizehn Stunden, denn diese Uhr geht falsch.
	for i: int in 13:
		var d := Vector2.from_angle(i*TAU/13-PI*0.5)
		draw_line(d*(SHORT+34),d*(SHORT+(62 if i == 0 else 48)),Color(1,0.78,0.38,glow),6 if i == 0 else 3,true)
	blade(hour,SHORT,WIDTH*1.15,-turn)
	blade(minute,LONG,WIDTH,turn)
	draw_circle(Vector2.ZERO,HUB,Color(0.23,0.05,0.11,glow))
	draw_arc(Vector2.ZERO,HUB,0,TAU,40,Color(1,0.78,0.38,glow),3,true)
