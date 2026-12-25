extends Node2D
const moon:=Color("86f7ec")
# Gebaute Stationen aus tools/atelier/sprites.py: Bild und Fußpunkt über der Unterkante in Bildschirmpixeln.
const STANDS:={1:[preload("res://assets/hub/rack.png"),110.0],2:[preload("res://assets/hub/bell.png"),110.0]}
var kind:=0
var time:=0.0
var viewer:Hunter
func _process(delta:float)->void:
	time+=delta
	if viewer:
		var d:=viewer.position-position
		modulate.a=move_toward(modulate.a,.36 if absf(d.x)<93 and d.y<0 and d.y>-285 else 1.0,delta*5)
	queue_redraw()

# Zeichnet die Station mit dem Fußpunkt bei at.
func stand(at:Vector2)->void:
	var art:Texture2D=STANDS[kind][0]
	var extent:=art.get_size()*.5
	draw_texture_rect(art,Rect2(at-Vector2(extent.x*.5,extent.y-STANDS[kind][1]),extent),false,Color(1.5,1.45,1.55) if kind==1 else Color.WHITE)

func _draw()->void:
	stand(Vector2.ZERO)
	for i in 18:
		var t:=fposmod(time*.24+i*.137,1)
		draw_circle(Vector2(sin(i*12.7+t)*87,44-t*190),1+i%2,Color(moon,sin(t*PI)*.74))
