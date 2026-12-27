extends Node
# Späte Kämpfe je Zahl ihrer Wellen.
var shapes := {}

func signature(value: int, area := 0) -> String:
	RNG.reset(value)
	var rows := MapGenerator.generate(area)
	var region := MapGenerator.AREAS[area]
	assert(rows.size() == [13,10,10][area])
	var result := ""
	var kinds := {}
	for row: Array in rows:
		for node: MapGenerator.Stop in row:
			assert(node.exits.size() <= 3 and node.area == area)
			# Kein Gegner verirrt sich ins andere Gebiet.
			for types: PackedStringArray in node.roster:
				for id: String in types:
					assert(id in region.pool or id in [region.mini,region.boss] or MapGenerator.CHAMPIONS.find_key(id) in region.pool)
				for solo: String in MapGenerator.SOLO:
					assert(types.count(solo) <= 1)
			assert(node.exits.is_empty() == (node.depth == rows.size()-1))
			if node.depth > 0:
				var reachable := false
				for parent: MapGenerator.Stop in rows[node.depth-1]:
					if node in parent.exits:
						reachable = true
				assert(reachable)
			kinds[node.kind] = kinds.get(node.kind,0)+1
			assert(node.waves.size() == node.roster.size())
			if node.kind == "fight" and node.depth+region.swell >= 8:
				shapes[node.waves.size()] = shapes.get(node.waves.size(),0)+1
				var crowd := 0
				for wave: PackedInt32Array in node.waves:
					crowd += wave.size()
				assert(crowd >= 23)
			assert(node.peaceful() == node.waves.is_empty())
			result += str(node.kind,node.event_id,node.layout,node.reward,node.waves,node.roster)
			for next: MapGenerator.Stop in node.exits:
				assert(next.depth == node.depth+1)
				result += str(next.lane)
				assert(node.kind != next.kind or not node.kind in MapGenerator.UNIQUE)
				for other: MapGenerator.Stop in row:
					for end: MapGenerator.Stop in other.exits:
						assert(other.lane <= node.lane or end.lane >= next.lane)
	# Keine Begegnung doppelt, solange noch andere passen, und jede nur dort, wo sie hingehört.
	var talks: Array[int] = []
	for row: Array in rows:
		for node: MapGenerator.Stop in row:
			if node.kind == "event":
				assert(Encounters.fits(Encounters.at(node.event_id),node))
				assert(node.event_id not in talks or range(Encounters.LIST.size()).all(func(id: int) -> bool: return id in talks or not Encounters.fits(Encounters.at(id),node)))
				talks.append(node.event_id)
	assert(kinds.size() == 9 and kinds.mini == rows[region.last-MapGenerator.LAIR].size() and kinds.shop >= region.minimum.shop and kinds.event >= region.minimum.event)
	return result

# Auf zufälligen Wegen durch viele Nächte: Jeder Raum kommt vor, Wiederholungen bleiben selten,
# und nie liegt derselbe Grundriss hinter zwei Türen nebeneinander.
func check_layouts() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed = 13
	for area: int in MapGenerator.AREAS.size():
		var names: Array = MapGenerator.AREAS[area].names
		var used := {}
		var fights := 0
		var repeats := 0
		for value: int in 200:
			RNG.reset(value)
			var node: MapGenerator.Stop = MapGenerator.generate(area)[0][0]
			var path := {}
			while true:
				if node.kind in ["fight","elite","curse"]:
					fights += 1
					repeats += int(path.has(node.layout))
					path[node.layout] = true
					used[node.layout] = true
				if node.exits.is_empty():
					break
				var ahead := {}
				for next: MapGenerator.Stop in node.exits:
					if next.kind in ["fight","elite","curse"]:
						assert(not ahead.has(next.layout))
						ahead[next.layout] = true
				node = node.exits[dice.randi_range(0,node.exits.size()-1)]
		assert(used.size() == names.size())
		print("Gebiet %d: %.1f Kampfräume je Nacht, %.2f Wiederholungen" % [area,fights/200.0,repeats/200.0])
		assert(names.size() < 10 or repeats < fights*0.1)

