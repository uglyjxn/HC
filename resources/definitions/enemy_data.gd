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
# Eigene Angriffsmuster (Skript, das AttackPattern erweitert).
@export var brain: Script
# Unterzeile des Banners, wenn der Boss erscheint, und Titel samt Unterzeile seines zweiten Akts.
@export var line := "Der Herr der dreizehnten Stunde"
@export var fury := PackedStringArray()
# Sätze im Kampf: Auftritt, zweiter Akt, Tod. Leer = er schweigt.
@export var barks := PackedStringArray()
