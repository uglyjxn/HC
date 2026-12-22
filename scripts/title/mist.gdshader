shader_type canvas_item;
// Ziehender Dunst zwischen den Häuserzeilen, oben und unten auslaufend.
uniform float strength = 0.5;
uniform vec3 tint : source_color = vec3(0.42, 0.52, 0.74);

float hash(vec2 p) {
	vec3 a = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	a += dot(a, a.yzx + 33.33);
	return fract((a.x + a.y) * a.z);
}

float noise(vec2 p) {
	vec2 a = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(a), hash(a + vec2(1, 0)), f.x), mix(hash(a + vec2(0, 1)), hash(a + vec2(1)), f.x), f.y);
}

void fragment() {
	vec2 q = UV * vec2(6.0, 2.6);
	float n = noise(q + vec2(TIME * 0.05, 0.0)) * 0.6 + noise(q * 2.3 + vec2(TIME * 0.09, 3.0)) * 0.28 + noise(q * 5.1 + vec2(TIME * 0.13, 7.0)) * 0.12;
	float edge = smoothstep(0.0, 0.45, UV.y) * (1.0 - smoothstep(0.6, 1.0, UV.y));
	COLOR = vec4(tint, smoothstep(0.32, 0.8, n) * edge * strength);
}
