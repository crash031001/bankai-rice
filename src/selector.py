#!/usr/bin/env python3
"""Ventana para elegir tu Bankai y el diseño de la barra. Todo el trabajo (y la marcha atrás) lo hace tema.py."""
import subprocess, sys, threading
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, GLib, Gtk, Pango
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tema as J
from paquetes import activo, listar


class Ventana(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Elige tu Bankai", default_width=800, default_height=700)
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=14, margin_bottom=14, margin_start=14, margin_end=14)
        self.set_child(caja)
        pila = Gtk.Stack(vexpand=True)
        caja.append(Gtk.StackSwitcher(stack=pila, halign=Gtk.Align.CENTER))
        self.lista, self.anima, self.barras, self.reloj = (Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=n) for n in (18, 12, 8, 12))
        for nombre, titulo, hoja in (("bankai", "Bankai", self.lista), ("animacion", "Animación", self.anima), ("barra", "Barra", self.barras),
                                      ("reloj", "Reloj", self.reloj)):
            rollo = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
            rollo.set_child(hoja)
            pila.add_titled(rollo, nombre, titulo)
        self.pila = pila
        self.estilo = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), self.estilo, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        caja.append(pila)
        self.estado = Gtk.Label(xalign=0, wrap=True)
        caja.append(self.estado)
        self.botones = []
        buenos, malos = listar(J.BASE)
        for p in buenos:
            self.lista.append(self.ficha(p))
        for por in malos.values():
            self.lista.append(Gtk.Label(label=f"No se puede usar — {por}", xalign=0, wrap=True))
        self.marcar()
        self.pintar_barras()
        self.pintar_animacion()
        self.pintar_reloj()
        self.estado.set_text("Se guardan aparte tus colores, nombre y fondo de cada Bankai." if J.ESTADO.exists()
                             else "El tema está desactivado: tu elección se verá al activarlo.")

    def pintar_barras(self):
        """Los diseños del Bankai puesto, dibujados con sus colores; un clic lo pone."""
        while hijo := self.barras.get_first_child():
            self.barras.remove(hijo)
        p = activo()
        c = J.resolver({**J.BASE, **p["colores"], **J.leer_colores()})
        color = {"primary": c["acento"], "on_primary": c["sobre_acento"], "secondary": c["secundario"], "tertiary": c["terciario"],
                 "surface": c["fondo"], "surface_container": c["panel"], "on_surface": c["texto"], "on_surface_variant": c["texto_suave"]}
        self.estilo.load_from_data(
            f".muestra {{ background: {color['surface']}; padding: 5px 12px; }}"
            + "".join(f".placa-{k} {{ background: {v}; padding: 1px 13px; border: 1px solid {v}; }}" for k, v in color.items())
            + "".join(f".filo-{k} {{ border-color: {v}; }}" for k, v in color.items()), -1)
        self.barras.append(Gtk.Label(label=f"Diseños para {p['nombre']}. Cada Bankai recuerda el suyo.", xalign=0, wrap=True))
        rejilla = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, min_children_per_line=2, max_children_per_line=2,
                              homogeneous=True, column_spacing=10, row_spacing=10)
        self.barras.append(rejilla)
        puesto, grupo, self.disenos = J.bankai_elegido(p), None, {}
        for clave, (nombre, piezas) in J.disenos(p).items():
            muestra = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER)
            for w in piezas.values():
                t = Gtk.Label(valign=Gtk.Align.CENTER)
                t.set_markup(f'<span font_family="{w["font_family"]}" size="12pt" weight="{w["font_weight"]}" '
                             f'color="{color[w["color"]]}">{GLib.markup_escape_text(w["label"])}</span>')
                if w.get("capsule"):
                    t.add_css_class("placa-" + w["capsule_fill"])
                    if "capsule_border" in w:
                        t.add_css_class("filo-" + w["capsule_border"])
                muestra.append(t)
            marco = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            fondo = Gtk.Box(height_request=44)
            fondo.add_css_class("muestra")
            muestra.set_hexpand(True)
            fondo.append(muestra)
            marco.append(fondo)
            b = Gtk.CheckButton(label=nombre, group=grupo, active=clave == puesto)
            grupo = grupo or b
            b.connect("toggled", self.elegir_barra, clave)
            toque = Gtk.GestureClick()
            toque.connect("released", lambda _g, _n, _x, _y, b=b: b.get_sensitive() and b.set_active(True))
            fondo.add_controller(toque)
            fondo.set_cursor(Gdk.Cursor.new_from_name("pointer"))
            marco.append(b)
            self.disenos[clave] = b
            rejilla.append(marco)
        for i in range(len(self.disenos)):      # el foco del teclado va al botón, no al hueco que lo contiene
            rejilla.get_child_at_index(i).set_focusable(False)

    def pintar_animacion(self):
        while hijo := self.anima.get_first_child():
            self.anima.remove(hijo)
        puesto = "clasico" if J.efectos.opcion("estilo") == "clasico" else "minimo"
        grupo, self.estilos = None, {}
        fila = Gtk.Box(spacing=14, homogeneous=True)
        self.anima.append(fila)
        for clave, texto in J.ESTILOS.items():
            hoja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            fila.append(hoja)
            b = Gtk.CheckButton(label=texto, group=grupo, active=clave == puesto)
            grupo = grupo or b
            b.connect("toggled", lambda b, k=clave: b.get_active() and self.ordenar("estilo", k))
            self.estilos[clave] = b
            vista = activo()["carpeta"] / f"vista-{clave}.jpg"
            if vista.is_file():
                foto = Gtk.Picture.new_for_filename(str(vista))
                foto.set_content_fit(Gtk.ContentFit.CONTAIN)
                foto.set_alternative_text(texto)
                toque = Gtk.GestureClick()
                toque.connect("released", lambda _g, _n, _x, _y, b=b: b.get_sensitive() and b.set_active(True))
                foto.add_controller(toque)
                foto.set_cursor(Gdk.Cursor.new_from_name("pointer"))
                hoja.append(foto)
            hoja.append(b)
        ver = Gtk.Button(label="Ver ahora", halign=Gtk.Align.START, sensitive=J.ESTADO.exists(),
                         tooltip_text="Reproduce la animación en tu pantalla. Hace falta tener el tema activado.")
        ver.connect("clicked", lambda _b: subprocess.Popen([sys.executable, str(J.AQUI / "liberar.py"), "ver"], start_new_session=True))
        self.anima.append(ver)

    def pintar_reloj(self):
        while hijo := self.reloj.get_first_child():
            self.reloj.remove(hijo)
        self.auras = {}
        if not activo()["reloj"]:
            self.reloj.append(Gtk.Label(label="El reloj de este Bankai no lleva aura.", xalign=0, wrap=True))
            return
        vista = activo()["carpeta"] / "vista-reloj.jpg"
        if vista.is_file():
            foto = Gtk.Picture.new_for_filename(str(vista))
            foto.set_size_request(-1, 330)
            foto.set_content_fit(Gtk.ContentFit.CONTAIN)
            foto.set_alternative_text("Reloj con su aura")
            self.reloj.append(foto)
        self.reloj.append(Gtk.Label(label="Aura del reloj del escritorio. Se ve al momento.", xalign=0, wrap=True))
        puesto, grupo = J.efectos.opcion("aura_reloj", "quieta"), None
        for clave, texto in J.AURAS.items():
            b = Gtk.CheckButton(label=texto, group=grupo, active=clave == (puesto if puesto in J.AURAS else "quieta"))
            grupo = grupo or b
            b.connect("toggled", lambda b, k=clave: b.get_active() and self.ordenar("aura", k))
            self.auras[clave] = b
            self.reloj.append(b)

    def elegir_barra(self, b, clave):
        if b.get_active():
            self.ordenar("bankai", clave)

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
        self.barras.set_sensitive(not ocupado)
        self.anima.set_sensitive(not ocupado)
        self.reloj.set_sensitive(not ocupado)

    def elegir(self, _b, ident):
        self.ordenar("paquete", ident)

    def ordenar(self, *orden):
        self.marcar(ocupado=True)
        self.estado.set_text("Preparando…")

        def trabajo():
            r = subprocess.run([sys.executable, J.__file__, *orden], capture_output=True, text=True)
            GLib.idle_add(listo, r.returncode, (r.stdout if r.returncode == 0 else r.stderr).strip().splitlines())

        def listo(codigo, lineas):
            self.marcar()
            if codigo or orden[0] == "paquete":     # si falló, vuelve a marcar el que sigue puesto
                self.pintar_barras()
                self.pintar_animacion()
                self.pintar_reloj()
            self.estado.set_text(lineas[-1] if lineas else ("Listo." if codigo == 0 else "No se pudo cambiar."))
        threading.Thread(target=trabajo, daemon=True).start()


app = Gtk.Application(application_id="local.bankai_rice.selector")
app.connect("activate", lambda a: (a.get_active_window() or Ventana(a)).present())
app.run()
