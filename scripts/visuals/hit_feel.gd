class_name HitFeel
extends RefCounted

# Stellschrauben für das Treffergefühl, je Härte: leichter Treffer, harter Treffer, tödlicher Treffer.
# Schaden und Rückstoß stehen hier nicht, das hier ist nur Darstellung.
const LIGHT := 0
const HEAVY := 1
const KILL := 2
# Trefferpause in Sekunden.
# Leichte Treffer halten nur Elias und den Getroffenen an, die anderen das ganze Bild.
const STOP: Array[float] = [0.045,0.043,0.05]
# Zittern und Stoß der Kamera in Bildpunkten.
const SHAKE: Array[float] = [2.0,6.0,7.0]
const KICK: Array[float] = [4.0,11.0,13.0]
const PUNCH: Array[float] = [0.0,0.018,0.026]
# Wie stark sich die getroffene Figur biegt.
const BEND: Array[float] = [0.6,1.0,1.0]
# Dauer der Zeitlupe nach dem letzten Gegner.
const SLOW := 0.5

# Echte Dauer des letzten Bildes, auch während der Zeitlupe. Main setzt sie.
static var real := 1.0/60.0
# Größer als 0: feste Bildzeit für Filmaufnahmen.
static var fixed := 0.0

# Richtung eines Stoßes auf dem Bildschirm (die Welt ist in Y gestaucht).
static func screen(impulse: Vector2) -> Vector2:
	return WorldView.project(impulse).normalized()

# Gedämpftes Nachfedern: sofort voll da, schwingt einmal zurück.
static func spring(time: float) -> float:
	return exp(-9.0*time)*cos(21.0*time)

# Zittern im Stand während der Trefferpause, quer durch alle Bilder gleich schnell.
static func tremble(time: float) -> float:
	return 1.0 if fmod(time,0.05) < 0.025 else -1.0
