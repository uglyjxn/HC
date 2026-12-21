class_name BuildItem
extends Resource

@export var title: String
@export var patron: String
@export_enum("Attack", "Special", "Cast", "Dash", "Ultimate", "Passiv", "Duo", "Relikt") var slot: String
@export_multiline var description: String
# Jeder Eintrag muss erfüllt sein. "|" trennt Alternativen: Segenstitel oder Patron.
@export var requires: PackedStringArray
# Bild im Siegel, nur für Relikte.
@export var icon: Texture2D
@export var effects: Array[EffectRule] = []