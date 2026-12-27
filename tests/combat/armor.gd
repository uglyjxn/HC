extends Node

# Gegner mit Rüstung: Leichte Treffer halten sie nicht auf, Schlusshieb, Spezial und Wand schon. Der Bruch lässt sie taumeln.
var room: OldTown
var hero: Hunter
var failed := 0

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func check(ok: bool, label: String) -> void:
	if not ok:
		failed += 1
		print("FEHLER: ",label)

func armored(life := 1000, armor := 200) -> Revenant:
	var foe := room.spawn("revenant",hero.position+Vector2(260,0))
	foe.health.setup(life,armor)
	foe.dozing = false
	foe.state = Revenant.State.TELEGRAPH
	foe.timer = foe.data.warning
	return foe

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	hero.health.invincible = true
	await frames(3)
	blows()
	crowd()
	if failed == 0:
		print("PASS: armor holds light hits, heavy hits, special and break stagger, armored per wave")
	get_tree().quit(failed)

func blows() -> void:
	var foe := armored()
	foe.receive(20,Vector2(140,0))
	check(foe.state == Revenant.State.TELEGRAPH and foe.health.current == 1000 and foe.health.armor == 180 and foe.push.length() < 60,"leichter Treffer hält nicht auf")
	foe.receive(20,Vector2(570,0))
	check(foe.state == Revenant.State.STUNNED,"Schlusshieb unterbricht")
	foe = armored()
	foe.receive(10,Vector2.ZERO,true)
	check(foe.state == Revenant.State.STUNNED,"Wandstoß unterbricht")
	foe = armored()
	room.build.strike(foe,10,Vector2(140,0),"attack",0)
	check(foe.state == Revenant.State.TELEGRAPH,"Hieb unterbricht nicht")
	room.build.strike(foe,10,Vector2(140,0),"special",3)
	check(foe.state == Revenant.State.STUNNED,"Spezial unterbricht")
	foe = armored()
	var heard: Array[Vector2] = []
	EventBus.armor_broken.connect(func(at: Vector2) -> void: heard.append(at))
	foe.receive(210,Vector2(140,0))
	check(foe.health.armor == 0 and foe.health.current == 990 and foe.state == Revenant.State.STUNNED and is_equal_approx(foe.timer,Fighter.SHATTER) and heard.size() == 1,"Bruch betäubt")
	foe.state = Revenant.State.TELEGRAPH
	foe.timer = foe.data.warning
	foe.receive(10,Vector2(140,0))
	check(foe.state == Revenant.State.STUNNED and heard.size() == 1,"ohne Rüstung wieder aufzuhalten")

# Zahl der Gepanzerten je Welle, über alle Kämpfe einer Karte.
func crowd() -> void:
	var here := RunManager.current
	var most := 0
	for area: int in 3:
		for row: Array in RunManager.rows:
			for stop: MapGenerator.Stop in row:
				RunManager.current = stop
				var old := stop.area
				stop.area = area
				for turn: int in stop.roster.size():
					var places := room.plated(turn)
					var early := area == 0 and stop.depth < OldTown.PLATED_FROM
					check(places.size() <= (0 if early or stop.kind in ["mini","boss"] else 1+area) and places.size()*2 <= stop.roster[turn].size(),"höchstens %d" % (1+area))
					most = maxi(most,places.size())
					for i: int in places:
						check(not room.strong(i,turn) and stop.roster[turn][i] not in MapGenerator.SHOOTERS,"kein Schütze, keine Elite")
				stop.area = old
		check(most == 1+area,"Gebiet %d: %d je Welle" % [area,most])
	Tuning.put("plated",0)
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			RunManager.current = stop
			for turn: int in stop.roster.size():
				check(room.plated(turn).is_empty(),"abgeschaltet")
	Tuning.reset()
	# In einer echten Welle trägt genau der Ausgewählte die Rüstung, das Leben bleibt.
	for row: Array in RunManager.rows:
		for stop: MapGenerator.Stop in row:
			if stop.kind == "fight" and stop.depth >= OldTown.PLATED_FROM:
				RunManager.current = stop
	RunManager.cleared = false
	room.enter()
	room.clear_warnings()
	var picked := room.plated(0)
	room.spawn_wave()
	for i: int in room.enemies.size():
		var foe := room.enemies[i]
		check(foe.health.maximum == foe.data.life and foe.health.armor == foe.data.armor+(ceili(foe.data.life*0.6) if i in picked else 0),"Rüstung an Platz %d" % i)
	RunManager.current = here
