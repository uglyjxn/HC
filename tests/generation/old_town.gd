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
			result += str(node.kind,node.event_id,node.layout,node.bonus,node.patron,node.waves,node.roster)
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

# Der Lohn hinter den Türen: Jeder Kampf hat genau einen, in einer Reihe kommt keiner doppelt vor,
# und oben sprechen vier Götter, je Gebiet einer mehr.
func check_loot() -> void:
	var count := {}
	for value: int in 200:
		RunManager.run_seed = value
		RunManager.favor = ["","Veles"][value % 2]
		RunManager.gather()
		assert(RunManager.pantheon.size() == 6 and (value % 2 == 0 or RunManager.gods(0)[0] == "Veles"))
		RNG.reset(value)
		for area: int in 3:
			var gods := RunManager.gods(area)
			assert(gods.size() == 4+area)
			for row: Array in MapGenerator.generate(area):
				var seen := {}
				for node: MapGenerator.Stop in row:
					assert(node.peaceful() == (node.bonus == "") or node.kind == "boss" and area == 2)
					assert(node.patron in gods+[""] and (node.patron == "" or node.bonus in ["Segen","Selten"]))
					# Nur wenn alle Götter der Nacht schon nebenan warten, bleibt ein Segen ohne Absender.
					assert(node.patron != "" or node.bonus not in ["Segen","Selten"] or row.filter(func(n: MapGenerator.Stop) -> bool: return n.patron != "").size() == gods.size())
					if node.kind == "fight":
						assert(node.bonus in MapGenerator.LOOT)
						count[node.bonus] = count.get(node.bonus,0)+1
					if not node.peaceful():
						var sign := node.bonus+node.patron+(node.champion().trophy.title if node.champion() else "")
						assert(not seen.has(sign))
						seen[sign] = true
	assert(count.size() == 5 and count.Segen > count.Augment and count.Augment > count.Herz)
	RunManager.favor = ""
	print("Lohn: ",count)

# Brunnen, Brief und Fährmann lenken die Türen, ohne dass zwei gleich werden.
func check_wishes() -> void:
	for value: int in 400:
		RunManager.pending_seed = value
		RunManager.begin()
		RunManager.finds["fang"] = 0
		RunManager.cleared = true
		var node := RunManager.current
		while not node.exits.is_empty():
			RunManager.ferry = ["","Augment","Segen","Stufe"][value % 4]
			RunManager.favor = ["","Veles"][value % 2]
			RunManager.pen = "Brigid"
			RunManager.bag.letters = 3
			var fights := node.exits.filter(func(n: MapGenerator.Stop) -> bool: return n.kind == "fight").size()
			RunManager.steer(node.exits)
			var signs := node.exits.filter(func(n: MapGenerator.Stop) -> bool: return not n.peaceful() and n.kind != "elite").map(func(n: MapGenerator.Stop) -> String: return n.bonus+n.patron)
			for sign: String in signs:
				assert(signs.count(sign) == 1)
			var wishes := RunManager.wishes()
			for i: int in mini(fights,wishes.size()):
				assert(node.exits.any(func(n: MapGenerator.Stop) -> bool: return n.bonus == wishes[i][0] and wishes[i][1] in ["",n.patron]))
			var before := node.exits.map(func(n: MapGenerator.Stop) -> String: return n.bonus+n.patron)
			RunManager.steer(node.exits)
			assert(before == node.exits.map(func(n: MapGenerator.Stop) -> String: return n.bonus+n.patron))
			node = node.exits[value % node.exits.size()]
	RunManager.clear_omens()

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
	check_loot()
	check_wishes()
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
		if not node.peaceful() and not room.doors.is_empty():
			# Erst den Lohn holen, vorher bleibt jede Tür zu.
			assert(RunManager.waiting)
			assert(room.build.choices.is_empty() and room.doors.all(func(door: TownDoor) -> bool: return not door.unlocked and not RunManager.advance(door.target)))
			hero.position = room.reward.position+Vector2(0,60)
			Input.action_press("interact")
			await frames(2)
			Input.action_release("interact")
			assert(not RunManager.waiting and room.reward == null)
		gold += 0 if node.peaceful() else RunManager.WAGE*node.factor()
		match node.lure():
			"Gold": gold += RunManager.hoard()
			"Herz": hp += RunManager.HEART
		assert(RunManager.gold == gold and hero.health.maximum == hp and is_equal_approx(hero.stats.power,power))
		if room.doors.is_empty():
			# Das Ergebnis wartet, bis der letzte Schlag gewirkt hat.
			await frames(110)
			assert(main.get_node("Result").visible and RunManager.final_boss() and RunManager.parting != "")
			break
		if node.champion():
			assert(room.build.choices.is_empty() and room.build.owned(node.champion().trophy))
		elif node.order() or node.kind == "rest":
			assert(room.build.choices.size() == 3 or room.build.asked[0] == "Stufe" and room.build.choices.size() > 0)
			if node.patron and node.order().contains(":"):
				assert(room.build.choices.all(func(e: BuildManager.Entry) -> bool: return node.patron in e.item.patron))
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