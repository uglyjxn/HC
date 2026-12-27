extends "res://tools/capture_forms.gd"

# Gestapelte Umbauten als Bilder nach user://stapel_<name>_<n>.png, je Waffe mehrere:
# <godot> --path . --fixed-fps 60 res://tools/capture_combos.tscn -- sabre|spear|gun|door
const CROWD := [Vector2(250,0),Vector2(330,90),Vector2(330,-90),Vector2(430,10),Vector2(-240,40)]

# Nur diese Augments und neue Ziele. Bilder nach so vielen Bildern ab dem Tastendruck. held unter 0: alle so viele neu drücken.
func stack(title: String, ids: Array, action: String, held: int, moments: Array, places := CROWD, form := "") -> void:
	wear(form if form else hero.attack.weapon.family)
	room.build.executor.reset_room()
	for id: String in ids:
		room.build.active.append(room.build.make_entry(load("res://data/augments/%s.tres" % id)))
	room.build.rebuild()
	hero.dash.charges = hero.dash.maximum
	hoard(places,9000,["revenant","grave_guard"],20.0)
	get_tree().current_scene.view.snap()
	get_tree().current_scene.hud.banner.offset.y = -500
	await wait(30)
	Input.action_press(action)
	var last: int = moments.max()
	for i: int in last+1:
		if i == held or (held < 0 and i % -held == 3):
			Input.action_release(action)
		elif held < 0 and i % -held == 0:
			Input.action_press(action)
		if i in moments:
			await RenderingServer.frame_post_draw
			get_viewport().get_texture().get_image().save_png("user://stapel_%s_%03d.png" % [title,i])
		await wait(1)
	Input.action_release(action)
	await wait(40)

func sabre() -> void:
	await stack("luftschnitt",["air_cut"],"attack",3,[12,18,24])
	await stack("rueckhand",["backhand"],"attack",3,[4,8,12])
	await stack("klingensturm",["air_cut","double_edge","splinter","homecoming"],"attack",60,[30,44,58,72])
	await stack("klingenkreuz",["throwing_sabre","splinter","long_blade","homecoming"],"special",4,[16,24,32,44])

func spear() -> void:
	await stack("dreizack",["trident"],"attack",3,[4,7,10])
	await stack("speerfaecher",["trident","javelin","fork"],"attack",60,[14,24,34,48,60])
	await stack("lanzenregen",["rain","fork"],"special",4,[50,65,80,95])

func gun() -> void:
	await stack("drehlauf",["autofire","breech"],"attack",60,[20,34,48])
	await stack("schrapnell",["autofire","silver_slugs","shrapnel","breech"],"attack",70,[20,34,48,62])
	await stack("flammen",["autofire","breech","buckshot"],"attack",70,[30,45,60],CROWD,"dragon")

func door() -> void:
	await stack("beben",["quake","double_knock","echo_chamber"],"attack",50,[18,28,40,56,70])
	await stack("drei_schilde",["three_shields","great_portal"],"special",14,[24,32,42,54])
	await stack("glassturm",["stained_glass","quake","double_knock"],"attack",-26,[62,68,74,80,86,92])
