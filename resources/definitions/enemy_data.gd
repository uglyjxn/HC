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
# Nur Eliten mit eigenem Namen: Name, Kraft, die sie beim Sieg hergeben, und Größe im Bild.
@export var alias := ""
@export var trophy: BuildItem
@export var bulk := 1.0
# Schwimmer der Siele: Bei Flut kämpfen sie in der Rinne, bei Ebbe stranden sie.
@export var swims := false
# Die Flut bewegt ihn nicht.
@export var firm := false
# Panzer: Anteil, den er von vorn abfängt. Von hinten trifft jeder Hieb die Kette und zählt mehr.
@export var shell := 0.0
@export var tint := Color("f25d60")
@export var patterns := PackedStringArray(["bite"])
@export var second := PackedStringArray()
# Dritter Akt, nur für große Bosse.
@export var third := PackedStringArray()
# Zugabe großer Bosse, wenn „Zorn der Alten“ dreimal schlägt.
@export var encore := PackedStringArray()
# Eigene Angriffsmuster (Skript, das AttackPattern erweitert).
@export var brain: Script
# Unterzeile des Banners, wenn der Boss erscheint, und Titel samt Unterzeile seines zweiten Akts.
@export var line := "Der Herr der dreizehnten Stunde"
@export var fury := PackedStringArray()
# Sätze im Kampf: Auftritt, je einer pro weiterem Akt, Tod. Leer = er schweigt.
@export var barks := PackedStringArray()
