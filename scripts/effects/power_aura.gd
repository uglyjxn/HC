class_name PowerAura
extends Node2D

# Ringe zu Elias' Füßen: Galopp in Wodans, Hitze in Brigids und Trommelschläge in Morrígans Farbe.
# So steht der Aufbau dort, wo man ohnehin hinsieht, und nicht im HUD.
const Seal := preload("res://district/seal.gd")
var powers: WildPowers
var turn := 0.0

func _ready() -> void:
	z_index = -1

func _process(dt: float) -> void:
	turn += dt
	queue_redraw()

func _draw() -> void:
	if powers.build.stat("gallop") > 0 and powers.gallop > 0.05:
		gauge(38,powers.gallop,Seal.tone("Wodan"))
		if powers.gallop >= 1:
			var back := -powers.hero.velocity.normalized()
			for i: int in 5:
				var side := back.orthogonal()*(i-2)*13
				var start := back*(30+fmod(turn*260+i*37,60))+side
				draw_line(start,start+back*38,Color(Seal.tone("Wodan"),0.55),3,true)
	if powers.build.stat("heat") > 0 and powers.heat > 0.03:
		gauge(46,powers.heat,Seal.tone("Brigid").lerp(Color("fff0b0"),powers.heat*0.5))
	if powers.drum > 0:
		for i: int in powers.drum:
			var at := Vector2.from_angle(TAU*i/WildPowers.DRUM_LIMIT-PI*0.5)*54
			draw_line(at,at*1.16,Color(Seal.tone("Morrígan"),0.9),3.5,true)
	if powers.bear > 0:
		draw_arc(Vector2.ZERO,62,0,TAU*clampf(powers.bear/8.0,0,1),48,Color(Seal.tone("Veles"),0.7),3,true)

func gauge(radius: float, share: float, tone: Color) -> void:
	draw_arc(Vector2.ZERO,radius,0,TAU,48,Color(tone,0.16),4,true)
	draw_arc(Vector2.ZERO,radius,-PI*0.5,-PI*0.5+TAU*share,48,Color(tone,0.85 if share < 1 else 1.0),4 if share < 1 else 6,true)
