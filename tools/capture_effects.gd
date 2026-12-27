extends "res://tools/capture_gods.gd"

# Alle Geschosse, Augment-Körper und Explosionen nacheinander:
# <godot> --path . --write-movie film.avi --fixed-fps 30 res://tools/capture_effects.tscn -- shots|bodies|calls
func title(text: String) -> void:
	print("SZENE ",Engine.get_process_frames()," ",text)

func scene(caption: String, ids: Array, places: Array, life := 500, still := 20.0) -> void:
	await super(caption,ids,places,life,still)
	get_tree().current_scene.hud.hide()

# Hier darf jede Waffe gezeigt werden, nicht nur der Säbel.
func wear(id: String, _augment := "") -> void:
	room.build.active.clear()
	room.build.rebuild()
	hero.attack.weapon = GameState.weapon_named(id if id in ["spear","gun","door"] else "sabre")
	hero.attack.refresh()
	hero.attack.cooldown = 0
	home()
	look(400)

const FAR: Array = [Vector2(330,0),Vector2(370,95),Vector2(380,-95),Vector2(450,20)]

func fan(kind: String, patron: String, count: int, spread: float, traits := {}) -> void:
	room.build.divine.fan(kind,patron,count,spread,40,traits)

func shots() -> void:
	RNG.cosmetic.seed = 5
	wear("sabre")
	await scene("",["ghost_blades"],FAR,9000)
	title("Geisterklingen (Säbel)")
	for i: int in 3:
		room.build.combos.place("blade",hero.position+Vector2(210+i*35,-95+i*95),12.0)
		await wait(5)
	await wait(16)
	for prop: ForgeProp in room.build.combos.props:
		prop.homing = true
	await wait(16)
	await scene("",["flurry"],[Vector2(110,30),Vector2(-100,-50),Vector2(330,0)],9000)
	title("Klingensturm (Säbel)")
	room.build.combos.flurry = 3.0
	for i: int in 3:
		room.build.combos.place("orbit",hero.position,3.0).uses = i
	await wait(46)
	room.build.combos.flurry = 0.0
	await wait(3)
	wear("spear")
	await scene("",["rain"],[Vector2(230,-60),Vector2(330,40)],9000)
	title("Lanzenregen (Silberlanze)")
	room.build.combos.rain()
	await wait(46)
	await scene("",["rod"],[Vector2(130,0),Vector2(220,-20),Vector2(310,10)],9000)
	title("Blitzableiter (Silberlanze)")
	room.build.combos.place("rod",hero.position+Vector2(330,60),6.0)
	await wait(8)
	for i: int in 3:
		room.build.combos.arc(room.enemies[0].position,hero.position+Vector2(335,60))
		await wait(13)
	wear("gun")
	await scene("",["powder_keg","trip_mine"],[Vector2(330,30),Vector2(250,-90),Vector2(370,100)],9000)
	title("Pulverfass und Tretmine (Bockbüchse)")
	var keg := room.build.combos.place("keg",hero.position+Vector2(270,20),14.0) as ForgeProp
	room.build.combos.place("mine",hero.position+Vector2(150,-85),14.0)
	await wait(24)
	room.build.combos.ignite(keg)
	await wait(28)
	wear("door")
	await scene("",["church_glass"],FAR,9000)
	title("Kirchenglas (Domschild)")
	for turn: int in 3:
		for i: int in 4:
			var way := hero.facing.rotated((i-1.5)*0.3)
			room.build.powers.hurl(hero.position+way*30,way,30,"glass",0.5)
		await wait(15)
	wear("sabre")
	await blessed("",[],FAR,9000)
	title("Geisterspeere (Wodan)")
	for i: int in 3:
		fan("spear","Wodan",1,0,{"speed":1050.0,"left":0.75,"radius":40.0,"force":0.0})
		await wait(15)
	await blessed("",[],[Vector2(130,20),Vector2(-120,-40),Vector2(300,0)],9000)
	title("Kreisende Äxte (Perun)")
	room.build.powers.axe_left = 1.6
	for i: int in 2:
		room.build.powers.axes.append(room.build.powers.body("axe","Perun",hero.position))
	await wait(50)
	await blessed("",[],FAR,9000)
	title("Eiszapfen (Perchta)")
	for i: int in 3:
		fan("icicle","Perchta",3,0.6,{"speed":820.0})
		await wait(16)
	await blessed("",[],FAR,9000)
	title("Feuerbälle (Brigid)")
	for i: int in 3:
		fan("fireball","Brigid",2,0.45,{"speed":620.0,"single":true,"burst":90.0})
		await wait(17)
	await wait(8)
	await blessed("",[],FAR,9000)
	title("Vipern (Veles)")
	for i: int in 2:
		for side: float in [-1.0,1.0]:
			room.build.divine.hunt("snake","Veles",hero.position,hero.facing.rotated(side*0.7),40,3)
		await wait(28)
	await blessed("",["crow_storm"],[Vector2(200,0),Vector2(290,90),Vector2(280,-90)],9000)
	title("Krähen (Morrígan)")
	call_power()
	await wait(56)
	await blessed("",[],[Vector2(430,0),Vector2(400,150),Vector2(400,-150)],9000)
	title("Gegnergeschosse")
	for turn: int in 3:
		for i: int in 3:
			var shot := EnemyProjectile.new()
			hero.get_parent().add_child(shot)
			shot.launch(room.enemies[i],room.enemies[i].position.direction_to(hero.position+Vector2(0,(i-1)*50)))
		await wait(18)
	await wait(20)
	title("Ende")

