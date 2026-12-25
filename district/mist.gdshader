shader_type canvas_item;
// Ziehender Nebel in der Tiefe unter dem Raum. Die Textur ist die Maske.
render_mode blend_mix, unshaded;
uniform vec3 near : source_color = vec3(0.05, 0.22, 0.20);
uniform vec3 far : source_color = vec3(0.16, 0.08, 0.26);

float hash(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float cloud(vec2 p) { return noise(p) * 0.55 + noise(p * 2.1 + 3.7) * 0.3 + noise(p * 4.3 + 9.1) * 0.15; }

void fragment() {
	vec2 p = UV * vec2(7.0, 6.6);
	float a = cloud(p + vec2(TIME * 0.05, TIME * 0.02));
	float b = cloud(p * 1.4 - vec2(TIME * 0.04, 0.0) + a);
	float veil = smoothstep(0.38, 0.8, b) * smoothstep(0.30, 1.0, UV.y);
	COLOR = vec4(mix(near, far, a), veil * 0.55 * texture(TEXTURE, UV).r);
}
