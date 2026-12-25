#version 440
// Reiatsu: llama de tinta negra con filo del color de acento, que fluye hacia arriba.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float time;
    float power;     // 0 nada · 0.35 contenida · 1 liberada
    float ratio;     // ancho / alto
    vec4 tone;
    vec4 paper;
};
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
    vec2 i = floor(p), f = fract(p);
    f = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) {
    float v = 0.0, a = 0.5;
    for (int i = 0; i < 5; i++) { v += a * noise(p); p = p * 2.03 + vec2(1.7, 9.2); a *= 0.5; }
    return v;
}
void main() {
    vec2 uv = qt_TexCoord0;
    float x = (uv.x - 0.5) * ratio;
    float h = 1.0 - uv.y;                                  // 0 abajo, 1 arriba
    vec2 q = vec2(x * 4.2, h * 2.6 - time * 1.7);
    float warp = fbm(q + vec2(0.0, -time * 0.6));
    float n = fbm(q * 1.35 + warp * 1.6);
    float alto = mix(0.25, 1.12, power);                   // la llama crece con el poder
    float ancho = mix(0.10, 0.30, power) * (1.0 - 0.72 * clamp(h / alto, 0.0, 1.0));
    float d = ancho - abs(x + (warp - 0.5) * 0.20 * h) + (n - 0.52) * 0.34 - max(0.0, h - alto * 0.62) * 0.55;
    float cuerpo = smoothstep(0.0, 0.012, d);
    // de fuera hacia dentro: halo, filo claro, anillo de tinta y un interior encendido
    float filo = cuerpo * (1.0 - smoothstep(0.006, 0.020, d));
    float tintaAnillo = cuerpo * (1.0 - smoothstep(0.050, 0.085, d));
    float halo = smoothstep(-0.16, 0.0, d) * (1.0 - cuerpo);
    float centro = exp(-x * x * 26.0) * (1.0 - smoothstep(0.35, 0.95, h));
    float veta = fbm(q * vec2(2.2, 1.1) + warp * 2.0);
    vec3 hondo = tone.rgb * 0.34;
    vec3 col = mix(hondo, tone.rgb, clamp(centro * 1.25 + (veta - 0.5) * 0.9, 0.0, 1.0));
    col = mix(col, paper.rgb, clamp(centro - 0.55, 0.0, 1.0) * 0.9);
    col = mix(col, vec3(0.022, 0.010, 0.018), tintaAnillo);
    col = mix(col, mix(tone.rgb, paper.rgb, 0.5), filo);
    col = mix(tone.rgb, col, cuerpo);
    float a = max(cuerpo, halo * halo * 0.55);
    a *= smoothstep(0.0, 0.05, power) * qt_Opacity;
    fragColor = vec4(col * a, a);
}
