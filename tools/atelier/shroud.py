"""Verhüllte Steinfiguren: ein Tuch fällt in Blender auf eine Gliederpuppe, die Falten entstehen durch die Simulation.

python tools/atelier/shroud.py [name ...]     schreibt cache/<name>.npz (verts, faces)
"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).parent
# Kugelketten (x, y, z, r). Blick nach -y, Höhe in Einheiten zu 100 Weltpixeln.
BODIES = {
	'mourner': {
		'robe': [(.74, 0), (.70, .3), (.60, 1.1), (.50, 1.9), (.46, 2.3)],
		'chains': [
			[(0, .02, 1.9, .40), (0, .0, 2.3, .40), (0, -.06, 2.62, .24)],
			[(0, -.20, 2.98, .25), (0, -.27, 3.14, .24)],
			[(-.38, 0, 2.42, .19), (-.50, -.22, 1.95, .15), (-.10, -.60, 2.05, .12), (-.03, -.60, 2.36, .09)],
			[(.38, 0, 2.42, .19), (.50, -.22, 1.95, .15), (.10, -.60, 2.05, .12), (.03, -.60, 2.36, .09)],
		], 'veil': 1.75,
	},
	'kneeler': {
		'robe': [(.95, 0), (.92, .25), (.74, .7), (.52, 1.15), (.44, 1.4)],
		'chains': [
			[(0, .05, 1.0, .42), (0, -.05, 1.45, .39), (0, -.20, 1.75, .24)],
			[(0, -.42, 1.98, .24), (0, -.52, 1.98, .23)],
			[(-.36, -.08, 1.52, .18), (-.48, -.42, 1.15, .14), (-.10, -.82, 1.28, .11), (-.03, -.84, 1.55, .09)],
			[(.36, -.08, 1.52, .18), (.48, -.42, 1.15, .14), (.10, -.82, 1.28, .11), (.03, -.84, 1.55, .09)],
		], 'veil': 1.45,
	},
	'bearer': {
		'robe': [(.76, 0), (.70, .3), (.58, 1.1), (.49, 1.9), (.46, 2.35)],
		'chains': [
			[(0, .02, 1.9, .40), (0, .02, 2.4, .40), (0, 0, 2.72, .23)],
			[(0, -.06, 3.10, .25), (0, -.12, 3.26, .24)],
			[(-.40, 0, 2.5, .19), (-.60, -.32, 2.05, .14), (-.34, -.86, 2.0, .11)],
			[(.40, 0, 2.5, .19), (.60, -.32, 2.05, .14), (.34, -.86, 2.0, .11)],
		], 'veil': 2.1,
	},
}


def robe(prof, n=180, m=60):
	"""Faltenrock: Drehkörper, dessen Falten nach unten tiefer werden."""
	h = prof[-1][1]
	z = np.linspace(0, h, m)
	r = np.interp(z, [p[1] for p in prof], [p[0] for p in prof])
	a = np.linspace(0, np.pi * 2, n, endpoint=False)
	v = []
	for q, s in zip(z, r):
		d = 1 - q / h
		f = np.abs(np.sin(a * 6.5 + .5 * np.sin(a * 2) + q * .25)) ** .7 * .5 + np.abs(np.sin(a * 11 + 1 + .7 * np.sin(a * 3))) * .3
		t = s * (1 + (f - .5) * (.10 + .24 * d))
		v += list(np.c_[np.cos(a) * t, np.sin(a) * t, np.full(n, q)])
	f = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
	return np.array(v), f


def body(chains):
	mb = bpy.data.metaballs.new('b')
	mb.resolution = .07
	mb.threshold = .05
	ob = bpy.data.objects.new('b', mb)
	bpy.context.collection.objects.link(ob)
	for c in chains:
		for a, b in zip(c, c[1:]):
			n = max(2, int(np.linalg.norm(np.subtract(b, a)[:3]) / .08))
			for i in range(n):
				p = np.array(a) + (np.array(b) - a) * i / (n - 1)
				e = mb.elements.new()
				e.co = p[:3]
				e.radius = p[3] * 1.25
	bpy.context.view_layer.update()
	me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
	bpy.data.objects.remove(ob)
	o = bpy.data.objects.new('body', me)
	bpy.context.collection.objects.link(o)
	return o


def drape(name):
	bpy.ops.wm.read_factory_settings(use_empty=True)
	sc = bpy.context.scene
	spec = BODIES[name]
	b = body(spec['chains'])
	rv, rf = robe(spec['robe'])
	me = bpy.data.meshes.new('robe')
	me.from_pydata(rv.tolist(), [], rf)
	ro = bpy.data.objects.new('robe', me)
	bpy.context.collection.objects.link(ro)
	ro.modifiers.new('c', 'COLLISION')
	ro.collision.thickness_outer = .02
	b.modifiers.new('c', 'COLLISION')
	b.collision.thickness_outer = .03
	b.collision.cloth_friction = 12
	bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
	g = bpy.context.object
	g.modifiers.new('c', 'COLLISION')
	g.collision.thickness_outer = .02
	g.collision.cloth_friction = 20
	top = max(v.co.z for v in b.data.vertices)
	head = max(b.data.vertices, key=lambda v: v.co.z).co
	bpy.ops.mesh.primitive_circle_add(vertices=8, radius=1, fill_type='NGON')
	bpy.data.objects.remove(bpy.context.object)
	n, R = 68, spec['veil']
	xs = np.linspace(-R, R, n)
	vs, keep = [], {}
	for i, x in enumerate(xs):
		for j, y in enumerate(xs):
			if np.hypot(x, y) < R:
				keep[i, j] = len(vs)
				vs.append((x + head.x, y + head.y * .5, top + .06))
	fs = [(keep[i, j], keep[i + 1, j], keep[i + 1, j + 1], keep[i, j + 1]) for i in range(n - 1) for j in range(n - 1) if all(k in keep for k in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)))]
	me = bpy.data.meshes.new('cloth')
	me.from_pydata(vs, [], fs)
	c = bpy.data.objects.new('cloth', me)
	bpy.context.collection.objects.link(c)
	m = c.modifiers.new('cloth', 'CLOTH')
	s = m.settings
	s.quality = 10
	s.mass = .5
	s.tension_stiffness = s.compression_stiffness = 22
	s.shear_stiffness = 8
	s.bending_stiffness = .6
	s.air_damping = 1.5
	m.collision_settings.distance_min = .02
	m.collision_settings.use_self_collision = True
	m.collision_settings.self_distance_min = .012
	F = 70
	m.point_cache.frame_end = F
	for f in range(1, F + 1):
		sc.frame_set(f)
	c.modifiers.new('s', 'SUBSURF').render_levels = 1
	c.modifiers['s'].levels = 1
	o = c.modifiers.new('t', 'SOLIDIFY')
	o.thickness = .03
	e = c.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
	v = np.array([x.co[:] for x in e.vertices], np.float32)
	f = np.array([p.vertices[:] for p in e.polygons], np.int32)
	bv = np.array([x.co[:] for x in b.data.vertices], np.float32)
	bf = [list(p.vertices) for p in b.data.polygons]
	f = f.tolist() + [[i + len(v) for i in q] for q in rf] + [[i + len(v) + len(rv) for i in q] for q in bf]
	f = np.array([q if len(q) == 4 else q + q[-1:] for q in f], np.int32)
	v = np.concatenate([v, rv, bv]).astype(np.float32)
	(HERE / 'cache').mkdir(exist_ok=True)
	np.savez_compressed(HERE / f'cache/{name}.npz', v=v, f=f)
	print(name, len(v), v.min(0), v.max(0), flush=True)


if __name__ == '__main__':
	for n in sys.argv[1:] or BODIES:
		drape(n)
