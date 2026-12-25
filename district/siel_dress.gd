extends "res://district/crypt_dress.gd"
# Ausstattung der Siele: Gaslicht, Klinker, Porzellan und das Strudelbecken des Wassermanns.

func _init() -> void:
	folder = "res://assets/siele/"
	glows = {"lock": "8dffb4", "ferry": "7ff0d0", "pipes": "9cf08a", "china": "a8ffd8", "hookyard": "e0d060", "basin": "68f0d8", "rest": "8dffc4", "shop": "b8ffb0", "event": "b0c8ff", "treasure": "ffe28a"}
	covers = {"lock": ["pier"], "ferry": ["boat","pipes"], "pipes": ["pipes","pier","pipes"], "china": ["cups","cups","pier"]}
	litter = ["algae","grate","algae","crockery","algae"]
	plain = "pier"
	muted = Color("9cb0a4")
	curb = [Color("34645c"),Color("07151a"),Color("7cbca0")]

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
	draw_colored_polygon(Carve.ngon(BASIN,566,44),curb[1])
	draw_colored_polygon(Carve.ngon(BASIN,548,44),Color("0c3038"))
	for arm: int in 13:
		for i: int in 9:
			var t := i/9.0
			var from := BASIN+Vector2.from_angle(arm*TAU/13+t*2.3)*lerpf(536,96,t)
			var to := BASIN+Vector2.from_angle(arm*TAU/13+(t+0.111)*2.3)*lerpf(536,96,t+0.111)
			var axis := (to-from)*0.49
			Carve.shard(self,(from+to)*0.5,axis,lerpf(34,11,t),Color("2c8c80") if arm % 2 else Color("1f6c70"),Color("12444c"))
	Carve.hoop(self,BASIN,552,12,Color("88b8a0"),curb[1],44)
	Carve.hoop(self,BASIN,533,4,Color("d8c890"),curb[1],44)
	Carve.hoop(self,BASIN,76,16,Color("c08c48"),curb[1],16)
	draw_colored_polygon(Carve.ngon(BASIN,64,16),Color("031014"))
	for i: int in range(-3,4):
		var half := sqrt(60.0*60.0-i*i*256.0)
		draw_line(BASIN+Vector2(i*16,-half),BASIN+Vector2(i*16,half),Color("5c7c84"),6)
