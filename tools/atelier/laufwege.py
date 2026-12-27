"""Misst, wie frei die Räume sind: Anteil gerader Läufe über 6 Einheiten (rund 2 s), die an einer Requisite oder am Rand enden.

python tools/atelier/laufwege.py [old_town/market ...]
"""
import math
import sys

import numpy as np
from shapely import prepared
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import plan
import room

REACH, HERO = 6, .16


def score(r, runs=800):
	walk = room.ground(r).buffer(-HERO - .12)
	for p in room.pits(r):
		walk = walk.difference(p.buffer(HERO + .12))
	feet = [room.body(r, n, room.place(f, a, b, yaw)) for n, a, b, yaw, f in room.footprints_cache(r) if f]
	props = unary_union([Polygon(f).buffer(HERO) for f in feet if f])
	free = walk.difference(props)
	inside = prepared.prep(free)
	rng = np.random.default_rng(3)
	x0, y0, x1, y1 = walk.bounds
	hits = {'Requisite': 0, 'Rand': 0}
	n = 0
	while n < runs:
		p = Point(rng.uniform(x0, x1), rng.uniform(y0, y1))
		if not inside.contains(p):
			continue
		n += 1
		t = rng.uniform(0, math.tau)
		line = LineString([p, (p.x + REACH * math.cos(t), p.y + REACH * math.sin(t))])
		at = {k: p.distance(q) if not q.is_empty else math.inf for k, q in (('Requisite', line.intersection(props)), ('Rand', line.difference(walk)))}
		first = min(at, key=at.get)
		if at[first] < math.inf:
			hits[first] += 1
	return {k: round(100 * v / runs) for k, v in hits.items()}


if __name__ == '__main__':
	for key in sys.argv[1:] or plan.ROOMS:
		print(f'{key:26}', ', '.join(f'{k} {v} %' for k, v in score(plan.ROOMS[key]).items()))
