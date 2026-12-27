extends "res://tools/capture_atelier.gd"
# Lauf geradeaus zu festen Punkten wie ein Spieler: steht Elias an etwas an, geht er erst nach kurzer Zeit herum.
const FIGHT := {"old_town": ["revenant","grave_guard","nightmare","revenant","revenant","nightmare","revenant"], "catacombs": ["nachzehrer","aufhocker","nachzehrer","nachzehrer","aufhocker","nachzehrer","nachzehrer"]}
func film(key: String) -> void:
	enter(key)
	room.hero.position = room.layout.get_node("PlayerStart").position
	main.view.snap()
	for sign: Node in main.find_children("*","Banner",true,false):
		sign.hide()
	print("Filmbeginn ",Engine.get_frames_drawn())
	var stops := 0
	var held := 0
	var around := 0
	var goals := ["Spawn5" if key.begins_with("old") else "Spawn4","Spawn2","Spawn4" if key.begins_with("old") else "Spawn5","Spawn1","Spawn3","Lamp","Spawn0"]
	var left := 540
	for goal: String in goals:
		var at := open_near(room.layout.get_node(goal).position)
		while left > 0 and room.hero.position.distance_to(at) > 60:
			left -= 1
			var before := room.hero.position
			steer(path_to(at) if around > 0 else before.direction_to(at))
			around -= 1
			await get_tree().physics_frame
			if room.hero.position.distance_to(before) < 1.5:
				held += 1
				if held % 18 == 0:
					around = 45
					stops += 1
	print("Lauf ",key," angestanden: ",held," von ",540-left," Schritten, umkehren: ",stops)
	var list: Array = FIGHT[key.get_slice("/",0)]
	for i: int in list.size():
		room.spawn(list[i],open_near(room.layout.get_node("Spawn%d" % (i%6)).position+Vector2(30*(i/6),40*(i/6))))
	left = 540
	while left > 0:
		left -= 1
		var near: Revenant = null
		for enemy: Revenant in room.enemies:
			if is_instance_valid(enemy) and (near == null or enemy.position.distance_to(room.hero.position) < near.position.distance_to(room.hero.position)):
				near = enemy
		if near == null:
			break
		var gap := near.position.distance_to(room.hero.position)
		if gap < 120:
			room.hero.facing = room.hero.position.direction_to(near.position)
			steer(room.hero.facing*0.4)
			if left % 14 == 0: Input.action_press("attack")
			elif left % 14 == 5: Input.action_release("attack")
		else:
			Input.action_release("attack")
			steer(path_to(near.position))
			if gap > 330 and left % 50 == 0: Input.action_press("dash")
			elif left % 50 == 45: Input.action_release("dash")
		await get_tree().physics_frame
	Input.action_release("attack")
	Input.action_release("dash")
	steer(Vector2.ZERO)
	print("Filmende ",Engine.get_frames_drawn())
