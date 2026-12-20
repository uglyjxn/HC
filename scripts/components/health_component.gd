class_name HealthComponent
extends Node

signal died
var maximum: int
var current: int
var immune := 0.0
var lives := 0
var invincible := false
var elite := false
var armor := 0
var max_armor := 0

func setup(value: int, shield := 0, armored_elite := false) -> void:
	max_armor = shield
	armor = shield
	elite = armored_elite
	maximum = value
	current = value

func _physics_process(delta: float) -> void:
	immune = maxf(0, immune - delta)

func hurt(amount: int, grace: float, armor_scale := 1.0) -> bool:
	if invincible or immune > 0 or current <= 0:
		return false
	# armor_scale verstärkt nur den Rüstungsanteil, der Rest trifft das Leben normal.
	var absorbed := mini(armor, roundi(amount * armor_scale))
	armor -= absorbed
	current = maxi(0, current - maxi(0, amount - ceili(absorbed / armor_scale)))
	immune = grace
	if current == 0:
		if lives > 0:
			lives -= 1
			current = ceili(maximum * 0.5)
			immune = 1.5
		else:
			died.emit()
	return true