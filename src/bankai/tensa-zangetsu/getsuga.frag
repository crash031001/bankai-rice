#version 440
// Tensa Zangetsu: la luna, el humo negro que la cubre y la media luna que barre la pantalla.
// El ruido viene de una textura: cuatro lecturas por píxel bastan y no ahoga a una gráfica integrada.
layout(location = 0) in vec2 qt_TexCoord0;
layout(location = 0) out vec4 fragColor;
layout(std140, binding = 0) uniform buf {
    mat4 qt_Matrix;
    float qt_Opacity;
    float time;      // reloj continuo (sigue durante la espera)
    float ratio;     // ancho / alto
    float luna;      // 0..1 cuánto se ha trazado
    float humo;      // 0..1 presión del humo
    float carga;     // 0..1 la luna se vuelve negra y prende
    float negativo;  // 1 durante el fotograma de impacto
    float avance;    // posición de la onda
    float retro;     // cuánto ha retrocedido la luna para tomar impulso
    vec4 tono;
    vec4 papel;
    vec4 tinta;
};
layout(binding = 1) uniform sampler2D ruido;    // R y G: dos nubes que se repiten sin costura
layout(binding = 2) uniform sampler2D letras;   // el nombre; solo se usa su alfa

const vec2 DIR = vec2(0.9615, -0.2747);         // hacia dónde vuela el Getsuga
const vec2 CENTRO = vec2(0.20, -0.02);

void main() {
    vec2 uv = qt_TexCoord0;
    vec2 p = vec2((uv.x - 0.5) * ratio, uv.y - 0.5);
    float s = dot(p, DIR), q = dot(p, vec2(-DIR.y, DIR.x));

    // ---- la onda: el centro va delante, las puntas detrás ----
    float n1 = texture(ruido, vec2(s * 0.20 - time * 0.7, q * 1.7)).g * 0.62
             + texture(ruido, vec2(s * 0.45 - time * 1.1, q * 4.3)).g * 0.38;      // vetas a lo largo del vuelo
    float d = s - (avance - 0.42 * q * q);                                  // > 0: aún no ha llegado
    float grueso = 0.34 * max(0.0, 1.0 - q * q * 1.15);
    float cola = d + grueso + (n1 - 0.5) * 0.56;                            // borde trasero, desgarrado
    if (cola < -0.22) { fragColor = vec4(0.0); return; }                    // ya es escritorio

    // ---- la escena de tinta ----
    vec2 m = p - CENTRO + DIR * retro;
    m.x *= 1.0 - 0.35 * min(retro, 1.0);                                     // se estira al coger velocidad
    float ang = atan(m.y, m.x);
    float r = 0.335;
    float disco = length(m) - r;
    float hueco = length(m - vec2(-0.115, -0.060)) - r * 0.93;
    float creciente = max(disco, -hueco);
    float giro = fract((ang + 2.35) / 6.2832);                               // se traza de punta a punta
    float trazada = 1.0 - smoothstep(luna * 1.12 - 0.10, luna * 1.12, giro);
    float cuerpo = (1.0 - smoothstep(0.0, 0.0035, creciente)) * trazada;

    float n2 = texture(ruido, p * vec2(1.15, 0.34) + vec2(0.0, time * 0.13)).g;
    float n3 = texture(ruido, p * vec2(2.3, 0.62) + vec2(n2 * 0.30, time * 0.30)).r;
    float llama = n2 * 0.66 + n3 * 0.34;
    float altura = 0.74 - 0.62 * humo - 0.16 * smoothstep(0.2, 0.9, abs(p.x));   // un mar de llamas, más alto a los lados
    float h = p.y - altura + (llama - 0.5) * 0.80;
    float nube = smoothstep(0.0, 0.05, h) * smoothstep(0.02, 0.25, humo);
    float filo = exp(-pow(h / 0.0060, 2.0)) * (0.35 + 0.65 * n3) * smoothstep(0.1, 0.5, humo);
    float brasa = exp(-abs(h) * 16.0) * smoothstep(0.1, 0.5, humo);

    vec3 noche = mix(tinta.rgb, papel.rgb, negativo);
    vec3 luz = mix(papel.rgb, tinta.rgb, negativo);
    float halo = exp(-max(creciente, 0.0) * 5.0) * luna * (1.0 - negativo);
    vec3 col = noche + tono.rgb * halo * (0.09 + 0.10 * carga);
    vec3 cara = luz * (0.90 + 0.16 * n3);
    cara = mix(cara, vec3(0.012, 0.010, 0.012), carga * (1.0 - negativo));
    col = mix(col, cara, cuerpo);
    float aro = exp(-pow(creciente / 0.0055, 2.0)) * trazada * carga * (1.0 - negativo);
    float aura = exp(-max(creciente, 0.0) * 17.0) * (1.0 - cuerpo) * trazada * carga * (0.25 + 1.1 * n3 * n3) * (1.0 - negativo);
    col += tono.rgb * aura * 0.75;
    col = mix(col, mix(tono.rgb, papel.rgb, 0.45), aro);

    float nl = nube * (1.0 - negativo);
    col = mix(col, tinta.rgb * 0.45, nl * 0.94);
    col += tono.rgb * (filo * 0.85 + brasa * 0.14) * (1.0 - negativo);

    col = mix(col, luz, texture(letras, uv).a);

    // ---- la onda sobre la escena ----
    float dentro = 1.0 - smoothstep(-0.004, 0.0, d);
    float veta = (exp(-pow((n1 - 0.64) / 0.030, 2.0)) + 0.5 * exp(-pow((n1 - 0.36) / 0.022, 2.0))) * smoothstep(0.01, 0.14, -d);
    vec3 filoOnda = vec3(0.010, 0.008, 0.010) + tono.rgb * veta * 0.80;
    col += tono.rgb * exp(-max(d, 0.0) * 13.0) * 0.55 * step(0.0, d);         // el resplandor va delante
    col = mix(col, filoOnda, dentro);
    float corte = exp(-pow(d / 0.0065, 2.0));
    col = mix(col, mix(tono.rgb, papel.rgb, 0.75), corte);

    float queda = smoothstep(-0.012, 0.0, cola);                              // opaco hasta el borde trasero
    float estela = exp(-pow((cola + 0.004) / 0.012, 2.0)) * dentro;
    float rastro = (1.0 - queda) * exp(cola * 20.0) * dentro * 0.55;
    vec3 sal = col * queda + tono.rgb * (estela * 0.95 + rastro);
    float a = clamp(queda + estela * 0.9 + rastro, 0.0, 1.0);
    fragColor = vec4(min(sal, vec3(a)), a) * qt_Opacity;
}
