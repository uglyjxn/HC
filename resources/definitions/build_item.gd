class_name BuildItem
extends Resource

@export var title: String
@export var patron: String
@export_enum("Attack", "Special", "Cast", "Dash", "Ultimate", "Passiv", "Duo", "Augment", "Trophäe") var slot: String
@export_multiline var description: String
# Jeder Eintrag muss erfüllt sein. "|" trennt Alternativen: Segenstitel oder Patron.
@export var requires: PackedStringArray
# Bild im Siegel, nur für Augments und Trophäen.
@export var icon: Texture2D
# Nur Augments: Waffe aus GameState.WEAPONS und Form ("base" = Grundform, leer = alle Formen).
@export var weapon := ""
@export var form := ""
# Nur Augments: Tastenfolge für die Karte, ob sie Übung braucht, und Dateinamen der Augments, die dazu passen.
@export var combo := ""
@export var hard := false
@export var partners: PackedStringArray
@export var effects: Array[EffectRule] = []

# Augments wirken nur mit ihrer Waffe, alles andere passt immer.
func fits(held: WeaponData) -> bool:
	return weapon == "" or (weapon == held.family and form in ["",held.variant])
