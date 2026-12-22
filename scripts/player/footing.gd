class_name Footing
extends RefCounted

# Wo Elias nach einem Sprung stehen darf: auf festem Boden, nicht in einer Wand und nur dort,
# von wo ein Weg zurück in den Raum führt.
const BODY := 20.0
const STEP := 12.0

static func open(hero: Hunter, point: Vector2) -> bool:
	if AbyssPit.swallows_at(hero.get_tree(),point):
		return false
	var circle := CircleShape2D.new()
	circle.radius = BODY
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = circle
	query.transform = Transform2D(0,point)
	query.collision_mask = 1 | AbyssPit.LAYER
	return hero.get_world_2d().direct_space_state.intersect_shape(query,1).is_empty() and connected(hero,point)

static func connected(hero: Hunter, point: Vector2) -> bool:
	if hero.build == null or hero.build.town.layout == null:
		return true
	var paths := hero.build.town.paths
	var from := walkable(paths,point)
	var to := walkable(paths,hero.build.town.layout.get_node("PlayerStart").position)
	return from != Vector2i.MAX and to != Vector2i.MAX and not paths.get_id_path(from,to).is_empty()

# Nächste freie Zelle des Wegerasters oder Vector2i.MAX.
static func walkable(paths: AStarGrid2D, point: Vector2) -> Vector2i:
	var cell := Vector2i((point/paths.cell_size).round())
	for shift: Vector2i in [Vector2i.ZERO,Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
		if paths.is_in_boundsv(cell+shift) and not paths.is_point_solid(cell+shift):
			return cell+shift
	return Vector2i.MAX

# Weitester fester Boden auf der Strecke. Ohne einen bleibt Elias, wo er ist.
static func furthest(hero: Hunter, from: Vector2, to: Vector2) -> Vector2:
	var length := from.distance_to(to)
	var way := from.direction_to(to)
	while length > 0:
		if open(hero,from+way*length):
			return from+way*length
		length -= STEP
	return from

# Wie weit man von from nach to kommt, bevor etwas im Weg ist.
static func clear(node: Node2D, from: Vector2, to: Vector2, mask := 1) -> float:
	var hit := node.get_world_2d().direct_space_state.intersect_ray(PhysicsRayQueryParameters2D.create(from,to,mask))
	return from.distance_to(to) if hit.is_empty() else from.distance_to(hit.position)
