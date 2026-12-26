#!/usr/bin/env python3
"""Ventana para elegir tu Bankai. Todo el trabajo (y la marcha atrás) lo hace tema.py."""
import subprocess, sys, threading
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import GLib, Gtk, Pango
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tema as J
from paquetes import activo, listar


class Ventana(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Elige tu Bankai", default_width=620, default_height=720)
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=14, margin_bottom=14, margin_start=14, margin_end=14)
        self.set_child(caja)
        rollo = Gtk.ScrolledWindow(vexpand=True)
        self.lista = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18)
        rollo.set_child(self.lista)
        caja.append(rollo)
        self.estado = Gtk.Label(xalign=0, wrap=True)
        caja.append(self.estado)
        self.botones = []
        buenos, malos = listar(J.BASE)
        for p in buenos:
            self.lista.append(self.ficha(p))
        for por in malos.values():
            self.lista.append(Gtk.Label(label=f"No se puede usar — {por}", xalign=0, wrap=True))
        self.marcar()
        self.estado.set_text("Se guardan aparte tus colores, nombre y fondo de cada Bankai." if J.ESTADO.exists()
                             else "El tema está desactivado: tu elección se verá al activarlo.")

    def ficha(self, p):
        f = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        vista = p["carpeta"] / "vista.jpg"
        if vista.is_file():
            foto = Gtk.Picture.new_for_filename(str(vista))
            foto.set_size_request(-1, 240)
            foto.set_content_fit(Gtk.ContentFit.COVER)
            foto.set_alternative_text(p["lectura"])
            f.append(foto)
        fila = Gtk.Box(spacing=10)
        titulo = Gtk.Label(xalign=0, hexpand=True)
        titulo.set_markup(f"<big><b>{GLib.markup_escape_text(p['nombre'])}</b></big>  {GLib.markup_escape_text(p['lectura'])}")
        fila.append(titulo)
        boton = Gtk.Button()
        boton.connect("clicked", self.elegir, p["id"])
        self.botones.append((p["id"], boton))
        fila.append(boton)
        f.append(fila)
        d = p.get("descripcion")
        texto = d.get("es" if (GLib.get_language_names() or [""])[0].startswith("es") else "en", "") if isinstance(d, dict) else ""
        if isinstance(texto, str) and texto:
            f.append(Gtk.Label(label=texto, xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD))
        return f

    def marcar(self, ocupado=False):
        puesto = activo()["id"]
        for i, b in self.botones:
            b.set_label("Puesto" if i == puesto else "Usar")
            b.set_sensitive(not ocupado and i != puesto)

    def elegir(self, _b, ident):
        self.marcar(ocupado=True)
        self.estado.set_text("Preparando…")

        def trabajo():
            r = subprocess.run([sys.executable, J.__file__, "paquete", ident], capture_output=True, text=True)
            GLib.idle_add(listo, r.returncode, (r.stdout if r.returncode == 0 else r.stderr).strip().splitlines())

        def listo(codigo, lineas):
            self.marcar()
            self.estado.set_text(lineas[-1] if lineas else ("Listo." if codigo == 0 else "No se pudo cambiar."))
        threading.Thread(target=trabajo, daemon=True).start()


app = Gtk.Application(application_id="local.bankai_rice.selector")
app.connect("activate", lambda a: (a.get_active_window() or Ventana(a)).present())
app.run()
