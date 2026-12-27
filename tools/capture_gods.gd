extends "res://tools/capture_forms.gd"

# Neue Segen in Aktion, je Gott mehrere mit Untertitel:
# <godot> --path . --write-movie film.avi --fixed-fps 60 res://tools/capture_gods.tscn -- wodan|perun|morrigan|perchta|veles|brigid
const CROWD: Array = [Vector2(120,0),Vector2(180,60),Vector2(190,-60),Vector2(270,10)]

func blessed(caption: String, ids: Array, places: Array = CROWD, life := 900, still := 20.0) -> void:
	await scene(caption,[],places,life,still)
	for id: String in ids:
		room.build.equip(room.build.make_entry(load("res://data/blessings/%s.tres" % id),1),true)
	hero.dash.charges = hero.dash.maximum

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

# Alle Filme zeigen den Säbel.
func wear(id: String, augment := "") -> void:
	super("sabre" if has_method(id) else id,augment)

func call_god(seconds: int) -> void:
	room.build.charge = 100
	room.build.call_power()
	await wait(seconds)

func wodan() -> void:
	await blessed("Geisterspeere:  jeder Schlusshieb",["spear_echo"])
	await combo(3,22)
	await wait(30)
	await blessed("Windhose:  Spezial",["whirlwind"])
	await press("special",130)
	await blessed("Speersturm:  Anrufung",["spear_storm"])
	await call_god(110)

func perun() -> void:
	await blessed("Himmelshammer:  jeder vierte Treffer",["sky_hammer"],[Vector2(75,-25),Vector2(75,30),Vector2(120,0),Vector2(230,50)])
	await combo(5,20)
	await wait(25)
	await blessed("Funkenflug:  Dash",["spark_flight"])
	await dash(Vector2.LEFT)
	await wait(70)
	await blessed("Gewitteranker:  Kette",["storm_anchor"])
	await press("cast",100)

func morrigan() -> void:
	await blessed("Rabenhieb:  jeder Schlusshieb",["raven_strike"])
	await combo(3,22)
	await wait(50)
	await blessed("Seelenernte:  jeder Kill springt weiter",["soul_harvest"],[Vector2(90,0),Vector2(190,60),Vector2(260,-50),Vector2(330,20),Vector2(380,-70)],15)
	await press("attack",120)
	await blessed("Krähensturm:  Anrufung",["crow_storm"])
	await call_god(170)

func perchta() -> void:
	await blessed("Lawine:  Spezial",["snowball"],[Vector2(150,0),Vector2(230,20),Vector2(330,-10)])
	await press("special",90)
	await blessed("Eisfigur:  Dash",["ice_statue"],[Vector2(60,40),Vector2(70,-40),Vector2(110,0)])
	await dash(Vector2.LEFT)
	await wait(80)
	await blessed("Eispanzer + Zapfenregen:  Kette",["snow_guard","icicle_fall"])
	await press("cast",100)

func veles() -> void:
	await blessed("Bärentatze + Wolfsrudel:  Spezial",["bear_paw","wolves"])
	await press("special",110)
	await blessed("Vipernwurf:  jeder Schlusshieb",["vipers"])
	await combo(3,22)
	await wait(60)
	await blessed("Weltenschlange:  Anrufung",["world_snake"])
	await call_god(140)

func brigid() -> void:
	await blessed("Schmiedehammer:  jeder Schlusshieb",["forge_hammer"])
	await combo(3,22)
	await wait(35)
	await blessed("Amboss:  Kette",["anvil"])
	await press("cast",80)
	await blessed("Drachenatem:  Anrufung",["dragon_breath"])
	await call_god(150)

# Ladungen, Resets und Boni ohne Grenze mit dem Säbel.
func endless() -> void:
	await scene("Da capo:  Spezial, gleich noch einmal",["da_capo"],CROWD,900)
	await press("special",34)
	await press("special",60)
	await scene("Schlussapplaus:  Spezial tötet und ist sofort wieder da",["ovation"],[Vector2(80,0),Vector2(60,60),Vector2(90,-50),Vector2(150,20)],20)
	await press("special",40)
	hoard([Vector2(90,10),Vector2(70,-60)],20,["revenant"],20.0)
	await press("special",60)
	await scene("Klingensturm + Fliegende Klinge:  Dash, Angriff, Spezial",["flurry","air_cut"],CROWD,900)
	await dash()
	await press("attack",26)
	await press("special",130)
