shader_type canvas_item;

// Weißer Trefferblitz für Figuren-Sprites. Schwimmer verschwinden unter der Wasserlinie.
uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0);
// Höhe der Wasserlinie über dem Fußpunkt in Bildpunkten des Blatts. dry = 1: an Land.
uniform float waterline = 0.0;
uniform float dry : hint_range(0.0, 1.0) = 1.0;
// Wer aus dem Boden steigt, ist darunter noch unsichtbar. Bildpunkte des Blatts, 0 = ganz oben.
uniform float buried = 0.0;
varying float height;

void vertex() {
	height = VERTEX.y;
}

void fragment() {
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
