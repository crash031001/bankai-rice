#!/usr/bin/env python3
"""Pasa la silueta de una imagen a vector, separada en capas que la animación puede mover.
Solo para quien diseña (no se instala): pip install potracer numpy pillow
Uso: calcar.py receta.json imagen salida.json    — ver docs/GUIA-SILUETAS.md

receta: {"caja": [x0,y0,x1,y1], "escala": 8, "suave": 0.55, "umbral": 128, "relleno": true,
         "borra": [[[x,y],...]], "capas": {"nombre": {"dentro": [[[x,y],...]], "fuera": [[[x,y],...]]}}}
Las coordenadas son píxeles del recorte. Una capa sin "dentro" es la figura entera menos "fuera"."""
import json, sys
import numpy as np, potrace
from PIL import Image, ImageDraw, ImageFilter


def trazar(m, k, motas):
    p = potrace.Bitmap(Image.fromarray(np.where(m, 0, 255).astype("uint8")), blacklevel=.5).trace(turdsize=motas, alphamax=1.0, opttolerance=.15 * k)
    q = lambda v: f"{v.x / k:.2f} {v.y / k:.2f}"
    d = []
    for c in p:
        d.append("M" + q(c.start_point))
        d += [f"L{q(s.c)}L{q(s.end_point)}" if s.is_corner else f"C{q(s.c1)} {q(s.c2)} {q(s.end_point)}" for s in c.segments]
        d.append("Z")
    return "".join(d)


def _engordar(m, r):
    """Dilata con un disco: con un cuadrado, los cierres salen en escalón."""
    s = m.copy()
    for a in range(0, 360, 6):
        for f in (1, .55):
            dx, dy = round(r * f * np.cos(np.radians(a))), round(r * f * np.sin(np.radians(a)))
            s |= np.roll(m, (dy, dx), (0, 1))
    return s


def main(receta, imagen, salida):
    r = json.load(open(receta)); k = r.get("escala", 8)
    im = Image.open(imagen).convert("L").crop(r["caja"]); w, h = im.size
    im = im.resize((w * k, h * k), Image.LANCZOS).filter(ImageFilter.GaussianBlur(r.get("suave", .55) * k))
    m = np.asarray(im) < r.get("umbral", 128)

    def zona(poligonos):
        z = Image.new("1", (w * k, h * k)); d = ImageDraw.Draw(z)
        for p in poligonos:
            d.polygon([(x * k, y * k) for x, y in p], fill=1)
        return np.asarray(z)
    m &= ~zona(r.get("borra", []))
    motas = r.get("motas", 60)
    capas = {}
    if r.get("relleno"):                       # todo lo que el contorno encierra: el papel que va debajo del dibujo
        q, hueco = 4, r.get("hueco", 3)          # a 4 px por unidad; «hueco»: rendijas del contorno que se dan por cerradas
        chica = Image.fromarray(np.pad(m, k * 8).astype("uint8") * 255).resize(((w + 16) * q, (h + 16) * q), Image.BOX).point(lambda v: 255 * (v > 90))
        gorda = Image.fromarray(_engordar(np.asarray(chica) > 0, hueco * q / 2).astype("uint8") * 255).copy()
        ImageDraw.floodfill(gorda, (0, 0), 128)
        lleno = Image.fromarray((~_engordar(np.asarray(gorda) == 128, hueco * q / 2)).astype("uint8") * 255).resize(((w + 16) * k, (h + 16) * k), Image.BICUBIC).filter(ImageFilter.GaussianBlur(k * .3))
        capas["relleno"] = (np.asarray(lleno)[k * 8:-k * 8, k * 8:-k * 8] > 128) | m
    for n, c in r["capas"].items():
        base = capas["relleno"] if c.get("de") == "relleno" else m
        capas[n] = base & (zona(c["dentro"]) if "dentro" in c else True) & ~zona(c.get("fuera", []))
    json.dump({"ancho": w, "alto": h, "capas": {n: trazar(c, k, motas) for n, c in capas.items()}}, open(salida, "w"), indent=0)
    print({n: int(c.sum() / k / k) for n, c in capas.items()})


if __name__ == "__main__":
    main(*sys.argv[1:4])
