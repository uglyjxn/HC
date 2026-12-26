"""Blender-Bühne: Kamera des Spiels, Lichtgruppen und die Bildebenen, aus denen ink.py zeichnet.

Die Kamera schaut wie WorldView auf den Boden (PROJECTION 0,65). Ein Bildpunkt entspricht genau einem
Bildschirmpunkt bei 1080p, daher passt ein Bild ohne Umrechnen in den Raum.
"""
import math
import tempfile

import bpy
import numpy as np
import OpenEXR
from mathutils import Matrix, Vector

TMP = tempfile.gettempdir()
PROJ = .65
UP = math.sqrt(1 - PROJ * PROJ)
PPU = 112.5	# Bildpunkte je Einheit (100 Weltpixel) bei 1080p


def reset():
	bpy.ops.wm.read_factory_settings(use_empty=True)
	s = bpy.context.scene
	s.render.engine = 'CYCLES'
	s.cycles.device = 'CPU'
	s.cycles.max_bounces = 2
	s.cycles.diffuse_bounces = 1
	s.cycles.use_adaptive_sampling = False
	s.render.film_transparent = True
	s.view_settings.view_transform = 'Raw'
	s.render.use_persistent_data = True
	w = bpy.data.worlds.new('w')
	w.use_nodes = True
	w.node_tree.nodes['Background'].inputs[1].default_value = 0
	s.world = w
	return s


def material():
	"""Ein mattes Material für alles, die Farbe kommt aus dem Attribut "col"."""
	m = bpy.data.materials.get('stein')
	if m:
		return m
	m = bpy.data.materials.new('stein')
	m.use_nodes = True
	t = m.node_tree
	t.nodes.clear()
	a = t.nodes.new('ShaderNodeAttribute')
	a.attribute_name = 'col'
	d = t.nodes.new('ShaderNodeBsdfDiffuse')
	o = t.nodes.new('ShaderNodeOutputMaterial')
	t.links.new(a.outputs['Color'], d.inputs['Color'])
	t.links.new(d.outputs[0], o.inputs[0])
	return m


def white():
	m = bpy.data.materials.new('weiss')
	m.use_nodes = True
	t = m.node_tree
	t.nodes.clear()
	d = t.nodes.new('ShaderNodeBsdfDiffuse')
	d.inputs['Color'].default_value = (.8, .8, .8, 1)
	t.links.new(d.outputs[0], t.nodes.new('ShaderNodeOutputMaterial').inputs[0])
	return m


def lamp(kind, group, energy, pos=(0, 0, 0), aim=None, size=.2, angle=60, blend=.2, frame=Matrix()):
	"""Lichtquelle in einer Lichtgruppe. Farbe erst in ink.py, damit sie sich ohne neues Rendern ändern lässt."""
	d = bpy.data.lights.new(group, kind)
	d.energy = energy
	if kind == 'SUN':
		d.angle = size
	elif kind == 'AREA':
		d.size = size
	else:
		d.shadow_soft_size = size
	if kind == 'SPOT':
		d.spot_size = math.radians(angle)
		d.spot_blend = blend
	o = bpy.data.objects.new(group, d)
	o.location = frame @ Vector(pos)
	if aim is not None:
		o.rotation_euler = (frame @ Vector(aim) - o.location).to_track_quat('-Z', 'Y').to_euler()
	bpy.context.collection.objects.link(o)
	vl = bpy.context.view_layer
	if group not in vl.lightgroups:
		vl.lightgroups.add(name=group)
	o.lightgroup = group
	return o


