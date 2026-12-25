class_name EffectRule
extends Resource

@export_enum("stat", "attack", "special", "cast", "dash", "ultimate", "kill", "hit", "chain", "slam", "wounded", "dodge", "hauled") var trigger: String
@export var operation: String
@export var amount: float
@export var duration: float
@export var radius: float
@export var conditions: PackedStringArray