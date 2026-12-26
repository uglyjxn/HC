class_name WispTrial
extends RoomTrial

# Irrlichterzug: Sechs Lichter schweben zum Tor. Wer eines erwischt, bekommt seinen Beutel Gold.
const COUNT := 6
const TIME := 20.0
const GOLD := 15
const LIFE := 30
const SPEED := 150.0
const SCARED := 285.0
const NEAR := 230.0
var left := TIME
var caught := 0
var gone := 0
var time := 0.0
# Je Irrlicht: Tor, Aufbruch und die Richtung, in die es gerade ausweicht.
var plans: Dictionary[Revenant,Dictionary] = {}

func begin(room: OldTown) -> void:
	super.begin(room)
	var gates: Array[Vector2] = []
	for door: TownDoor in town.doors:
		gates.append(door.position)
	for i: int in COUNT:
		var from := marker("Station")+Vector2.from_angle(i*TAU/COUNT)*Vector2(120,90)
		var unit := town.spawn("will_o_wisp",from)
		unit.health.setup(LIFE)
		unit.errand = roam
		plans[unit] = {"gate": gates[i % gates.size()], "start": 3.0+i*2.4, "turn": i*TAU/COUNT, "dodge": Vector2.ZERO, "think": 0.0}
	town.remark.emit("Sechs Irrlichter fliehen zum Tor. Fang sie, bevor sie hindurch sind!")

func status() -> String:
	return "Irrlichter %d / %d   ·   noch %d s" % [caught,COUNT,ceili(left)]

func roam(unit: Revenant, dt: float) -> Vector2:
	var plan := plans[unit]
	var away := town.hero.position.direction_to(unit.position)
	plan.think -= dt
	if unit.position.distance_to(town.hero.position) < NEAR:
		if plan.think <= 0:
			plan.think = 0.25
			plan.dodge = open_way(unit.position,away)
		return plan.dodge*SCARED
	if time < plan.start:
		# Erst kreisen sie noch um den Platz, dann bricht eines nach dem anderen auf.
		var goal: Vector2 = marker("Station")+Vector2.from_angle(plan.turn+time*0.7)*Vector2(210,150)
		return unit.position.direction_to(goal)*minf(SPEED,unit.position.distance_to(goal)*3)
	var gate: Vector2 = plan.gate
	return Revenant.steer(unit,gate,town.paths,unit.position.direction_to(gate))*SPEED

# Die freieste Richtung weg von Elias. In einer Ecke schlüpft es seitlich vorbei.
func open_way(at: Vector2, away: Vector2) -> Vector2:
	var best := away
	var score := -INF
	for i: int in range(-4,5):
		var way := away.rotated(i*PI/6)
		var value := way.dot(away)
		if not town.free_way(at,at+way*120):
			value -= 3
		if value > score:
			score = value
			best = way
	return best

func tick(dt: float) -> void:
	time += dt
	left -= dt
	for unit: Revenant in town.enemies.duplicate():
		if left <= 0 or unit.position.distance_to(plans[unit].gate) < 46:
			slip(unit)
	if left <= 0 or town.enemies.is_empty():
		wrap_up()

func slip(unit: Revenant) -> void:
	gone += 1
	town.enemies.erase(unit)
	Ink.spawn(unit.get_parent(),unit.position,"ring",Color("c9b4ff"),80,.45)
	unit.queue_free()

func fell(_enemy: Revenant) -> void:
	caught += 1
	RunManager.gold += GOLD
	if caught == COUNT:
		wrap_up()

func wrap_up() -> void:
	if caught == COUNT:
		complete("Segen","Alle sechs Lichter","Das erste Irrlicht: „Alle sechs! Nimm den Segen auch noch, uns kann es jetzt egal sein.“",true)
	else:
		complete("","%d Lichter gefangen" % caught if caught != 1 else "Ein Licht gefangen","Das sechste Irrlicht: „Wir sind durch! Zählt mal nach.“" if caught else "Das erste Irrlicht: „Er hat keinen erwischt. Sagt es keinem weiter, das ist ihm sicher peinlich.“")