func frames(n: int) -> void:
	for i: int in n:
		await get_tree().physics_frame

func _ready() -> void:
	for i: int in 100:
		assert(signature(i) == signature(i))
		for depth: int in [1,2]:
			assert(signature(i,depth) == signature(i,depth))
	assert(signature(5) != signature(6))
	check_layouts()
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	var room := main.get_node("Room") as OldTown
	var hero := room.hero
	hero.health.invincible = true
	await frames(3)
	var key := InputEventKey.new()
	key.physical_keycode = KEY_TAB
	key.pressed = true
	main._input(key)
	assert(main.chart.visible and get_tree().paused)
	await frames(2)
	main._input(key)
	assert(not get_tree().paused)
	var gold := 0
	var hp := 100
	var power := 1.0
	# Eine ganze Nacht: durch das Domtor, die Katakomben und die Gussgrube bis ins Strudelbecken.
	for depth: int in MapGenerator.offset(MapGenerator.AREAS.size()):
		var node := RunManager.current
		assert(RunManager.reached() == depth and room.hero == hero and hero.ammo == Hunter.MAX_AMMO)
		assert(not RunManager.cleared)
		if node.peaceful():
			hero.position = room.layout.get_node("Station").position
			Input.action_press("interact")
			await frames(2)
			Input.action_release("interact")
			assert(main.station.visible and get_tree().paused)
			match node.kind:
				"shop": main.station.choose("leave")
				"rest": main.station.choose("upgrade")
				"treasure":
					main.station.choose("coins")
					gold += 80
				"event":
					# Zweimal reden, dann die Wahl ohne Folgen für Karte und Kampf.
					var pick: String = {"muenzerin":"gift","briefe":"forget","severin":"decline","vorhang":"boo"}.get(Encounters.at(node.event_id).id,"leave")
					main.station.talk.advance()
					main.station.choose(pick)
					main.station.talk.skip()
					gold += {"gift":15,"decline":40,"boo":20}.get(pick,0)
		else:
			assert(not room.warnings.is_empty())
		for index: int in node.waves.size():
			await frames(76)
			if main.station.visible:
				main.station.talk.skip()
			assert(room.warnings.is_empty())
			assert(room.wave == index+1 and room.enemies.size() == node.waves[index].size())
			for door: TownDoor in room.doors:
				assert(not door.unlocked and not RunManager.advance(door.target))
			for enemy: Revenant in room.enemies.duplicate():
				enemy.receive(99999,Vector2.ZERO)
			await frames(9)
		assert(RunManager.cleared)
		RunManager.claim(hero)
		match node.reward:
			0: gold += RunManager.GOLD*node.factor()
			1: hp += 15*node.factor()
			2: power += 0.1*node.factor()
		assert(RunManager.gold == gold and hero.health.maximum == hp and is_equal_approx(hero.stats.power,power))
		if room.doors.is_empty():
			# Das Ergebnis wartet, bis der letzte Schlag gewirkt hat.
			await frames(110)
			assert(main.get_node("Result").visible and RunManager.final_boss() and RunManager.parting != "")
			break
		if node.champion():
			assert(room.build.choices.is_empty() and room.build.owned(node.champion().trophy))
		elif not node.peaceful() or node.kind == "rest":
			assert(room.build.choices.size() == 3)
			main.builds.choose(room.build.choices[0])
			if main.builds.pending:
				main.builds.confirm()
		assert(not main.builds.visible)
		hp = hero.health.maximum
		var choice := room.doors[depth % room.doors.size()]
		assert(choice.unlocked)
		var dest := choice.target
		hero.position = choice.position
		hero.ammo = 1
		Input.action_press("interact")
		await frames(2)
		Input.action_release("interact")
		# Elias geht erst durch die Tür, dann wechselt der Raum.
		for i: int in 40:
			if RunManager.current == dest:
				break
			await frames(1)
		assert(RunManager.current == dest)
	assert(shapes.size() == 3 and shapes.has(2) and shapes.has(4))
	print("PASS: 100 seeds, map, locked doors, waves, single rewards, transitions, victory, rooms=",RunManager.reached()+1)
	get_tree().quit()