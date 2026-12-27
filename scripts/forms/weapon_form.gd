class_name WeaponForm
extends RefCounted

# Basis einer freigeschalteten Waffenform: eigene Angriffe und Clips, Werte aus der .tres.
# Eine Form lebt einen Raum lang, danach legt AttackController sie frisch an.
var owner: AttackController
var hero: Hunter
var dash: DashController
# Bildschirmhöhe über dem Boden, nur Darstellung.
var lift := 0.0
var windup := 0.0
var stroke := Callable()
# Was in ein paar Augenblicken passiert: [Sekunden, Aufruf].
var later: Array[Array] = []
var begun := false

# ---- Von den Formen überschrieben ----

func begin() -> void:
	pass

func update(_dt: float) -> void:
	pass

func pace() -> float:
	return 1.0

# Clip, der läuft, solange Elias etwas hält. Leer = normales Stehen und Laufen.
func stance() -> String:
	return ""

# Elias ist in der Luft oder im Tanz: kein Laufen, kein Dash.
func bound() -> bool:
	return false

# Füllstand über der Kapuze von 0 bis 1, unter 0 gibt es keinen.
func gauge() -> float:
	return -1.0

# Steht als Nächstes der Schlusshieb an?
func finisher() -> bool:
	return false

func leave() -> void:
	pass

# ---- Ablauf ----

func step(dt: float) -> void:
	if not begun:
		begun = true
		begin()
	for item: Array in later.duplicate():
		item[0] -= dt
		if item[0] <= 0:
			later.erase(item)
			(item[1] as Callable).call()
	update(dt)

func after(seconds: float, what: Callable) -> void:
	later.append([seconds,what])

# ---- Helfer ----

func world() -> Node:
	return hero.get_parent()

func forged(key: String) -> bool:
	return owner.forge.has(key)

func pressed() -> bool:
	return owner.buffer > 0 or Input.is_action_pressed("attack")

# Spezial gedrückt? Verbraucht den Tastendruck.
func called() -> bool:
	if owner.special_buffer <= 0:
		return false
	owner.special_buffer = 0
	return true

# Dash-Angriff: Klick kurz nach dem Ausweichen.
func rushing() -> bool:
	if owner.buffer <= 0 or dash.window <= 0:
		return false
	dash.window = 0
	owner.buffer = 0
	return true

func act(clip: String, seconds := 0.0, toward := Vector2.ZERO) -> void:
	owner.acted.emit(clip,seconds,toward)

func spend(index: int) -> void:
	owner.buffer = 0
	owner.cooldown = owner.weapon.recovery[index]/(1.0 if index == 3 else owner.tempo(hero))
	owner.struck.emit(index)

# Ausholen, dann zuschlagen.
func swing(index: int, clip: String, wait: float, hit: Callable) -> void:
	spend(index)
	windup = wait
	stroke = hit
	act(clip,owner.cooldown)

func waiting(dt: float) -> bool:
	if windup <= 0:
		return false
	windup -= dt
	if windup <= 0:
		stroke.call()
	return true

func reach(index: int) -> float:
	return owner.weapon.reach[index]*(hero.build.powers.reach() if hero.build else 1.0)

# Trefferfläche mit den Werten des Angriffs aus der .tres.
func blow(index: int) -> void:
	var data := owner.weapon
	var power := hero.stats.roll(data.damage[index])
	var box := HitboxComponent.create(hero,hero.facing,data.reach[index],data.arc[index],power,data.push[index],false,data.lane(index))
	box.kind = "special" if index == 3 else "attack"
	box.step = index
	box.critical = hero.stats.critical
	echo(index,power)
	if index != 3 and hero.build:
		hero.build.combos.mods.multiply(index,hero.build.combos.mods.slash.bind(index))

func echo(index: int, power: int) -> void:
	if hero.build:
		hero.build.executor.echo(owner.weapon,index,power)

func special() -> void:
	if hero.build:
		hero.build.executor.special()

# Einzelner Treffer ohne Trefferfläche, löst Segen aus wie jeder andere.
func hurt(foe: Fighter, damage: float, impulse: Vector2, index: int) -> void:
	if not is_instance_valid(foe) or foe.health.current <= 0:
		return
	var amount := hero.stats.roll(roundi(damage))
	if hero.build:
		hero.build.strike(foe,amount,impulse,"special" if index == 3 else "attack",index)
	else:
		foe.receive(amount,impulse)

# Dauerschaden: zählt nicht als Waffentreffer.
func graze(foe: Fighter, damage: float) -> void:
	if is_instance_valid(foe) and foe.health.current > 0:
		foe.receive(roundi(damage*hero.stats.force()),Vector2.ZERO,false,true)

# Lebende Gegner im Umkreis, die nächsten zuerst.
func foes(at: Vector2, radius: float) -> Array[Revenant]:
	var found: Array[Revenant] = []
	for child: Node in world().get_children():
		if child is Revenant and child.health.current > 0 and child.position.distance_to(at) <= radius:
			found.append(child)
	found.sort_custom(func(a: Revenant, b: Revenant) -> bool:
		return a.position.distance_squared_to(at) < b.position.distance_squared_to(at))
	return found

func ahead(foe: Fighter, half: float) -> bool:
	return absf(hero.facing.angle_to(hero.position.direction_to(foe.position))) <= half

func fx(kind: String, at: Vector2, seconds: float, under := false) -> FormFx:
	return FormFx.spawn(hero,kind,at,seconds,under)
