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
# Nur Augments: was sich an der Waffe ändert, ob es ein Umbau oder ein Verstärker ist, und Dateinamen der Augments,
# die besonders gut damit stapeln.
@export var part := ""
@export var rebuild := false
@export var partners: PackedStringArray
@export var effects: Array[EffectRule] = []

# Augments wirken nur mit ihrer Waffe, alles andere passt immer.
func fits(held: WeaponData) -> bool:
	return weapon == "" or (weapon == held.family and form in ["",held.variant])