func bodies() -> void:
	RNG.cosmetic.seed = 5
	wear("spear")
	await scene("",["rope"],FAR,9000)
	title("Lanzenwurf (Silberlanze)")
	await press("special",60)
	wear("door")
	await scene("",[],FAR,9000)
	title("Schildwurf (Domschild)")
	await press("special",56)
	await scene("",["ghost_door"],[Vector2(110,0),Vector2(120,50)],9000)
	title("Geistertür (Domschild)")
	for way: Vector2 in [Vector2.RIGHT,Vector2(1,1).normalized(),Vector2.DOWN]:
		var prop := room.build.combos.place("door",hero.position+way*190,1.2)
		prop.aim = way
		await wait(12)
	await wait(24)
	wear("gun")
	await scene("",[],FAR,9000)
	title("Schuss und Treffer (Bockbüchse)")
	await press("attack",22)
	await press("attack",22)
	await press("special",30)
	wear("sabre")
	await scene("",["red_thread"],[Vector2(190,40),Vector2(260,-70)],9000)
	title("Hiebe und Roter Faden (Säbel)")
	room.build.combos.place("thread",hero.position,6.0).host = room.enemies[0].get_instance_id()
	room.build.combos.threaded[room.enemies[0].get_instance_id()] = 6.0
	await combo(3,16)
	await wait(12)
	await blessed("",[],FAR,9000)
	title("Rabenfedern und Druckwelle")
	fan("feather","Morrígan",7,1.3,{"speed":880.0})
	await wait(22)
	for patron: String in ["Wodan","Perun"]:
		room.build.powers.throw("wave",patron,hero.position,hero.facing,{"speed":640.0,"left":0.75,"amount":20,"radius":44.0})
		await wait(20)
	await blessed("",[],FAR,9000)
	title("Feuerrad und Glutsteine (Brigid)")
	room.build.powers.throw("wheel","Brigid",hero.position+hero.facing*30,hero.facing,{"speed":430.0,"left":1.6,"amount":20,"radius":46.0,"again":0.5,"bounce":true,"force":100.0})
	for i: int in 3:
		room.build.powers.stones.append({"wait":0.3+i*0.2,"left":0.45,"index":i,"at":Vector2.ZERO,"radius":90.0,"amount":20,"node":null})
	await wait(56)
	await blessed("",[],FAR,9000)
	title("Sargdeckel (Trophäe) und Eisbahn (Perchta)")
	hero.dash.direction = Vector2(0.9,0.44)
	room.build.powers.lay_ice(0.2,1.5)
	room.build.powers.throw("lid","",hero.position,hero.facing,{"speed":520.0,"left":1.6,"amount":20,"radius":38.0,"homing":6.0,"again":0.35,"ghostly":true})
	await wait(50)
	await blessed("",[],[Vector2(420,10)],9000)
	title("Frost, Gift und Glut am Boden")
	for i: int in 3:
		room.build.executor.show_area(hero.position+Vector2(130+i*165,[60,-70,60][i]),95,1.7,Color(["79dcff","95cb62","ff7846"][i]),["frost","poison","burn"][i])
	await wait(56)
	title("Ende")

