class_name SextonPattern
extends AttackPattern

# Der Küster: Sein Schlag auf den Boden schickt eine Druckwelle durch den ganzen Raum. Durch sie dasht man hindurch.
# Ab der Hälfte seines Lebens läutet er zweimal.
const SIZE := 118.0
const ECHO := 0.5

func range_for(actor: Revenant) -> float:
	return 520.0 if next(actor) == "knell" else super(actor)

func prepare(actor: Revenant) -> void:
	if next(actor) != "knell":
		super(actor)
		return
	clear()
	points.clear()
	kind = "knell"
	index += 1
	area(actor,actor.position,SIZE)

func execute(actor: Revenant) -> void:
	if kind != "knell":
		super(actor)
		return
	clear()
	strike_at(actor,actor.position,SIZE)
	ring(actor)
	actor.timer = 0.9
	if actor.health.current*2 <= actor.health.maximum:
		remaining = 1
		timer = ECHO
		actor.timer += ECHO

func ring(actor: Revenant) -> void:
	BellWave.launch(actor,actor.position).size = SIZE*0.7
	Sound.play("toll",actor.global_position)

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind != "knell":
		return super(actor,dt)
	timer -= dt
	if remaining > 0 and timer <= 0:
		remaining -= 1
		ring(actor)
	return Vector2.ZERO
