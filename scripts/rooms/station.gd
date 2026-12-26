extends Node2D
# Bilder aus tools/atelier/sprites.py: zwei Bildpunkte je Spielpunkt, so weit liegt die Unterkante unter dem Fußpunkt.
const FOOT := 110.0
var art: Texture2D
var talking := true
# Martas kleiner Stand neben der Kerze. Er bleibt offen, auch wenn der Raum geschafft ist.
var stall := false

func _process(_delta: float) -> void:
	var hero := (get_parent().get_parent() as OldTown).hero
	if is_instance_valid(hero):
		var v := hero.global_position-global_position
		modulate.a = move_toward(modulate.a,0.28 if v.y<0 and v.y> -415 and absf(v.x)<135 else 1.0, _delta*4)
	var town := get_parent().get_parent() as OldTown
	# Martas Stand bleibt stehen, während Elias ihn verteidigt. Alle anderen machen Platz.
	if not stall:
		visible = town.trial.stays() if town.trial else not (RunManager.cleared or town.duel > 0)
	talking = town.trial == null
	queue_redraw()

func _draw() -> void:
	var kind := "shop" if stall else RunManager.current.kind
	var tint := Color("71e4c8") if kind == "rest" else Color("f6ce88")
	if kind in ["shop","event","rest","treasure"]:
		draw_set_transform(Vector2.ZERO,0,Vector2(1,1.0/WorldView.PROJECTION))
		if kind == "event":
			# Jede Begegnung hat ihr eigenes Bild, der Fußpunkt bleibt derselbe.
			var entry := Encounters.at(RunManager.current.event_id)
			art = load(entry.prop)
			tint = entry.tint
		else:
			art = load(["res://district/","res://assets/crypt/","res://assets/siele/"][RunManager.area()]+kind+".png")
		var extent := art.get_size()*(0.34 if stall else 0.5)
		draw_texture_rect(art,Rect2(Vector2(-extent.x*0.5,FOOT*(0.68 if stall else 1.0)-extent.y),extent),false)
		if not talking:
			return
		# In der Zuflucht zeigen die beiden Schilder voneinander weg.
		var room := get_parent().get_parent() as OldTown
		var left: bool = is_instance_valid(room.stall) and (room.stall.position.x < room.layout.get_node("Station").position.x) == stall
		var edge := -305.0 if left else 131.0
		draw_rect(Rect2(edge,-63,174,31),Color("0d0c19dc"))
		draw_string(UiStyle.font("menu_fett"),Vector2(edge,-42),"E / A   ·   "+("Marta" if stall else "Ansprechen" if kind == "event" else "Benutzen"),HORIZONTAL_ALIGNMENT_CENTER,174,16,tint)
		return
	draw_circle(Vector2.ZERO,110,Color("d4b67016"))
	draw_circle(Vector2.ZERO,110,tint,false,2)
	draw_rect(Rect2(-48,-35,96,55),Color("373148"))
	draw_rect(Rect2(-48,-35,96,55),tint,false,3)
	if kind == "treasure":
		draw_line(Vector2(-48,-9),Vector2(48,-9),tint,4)
		draw_circle(Vector2(0,-9),9,tint)
	elif kind == "rest":
		draw_line(Vector2(0,-26),Vector2(0,12),tint,8)
		draw_line(Vector2(-18,-7),Vector2(18,-7),tint,8)
	else:
		draw_string(UiStyle.font("menu_fett"),Vector2(-40,5),"?" if kind == "event" else "G",HORIZONTAL_ALIGNMENT_CENTER,80,34,tint)
	draw_string(UiStyle.font("menu_fett"),Vector2(-160,-65),RunManager.current.title(),HORIZONTAL_ALIGNMENT_CENTER,320,26,tint)
	draw_string(UiStyle.font("menu_fett"),Vector2(-160,66),"E / A   ·   Benutzen",HORIZONTAL_ALIGNMENT_CENTER,320,21,Color.WHITE)
