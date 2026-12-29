extends Node

# Kampfräume der Altstadt: Jeder lädt, alle wichtigen Punkte sind frei und vom Start aus erreichbar,
# jedes Tor hat davor Platz zum Stehen. Mehr zu den Gebieten unter der Erde prüfen catacombs.gd und sewers.gd.
var room: OldTown

func cell(at: Vector2) -> Vector2i:
	return Vector2i((at/room.paths.cell_size).round())

func _ready() -> void:
	RunManager.pending_seed = 18800217
	var main := preload("res://scenes/main/old_town.tscn").instantiate()
	add_child(main)
	room = main.get_node("Room")
	room.hero.health.invincible = true
	assert(OldTown.LAYOUTS.size() == MapGenerator.NAMES.size())
	for area: int in MapGenerator.AREAS.size():
		if area > 0:
			main.menu.go_down(main,room,area)
		for i: int in MapGenerator.AREAS[area].names.size():
			var stop := RunManager.current
			stop.layout = i
			RunManager.cleared = false
			room.enter()
			var file := room.layout.scene_file_path
			var start: Vector2 = room.layout.get_node("PlayerStart").position
			var spots := {}
			for spot: String in ["Lamp","Station","Spawn0","Spawn1","Spawn2","Spawn3","Spawn4","Spawn5"]:
				spots[spot] = room.layout.get_node(spot).position
			# Die Laterne selbst steht im Weg, vor ihr muss Platz sein.
			spots["Lamp"] += Vector2(0,56)
			for slot: int in 3:
				spots["Door%d" % slot] = room.layout.get_node("Door%d" % slot).position+Vector2(0,60)
			for spot: String in spots:
				assert(not room.paths.is_point_solid(cell(spots[spot])),file+" "+spot)
				assert(not room.paths.get_id_path(cell(start),cell(spots[spot])).is_empty(),file+" Weg zu "+spot)
			for slot: int in MapGenerator.CAMPS:
				assert(start.distance_to(spots["Spawn%d" % slot]) > 300,file+" Spawn%d zu nah" % slot)
			# Die Plätze neben den Markern sind frei, erreichbar, nicht am Eingang und nicht aufeinander.
			assert(room.spots.size() == MapGenerator.CAMPS*MapGenerator.GROUP)
			for slot: int in range(MapGenerator.CAMPS,room.spots.size()):
				var at := room.spots[slot]
				assert(room.free_way(room.spots[slot % MapGenerator.CAMPS],at) and start.distance_to(at) >= 300,file+" Platz %d" % slot)
				for other: int in slot:
					assert(at.distance_to(room.spots[other]) >= 60,file+" Platz %d zu dicht an %d" % [slot,other])
			# Eine Gruppe steigt nahe bei Elias auf, eine andere weiter weg. Die zweite Welle richtet sich danach, wo er gerade steht.
			for turn: int in mini(2,stop.waves.size()):
				if turn > 0:
					room.hero.position = room.spots[5]
					room.scatter(Array(stop.waves[turn]),turn)
				var gaps := Array(stop.waves[turn]).map(func(slot: int) -> float: return room.spots[slot].distance_to(room.hero.position))
				assert(gaps.min() >= 300 and gaps.min() <= OldTown.NEXT.y and gaps.max() > gaps.min()+150,file+" Welle %d %s" % [turn,gaps])
			for frame: int in 3:
				await get_tree().physics_frame
	print("PASS: rooms, layouts=",OldTown.LAYOUTS.size()+OldTown.BELOW.size()+OldTown.SEWERS.size())
	get_tree().quit()
