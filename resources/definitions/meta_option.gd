class_name MetaOption
extends Resource

@export var title: String
@export var detail: String
@export var cost: int
@export var limit := 1
@export var points := 0
# Glocken: Wirkung bei einem, zwei und drei Schlägen.
@export var strokes := PackedStringArray()