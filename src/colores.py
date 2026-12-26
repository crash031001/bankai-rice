#!/usr/bin/env python3
"""Ventana para cambiar todos los colores del tema japonés, al momento."""
import subprocess, sys, threading
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
from gi.repository import Gdk, GLib, Gtk
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tema as J

PRESETS_DIR = J.CONF / "mis-combinaciones"
BASE = J.FABRICA
PRESETS = {
    "Colores del paquete": {},
    "Sakura": {"acento": "#e8919d", "secundario": "#f2cdd0", "fondo": "#201a1f", "panel": "#2d242b", "texto": "#f0e1e4", "texto_suave": "#d9bfc4", "borde": "#5e4a55"},
    "Bambú": {"acento": "#a7c080", "secundario": "#d3c6aa", "fondo": "#1c211c", "panel": "#272e27", "texto": "#e2dfc8", "texto_suave": "#c5c1a4", "borde": "#4a5447"},
    "Índigo (aizome)": {"acento": "#8aa9e0", "secundario": "#c9d1e3", "fondo": "#141a2b", "panel": "#1e2640", "texto": "#e3e6ef", "texto_suave": "#b4bcd3", "borde": "#3d4a70"},
    "Sumi (tinta y rojo sello)": {"acento": "#d8574a", "secundario": "#bfb8a8", "fondo": "#151515", "panel": "#222222", "texto": "#e8e4d9", "texto_suave": "#b8b3a6", "borde": "#454545"},
}


