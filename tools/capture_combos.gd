extends "res://tools/capture_forms.gd"

# Combos aus Augments in Aktion, je Waffe mehrere mit Untertitel:
# <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_combos.tscn -- sabre|spear|gun|door

# Nur diese Augments, neue Ziele, Untertitel mit Namen und Tastenfolge.
func scene(caption: String, ids: Array, places: Array, life := 500, still := 20.0) -> void:
	wear(hero.attack.weapon.family)
	room.build.executor.reset_room()
	for id: String in ids:
		room.build.equip(room.build.make_entry(load("res://data/augments/%s.tres" % id)),true)
	hero.dash.charges = hero.dash.maximum
	hero.ammo = Hunter.MAX_AMMO
	hoard(places,life,["revenant"],still)
	get_tree().current_scene.view.snap()
	get_tree().current_scene.hud.banner.offset.y = -500
	get_tree().current_scene.hud.say(caption,5)
	await wait(26)

func dash(way := Vector2.RIGHT) -> void:
	walk(way,8)
	await wait(1)
	await press("dash",12)

func sabre() -> void:
	await scene("Offene Wunden + Haken und Hieb:  Kette, Angriff, Angriff, Schlusshieb",["open_wounds","hook_cut"],[Vector2(290,20)],900)
	await press("cast",24)
	await combo(3,20)
	await wait(35)
	await scene("Geisterklingen + Henkershieb:  Schlusshiebe sammeln, Spezial",["ghost_blades","headsman"],[Vector2(110,0),Vector2(150,50),Vector2(190,-40)],900)
	for i: int in 3:
		look(400,-160+i*160)
		await combo(2,24)
		await wait(8)
	await press("special",60)
	await scene("Seitenwechsel + Gnadenstoß:  hindurch dashen, Angriff",["cross_step","coup"],[Vector2(80,0),Vector2(330,20)],110)
	await dash()
	look(-300)
	await press("attack",26)
	look(300,20)
	await dash()
	await press("attack",45)

func spear() -> void:
	await scene("Schaschlik + Heugabel:  Kette, Angriff",["shish","pitchfork"],[Vector2(270,0),Vector2(330,10),Vector2(400,-10)],400)
	await press("cast",26)
	await press("attack",55)
	await scene("Blitzableiter + Nähmaschine:  Spezial, Angriff halten",["rod","sewing"],[Vector2(130,0),Vector2(200,10),Vector2(280,0)],1400)
	await press("special",52)
	await hold("attack",110)
	await wait(10)
	await scene("Schattenlanze + Lanzenregen:  Dash, Angriff, Angriff, Spezial",["phantom","rain","triple"],[Vector2(230,0),Vector2(270,60),Vector2(270,-60)],600)
	await dash()
	await combo(3,22)
	await press("special",90)

func gun() -> void:
	await scene("Pulverfass + Tretmine:  Kill, dann aufs Fass schießen",["powder_keg","trip_mine"],[Vector2(200,0),Vector2(290,50),Vector2(300,-50),Vector2(380,0)],150)
	room.enemies[0].health.current = 10
	await press("attack",30)
	await press("attack",50)
	await scene("Raketensprung + Schneller Zug:  Dash, Angriff, Dash, Angriff",["rocket_jump","fast_hands","hot_shells"],[Vector2(150,0),Vector2(210,60),Vector2(260,-60)],700)
	for way: Vector2 in [Vector2.RIGHT,Vector2.LEFT,Vector2.RIGHT]:
		await dash(way)
		await press("attack",22)
	await wait(20)
	await scene("Aus der Hüfte + Zielwasser:  Angriff, Spezial, Angriff",["quickdraw","tracer","ricochet"],[Vector2(170,0),Vector2(240,60),Vector2(240,-60)],900)
	await press("attack",22)
	await hold("special",22)
	await wait(30)
	await press("attack",45)

func door() -> void:
	await scene("Geistertür + Squash:  Schlusshieb, dann im Rückflug treffen",["ghost_door","squash","tithe"],[Vector2(110,0)],1500)
	await combo(3,28)
	await combo(5,24)
	await wait(20)
	await scene("Große Glocke + Buntglas:  Angriff, Angriff, Schlusshieb, Spezial",["big_bell","stained_glass"],[Vector2(110,0),Vector2(170,60),Vector2(180,-60)],900)
	await combo(3,28)
	await press("special",70)
	await scene("Türsteher + Abrissbirne:  Kette, Angriff",["bouncer","wrecking"],[Vector2(270,0),Vector2(340,30),Vector2(400,-20)],900)
	await press("cast",30)
	await press("attack",60)
