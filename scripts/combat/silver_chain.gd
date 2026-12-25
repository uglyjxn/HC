class_name SilverChain
extends Node2D

# Silberkette auf Q: Leichte Gegner reißt sie zu Elias heran, auch in Abgründe hinein.
# Zu großen und zu Eliten zieht sie Elias hin. Wer gepackt wurde, bleibt kurz markiert und benommen.
enum State { OUT, HOLD, BACK }
const SPEED := 1500.0
const HOME := 2100.0
const REACH := 500.0
# So breit greift der Haken neben der Wurflinie.
const GRIP := 36.0
const DAMAGE := 25
const MARK := 4.0
const DAZE := 0.9
# So nah vor Elias kommt ein herangezogener Gegner zum Stehen.
const GAP := 72.0
# Ab so viel Leben samt Rüstung ist ein Gegner zu schwer zum Ziehen.
const HEFT := 300
const LINK := 17.0
# So weit springt die Natternbrut.
const LEAP := 240.0

var hero: Hunter
var state := State.OUT
var direction: Vector2
var left := REACH
var grip := GRIP
var hold := 0.0
# Unter 1: Nebenkette von Hugin und Munin. Sie zieht nur Leichte heran, Elias selbst nie.
var share := 1.0
var held: Array[Revenant] = []
var anchor: Revenant
# Rückruf: schon getroffene Gegner auf dem Heimweg.
var passed: Array[int] = []

func launch(actor: Hunter, turn := 0.0, part := 1.0) -> void:
	hero = actor
	share = part
	position = actor.position
	direction = actor.facing.rotated(turn)
	left = REACH*(1.0+stat("chain_reach")*0.01)
	grip = GRIP*(1.0+stat("chain_reach")*0.01)
	z_index = 3

func heavy(foe: Revenant) -> bool:
	if not foe.data.second.is_empty():
		return true
	# Enterdraggen: Nur eine Elite in Rüstung stemmt sich noch dagegen.
	if stat("grapnel") > 0:
		return foe.health.elite and foe.health.armor > 0
	return foe.health.elite or foe.data.life+foe.data.armor >= HEFT

func daze() -> float:
	return DAZE+stat("shackle")

func stat(key: String) -> float:
	return hero.build.stat(key) if hero.build else 0.0

func _physics_process(dt: float) -> void:
	queue_redraw()
	if not is_instance_valid(hero) or hero.health.current <= 0:
		queue_free()
		return
	match state:
		State.OUT:
			fly(dt)
		State.HOLD:
			keep(dt)
		State.BACK:
			retreat(dt)

func fly(dt: float) -> void:
	var step := minf(SPEED*dt,left)
	var end := position+direction*step
	var wall := get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(position,end,1))
	if not wall.is_empty():
		end = wall.position
		left = 0
	else:
		left -= step
	var near: Array[Revenant] = []
	for child: Node in get_parent().get_children():
		var foe := child as Revenant
		if foe and foe.health.current > 0 and foe not in held and Geometry2D.get_closest_point_to_segment(foe.position,position,end).distance_to(foe.position) <= grip:
			near.append(foe)
	near.sort_custom(func(a: Revenant, b: Revenant) -> bool:
		return position.distance_squared_to(a.position) < position.distance_squared_to(b.position))
	for foe: Revenant in near:
		var last := held.size() >= roundi(stat("pierce")) or heavy(foe)
		catch(foe)
		if last:
			position = foe.position
			settle()
			return
	position = end
	if left <= 0:
		if held.is_empty():
			state = State.BACK
		else:
			settle()

func catch(foe: Revenant) -> void:
	held.append(foe)
	var at := foe.position
	var id := preload("res://district/seal.gd").for_slot(hero,"Cast")
	if id != "":
		var spark = preload("res://district/ink.gd").spawn(get_parent(),at,"hit",preload("res://district/seal.gd").tone(id),56,.33)
		spark.patron = id
	var amount := roundi(hero.stats.roll(DAMAGE)*share)
	# Nur ein leichter Ruck beim Treffer. Den eigentlichen Zug gibt settle(), wenn die Kette straff ist.
	if hero.build:
		hero.build.strike(foe,amount,direction*40,"cast",-1,hero.stats.critical)
		hero.build.executor.candle(at)
	else:
		foe.receive(amount,direction*40)
	foe.status.add(&"mark",get_instance_id(),MARK)
	if foe.health.current <= 0 or heavy(foe):
		return
	foe.stagger(daze())
	# Galgenstrick.
	if not foe.health.elite and foe.health.current < foe.health.maximum*minf(70,stat("gallows"))*0.01:
		preload("res://district/ink.gd").spawn(get_parent(),at,"ring",Color("ce92ff"),70,0.4).patron = "Morrígan"
		foe.receive(foe.health.current+foe.health.armor,Vector2.ZERO,false,true)

# Natternbrut: Vom letzten Gepackten springt der Haken auf den nächsten Leichten über.
func spread() -> void:
	if share < 1 or held.is_empty():
		return
	var from := position
	# Höhere Stufen springen auch weiter, bevor ein zweiter Sprung dazukommt.
	var reach := LEAP*(1.0+(stat("brood")-1.0)*0.6)
	for i: int in roundi(stat("brood")):
		var next: Revenant
		for foe: Revenant in hero.build.powers.foes():
			var far := from.distance_to(foe.position)
			if foe not in held and not heavy(foe) and far <= reach and (next == null or far < from.distance_to(next.position)):
				next = foe
		if next == null:
			return
		hero.build.powers.bolt("Veles",from,next.position)
		from = next.position
		catch(next)

