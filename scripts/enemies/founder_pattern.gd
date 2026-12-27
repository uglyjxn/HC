class_name FounderPattern
extends AttackPattern

# Meister Veit, der Glockengießer: Schallringe, fallende Glocken und flüssige Bronze.
# Ansturm und Beschwörung kommen unverändert aus AttackPattern.
const OWN: Array[String] = ["smash","toll","bells","pour"]
const HAMMER := 135.0
const REACH := 105.0
const TOLL_BEAT := 0.55
const LANE := 74.0
const POOL_STEP := 78.0
const POOL_LIFE := 2.6
# Hinterlässt der Ansturm im zweiten Akt flüssige Bronze, dann in diesem Abstand.
var trail := Vector2.INF

func range_for(actor: Revenant) -> float:
	match next(actor):
		"smash": return 190
		"charge": return 340
	return actor.data.reach-18

func prepare(actor: Revenant) -> void:
	if next(actor) not in OWN:
		super.prepare(actor)
		return
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	match kind:
		"smash": area(actor,actor.position+actor.facing*REACH,HAMMER)
		"toll": area(actor,actor.position,120)
		"bells":
			for at: Vector2 in belfry(actor,5 if phase == 1 else 7):
				drop(actor,at)
		"pour":
			var count := 3 if phase == 1 else 5
			for i: int in count:
				ray(actor,actor.facing.rotated((i-(count-1)*0.5)*0.38),LANE)

# Eine Glocke gilt immer Elias, die übrigen hängen im Kreis um ihn und nur über festem Boden.
func belfry(actor: Revenant, count: int) -> Array[Vector2]:
	var aim := actor.target.position
	var found: Array[Vector2] = [aim]
	var turn := RNG.combat.randf()*TAU
	for i: int in count-1:
		var at := aim+Vector2.from_angle(turn+i*TAU/(count-1))*(175.0 if i % 2 == 0 else 250.0)
		if solid(actor,at):
			found.append(at)
	return found

func drop(actor: Revenant, at: Vector2) -> void:
	var bell := TollBell.new()
	bell.position = at
	bell.radius = TOLL_SIZE
	bell.actor = actor
	points.append(at)
	actor.get_parent().add_child(bell)
	DangerGround.add(actor,bell)
	warnings.append(bell)

static func solid(actor: Revenant, at: Vector2) -> bool:
	return actor.build == null or actor.build.town.layout.contains(at)

func execute(actor: Revenant) -> void:
	if kind not in OWN:
		trail = actor.position
		super.execute(actor)
		return
	clear()
	timer = 0
	match kind:
		"smash":
			strike_at(actor,points[0],HAMMER)
			BellWave.launch(actor,points[0])
			actor.timer = 1.1
		"toll":
			remaining = 3 if phase == 1 else 5
			actor.timer = remaining*TOLL_BEAT+0.7
		"bells":
			for at: Vector2 in points:
				strike_at(actor,at,TOLL_SIZE)
			actor.timer = 1.2
		"pour":
			for heading: Vector2 in headings:
				cast(actor,heading)
			actor.timer = 1.4

# Die Bronze läuft eine Bahn entlang und bleibt an der nächsten Mauer stehen.
func cast(actor: Revenant, heading: Vector2) -> void:
	var end := actor.position+heading*670
	var wall := actor.get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(actor.position,end,1))
	var length := actor.position.distance_to(wall.position if wall else end)
	var along := 70.0
	while along < length:
		var at := actor.position+heading*along
		if solid(actor,at):
			BronzePool.pour(actor,at,LANE*0.5+4,along/900.0,POOL_LIFE)
		along += POOL_STEP

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind not in OWN:
		if kind == "charge" and phase > 1 and timer > 0 and actor.position.distance_to(trail) > POOL_STEP:
			trail = actor.position
			if solid(actor,trail):
				BronzePool.pour(actor,trail,LANE*0.5,0.12,POOL_LIFE)
		return super.advance(actor,dt)
	timer -= dt
	if kind == "toll" and remaining > 0 and timer <= 0:
		BellWave.launch(actor,actor.position)
		remaining -= 1
		timer = TOLL_BEAT
	return Vector2.ZERO
