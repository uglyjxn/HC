class_name HofRoom
extends PaintedRoom

# Der Hof des Glockenturms. Grundbild ist der leere Hof, jede Station liegt als eigenes Stück darüber (stufen.json aus
# tools/atelier/hof_stufen.py): Bild, Verdecker, Kollision und Licht. show_stage() stellt sie hin.
var stages := {}
# Verdecker und Lichter je Station: was mit ihr kommt und was mit ihr geht.
var parts: Dictionary[String,Array] = {}
var gone: Dictionary[String,Array] = {}
# Sichtbarkeit je Station, 0 bis 1.
var shown: Dictionary[String,float] = {}
var bare: Image
var lit: Image

func plate_file() -> String:
	return "leer.webp"

func _ready() -> void:
	super()
	var extra: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(folder+"/stufen.json"))
	stages = extra.stages
	lit = lightmap
	bare = (load(folder+"/lichtkarte_leer.png") as Texture2D).get_image()
	if bare.is_compressed():
		bare.decompress()
	bare.convert(lit.get_format())
	lightmap = bare.duplicate()
	for id: String in stages:
		var piece := sprite("s_%s.webp" % id,-9)
		piece.scale = pixel()
		piece.position += Vector2(stages[id].at[0],stages[id].at[1])*pixel()
		add_child(piece)
		parts[id] = [piece]
		gone[id] = []
		shown[id] = 0.0
	for item: Dictionary in extra.props:
		add_cover(item)
		gone[item.until].append(covers.back())
	for item: Dictionary in extra.glows:
		var glow := sprite("licht_%s.webp" % item.name,-7)
		glow.scale = pixel()*2.0
		glow.position += Vector2(item.at[0],item.at[1])*pixel()
		glow.material = CourtGlow.shared_material()
		add_child(glow)
		gone[item.until].append(glow)
		glow.set_meta("like",item.like)
		parts[item.until].append(glows[item.like])
	for id: String in stages:
		for cover: Dictionary in covers:
			if cover.name in stages[id].props:
				parts[id].append(cover)
		if id == "coach":
			# Die beiden kleinen Lichthöfe hängen an den Laternen der Kutsche.
			for halo: CourtGlow in halos:
				if halo.radius < 80:
					parts[id].append(halo)
		show_stage(id,0.0)

# Stellt eine Station hin oder nimmt sie weg. Zwischenwerte blenden über.
func show_stage(id: String, amount: float) -> void:
	shown[id] = amount
	for part: Variant in parts[id]:
		fade(part,amount)
	for part: Variant in gone[id]:
		fade(part,1.0-amount)
	for name: String in stages[id].props:
		var body := get_node_or_null("Fuss_"+name) as StaticBody2D
		# Statuen, Urnen und Kisten stehen immer da, nur ihr Licht wechselt.
		if body and name.begins_with({"well":"fountain","coach":"carriage","book":"books"}.get(id,"-")):
			body.collision_layer = 1 if amount > 0 else 0
	var area := Rect2i(Vector2i(stages[id].at[0],stages[id].at[1])/9,Vector2i(stages[id].size[0],stages[id].size[1])/9)
	if amount in [0.0,1.0]:
		lightmap.blit_rect(lit if amount == 1.0 else bare,area,area.position)

func fade(part: Variant, amount: float) -> void:
	if part is Dictionary:
		part.shown = amount
		for strip: Sprite2D in part.strips:
			strip.modulate.a = part.alpha*amount
			strip.visible = amount > 0
	else:
		part.visible = amount > 0
		if part.z_index == -9:
			part.modulate.a = amount

func _process(delta: float) -> void:
	super(delta)
	for id: String in stages:
		for part: Variant in gone[id]:
			if part is Sprite2D:
				part.modulate.a = glows[part.get_meta("like")].modulate.a
	# Der Verdecker blendet sich vor Elias aus, die Station bleibt dabei weggeräumt.
	for cover: Dictionary in covers:
		if cover.has("shown") and cover.shown < 1.0 and cover.shown > 0.0:
			for strip: Sprite2D in cover.strips:
				strip.modulate.a = cover.alpha*cover.shown
