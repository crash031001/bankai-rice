#version 440
// El aura del reloj: hilos que nacen en el filo de la luna, se despegan y suben. Con «tiempo» parado es una imagen fija.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float tiempo;
    float fuerza;    // 1 en reposo; sube con el clic
    float derecha;   // borde de la ventana, en radios desde el centro
    vec2 medio;      // medio tamaño del recuadro, en radios
    vec4 tono;
    vec4 papel;
};
layout(binding = 1) uniform sampler2D ruido;

void main() {
    vec2 p = (qt_TexCoord0 * 2.0 - 1.0) * medio;
    float t = tiempo;
    float d0 = length(p);
    if (d0 < 0.93) { fragColor = vec4(0.0); return; }          // lo tapa el disco

    // retrocede por la corriente hasta el filo y suma la luz que encuentra
    vec2 q = p;
    float luz = 0.0;
    const int N = 18;
    for (int i = 0; i < N; i++) {
        float k = float(i) / float(N), d = length(q);
        vec2 n = q / d;
        float a = atan(n.y, n.x) / 6.2831853;
        float brasa = texture(ruido, vec2(a * 2.0 + t * 0.011, t * 0.045)).r * 0.62
                    + texture(ruido, vec2(a * 5.0 - t * 0.017, 0.37 + t * 0.080)).r * 0.38;
        brasa = smoothstep(0.40, 0.86, brasa) * (0.60 - 0.40 * n.y);
        float f = (d - 1.0) / 0.055;
        luz += exp(-f * f) * brasa * pow(1.0 - k, 1.5);
        float sube = min(1.0, 0.30 + k * 1.5);
        float lado = texture(ruido, q * 0.16 + vec2(0.0, t * 0.055)).g - 0.5;
        q -= (n * 0.62 * (1.0 - 0.75 * sube) + vec2(lado * 1.1, -sube)) * 0.056;
    }
    luz = luz * 0.62 * fuerza;
    luz = luz / (1.0 + 0.30 * luz * luz);
    float halo = exp(-max(d0 - 1.0, 0.0) / 0.13) * 0.30 * fuerza;

    // ascuas sueltas
    float ascua = 0.0;
    for (int i = 0; i < 9; i++) {
        float h = fract(float(i) * 0.6180 + 0.13), v = fract(t * (0.10 + 0.07 * h) + h * 7.31);
        float a = -3.0 + 2.86 * fract(float(i) * 0.7548 + 0.31);
        vec2 c = vec2(cos(a), sin(a)) * (1.02 + 0.22 * v) + vec2(sin(v * 5.0 + h * 9.0) * 0.05, -0.62 * v);
        vec2 e = (p - c) / vec2(0.011, 0.018);
        ascua += exp(-dot(e, e)) * smoothstep(0.0, 0.12, v) * (1.0 - v);
    }

    // se apaga antes de llegar a los bordes: nunca se ve un corte recto
    float marco = smoothstep(0.0, 0.42, medio.y + p.y) * smoothstep(0.0, 0.18, derecha - p.x)
                * smoothstep(0.0, 0.2, p.x + medio.x) * smoothstep(0.0, 0.15, medio.y - p.y);
    float a = clamp(luz * 0.85 + halo + ascua, 0.0, 1.0) * marco;
    vec3 col = mix(tono.rgb, papel.rgb, clamp((luz - 0.75) * 0.45 + ascua * 0.5, 0.0, 0.5));
    fragColor = vec4(col * a, a) * qt_Opacity;
}