class View:
	"""Bildausschnitt in Einheiten: x0..x1 und Bildschirmhöhe y0..y1 (nach unten, Boden y * 0,65)."""
	def __init__(self, x0, y0, x1, y1):
		self.box = x0, y0, x1, y1
		self.w, self.h = round((x1 - x0) * PPU), round((y1 - y0) * PPU)

	def camera(self):
		x0, y0, x1, y1 = self.box
		c = bpy.data.cameras.get('cam') or bpy.data.cameras.new('cam')
		o = bpy.data.objects.get('cam') or bpy.data.objects.new('cam', c)
		if o.name not in bpy.context.collection.objects:
			bpy.context.collection.objects.link(o)
		c.type = 'ORTHO'
		c.ortho_scale = max(x1 - x0, y1 - y0)
		c.clip_end = 200
		# Bildschirmhöhe = -(Y * PROJ + Z * UP)
		m = -(y0 + y1) / 2
		up, back = Vector((0, PROJ, UP)), Vector((0, -UP, PROJ))
		o.location = Vector(((x0 + x1) / 2, 0, 0)) + up * m + back * 60
		o.rotation_euler = (math.atan2(UP, PROJ), 0, 0)
		s = bpy.context.scene
		s.camera = o
		return s

	def shoot(self, tag, light=True, samples=14, group=None):
		"""Mit group brennt nur diese Lichtgruppe, so entrauscht Cycles jede für sich."""
		s = self.camera()
		for o in bpy.data.objects:
			if o.type == 'LIGHT':
				o.hide_render = bool(group) and o.lightgroup != group
		vl = s.view_layers[0]
		im = s.render.image_settings
		im.media_type = 'MULTI_LAYER_IMAGE'
		im.file_format = 'OPEN_EXR_MULTILAYER'
		im.color_depth = '32'
		for p in ('z', 'normal', 'position', 'object_index', 'diffuse_color'):
			setattr(vl, 'use_pass_' + p, not light)
		k = 1 if light else 2
		s.render.resolution_x, s.render.resolution_y = self.w * k, self.h * k
		s.render.resolution_percentage = 100
		s.cycles.samples = samples if light else 1
		s.cycles.use_denoising = light
		s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS' if light else 'BOX'
		s.cycles.filter_width = 1.2 if light else .01
		vl.material_override = (bpy.data.materials.get('weiss') or white()) if light else None
		s.render.filepath = f'{TMP}/atelier_{tag}_{"l" if light else "g"}.exr'
		bpy.ops.render.render(write_still=True)
		out = {}
		for p in OpenEXR.File(s.render.filepath).parts:
			for n, c in p.channels.items():
				out[n.split('.', 1)[1]] = c.pixels
		return out


def geometry(view, tag):
	g = view.shoot(tag, False)
	vec = lambda n, ks: g[n][..., :3] if n in g else np.dstack([g[f'{n}.{k}'] for k in ks])
	return {'z': g['Depth.Z'], 'n': vec('Normal', 'XYZ').astype(np.float16), 'p': vec('Position', 'XYZ'), 'id': np.rint(g['Object Index.X']).astype(np.int16), 'col': vec('Diffuse Color', 'RGB').astype(np.float16)}


def layers(view, tag, samples=14, scale=1.0):
	"""Alles, was ink.py braucht: Geometrie in doppelter Auflösung, Licht je Gruppe in einfacher (mal scale).

	Die Geometrie entsteht in Kacheln, sonst reichen 15 GB Speicher für einen ganzen Raum nicht."""
	x0, y0, x1, y1 = view.box
	nx, ny = max(1, round(view.w / 900)), max(1, round(view.h / 900))
	xs = [round(view.w * i / nx) for i in range(nx + 1)]
	ys = [round(view.h * i / ny) for i in range(ny + 1)]
	rows = []
	for a, b in zip(ys, ys[1:]):
		row = [geometry(View(x0 + c / PPU, y0 + a / PPU, x0 + d / PPU, y0 + b / PPU), tag) for c, d in zip(xs, xs[1:])]
		rows.append({k: np.concatenate([q[k] for q in row], 1) for k in row[0]})
	r = {k: np.concatenate([q[k] for q in rows], 0) for k in rows[0]}
	del rows, row
	r['light'] = {}
	import cv2
	for lg in [g.name for g in bpy.context.view_layer.lightgroups]:
		soft = View(*view.box)
		# Weiches Fülllicht hat keine scharfen Schatten, dafür reicht die halbe Größe
		k = scale * (.5 if lg in ('fuell', 'tiefe', 'rot') else 1)
		soft.w, soft.h = round(view.w * k), round(view.h * k)
		l = soft.shoot(tag, True, samples, lg)
		c = l['Combined'] if 'Combined' in l else np.dstack([l['Combined.' + k] for k in 'RGB'])
		r['light'][lg] = cv2.resize(np.maximum(c[..., :3].mean(-1), 0) / .8, (view.w, view.h), interpolation=cv2.INTER_LINEAR)
	return r