func calls() -> void:
	RNG.cosmetic.seed = 5
	wear("sabre")
	await blessed("",[],FAR,9000)
	title("Windhose (Wodan)")
	room.build.powers.throw("tornado","Wodan",hero.position+hero.facing*60,hero.facing,{"speed":150.0,"left":2.2,"amount":20,"radius":78.0,"again":0.35,"homing":2.5,"drag":150.0})
	await wait(60)
	await blessed("",[],FAR,9000)
	title("Himmelshammer (Perun) und Amboss (Brigid)")
	room.build.divine.fall("hammer","Perun",hero.position+Vector2(180,-50),0,20,95,260,true)
	await wait(26)
	room.build.divine.fall("anvil","Brigid",hero.position+Vector2(320,60),0,20,120,320)
	await wait(34)
	await blessed("",[],FAR,9000)
	title("Schmiedehammer und Phönix (Brigid)")
	for i: int in 3:
		room.build.divine.erupt(hero.position+Vector2(140+i*95,0),20)
		await wait(4)
	await wait(12)
	room.build.divine.hunt("phoenix","Brigid",hero.position,Vector2(0.3,-1).normalized(),20,1,115.0)
	await wait(34)
	await blessed("",["wolves"],[Vector2(230,20),Vector2(330,-70),Vector2(260,110)],9000)
	title("Geisterwölfe und Bärentatze (Veles)")
	await wait(40)
	room.build.divine.fall("paw","Veles",hero.position+Vector2(250,20),0,20,130,300)
	await wait(28)
	await blessed("",[],FAR,9000)
	title("Weltenschlange und Knochenhand (Veles)")
	room.build.divine.fall("serpent","Veles",hero.position+Vector2(300,40),0,20,130,300)
	await wait(24)
	room.build.powers.body("hand","Veles",hero.position+Vector2(150,40)).life = 0.8
	await wait(28)
	await blessed("",[],FAR,9000)
	title("Seelen und Schattenbild (Morrígan)")
	for i: int in 3:
		room.build.divine.hunt("ghost","Morrígan",hero.position,hero.facing.rotated((i-1)*0.9),20,1,60.0)
	room.build.divine.decoy(hero.position+Vector2(-70,60),20,120)
	await wait(46)
	await blessed("",["snow_guard"],FAR,9000)
	title("Eispanzer, Schneeball und Eisfigur (Perchta)")
	await wait(16)
	room.build.powers.throw("snowball","Perchta",hero.position+hero.facing*30,hero.facing,{"speed":420.0,"left":1.3,"amount":20,"radius":30.0,"force":200.0,"grow":1.0})
	room.build.powers.body("statue","Perchta",hero.position+Vector2(110,90)).life = 0.9
	await wait(44)
	await blessed("",[],[Vector2(380,0)],9000)
	title("Heißes Brot (Brigid)")
	room.build.powers.body("bread","Brigid",hero.position+Vector2(130,40))
	await wait(30)
	title("Ende")

func call_power() -> void:
	room.build.charge = 100
	room.build.call_power()
