class_name Backdrop
extends ColorRect

# Ruhiger Hintergrund für Gespräche und Karten: Das Spiel dahinter wird unscharf, dunkel und fast farblos.
# Ein matter Schein hebt die Figur oder die Karten davon ab.
const CODE := "
shader_type canvas_item;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform vec4 glow : source_color = vec4(0.0);
uniform vec2 spot = vec2(0.5);
uniform float light = 0.3;
void fragment() {
	vec3 far = vec3(0.0);
	for (int x = -1; x <= 1; x++)
		for (int y = -1; y <= 1; y++)
			far += textureLod(screen, SCREEN_UV + vec2(float(x), float(y) * 1.78) * 0.012, 4.0).rgb;
	far /= 9.0;
	far = mix(vec3(dot(far, vec3(0.3, 0.59, 0.11))), far, 0.45) * light;
	float edge = smoothstep(0.95, 0.25, distance(UV, vec2(0.5, 0.45)));
	float pool = smoothstep(1.0, 0.0, length((UV - spot) * vec2(1.78, 1.0)) / 0.62);
	COLOR = vec4(vec3(0.022, 0.027, 0.055) + far * edge + glow.rgb * glow.a * pool * pool, 1.0);
}"

static var shared: Shader

func _init(light: float) -> void:
	if shared == null:
		shared = Shader.new()
		shared.code = CODE
	size = Vector2(1280,720)
	mouse_filter = MOUSE_FILTER_IGNORE
	material = ShaderMaterial.new()
	material.shader = shared
	material.set_shader_parameter("light",light)

# at in Bildschirmpunkten, die Deckkraft von tint ist die Stärke.
func shine(tint: Color, at: Vector2) -> void:
	material.set_shader_parameter("glow",tint)
	material.set_shader_parameter("spot",at/size)
