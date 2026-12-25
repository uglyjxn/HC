class_name HostPattern
extends AttackPattern

# Der Wassermann bittet zum Tee: Kreiswellen mit Lücke, das Spiel mit den Tassen und die geflutete Halle.
const OWN: Array[String] = ["pour","cups","flood","smash"]
const BELLY := 140.0
const REACH := 95.0
const WAVE_BEAT := 1.0
const SHUFFLE := 0.62
const SWAPS := 3
const HIDE := 7.5
const BURST := 118.0
# Weiter weg von Elias versteckt er sich nicht.
const HIDEOUT := 900.0
const CAUGHT := 2.6
const FLOOD := 7.4
const SPOUT := 1.5
var cups: Array[SoulCup] = []
var host: Revenant
# Leben und Rüstung beim Verstecken: Jeder Treffer darunter verrät ihn.
var kept := 0
var swaps := 0
var ending := false

func range_for(actor: Revenant) -> float:
	return 185.0 if next(actor) == "smash" else actor.data.reach-18

func field(actor: Revenant) -> SaucerField:
	return actor.build.town.layout.saucers if actor.build else null

# Aufräumen gehört zu jedem Abbruch: Aktwechsel, Sieg, neuer Angriff.
func clear() -> void:
	super.clear()
	for cup: SoulCup in cups:
		if is_instance_valid(cup):
			cup.queue_free()
	cups.clear()
	if is_instance_valid(host):
		host.visible = true
		var dishes := field(host)
		if dishes and (dishes.flooded() or not dishes.order.is_empty()):
			dishes.ebb()

func prepare(actor: Revenant) -> void:
	if next(actor) not in OWN:
		super.prepare(actor)
		return
	host = actor
	clear()
	points.clear()
	headings.clear()
	kind = next(actor)
	index += 1
	match kind:
		"smash": area(actor,actor.position+actor.facing*REACH,BELLY)
		"pour": area(actor,actor.position,96)
		"cups": area(actor,actor.position,70)
		"flood":
			area(actor,actor.position,70)
			if field(actor):
				field(actor).announce(actor.target.position,8)

func execute(actor: Revenant) -> void:
	if kind not in OWN:
		super.execute(actor)
		return
	if kind == "flood":
		# Die angesagten Tassen bleiben gültig.
		super.clear()
	else:
		clear()
	timer = 0
	match kind:
		"smash":
			strike_at(actor,points[0],BELLY)
			actor.timer = 1.0
		"pour":
			remaining = 2+phase
			actor.timer = remaining*WAVE_BEAT+0.5
		"cups": hide(actor)
		"flood":
			if field(actor):
				field(actor).flood(FLOOD)
			timer = 1.2
			remaining = 4
			actor.timer = FLOOD+0.5

func hide(actor: Revenant) -> void:
	var spots: Array[Vector2] = []
	for i: int in SaucerField.SPOTS:
		var away := SaucerField.spot(i).distance_to(actor.target.position)
		if away > 150 and away < HIDEOUT:
			spots.append(SaucerField.spot(i))
	var count := mini(spots.size(),3+phase)
	for i: int in count:
		var cup := SoulCup.new()
		cup.position = spots.pop_at(RNG.combat.randi_range(0,spots.size()-1))
		cup.real = i == 0
		actor.get_parent().add_child(cup)
		cups.append(cup)
	preload("res://district/ink.gd").spawn(actor.get_parent(),actor.position,"ring",Color("7ff0d8"),150,.5)
	actor.visible = false
	actor.position = cups[0].position
	kept = actor.health.current+actor.health.armor
	swaps = SWAPS
	ending = false
	timer = 0.7
	actor.timer = HIDE
	actor.health.immune = SWAPS*SHUFFLE+0.8
	if not actor.target.attack.struck.is_connected(poke):
		actor.target.attack.struck.connect(poke)

# Elias schlägt nach einer Tasse. Unter der falschen wartet eine Seele.
func poke(_index: int) -> void:
	if not is_instance_valid(host) or swaps > 0 or kind != "cups":
		return
	var hero := host.target
	for cup: SoulCup in cups:
		if cup.real or cup.glide > 0 or cup.struck > 0 or cup.position.distance_to(hero.position) > SoulCup.TOUCH:
			continue
		if hero.facing.dot(hero.position.direction_to(cup.position)) > 0.35:
			cup.struck = 10
			burst(cup)

func burst(cup: SoulCup) -> void:
	area(host,cup.position,BURST)
	(warnings.back() as HitboxComponent).fuse = 0.55

func washed(_actor: Revenant) -> void:
	pass

func advance(actor: Revenant, dt: float) -> Vector2:
	if kind not in OWN:
		return super.advance(actor,dt)
	timer -= dt
	match kind:
		"pour":
			if remaining > 0 and timer <= 0:
				# Die Lücke liegt nie genau bei Elias, aber immer in Laufweite.
				var toward := actor.position.angle_to_point(actor.target.position)
				TideWave.launch(actor,toward+RNG.combat.randf_range(0.35,1.0)*(1 if RNG.combat.randf() < 0.5 else -1))
				remaining -= 1
				timer = WAVE_BEAT
		"flood":
			if remaining > 0 and timer <= 0:
				shoot(actor,actor.position.direction_to(actor.target.position))
				remaining -= 1
				timer = SPOUT
		"cups": watch_cups(actor,dt)
	return Vector2.ZERO

func watch_cups(actor: Revenant, dt: float) -> void:
	if cups.is_empty():
		return
	if swaps > 0:
		if timer <= 0:
			swaps -= 1
			timer = SHUFFLE
			shuffle_cups()
		actor.position = cups[0].position
		kept = actor.health.current+actor.health.armor
		return
	actor.position = cups[0].position
	for warning: Node2D in warnings.duplicate():
		var box := warning as HitboxComponent
		box.burnt += dt
		if box.burnt >= box.fuse:
			strike_at(actor,box.position,BURST)
			for cup: SoulCup in cups.duplicate():
				if cup.position.distance_to(box.position) < 4 and not cup.real:
					cups.erase(cup)
					cup.queue_free()
			warnings.erase(box)
			box.queue_free()
	if actor.health.current+actor.health.armor < kept and actor.health.immune <= 0:
		# Erwischt: Er sitzt im Freien, jeder Treffer zählt doppelt.
		actor.strand(CAUGHT)
		return
	if actor.timer < 0.8 and not ending:
		ending = true
		for cup: SoulCup in cups:
			if not cup.real and cup.struck <= 0:
				cup.struck = 10
				burst(cup)
	if actor.timer <= 0.05:
		clear()

func shuffle_cups() -> void:
	var spots: Array[Vector2] = []
	for cup: SoulCup in cups:
		spots.append(cup.goal if cup.goal != Vector2.ZERO else cup.position)
	# Im Kreis weiter, mal links-, mal rechtsherum.
	var step := 1 if RNG.combat.randf() < 0.5 else cups.size()-1
	for i: int in cups.size():
		cups[i].slide(spots[(i+step) % cups.size()],SHUFFLE*0.92)
