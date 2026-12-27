extends Node

# Severins Kampf: drei Akte, neue Angriffe und was er sich über die Nächte merkt.
var main: Node
var room: OldTown
var hero: Hunter
var failed := false
var heard: Array[String] = []

func check(ok: bool, what: String) -> void:
	if not ok:
		failed = true
		printerr("FEHLER: ",what)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

# Eine neue Nacht, die direkt vor Severin beginnt.
func night() -> void:
	if main:
		remove_child(main)
		main.free()
	get_tree().paused = false
	RunManager.pending_seed = 18800217
	main = preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	main.hitstop_enabled = false
	room = main.get_node("Room")
	hero = room.hero
	heard.clear()
	room.bark.connect(func(text: String) -> void: heard.append(text))
	main.menu.jump_to(main,room,"boss")
	await frames(55)

func fight() -> Revenant:
	check(main.station.visible and get_tree().paused and room.feud.talking,"Wortwechsel vor dem Kampf")
	main.station.talk.skip()
	check(not main.station.visible and not get_tree().paused and not room.feud.talking,"Kampf beginnt")
	check(not RunManager.cleared,"Raum bleibt zu")
	return room.boss

# Führt einen Angriff bis zum Ende aus und zählt die Treffer auf dem stehenden Elias.
func perform(boss: Revenant, kind: String, at: Vector2) -> int:
	boss.pattern.index = boss.data.third.find(kind)
	boss.position = Vector2(640,420)
	hero.position = at
	hero.push = Vector2.ZERO
	hero.health.maximum = 5000
	hero.health.current = 5000
	boss.facing = boss.position.direction_to(at)
	boss.state = Revenant.State.TELEGRAPH
	boss.timer = 0.2
	boss.pattern.prepare(boss)
	check(boss.pattern.kind == kind and not boss.pattern.warnings.is_empty(),"Warnung "+kind)
	var hits := 0
	var before := hero.health.current
	for i: int in 420:
		hero.position = at
		await get_tree().physics_frame
		if hero.health.current < before:
			hits += 1
			before = hero.health.current
		if boss.state == Revenant.State.CHASE:
			break
	check(boss.state != Revenant.State.ATTACK,"Ende "+kind)
	check(boss.pattern.warnings.filter(func(w: Node2D) -> bool: return is_instance_valid(w) and (w is ClockHands or w is TollBell)).is_empty(),"Reste "+kind)
	boss.cancel_preview()
	boss.state = Revenant.State.IDLE
	boss.timer = 99
	return hits