# Geladene Glieder: Ein Blitz fährt durch die straffe Kette.
func spark() -> void:
	if share < 1 or stat("live_links") <= 0:
		return
	hero.build.powers.bolt("Perun",hero.position,position)
	for foe: Revenant in hero.build.powers.foes():
		if foe in held or Geometry2D.get_closest_point_to_segment(foe.position,hero.position,position).distance_to(foe.position) <= 44:
			hero.build.executor.lightning(foe,roundi(stat("live_links")))

# Die Kette ist straff: Leichte kommen zu Elias, zum ersten Schweren fliegt er selbst.
func settle() -> void:
	state = State.HOLD
	hold = 0.55
	Sound.play("spear_throw",global_position)
	spread()
	spark()
	if hero.build and share >= 1:
		hero.build.powers.hauled()
	for foe: Variant in held:
		if not is_instance_valid(foe) or foe.health.current <= 0:
			continue
		if heavy(foe):
			if share >= 1:
				anchor = foe
			continue
		var way: Vector2 = hero.position-foe.position
		foe.stagger(daze())
		# Genau so viel Schwung, dass er kurz vor Elias zum Stehen kommt.
		foe.push = way.normalized()*sqrt(3300*maxf(0,way.length()-GAP))
	if anchor:
		hero.reel(anchor.position)

func keep(dt: float) -> void:
	hold -= dt
	var from := position
	if anchor:
		if is_instance_valid(anchor):
			position = anchor.position
		if hero.reeling <= 0 or hold <= 0:
			arrive()
		sweep(hero.position,from)
		return
	var tip: Revenant
	for foe: Variant in held:
		if is_instance_valid(foe) and foe.health.current > 0:
			tip = foe
	if tip == null:
		state = State.BACK
		burst()
		return
	position = tip.position
	sweep(from,position)
	if hold <= 0 or tip.push.length() < 60:
		arrive()

func arrive() -> void:
	burst()
	if hero.build:
		for foe: Variant in held:
			if is_instance_valid(foe) and foe.health.current > 0 and not heavy(foe):
				hero.build.executor.fire("hauled",foe)
		if anchor and stat("sky_ride") > 0:
			hero.build.executor.flare(hero.position,"Perun",140)
			hero.build.executor.lightning_area(hero.position,140,roundi(stat("sky_ride")))
	queue_free()

func retreat(dt: float) -> void:
	var from := position
	position = position.move_toward(hero.position,HOME*dt)
	sweep(from,position)
	if position.distance_to(hero.position) < 20:
		queue_free()

# Rückruf: Auf dem Heimweg trifft die Kette alles im Weg, nur nicht die Gepackten.
func sweep(from: Vector2, to: Vector2) -> void:
	if share < 1 or stat("recall") <= 0:
		return
	for foe: Revenant in hero.build.powers.foes():
		if foe in held or foe.get_instance_id() in passed or Geometry2D.get_closest_point_to_segment(foe.position,from,to).distance_to(foe.position) > 48:
			continue
		passed.append(foe.get_instance_id())
		foe.receive(hero.build.powers.scaled(stat("recall")),foe.position.direction_to(hero.position)*maxf(260,foe.push.length()))

# Glutkette: Am Ende des Zugs explodiert der Haken.
func burst() -> void:
	if share < 1 or stat("bomb") <= 0 or held.is_empty():
		return
	preload("res://district/ink.gd").spawn(get_parent(),position,"ring",Color("ff8244"),115,0.4).patron = "Brigid"
	Sound.play("blast",global_position)
	hero.build.executor.pulse(position,115,roundi(stat("bomb")),200)

func _draw() -> void:
	if not is_instance_valid(hero):
		return
	# Brusthöhe an beiden Enden, sonst schleift die Kette am Boden.
	var lift := PlayerInput.CHEST*0.8
	var home := to_local(hero.position)+lift
	var tip := lift
	var way := tip-home
	var length := way.length()
	if length < 4:
		return
	var along := way/length
	var side := along.orthogonal()
	var slack := 9.0 if state == State.BACK else (4.0 if state == State.OUT else 0.0)
	var count := maxi(1,floori(length/LINK))
	draw_line(home,tip,Color("9fe8f540"),14 if share >= 1 else 9)
	for i: int in count:
		var u := (i+0.5)/count
		var at := home.lerp(tip,u)+side*sin(u*TAU*2.0+left*0.05)*slack*sin(u*PI)
		if i % 2 == 0:
			var oval := PackedVector2Array()
			for k: int in 11:
				var turn := Vector2.from_angle(k*TAU/10)
				oval.append(at+along*turn.x*11+side*turn.y*6.5)
			draw_polyline(oval,Color("12101c"),7,true)
			draw_polyline(oval,Color("c9dbe6"),3.4,true)
		else:
			draw_line(at-along*9,at+along*9,Color("12101c"),8,true)
			draw_line(at-along*8,at+along*8,Color("f1fbff"),3.8,true)
	# Haken mit zwei Widerhaken.
	var hook := PackedVector2Array([tip+along*29,tip+side*8,tip-along*12+side*25,tip-along*3+side*5,tip-along*14,tip-along*3-side*5,tip-along*12-side*25,tip-side*8])
	draw_colored_polygon(hook,Color("dff3fa"))
	hook.append(hook[0])
	draw_polyline(hook,Color("12101c"),2.5,true)
	draw_circle(tip-along*12,6,Color("ffbc50"))
