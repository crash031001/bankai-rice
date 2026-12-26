#version 440
// Viento en la ropa: ondas que nacen quietas en el pivote (la cintura) y crecen hacia el borde de la tela.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float time;
    float fuerza;      // en fracción del alto
    float ratio;       // ancho / alto
    float desde;       // a qué distancia del pivote empieza a moverse
    float hasta;       // y dónde se mueve del todo
    vec2 pivote;
    vec4 tinte;        // alfa > 0: pinta la silueta de un solo color
};
layout(binding = 1) uniform sampler2D src;
void main() {
    vec2 p = vec2(qt_TexCoord0.x * ratio, qt_TexCoord0.y), c = vec2(pivote.x * ratio, pivote.y);
    vec2 r = p - c;
    float d = length(r);
    vec2 u = r / max(d, 1e-4), n = vec2(-u.y, u.x);
    float w = smoothstep(desde, hasta, d);
    float a = dot(n, p);
    float onda = sin(d * 17.0 - time * 5.2 + a * 4.0) + 0.45 * sin(d * 33.0 - time * 8.3 + a * 9.0 + 1.7);
    p -= (n * onda + u * 0.35 * sin(time * 3.1 + a * 7.0)) * fuerza * w * w;
    vec4 t = texture(src, vec2(p.x / ratio, p.y));
    fragColor = mix(t, vec4(tinte.rgb, 1.0) * t.a, tinte.a) * qt_Opacity;
}
