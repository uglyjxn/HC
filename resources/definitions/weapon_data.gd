class_name WeaponData
extends Resource

# Reihenfolge: drei Hiebe, Rundumschlag, Dash-Angriff.
@export var returning := false
@export var title: String
@export var damage: PackedInt32Array
@export var reach: PackedFloat32Array
@export var arc: PackedFloat32Array
@export var recovery: PackedFloat32Array
@export var push: PackedFloat32Array
# Breite der Stoßbahn je Angriff. 0 = Kegel aus arc.
@export var width: PackedFloat32Array

func lane(index: int) -> float:
	return width[index] if index < width.size() else 0.0


# Schusswaffe: Läufe, Zielen und Nachladen regelt DoubleGun.
@export var gun := false
# Schildwaffe: Stöße, Laden und Vergeltung regelt CathedralDoor.
@export var door := false
# Freischaltbare Form einer Waffe: Skript, das WeaponForm erweitert und die Angriffe selbst regelt.
@export var form: Script
# Schlüssel der Waffe aus GameState.WEAPONS und der Form aus GameState.FORMS. Danach richten sich die Augments.
@export var family := ""
@export var variant := "base"
# Preis einer Form in Erinnerungen.
@export var price := 0
# Eigene Elias-Clips für diese Waffe. Leer = elias.tres mit Säbel- und Lanzen-Clips.
# Nur der Pfad: Menüs lesen Name, Preis und Bild, ohne die großen Bilderbögen zu laden.
@export_file("*.tres") var clips := ""
# Lädt die Clips. Wer sie zeigt, hält sie auch fest (HunterSprite).
var frames: SpriteFrames:
	get: return load(clips) if clips else null
# Bild für die Rüstkammer.
@export var picture: Texture2D
