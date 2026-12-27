class_name PaintedAir
extends Node2D

# Wetter und Luft der gemalten Räume: Schnee, Nebel und Mondstrahlen über der Altstadt, Staub im Kerzenlicht
# der Katakomben, grüner Dunst und Tropfen in den Sielen. Schnee, Nebel und Staub rechnet air.gdshader.
# Anders als Figuren und Räume absichtlich ohne Tusche: weich, mit Tiefe und vom Licht des Raums gefärbt.
const LOOKS := {
	"old_town": {"fog_tint": Color("5f7fa8"), "fog": 0.62, "beams": 0.30, "fleck_tint": Color("e6f0ff"), "flecks": 1.0, "falling": 1.0},
	"catacombs": {"fog_tint": Color("6a4a3a"), "fog": 0.42, "beams": 0.0, "fleck_tint": Color("ffc47a"), "flecks": 0.8, "falling": 0.0},
	"sewers": {"fog_tint": Color("3f8a78"), "fog": 0.66, "beams": 0.0, "fleck_tint": Color("b8ffe0"), "flecks": 0.45, "falling": 0.0}
}
const DROPS := {"old_town": 0, "catacombs": 8, "sewers": 26}
const WET := Color("a8e8e0")
# Ein Material für alle Räume, sonst übersetzt Godot den Shader bei jedem Raumwechsel neu.
static var paint: ShaderMaterial
var region := "old_town"
var time := randf()*50.0
var blown := 0.0
var box := Rect2()
var outline := PackedVector2Array()
var drops := 0

func _ready() -> void:
	z_index = 8
	var room := get_parent() as PaintedRoom
	box = room.camera_bounds()
	outline = room.outline
	drops = roundi(DROPS[region]*clampf(box.get_area()/5.0e6,1.0,2.4))
	if paint == null:
		paint = ShaderMaterial.new()
		paint.shader = preload("res://district/air.gdshader")
		paint.set_shader_parameter("noise",preload("res://assets/effects/dunst.png"))
	for key: String in LOOKS[region]:
		paint.set_shader_parameter(key,LOOKS[region][key])
	var lights: Texture2D = load(room.folder+"/lichtkarte.png")
	var flat := Vector2(1,WorldView.PROJECTION)*WorldView.ZOOM
	var at := room.start()*flat
	var size := lights.get_size()*9.0*room.pixel()*flat
	paint.set_shader_parameter("lights",lights)
	paint.set_shader_parameter("lights_box",Vector4(at.x,at.y,size.x,size.y))
	var veil := ColorRect.new()
	veil.material = paint
	veil.mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Größer als der Kamerabereich, damit auch beim Wackeln kein Rand zu sehen ist.
	veil.position = box.position-Vector2(1200,1200)
	veil.size = box.size+Vector2(2400,2400)
	veil.show_behind_parent = true
	add_child(veil)

func _process(delta: float) -> void:
	time += delta
	# Böen kommen und gehen, der Weg wächst mit ihrer Stärke.
	var gust := clampf(0.4+0.4*sin(time*0.23)+0.25*sin(time*0.71+1.0),0.0,1.0)
	blown += delta*(0.35+1.1*gust)
	paint.set_shader_parameter("clock",time)
	paint.set_shader_parameter("blown",blown)
	paint.set_shader_parameter("gust",gust)
	paint.set_shader_parameter("view",get_viewport_rect().size)
	paint.set_shader_parameter("corner",-get_viewport().canvas_transform.origin)
	if drops > 0:
		queue_redraw()

# Tropfen fallen als feiner Faden und laufen auf dem Boden als zwei Ringe aus.
func _draw() -> void:
	for i: int in drops:
		var beat := time*0.6+i*0.37
		var t := fposmod(beat,1.0)
		var turn := floori(beat)
		var at := box.position+Vector2(fposmod(sin(turn*12.9+i*78.2)*4375.5,1.0),fposmod(sin(turn*39.3+i*11.1)*2731.7,1.0))*box.size
		if not Geometry2D.is_point_in_polygon(at,outline):
			continue
		if t < 0.4:
			var high := (0.4-t)*1500
			draw_polyline_colors(PackedVector2Array([at-Vector2(0,high+60),at-Vector2(0,high)]),PackedColorArray([Color(WET,0),Color(WET,0.55)]),1.6,true)
		else:
			var ring := (t-0.4)/0.6
			draw_arc(at,3+ring*30,0,TAU,28,Color(WET,0.42*pow(1-ring,1.5)),1.4,true)
			if ring > 0.2:
				draw_arc(at,(ring-0.2)*22,0,TAU,20,Color(WET,0.28*(1-ring)),1.2,true)
