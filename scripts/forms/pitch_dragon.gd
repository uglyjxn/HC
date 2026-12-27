extends WeaponForm

# Pechdrache: Feuerstrahl, solange man hält. Zu lange, und der Kessel muss abkühlen.
# Rechtsklick spuckt Pech: Es klebt und geht am Feuer in Flammen auf.
const TANK := 2.8
const HEATING := 2.2
const COOLING := 1.2
const TICK := 0.25
const THROW := 250.0
const POOLS := 3
const PUDDLES := 10
const TIPS := "res://assets/forms/pechdrache.json"
static var tips: Dictionary

var heat := 0.0
var hot := false
var warm := false
var spraying := false
var tick := 0.0
var beat := 0
var breath: FormFx
# Hinterlader: die zweite Flamme aus dem Kessel.
var rear: FormFx
var pools: Array[FormFx] = []
var dropped := Vector2.INF

func pace() -> float:
	return 0.55 if spraying else 1.0

func stance() -> String:
	return "spray" if spraying else ""

func gauge() -> float:
	return heat/tank() if heat > 0 else -1.0

# Drehlauf: Der Kessel hält doppelt so lange durch.
func tank() -> float:
	return TANK*(1.0+owner.forge.n("autofire",1.0))

func leave() -> void:
	if is_instance_valid(breath):
		breath.queue_free()
	if is_instance_valid(rear):
		rear.queue_free()

# Mündung auf dem Bild, beim Rendern aus dem Modell gemessen.
func muzzle(clip: String) -> Vector2:
	if tips.is_empty():
		tips = JSON.parse_string(FileAccess.get_file_as_string(TIPS))
	var tip: Array = tips[clip].tip[posmod(roundi(atan2(hero.facing.x,hero.facing.y)*8/TAU),8)]
	return hero.position+Vector2(tip[0],tip[1])

# Abgelaufene Lachen löschen sich selbst, sie müssen vor jedem Zugriff aus der Liste.
# Variant, weil ein freigegebenes Objekt nicht als FormFx übergeben werden kann.
func step(dt: float) -> void:
	pools = pools.filter(func(pool: Variant) -> bool: return is_instance_valid(pool) and not pool.is_queued_for_deletion())
	super(dt)

func update(dt: float) -> void:
	tend(dt)
	trail()
	spraying = false
	if dash.remaining <= 0 and rushing():
		if forged("bayonet"):
			owner.forge.bayonet()
		else:
			swing(4,"slug",0.05,puff)
	if waiting(dt):
		show_breath()
		return
	if heat > 0 and heat <= dt*COOLING and warm:
		cooled()
	heat = maxf(0,heat-dt*COOLING)
	if heat <= 0:
		hot = false
	if dash.remaining <= 0:
		if owner.cooldown <= 0 and called():
			swing(3,"slug",0.07,spit)
		elif owner.cooldown <= 0 and not hot and pressed():
			spray(dt)
	show_breath()
	tick = maxf(0,tick-dt)

func show_breath() -> void:
	if not is_instance_valid(breath):
		breath = fx("breath",hero.position,0)
	breath.position = muzzle("spray")
	breath.aim = hero.facing
	breath.lit = spraying
	if not forged("breech"):
		return
	if not is_instance_valid(rear):
		rear = fx("breath",hero.position,0)
	rear.position = 2*hero.position-breath.position
	rear.position.y = breath.position.y
	rear.aim = -hero.facing
	rear.lit = spraying

func spray(dt: float) -> void:
	owner.buffer = 0
	spraying = true
	heat += dt*HEATING
	if tick <= 0:
		tick = TICK/owner.tempo(hero)/(1.6 if forged("autofire") else 1.0)
		# Jeder achte Stoß zählt als Schlusshieb, sonst hätte der Strahl nie einen.
		beat += 1
		var index := 2 if beat % 8 == 0 else 0
		owner.struck.emit(index)
		scorch(index)
	warm = warm or heat > tank()*0.5
	if heat < tank():
		return
	if forged("overpressure"):
		vent()
	else:
		hot = true
		Sound.play("gas_burst",hero.global_position)

# Zählt für Augments wie Nachladen, aber nur, wenn der Kessel vorher wenigstens halb heiß war.
func cooled() -> void:
	warm = false
	if hero.build:
		hero.build.combos.reloaded()

