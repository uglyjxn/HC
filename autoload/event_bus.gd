extends Node

signal impact(at: Vector2, amount: int, heavy: bool, friendly: bool)
# Nur für die Darstellung: wer getroffen wurde, woher und wie hart (HitFeel.LIGHT … HitFeel.KILL).
signal hit(target: Fighter, impulse: Vector2, grade: int)
signal finished
signal wall_slam(at: Vector2)
# Die Rüstung eines Gegners ist zerbrochen.
signal armor_broken(at: Vector2)
# Meldung des Auftragsbuchs: Überschrift und Name.
signal notice(heading: String, name: String)