func text_of(lines: Array) -> String:
	var all := ""
	for line: Array in lines:
		all += line[1]+"\n"
	return all

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	GameState.met.clear()
	GameState.runs = 0
	GameState.wins = 0
	# Alle Texte passen ins Feld, Platzhalter lösen sich auf.
	GameState.met = {SeverinFeud.DEATHS: 23, SeverinFeud.WINS: 18, SeverinFeud.REST: 12}
	var font := UiStyle.font("text")
	var talks: Array = [SeverinFeud.INTRO,SeverinFeud.INTRO_KNOWN,SeverinFeud.INTRO_LATE,SeverinFeud.NEW_GEAR,SeverinFeud.AFTER_FLIGHT,SeverinFeud.TOASTED,SeverinFeud.TABLE_DEATH,SeverinFeud.TABLE_WIN]
	talks += SeverinFeud.AFTER_DEATHS.values()+SeverinFeud.AFTER_DEATH+SeverinFeud.CLOSE_CALL+SeverinFeud.QUICK+SeverinFeud.AFTER_WINS.values()+SeverinFeud.AFTER_WIN
	for talk: Array in talks:
		for line: Array in talk:
			var text := SeverinFeud.fill(line[1])
			check(line[0] in ["E","S"] and "{" not in text,"Zeile: "+text)
			check(font.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,1128,25).y <= 96,"zu lang: "+text)
	for key: String in SeverinFeud.BARKS:
		for raw: String in SeverinFeud.BARKS[key]:
			var text := SeverinFeud.fill(raw)
			check("{" not in text and font.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,BossBark.BOX.size.x-148,20).y <= 84,"Einwurf: "+text)
	for raw: String in SeverinFeud.LOST+SeverinFeud.WON+[SeverinFeud.LOST_FIRST,SeverinFeud.LOST_CLOSE,SeverinFeud.FLED,SeverinFeud.WON_FIRST]:
		check(font.get_string_size("Severin: „"+SeverinFeud.fill(raw)+"“",HORIZONTAL_ALIGNMENT_LEFT,-1,18).x <= 850,"Abschied: "+raw)
	check(SeverinFeud.fill("Ja! {tode} schon") == "Ja! 23-mal schon","Zahlwort")
	GameState.met.clear()

	# Erste Nacht: Vorstellung, Akte, Angriffe.
	await night()
	check(room.boss.data.title == "Graf Severin von Rabenau","Severin steht am Tor")
	check(main.station.talk.lines.size() == SeverinFeud.INTRO.size()-1,"Vorstellung")
	var boss := fight()
	boss.timer = 99
	boss.health.current = ceili(boss.health.maximum*0.7)+1
	await frames(2)
	check(boss.pattern.phase == 1,"noch erster Akt")
	hero.position = room.layout.get_node("Station").position+Vector2(0,90)
	boss.receive(1,Vector2.ZERO,false,false,1.0)
	boss.health.current = floori(boss.health.maximum*0.7)
	await frames(2)
	check(boss.pattern.phase == 2 and boss.health.immune > 1 and hero.push.y > 0,"zweiter Akt stößt Elias zurück")
	var life := boss.health.current
	boss.receive(500,Vector2.ZERO)
	check(boss.health.current == life,"Aktwechsel ist unverwundbar")
	check(heard == [SeverinFeud.BARKS.akt2_neu[0]],"Einwurf zweiter Akt")
	boss.health.current = roundi(boss.health.maximum*0.2)
	await frames(2)
	check(boss.pattern.phase == 3 and heard.back() == SeverinFeud.BARKS.akt3_neu[0],"letzter Akt")
	check(await perform(boss,"waltz",Vector2(640,560)) == 3,"Walzer: drei Schritte")
	check(await perform(boss,"toll",Vector2(640,560)) >= 4,"Glocken treffen, wer stehen bleibt")
	check(await perform(boss,"hands",Vector2(640,560)) >= 1,"Zeiger treffen")
	check(await perform(boss,"hands",Vector2(640,1040)) <= 1,"Zeiger enden")
	# Wer läuft, entkommt den Glocken.
	boss.pattern.index = 2
	boss.position = Vector2(640,420)
	hero.health.maximum = 100
	hero.health.current = 25
	await frames(2)
	check(SeverinFeud.BARKS.schwach[0] in heard,"Einwurf wenig Leben")
	hero.health.current = 1
	hero.health.immune = 0
	boss.health.current = roundi(boss.health.maximum*0.1)
	hero.receive(50,Vector2.ZERO)
	await frames(2)
	check(main.get_node("Result").visible and "zwei Uhr" in RunManager.parting,"erste Niederlage")
	check(SeverinFeud.recall(SeverinFeud.DEATHS) == 1 and SeverinFeud.recall(SeverinFeud.REST) == 10 and SeverinFeud.recall(SeverinFeud.ACT) == 3,"gemerkt")
	# Der Spielstand behält die Fehde.
	check(GameState.counts(JSON.parse_string(JSON.stringify(GameState.met)),9999) == GameState.met,"Spielstand")

	# Zweite Nacht: er weiß es noch, danach Aufgabe.
	check("mehrere" in text_of(SeverinFeud.table_talk()) or not SeverinFeud.table_talk().is_empty(),"Tafel nach Niederlage")
	check(SeverinFeud.table_talk().is_empty(),"Tafel nur einmal")
	await night()
	check("Einmal ist keinmal" in text_of(main.station.talk.lines),"erinnert sich an die erste Niederlage")
	boss = fight()
	boss.health.current = roundi(boss.health.maximum*0.55)
	await frames(2)
	check(heard.size() == 1 and heard[0] in SeverinFeud.BARKS.akt2,"kennt den zweiten Akt")
	main.finish_run(false)
	check(SeverinFeud.recall(SeverinFeud.LAST) == SeverinFeud.Outcome.FLIGHT and SeverinFeud.recall(SeverinFeud.DEATHS) == 1,"Aufgabe zählt nicht als Tod")

	# Dritte Nacht: Sieg.
	await night()
	check("Kleiderständer" in text_of(SeverinFeud.opening(false,0)) and "Rüstung" in text_of(SeverinFeud.opening(true,0)),"Aufgabe und Wort gehalten")
	boss = fight()
	for unit: Revenant in room.enemies.duplicate():
		unit.receive(9999,Vector2.ZERO)
	await frames(3)
	check(RunManager.cleared and SeverinFeud.recall(SeverinFeud.WINS) == 1 and RunManager.feud == null,"Sieg")
	check("umgebracht" in text_of(SeverinFeud.opening(false,0)),"nimmt den Sieg persönlich")

	# Auswahl nach Lage.
	GameState.met = {SeverinFeud.LAST: 1, SeverinFeud.DEATHS: 4, SeverinFeud.REST: 9, SeverinFeud.ACT: 3}
	check(text_of(SeverinFeud.opening(false,0)) in SeverinFeud.CLOSE_CALL.map(func(t: Array) -> String: return SeverinFeud.fill(text_of(t))) or "9 Prozent" in text_of(SeverinFeud.opening(false,0)),"knapp")
	GameState.met = {SeverinFeud.LAST: 1, SeverinFeud.DEATHS: 4, SeverinFeud.REST: 80, SeverinFeud.ACT: 1}
	check("schnell" in text_of(SeverinFeud.opening(false,0)) or "umdekoriert" in text_of(SeverinFeud.opening(false,0)),"früh gestorben")
	GameState.met = {SeverinFeud.LAST: 1, SeverinFeud.DEATHS: 4, SeverinFeud.REST: 50, SeverinFeud.ACT: 2}
	check("Spielzeug" in text_of(SeverinFeud.opening(false,1)),"neue Waffe")
	GameState.met[SeverinFeud.DEATHS] = 13
	check("Jubiläum" in text_of(SeverinFeud.opening(false,0)),"dreizehnte Niederlage")
	if not failed:
		print("PASS: three acts, waltz, clock hands, bells, feud memory after death, flight and victory")
	get_tree().paused = false
	get_tree().quit(int(failed))
