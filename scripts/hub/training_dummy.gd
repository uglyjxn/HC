class_name TrainingDummy
extends Revenant

# Übungsskelett im Hof: steht fest am Pfahl, greift nie an und geht nie kaputt.
# Für die Waffen ist es ein Gegner wie jeder andere, zu schwer für die Silberkette (Elias fliegt hin).
# Über dem Hut steht, was die laufende Trefferserie bringt.

# So lange nach dem letzten Treffer endet die Serie.
const REST := 3.0
# Schwere Hiebe drehen es einmal um den Pfahl.
const SPIN := 1.0
var home := Vector2.ZERO
var total := 0
var started := 0.0
var last := -REST
var clock := 0.0
var turning := 0.0
var sense := 1.0
@onready var board: Node2D = $Board

func _ready() -> void:
	super()
	home = position
	facing = Vector2.DOWN
	board.draw.connect(draw_board)

# Steht schon da, statt aus dem Boden zu steigen.
func settled() -> void:
	($Sprite as EnemySprite).age = EnemySprite.RISE

func receive(base: int, impulse: Vector2, slam := false, secondary := false, armor_scale := 1.0) -> void:
	health.current = health.maximum
	super(base,impulse,slam,secondary,armor_scale)
	var dealt := health.maximum-health.current
	health.current = health.maximum
	push = Vector2.ZERO
	if dealt <= 0:
		return
	if clock-last >= REST:
		total = 0
		started = clock
	total += dealt
	last = clock
	if impulse.length() > 400 and turning <= 0:
		turning = SPIN
		sense = -1.0 if impulse.x < 0 else 1.0

func stagger(duration: float) -> void:
	state = State.STUNNED
	timer = maxf(duration,0.7)

# Schaden je Sekunde, ein einzelner Hieb zählt als eine Sekunde.
func rate() -> int:
	return roundi(total/maxf(1.0,last-started))

func _physics_process(dt: float) -> void:
	clock += dt
	flash = maxf(0,flash-dt)
	# Manche Angriffe schieben ihr Ziel oder nehmen es mit. Der Pfahl hält.
	push = Vector2.ZERO
	position = home
	if hold > 0:
		hold -= dt
		return
	timer -= dt
	if state == State.STUNNED and timer <= 0:
		state = State.IDLE
	turning = maxf(0,turning-dt)
	facing = Vector2.DOWN.rotated(-sense*TAU*pow(turning/SPIN,2))

func _process(_dt: float) -> void:
	board.queue_redraw()

func _draw() -> void:
	draw_circle(Vector2.ZERO,34,Color("00000070"))

# In Bildschirmpixeln, damit die Schrift nicht gestaucht wird.
func draw_board() -> void:
	var shown := clampf((REST-(clock-last))*2.0,0,1)
	if total == 0 or shown <= 0:
		return
	board.draw_set_transform(Vector2.ZERO,0,Vector2(1,1/WorldView.PROJECTION))
	var top := -($Sprite as EnemySprite).head_height()-16
	write("Schaden %d" % total,top-20,24,Color("ffd77a"),shown)
	write("%d je Sekunde" % rate(),top,18,Color("e9dcc0"),shown)

func write(value: String, y: float, size: int, color: Color, alpha: float) -> void:
	var font := UiStyle.font("menu_fett")
	board.draw_string_outline(font,Vector2(-150,y),value,HORIZONTAL_ALIGNMENT_CENTER,300,size,6,Color(0.04,0.03,0.07,0.9*alpha))
	board.draw_string(font,Vector2(-150,y),value,HORIZONTAL_ALIGNMENT_CENTER,300,size,Color(color,alpha))
