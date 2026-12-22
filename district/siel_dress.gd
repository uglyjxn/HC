extends "res://district/crypt_dress.gd"
# Ausstattung der Siele: Gaslicht, Klinker, Porzellan und das Strudelbecken des Wassermanns.

func _init() -> void:
	folder = "res://assets/siele/"
	glows = {"lock": "8dffb4", "ferry": "7ff0d0", "pipes": "9cf08a", "china": "a8ffd8", "hookyard": "e0d060", "basin": "68f0d8", "rest": "8dffc4", "shop": "b8ffb0", "event": "b0c8ff", "treasure": "ffe28a"}
	covers = {"lock": ["pier"], "ferry": ["boat","pipes"], "pipes": ["pipes","pier","pipes"], "china": ["cups","cups","pier"]}
	litter = ["algae","grate","algae","crockery","algae"]
	plain = "pier"
	deep = Color("050d11")
	muted = Color("9cb0a4")
	curb = [Color("365a56"),Color("0a181c"),Color("84b09c")]

func accent(tint: Color) -> void:
	if key == "basin":
		light(BASIN,680,Color(tint,0.3))
	elif layout.channel:
		for x: float in layout.channel.bridges:
			light(layout.channel.middle(x),300,Color(tint,0.16))

const BASIN := Vector2(800,620)

func draw_floor(tint: Color) -> void:
	if key == "basin":
		draw_basin(tint)
	elif key in ["rest","shop","event","treasure"]:
		draw_seal(Vector2(640,350),tint)

# Der Strudel: dreizehn Arme aus Mosaik laufen auf den Abfluss in der Mitte zu.
func draw_basin(tint: Color) -> void:
	draw_circle(BASIN,560,Color("06181c80"))
	for arm: int in 13:
		var line := PackedVector2Array()
		for i: int in 34:
			var t := i/33.0
			line.append(BASIN+Vector2.from_angle(arm*TAU/13+t*2.3)*lerpf(545,70,t))
		draw_polyline(line,Color("0a1e22"),24,true)
		draw_polyline(line,Color("1c6a68") if arm % 2 else Color("2c8c80"),14,true)
		draw_polyline(line,Color(tint,0.5),2.5,true)
	for ring: Array in [[556.0,18,Color("0a1a1e")],[556.0,10,Color("88b8a0")],[540.0,3,Color("d8c890")],[72.0,26,Color("0a1a1e")],[72.0,14,Color("b88a48")]]:
		draw_arc(BASIN,ring[0],0,TAU,128,ring[2],ring[1],true)
	draw_circle(BASIN,58,Color("031014"))
	for i: int in range(-3,4):
		var half := sqrt(58.0*58.0-i*i*256.0) if absf(i*16) < 58 else 0.0
		draw_line(BASIN+Vector2(i*16,-half),BASIN+Vector2(i*16,half),Color("5c7c84"),5,true)
