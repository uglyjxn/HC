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
# Eigene Elias-Clips für diese Waffe. Leer = elias.tres mit Säbel- und Lanzen-Clips.
@export var frames: SpriteFrames
# Bild für die Rüstkammer.
@export var picture: Texture2D