# Alles im Kegel brennt, Pech fängt Feuer.
func scorch(index: int) -> void:
	lick(0,1,index)
	echo(index,owner.weapon.damage[index])
	if hero.build:
		hero.build.combos.mods.multiply(index,lick.bind(index))

# Eine Flammenzunge, von der Blickrichtung aus gedreht. Grobschrot macht sie breiter und länger.
func lick(turn: float, share: float, index: int) -> void:
	var data := owner.weapon
	var way := hero.facing.rotated(turn)
	var broad := 1.0+owner.forge.n("buckshot",0.3)
	var long := reach(index)*broad
	var half := deg_to_rad(data.arc[index])*0.5*broad
	var far := Footing.clear(hero,hero.position,hero.position+way*long)
	for foe: Revenant in foes(hero.position,long):
		if absf(way.angle_to(hero.position.direction_to(foe.position))) <= half and Footing.clear(hero,hero.position,foe.position) >= hero.position.distance_to(foe.position)-1:
			hurt(foe,data.damage[index]*share,way*(26.0 if index in [0,2] else data.push[index]),index)
	for pool: FormFx in pools:
		var along := clampf((pool.position-hero.position).dot(way),0,far)
		if not pool.lit and pool.position.distance_to(hero.position+way*along) < pool.radius+10:
			ignite(pool)

func puff() -> void:
	hero.push = -hero.facing*160
	scorch(4)
	var burst := fx("blaze",hero.position+hero.facing*110,0.4)
	burst.scale = Vector2.ONE*0.6

# Überdruck: Statt zu überhitzen bläst der Kessel ab.
func vent() -> void:
	heat = 0
	cooled()
	spraying = false
	owner.cooldown = 0.35
	fx("steam",hero.position,0.6)
	Sound.play("gas_burst",hero.global_position)
	for foe: Revenant in foes(hero.position,190):
		hurt(foe,owner.forge.n("overpressure",70),hero.position.direction_to(foe.position)*560,2)

# ---- Pech ----

func spit() -> void:
	special()
	echo(3,owner.weapon.damage[3])
	hero.push = -hero.facing*220
	var land := Footing.furthest(hero,hero.position,hero.position+hero.facing*minf(THROW,Footing.clear(hero,hero.position,hero.position+hero.facing*THROW)))
	var glob := fx("blob",muzzle("slug"),0.32)
	glob.tip = land-glob.position
	after(0.32,pour.bind(land,88.0,8.0))

func pour(at: Vector2, radius: float, seconds: float) -> void:
	var same := pools.filter(func(pool: FormFx) -> bool: return (pool.radius > 60) == (radius > 60))
	if same.size() >= (POOLS if radius > 60 else PUDDLES):
		same[0].queue_free()
		pools.erase(same[0])
	var pool := fx("pitch",at,seconds,true)
	pool.radius = radius
	pool.beat = 0
	pools.append(pool)

# Pechspur: Der Dash lässt kleine Lachen liegen.
func trail() -> void:
	if dash.remaining <= 0 or not forged("pitch_trail"):
		dropped = Vector2.INF
		return
	if not dropped.is_finite() or dropped.distance_to(hero.position) > 48:
		dropped = hero.position
		pour(hero.position,46,5)

func tend(dt: float) -> void:
	for pool: FormFx in pools.duplicate():
		pool.beat -= dt
		if pool.beat > 0:
			continue
		pool.beat = 0.25
		for foe: Revenant in foes(pool.position,pool.radius+10):
			if pool.lit:
				graze(foe,11 if pool.radius > 60 else 11+owner.forge.n("pitch_trail",10))
			else:
				foe.mired = 0.35

func ignite(pool: FormFx) -> void:
	if pool == null or pool.lit:
		return
	pool.lit = true
	pool.age = 0
	pool.duration = 3.2
	var share := pool.radius/88
	fx("blaze",pool.position,0.6).scale = Vector2.ONE*share
	Sound.play("blast",pool.global_position,linear_to_db(share))
	for foe: Revenant in foes(pool.position,pool.radius+30*share):
		hurt(foe,owner.weapon.damage[3]*share,pool.position.direction_to(foe.position)*owner.weapon.push[3],3)
	# Das Feuer springt auf Lachen in der Nähe über.
	for other: FormFx in pools:
		if not other.lit and other.position.distance_to(pool.position) < 230:
			var id := other.get_instance_id()
			after(0.16,func() -> void: ignite(instance_from_id(id) as FormFx))
