class_name PowerBody
extends Node2D

# Sichtbarer Körper eines Segens: Axt, Krähe, Eiszapfen, Feuerrad, Donnerwelle, Blitzbogen, Eisbahn, Glutstein.
# Bewegung und Treffer rechnet WildPowers, das Bild zeigt FxSkin.
var kind := "axe"
var tone := Color.WHITE
var heading := Vector2.RIGHT
# Nur für Blitzbogen und Eisbahn: Weg vom Start zum Ziel.
var reach := Vector2.ZERO
# Fallhöhe in Bildpunkten.
var height := 0.0
# Über 0 verschwindet der Körper nach dieser Zeit von selbst.
var life := 0.0
# Schneeball: wächst beim Rollen und trifft entsprechend härter.
var size := 1.0
# Fällt von oben und zeigt dabei nach unten.
var falling := false
# Geisterwolf: läuft er gerade?
var moving := false
var age := 0.0
var skin: FxSkin
# Nur für die Eisbahn.
var spikes: Array[Sprite2D] = []


# Ein Material für alle leuchtenden Körper. Es bleibt immer bestehen: Sonst verwirft Godot den Shader mit
# dem letzten Körper und übersetzt ihn beim nächsten Wurf neu, das Bild bleibt dann kurz stehen.
static var unlit: CanvasItemMaterial

static func unlit_material() -> CanvasItemMaterial:
	if unlit == null:
		unlit = CanvasItemMaterial.new()
		unlit.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	return unlit

func _ready() -> void:
	z_index = 2
	if kind == "warm":
		# Mit Licht übersetzt Godot die Shader ein zweites Mal, sonst beim ersten Treffer.
		var lamp := PointLight2D.new()
		lamp.texture = CourtGlow.shared_texture()
		lamp.texture_scale = 4
		lamp.energy = 0.004
		lamp.range_z_max = 2
		add_child(lamp)
		# Der Lichtfleck, den jeder Treffer auf den Boden wirft.
		var pool := Polygon2D.new()
		pool.polygon = PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)])
		pool.color = Color(1,1,1,0.004)
		pool.material = CourtGlow.shared_material()
		add_child(pool)
		# Der Shader für Schweife, Blitze und Explosionen.
		FxSkin.prepare(get_parent())
		FxSkin.picture(self,"tail",Color.WHITE).modulate.a = 0.004
	else:
		# Fliegt im Physiktakt, gezeigt wird die Bewegung in jedem Bild.
		physics_interpolation_mode = PHYSICS_INTERPOLATION_MODE_ON
		reset_physics_interpolation()
	if kind in ["warm","ice"]:
		# Leuchtet von selbst, sonst verschluckt das Raumlicht das Eis.
		material = unlit_material()
	# Aufrecht trotz gestauchter Welt.
	if kind not in ["wave","arc","ice"]:
		scale.y = 1.0/WorldView.PROJECTION
	skin = FxSkin.dress(self,kind,tone if tone != Color("efc686") else Color("ffd27a"))

func _process(dt: float) -> void:
	age += dt
	if life > 0 and age >= life:
		queue_free()
		return
	queue_redraw()

# Blickrichtung auf dem Bildschirm, weil die Welt gestaucht gezeichnet wird.
func seen() -> Vector2:
	return Vector2(heading.x,heading.y*WorldView.PROJECTION).normalized()

# Verschwindet gegen Ende der Lebenszeit.
func fade(seconds := 0.2) -> float:
	return clampf((life-age)/seconds,0,1) if life > 0 else 1.0

func _draw() -> void:
	match kind:
		"warm": warm()
		"ice": ice()
		"arc","wave","guard": pass
		_:
			var wide: float = {"tornado":52,"serpent":46,"paw":60,"hammer":40,"anvil":44,"wheel":34,"statue":26,"hand":34,"wolf":34,"stone":34,"phoenix":26,"snowball":24*size}.get(kind,20)
			draw_set_transform(Vector2.ZERO,0,Vector2(1,0.42))
			draw_circle(Vector2.ZERO,wide,Color(0,0,0,0.3))

# Zeichnet fast unsichtbar alles, was leuchtende Körper brauchen, damit der erste Wurf im Kampf nicht ruckelt.
# Zählt gezeichnete Bilder statt Sekunden, das Laden des Raums dauert länger als jede Frist.
var drawn := 0
func warm() -> void:
	var faint := Color(1,1,1,0.004)
	draw_rect(Rect2(0,0,2,2),faint)
	draw_circle(Vector2.ZERO,2,faint)
	draw_polyline(PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)]),faint,2,true)
	draw_colored_polygon(PackedVector2Array([Vector2.ZERO,Vector2(3,0),Vector2(3,3)]),faint)
	drawn += 1
	if drawn > 20:
		queue_free()

func ice() -> void:
	# Friert in einer Fünftelsekunde vom Start bis zum Ziel zu.
	# Im ersten Bild hat die Bahn noch keine Fläche.
	if age <= 0 or reach.is_zero_approx():
		return
	var way := reach.normalized()
	var side := way.orthogonal()
	var width := WildPowers.LANE_WIDTH
	var full := reach.length()+width*1.2
	var grown := full*minf(1,age/0.2)
	var top := PackedVector2Array()
	var low := PackedVector2Array()
	for i: int in 11:
		var at := way*(grown*i/10.0-width*0.6)
		var bulge := sqrt(maxf(0.08,1.0-pow(absf(i-5)/5.0,6)))
		top.append(at-side*width*bulge*(0.86+0.2*sin(i*5.1)))
		low.append(at+side*width*bulge*(0.86+0.2*sin(i*3.7+2)))
	var edge := top.duplicate()
	low.reverse()
	edge.append_array(low)
	low.reverse()
	draw_colored_polygon(edge,Color(tone.lerp(Color("2f5f9c"),0.45),0.55))
	# Helle Bruchflächen und Risse statt eines glatten Balkens.
	for i: int in range(1,10,2):
		var mid := top[i].lerp(low[i],0.35+0.3*(0.5+0.5*sin(i*2.3)))
		draw_colored_polygon(PackedVector2Array([top[i-1].lerp(low[i-1],0.12),top[i+1].lerp(low[i+1],0.12),mid]),Color(tone.lerp(Color.WHITE,0.5),0.38))
		draw_polyline(PackedVector2Array([top[i-1].lerp(low[i-1],0.12),mid,low[i+1].lerp(top[i+1],0.15)]),Color(1,1,1,0.55),1.6,true)
	edge.append(edge[0])
	draw_polyline(edge,FxSkin.INK,11,true)
	draw_polyline(edge,tone.lerp(Color.WHITE,0.45),4.5,true)
	# Zacken wachsen am Rand hoch, sobald das Eis dort angekommen ist.
	if spikes.is_empty():
		for i: int in 6:
			spikes.append(FxSkin.picture(self,"shards",tone))
			spikes[i].frame = i%3
			spikes[i].offset = Vector2(0,-42)
	for i: int in 6:
		spikes[i].position = (top if i%2 else low)[1+int(i*1.7)]
		spikes[i].scale = Vector2(1,1.0/WorldView.PROJECTION)*FxSkin.PIXEL*(0.55+0.15*(i%3))*minf(1,age/0.25)
