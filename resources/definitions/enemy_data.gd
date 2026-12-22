class_name EnemyData
extends Resource

@export var life: int
@export var speed: float
@export var damage: int
@export var reach: float
@export var warning: float

@export var armor := 0
@export var elite := false
@export var title := "Wiedergänger"
@export var tint := Color("f25d60")
@export var patterns := PackedStringArray(["bite"])
@export var second := PackedStringArray()
# Dritter Akt, nur für große Bosse.
@export var third := PackedStringArray()