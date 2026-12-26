#version 440
// Aura de la figura: su propia silueta difuminada, estirada hacia arriba en lenguas. Con time fijo queda quieta.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float time;
    float power;       // 0 nada · 1 plena
    float ratio;
    float suelo;       // altura (0..1) donde se apaga
    vec4 tono;
    vec4 nucleo;
};
layout(binding = 1) uniform sampler2D src;   // silueta difuminada (alfa)
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { return 0.55 * noise(p) + 0.3 * noise(p * 2.1 + 4.7) + 0.15 * noise(p * 4.3 + 9.1); }
void main() {
    vec2 uv = qt_TexCoord0, p = vec2(uv.x * ratio, uv.y);
    float n = fbm(vec2(p.x * 9.0, p.y * 4.5 + time * 1.5));
    float m = fbm(vec2(p.x * 20.0 + 3.0, p.y * 8.0 + time * 2.6));
    float sube = (0.02 + 0.10 * n * n) * power;
    vec2 q = uv + vec2((m - 0.5) * 0.035 / ratio, sube);
    float cerca = texture(src, q).a, lejos = texture(src, uv + vec2(0.0, sube * 0.5)).a;
    float lengua = smoothstep(0.16 + 0.20 * m, 0.52 + 0.20 * m, cerca);
    float filo = lengua * (1.0 - smoothstep(0.40, 0.80, cerca));
    float a = clamp(0.55 * lengua + 0.45 * filo + 0.40 * lejos * lejos, 0.0, 1.0);
    a += (hash(gl_FragCoord.xy) - 0.5) / 160.0;                       // sin bandas en los tonos oscuros
    a *= power * (1.0 - smoothstep(suelo - 0.22, suelo, uv.y)) * qt_Opacity;
    vec3 col = mix(tono.rgb, nucleo.rgb, 0.55 * filo);
    fragColor = vec4(col, 1.0) * clamp(a, 0.0, 1.0);
}