class Ventana(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Colores de Bankai Rice", default_width=560, default_height=760)
        self.col = J.leer_colores()
        self.al_abrir = dict(self.col)
        self.filas, self.pendiente, self.ocupado, self.rellenando = {}, 0, False, False

        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin_top=12, margin_bottom=12, margin_start=14, margin_end=14)
        self.set_child(caja)

        arriba = Gtk.Box(spacing=8)
        arriba.append(Gtk.Label(label="Combinación"))
        self.lista = Gtk.DropDown(hexpand=True)
        self.cargar_lista()
        self.lista.connect("notify::selected", self.elegir_preset)
        arriba.append(self.lista)
        caja.append(arriba)

        cuerpo = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        rollo = Gtk.ScrolledWindow(vexpand=True)
        rollo.set_child(cuerpo)
        caja.append(rollo)

        grupo = None
        for g, clave, nombre, _ in J.COLORES:
            if g != grupo:
                grupo = g
                titulo = Gtk.Label(xalign=0, margin_top=12)
                titulo.set_markup(f"<b>{g}</b>")
                cuerpo.append(titulo)
            fila = Gtk.Box(spacing=8, margin_end=12)
            fila.append(Gtk.Label(label=nombre, xalign=0, hexpand=True))
            boton = Gtk.ColorDialogButton(dialog=Gtk.ColorDialog(title=nombre, with_alpha=False))
            texto = Gtk.Entry(width_chars=8, max_width_chars=8)
            auto = Gtk.Button(icon_name="edit-undo-symbolic", tooltip_text="Valor de fábrica")
            boton.connect("notify::rgba", self.desde_selector, clave)
            texto.connect("activate", self.desde_texto, clave)
            foco = Gtk.EventControllerFocus()
            foco.connect("leave", lambda _c, t=texto, k=clave: self.desde_texto(t, k))
            texto.add_controller(foco)
            auto.connect("clicked", lambda _b, k=clave: self.poner(k, BASE[k]))
            for w in (boton, texto, auto):
                fila.append(w)
            cuerpo.append(fila)
            self.filas[clave] = (boton, texto)

        abajo = Gtk.Box(spacing=8)
        self.nombre = Gtk.Entry(placeholder_text="Nombre para guardar", hexpand=True)
        abajo.append(self.nombre)
        for etiqueta, accion in (("Guardar", self.guardar), ("Deshacer todo", self.deshacer), ("Aplicar", self.releer)):
            b = Gtk.Button(label=etiqueta)
            b.connect("clicked", accion)
            abajo.append(b)
        caja.append(abajo)
        self.estado = Gtk.Label(xalign=0, wrap=True)
        caja.append(self.estado)
        self.pintar()
        self.decir("Los cambios se ven al momento." if J.ESTADO.exists()
                   else "El tema está desactivado: se guardan y se verán al activarlo.")

    def decir(self, t):
        self.estado.set_text(t)

    def pintar(self):
        self.rellenando = True
        real = J.resolver(self.col)
        for clave, (boton, texto) in self.filas.items():
            rgba = Gdk.RGBA()
            rgba.parse(real[clave])
            boton.set_rgba(rgba)
            texto.set_text(self.col[clave])
        self.rellenando = False

    def poner(self, clave, valor):
        if self.col[clave] != valor:
            self.col[clave] = valor
            self.cambiado()
        self.pintar()

    def desde_selector(self, boton, _p, clave):
        if not self.rellenando:
            c = boton.get_rgba()
            self.poner(clave, "#%02x%02x%02x" % tuple(round(v * 255) for v in (c.red, c.green, c.blue)))

    def desde_texto(self, texto, clave):
        v = texto.get_text().strip().lower()
        m = J.HEX.fullmatch(v)
        if m:
            self.poner(clave, "#" + m.group(1))
        elif v == "auto" and BASE[clave] == "auto":
            self.poner(clave, "auto")
        else:
            self.decir(f"«{v}» no es un color: usa el formato #rrggbb.")
            texto.set_text(self.col[clave])

    def cambiado(self):
        if J.paquetes.activo()["id"] != J.PAQUETE["id"]:      # no mezclar los colores de dos Bankai
            self.decir("Has cambiado de Bankai: cierra y abre esta ventana para editar sus colores.")
            return
        J.escribir_colores(self.col)
        if self.pendiente:
            GLib.source_remove(self.pendiente)
        self.pendiente = GLib.timeout_add(600, self.aplicar)

    def aplicar(self):
        if self.ocupado:          # ya hay una aplicación en marcha: reintentar
            return True
        self.pendiente = 0
        if not J.ESTADO.exists():
            self.decir("Guardado. Se verá al activar el tema.")
            return False
        self.ocupado = True
        self.decir("Aplicando…")

        def trabajo():
            r = subprocess.run([sys.executable, J.__file__, "aplicar"], capture_output=True, text=True)
            GLib.idle_add(listo, r.returncode)

        def listo(codigo):
            self.ocupado = False
            self.decir("Aplicado." if codigo == 0 else "No se pudo aplicar.")

        threading.Thread(target=trabajo, daemon=True).start()
        return False

    # ---- combinaciones ----
    def cargar_lista(self):
        self.propias = {f.stem: f for f in sorted(PRESETS_DIR.glob("*.txt"))}
        nombres = ["(elegir)"] + list(PRESETS) + list(self.propias)
        self.lista.set_model(Gtk.StringList.new(nombres))

    def elegir_preset(self, lista, _p):
        item = lista.get_selected_item()
        nombre = item.get_string() if item else "(elegir)"
        if nombre in self.propias:
            self.col = J.leer_colores(self.propias[nombre])
        elif nombre in PRESETS:
            self.col = {**BASE, **PRESETS[nombre]}
        else:
            return
        self.pintar()
        self.cambiado()

    def guardar(self, _b):
        nombre = self.nombre.get_text().strip().replace("/", "-")
        if not nombre or nombre.startswith("."):
            self.decir("Escribe un nombre para tu combinación.")
            return
        PRESETS_DIR.mkdir(exist_ok=True)
        J.escribir_colores(self.col, PRESETS_DIR / f"{nombre}.txt")
        self.cargar_lista()
        self.decir(f"Guardada «{nombre}».")

    def deshacer(self, _b):
        self.col = dict(self.al_abrir)
        self.pintar()
        self.cambiado()

    def releer(self, _b):
        self.col = J.leer_colores()
        self.pintar()
        self.cambiado()

    def do_close_request(self):
        if self.pendiente:
            GLib.source_remove(self.pendiente)
            self.pendiente = 0
            subprocess.Popen([sys.executable, J.__file__, "aplicar"])
        return False


app = Gtk.Application(application_id="local.bankai_rice.colores")
app.connect("activate", lambda a: (a.get_active_window() or Ventana(a)).present())
app.run()
