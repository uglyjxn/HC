shader_type canvas_item;

// Weißer Trefferblitz für Figuren-Sprites. Schwimmer verschwinden unter der Wasserlinie.
uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0);
// Höhe der Wasserlinie über dem Fußpunkt in Bildpunkten des Blatts. dry = 1: an Land.
uniform float waterline = 0.0;
uniform float dry : hint_range(0.0, 1.0) = 1.0;
// Wer aus dem Boden steigt, ist darunter noch unsichtbar. Bildpunkte des Blatts, 0 = ganz oben.
uniform float buried = 0.0;
// Spiegelbild: Alle Farben werden kaltes Glas, Rot wird helles Eis. Eine reine Tönung ließe die rote Kapuze rot.
uniform float mirror : hint_range(0.0, 1.0) = 0.0;
// Goldrand um Gegner mit Rüstung.
uniform float plate : hint_range(0.0, 1.0) = 0.0;
const float RIM = 5.0;
varying float height;

void vertex() {
	height = VERTEX.y;
}

void fragment() {
	if (plate > 0.0 && COLOR.a < 0.95) {
		float near = 0.0;
		for (int i = 0; i < 8; i++) {
			float turn = float(i) * 0.7854;
			vec2 at = UV + vec2(cos(turn), sin(turn)) * RIM * TEXTURE_PIXEL_SIZE;
			// Nicht ins Nachbarbild des Blatts greifen.
			vec2 inside = step(REGION_RECT.xy, at) * step(at, REGION_RECT.xy + REGION_RECT.zw);
			near = max(near, texture(TEXTURE, at).a * inside.x * inside.y);
		}
		COLOR = mix(vec4(vec3(1.0, 0.80, 0.36), 1.0) * near, COLOR, COLOR.a);
	}
	if (mirror > 0.0) {
		float light = dot(COLOR.rgb, vec3(0.62, 0.35, 0.18));
		vec3 glass = mix(vec3(0.02, 0.06, 0.20), vec3(0.20, 0.55, 1.0), smoothstep(0.0, 0.5, light));
		glass = mix(glass, vec3(0.88, 0.97, 1.0), smoothstep(0.45, 0.95, light));
		COLOR.rgb = mix(COLOR.rgb, glass * COLOR.a, mirror);
	}
	COLOR.rgb = mix(COLOR.rgb, flash_color.rgb, flash * COLOR.a);
	if (buried > 0.5) {
		// Aufgerissene Kante statt eines glatten Schnitts.
		COLOR.a *= 1.0 - step(34.0 - buried + 7.0 * sin(UV.x * 260.0) + 5.0 * sin(UV.x * 610.0), height);
	}
	float under = -waterline - 5.0 * sin(TIME * 5.0 + UV.x * 400.0);
	if (dry < 0.99 && height > under) {
		COLOR.rgb = mix(COLOR.rgb, vec3(0.10, 0.55, 0.56) * COLOR.a, 0.75);
		COLOR.a *= height > under + 14.0 ? 0.22 : 1.0;
	}
}
