class_name GasLamp
extends Node2D

# Undichte Laterne im Kampfraum. Sie faucht, dann schlägt eine Stichflamme heraus und trifft alles
# im Ring: Elias, aber auch die Gegner. Wer sie hinlockt, spart sich ein paar Hiebe.
# Das Bild ist das Requisit des Gebiets, der Ring am Boden zeigt immer, wie weit sie reicht.
const REACH := 96.0
const HURT := 10
const SCORCH := 40
const WARN := 1.2
const BLAZE := 0.55
const PROPS := ["lamp","candelabra","gaslight"]
const TONES := ["ffae4a","ffb45e","5dffb0"]

var timer := 5.0
var interval := 5.0
var tone := Color(TONES[0])
var prop: CourtProp
var fire: Node2D
var flash: CourtGlow
# Zeit seit der letzten Stichflamme.
var burnt := 9.0
var lit := false
var near := false
# Zuletzt gezeichneter Zustand. Nach einer Stichflamme braucht es noch ein ruhiges Bild.
var drawn := false
var restless := true

# Vor der Wegsuche aufrufen, damit Gegner um den Fuß herumlaufen.
func plant(layout: RoomLayout, viewer: Node2D, area: int) -> void:
	lit = true
	tone = Color(TONES[area])
	z_index = -2
	prop = (load("res://scenes/hub/modules/%s.tscn" % PROPS[area]) as PackedScene).instantiate()
	prop.position = position
	prop.viewer = viewer
	layout.add_child(prop)
	flash = CourtGlow.new()
	flash.radius = 330
	flash.tint = Color(tone,0.0)
	flash.z_index = 3
	add_child(flash)
	fire = Node2D.new()
	fire.z_index = 5
	fire.draw.connect(draw_fire)
	add_child(fire)

# Nach dem Kampf brennt sie ruhig weiter.
func rest() -> void:
	lit = false
	if is_instance_valid(prop):
		prop.sprite.position = Vector2.ZERO
		prop.sprite.modulate = Color.WHITE

func tick(dt: float, hero: Hunter, foes: Array[Revenant]) -> void:
	timer -= dt
	near = position.distance_to(hero.position) <= REACH+DangerGround.NEAR
	if timer > 0:
		return
	burnt = 0.0
	if position.distance_to(hero.position) <= REACH:
		hero.receive(HURT,position.direction_to(hero.position)*160)
	# Kopie: Wer stirbt, verschwindet sofort aus der Liste.
	for foe: Revenant in foes.duplicate():
		if position.distance_to(foe.position) <= REACH:
			foe.receive(SCORCH,position.direction_to(foe.position)*330)
	interval = maxf(2.5,interval-0.45)
	timer = interval

func _process(dt: float) -> void:
	if not is_instance_valid(prop):
		return
	burnt += dt
	var heat := clampf(1.0-timer/WARN,0,1) if lit else 0.0
	var blaze := clampf(1.0-burnt/BLAZE,0,1)
	flash.modulate = Color(tone,minf(1.0,0.35*heat+blaze))
	if lit:
		prop.sprite.position.x = sin(timer*70)*2.5*heat
		var glow := 1.0+0.45*heat+0.8*blaze
		prop.sprite.modulate = Color(glow,glow,glow,prop.sprite.modulate.a)
	# Zwischen zwei Stichflammen steht das Bild still.
	if heat > 0 or blaze > 0 or drawn != lit or restless:
		restless = heat > 0 or blaze > 0
		drawn = lit
		queue_redraw()
		fire.queue_redraw()

func _draw() -> void:
	if prop == null:
		return
	# Ruß und der stehende Ring.
	draw_circle(Vector2.ZERO,REACH*0.86,Color("0a071238"))
	draw_circle(Vector2.ZERO,REACH*0.55,Color("0a071238"))
	if not lit:
		return
	var heat := clampf(1.0-timer/WARN,0,1)
	if heat <= 0:
		for i: int in 16:
			draw_arc(Vector2.ZERO,REACH,i*TAU/16,(i+0.35)*TAU/16,4,Color(tone,0.2),2,true)
		return
	# Dieselbe Sprache wie DangerGround: gedämpft, solange Elias weit weg ist, die Füllung erreicht den Rand beim Schlag.
	draw_circle(Vector2.ZERO,REACH,Color(1,0.3,0.1,0.18 if near else 0.08))
	if near:
		draw_circle(Vector2.ZERO,REACH*heat,Color(1,0.3,0.1,0.1+0.14*heat))
	draw_arc(Vector2.ZERO,REACH,0,TAU,64,Color("ff7a48") if near else Color(1,0.48,0.28,0.38),2.5 if near else 1.5,true)

# Stichflammen, in Bildschirmpixeln gezeichnet, damit sie aufrecht stehen.
func draw_fire() -> void:
	if burnt >= BLAZE:
		return
	var t := burnt/BLAZE
	var fade := 1.0-t
	var high := sin(PI*minf(1.0,0.25+t*0.75))
	fire.draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
	for layer: Array in [[1.0,Color(tone.darkened(0.25),0.5*fade)],[0.68,Color(tone,0.8*fade)],[0.34,Color(1,0.97,0.82,fade)]]:
		var size: float = layer[0]
		for i: int in 14:
			var at := Vector2.from_angle(i*TAU/14+0.2)*REACH*(0.25+0.65*sqrt(t))
			at.y *= WorldView.PROJECTION
			var tall := (52.0+22.0*sin(i*2.4))*high*size
			var wide := (15.0+4.0*cos(i*1.7))*fade*size
			if wide < 0.5 or tall < 1.0:
				continue
			var lean := sin(i*3.1+burnt*16)*7.0
			fire.draw_colored_polygon(PackedVector2Array([at+Vector2(-wide,0),at+Vector2(-wide*0.6+lean*0.4,-tall*0.45),at+Vector2(lean,-tall),at+Vector2(wide*0.7+lean*0.4,-tall*0.4),at+Vector2(wide,0),at+Vector2(0,wide*0.35)]),layer[1])
