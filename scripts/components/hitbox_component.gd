class_name HitboxComponent
extends Area2D

var struck: Array[int] = []
var life := 0.13
var kind := "attack"
# Combo-Stufe und kritischer Wurf des auslösenden Angriffs.
var step := -1
var critical := false
var power: int
var force: float
var source: Fighter
var warning := false
# Eigene Zündzeit für Warnungen, die mitten im Angriff entstehen (0 = Warnzeit des Gegners).
var fuse := 0.0
var burnt := 0.0

# lane > 0: gerade Stoßbahn dieser Breite statt Kegel, beginnt leicht hinter dem Angreifer.
static func create(actor: Fighter, direction: Vector2, radius: float, degrees: float, damage: int, strength: float, preview := false, lane := 0.0) -> HitboxComponent:
	if not preview and actor is Hunter and actor.build:
		radius *= actor.build.powers.reach()
	var box := HitboxComponent.new()
	box.source = actor
	box.warning = preview
	box.power = damage
	box.force = strength
	box.collision_layer = 0 if preview else (32 if actor.collision_layer == 2 else 64)
	box.collision_mask = 0 if preview else (16 if actor.collision_layer == 2 else 8)
	var polygon := CollisionPolygon2D.new()
	var points := PackedVector2Array()
	if lane > 0:
		var half := lane * 0.5
		points.append(Vector2(-18, -half))
		points.append(Vector2(radius - half, -half))
		for i: int in 9:
			points.append(Vector2(radius - half, 0) + Vector2.from_angle(PI * (i / 8.0 - 0.5)) * half)
		points.append(Vector2(-18, half))
	elif degrees < 360:
		points.append(Vector2.ZERO)
	if lane <= 0:
		for i: int in (33 if degrees < 360 else 32):
			points.append(Vector2.from_angle(deg_to_rad(degrees * (i / 32.0 - 0.5))) * radius)
	polygon.polygon = points
	polygon.disabled = preview
	box.add_child(polygon)
	box.size_fx=radius
	box.lane_fx=lane
	box.angle_fx=deg_to_rad(degrees)
	actor.get_parent().add_child(box)
	box.global_position = actor.global_position
	box.rotation = direction.angle()
	box.area_entered.connect(box.contact)
	if not preview:
		box.swing()
	return box

func contact(area: Area2D) -> void:
	if not area is HurtboxComponent or not is_instance_valid(source) or source.health.current == 0:
		return
	var target := area.get_parent() as Fighter
	if target.get_instance_id() in struck:
		return
	struck.append(target.get_instance_id())
	var impulse := global_position.direction_to(target.global_position) * force
	if kind == "echo":
		# Schattenschwestern lösen keine weiteren Segen aus.
		target.receive(power,Vector2.ZERO,false,true)
	elif source is Hunter and source.build:
		var forge: WeaponAugments = source.attack.forge
		var amount := power
		if kind == "attack" and forge.has("steel_spring"):
			# Federstahl: außen immer kritisch.
			if global_position.distance_to(target.global_position)/size_fx >= WeaponAugments.TIP and not critical:
				amount = roundi(power*(1.0+forge.n("steel_spring",0.6)))
		source.build.strike(target,amount,impulse,kind,step)
		if kind == "attack" and lane_fx > 0:
			forge.pin(target)
	else:
		if target is Hunter and source is Revenant and source.id:
			RunManager.slayer = source.id
		target.receive(roundi(power*source.weakness()),impulse)

func _physics_process(delta: float) -> void:
	if warning:
		return
	life -= delta
	if life <= 0:
		queue_free()
var size_fx:=0.0
var lane_fx:=0.0
var angle_fx:=0.0

func swing()->void:
	paint.call_deferred()

func paint()->void:
	if not is_instance_valid(source) or not is_inside_tree():return
	var player:=source as Hunter
	var thrust:bool=player!=null and (player.attack.weapon.family in ["spear","gun"] or lane_fx>0)
	var full:=angle_fx>=TAU-.01
	var strong:=force>=400 or full
	var color:=Color("ff3855")
	if player:color=Color("ffbf43") if strong else Color("57e9ec")
	var mode:="ring" if full else ("thrust" if thrust else "cut")
	var fx=preload("res://district/ink.gd").spawn(get_parent(),position,mode,color,size_fx,.36 if strong else .24,rotation)
	if player:
		var seal:=preload("res://district/seal.gd")
		fx.patron=seal.for_slot(player,"Special" if kind=="special" else "Attack")
		if fx.patron!="":fx.ink=seal.tone(fx.patron)
	fx.span=angle_fx
	if player:
		fx.weight*=1.5 if strong else 1.0
	else:
		# Der Hieb bestätigt nur die Warnung am Boden, er soll sie und die nächste nicht verdecken.
		fx.weight=.6
		fx.duration=.22
	fx.reverse=player!=null and player.attack.combo==2
