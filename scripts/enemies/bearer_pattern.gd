class_name BearerPattern
extends AttackPattern

# Der Sargträger: Er wirft seinen Sargdeckel, der von den Wänden abprallt. Die Linie am Boden zeigt die ganze Bahn.
# Ab der Hälfte seines Lebens wirft er zwei.
const REACH := 1050.0
const SPREAD := 0.3

func range_for(actor: Revenant) -> float:
	return 560.0 if next(actor) == "lid" else super(actor)

func prepare(actor: Revenant) -> void:
	if next(actor) != "lid":
		super(actor)
		return
	clear()
	points.clear()
	headings.clear()
	kind = "lid"
	index += 1
	var turns: Array[float] = [0.0]
	if actor.health.current*2 <= actor.health.maximum:
		turns = [-SPREAD*0.5,SPREAD*0.5]
	for turn: float in turns:
		ray(actor,actor.facing.rotated(turn),34)
		(warnings.back() as Line2D).points = CoffinLid.path(actor,actor.position,actor.facing.rotated(turn),REACH)

func execute(actor: Revenant) -> void:
	if kind != "lid":
		super(actor)
		return
	clear()
	for heading: Vector2 in headings:
		CoffinLid.fling(actor,heading,REACH)
	Sound.play("spear_throw",actor.global_position)
	actor.timer = 0.75

func advance(actor: Revenant, dt: float) -> Vector2:
	return Vector2.ZERO if kind == "lid" else super(actor,dt)
