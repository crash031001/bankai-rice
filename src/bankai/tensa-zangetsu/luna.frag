#version 440
// Versión mínima: una luna y nada más. Al soltarse, crece y el escritorio aparece por su hueco.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float ratio;     // ancho / alto
    float radio;     // de la luna, en altos de pantalla
    float traza;     // 0..1 cuánto se ha dibujado
    float carga;     // 0..1 de hueso a negra con el filo encendido
    float abre;      // 0..1 el hueco deja ver el escritorio
    float giro;      // radianes
    vec2 centro;
    vec4 tono;
    vec4 papel;
    vec4 tinta;
};
layout(binding = 1) uniform sampler2D letras;

void main() {
    vec2 uv = qt_TexCoord0;
    vec2 m = vec2((uv.x - 0.5) * ratio, uv.y - 0.5) - centro;
    float c = cos(giro), s = sin(giro);
    m = vec2(c * m.x + s * m.y, -s * m.x + c * m.y);
    float px = fwidth(m.x) + fwidth(m.y);
    float disco = length(m) - radio;
    float hueco = length(m - vec2(-0.34, -0.18) * radio) - radio * 0.93;
    float creciente = max(disco, -hueco);
    float punta = fract((atan(m.y, m.x) + 2.35) / 6.2832);
    float trazada = 1.0 - smoothstep(traza * 1.12 - 0.10, traza * 1.12, punta);
    float cuerpo = (1.0 - smoothstep(-px, px, creciente)) * trazada;

    float crece = max(radio / 0.21, 1.0);                                   // el filo engorda, pero menos que la luna
    float g = 0.0021 * pow(crece, 0.45);
    float filo = exp(-pow(creciente / (g + px * 0.5), 2.0)) * trazada * carga;
    filo = max(filo, exp(-pow(disco / (g + px * 0.5), 2.0)) * abre * 0.8);           // también donde el hueco toca la noche
    float halo = exp(-max(creciente, 0.0) / (0.030 * pow(crece, 0.6))) * trazada * carga * 0.34;

    vec3 col = mix(tinta.rgb, papel.rgb, texture(letras, uv).a);
    col += tono.rgb * halo * (1.0 - cuerpo);
    col = mix(col, mix(papel.rgb, vec3(0.012, 0.010, 0.012), carga), cuerpo);

    // el hueco: dentro del disco y fuera del creciente
    float dentro = (1.0 - smoothstep(-px, px, disco)) * smoothstep(-px, px, -hueco) * abre;
    float a = 1.0 - dentro;
    vec3 sal = col * a;
    vec3 luz = mix(tono.rgb, papel.rgb, 0.30);
    float brillo = clamp(filo + halo * dentro * 0.6, 0.0, 1.0);
    sal = mix(sal, luz * max(filo, 0.0) + tono.rgb * halo * dentro * 0.6 * (1.0 - filo), brillo);
    a = max(a, brillo);
    fragColor = vec4(min(sal, vec3(a)), a) * qt_Opacity;
}
