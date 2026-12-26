#!/usr/bin/env python3
"""Ventana de ajustes: Bankai, animación, barra, reloj, bloqueo y efectos. Todo el trabajo (y la marcha atrás) lo hace tema.py."""
import subprocess, sys, threading
from pathlib import Path
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango
sys.path.insert(0, str(Path(__file__).resolve().parent))
import tema as J
from paquetes import ICONOS, activo, listar

ES = (GLib.get_language_names() or [""])[0].startswith("es")
VISTAS = J.AQUI / "vistas"


def T(es, en):
    return es if ES else en


ESTILOS = {"minimo": T("Mínima: corta y sobria", "Minimal: short and quiet"),
           "clasico": T("Clásica: extendida, con el espadachín", "Classic: extended, with the swordsman")}
AURAS = {"quieta": T("Quieta: se dibuja una vez y no gasta", "Still: drawn once, no cost"),
         "viva": T("Viva: se mueve mientras el escritorio está despejado", "Moving: while the desktop is clear"),
         "no": T("Sin aura", "No aura")}
AURAS_FIGURA = {"viva": T("Viva: arde detrás de la figura", "Moving: burns behind the figure"),
                "quieta": T("Quieta: un halo que no se mueve", "Still: a halo that does not move"), "no": T("Sin aura", "No aura")}
VALORES = {"templo": T("Templo", "Temple"), "taiko": "Taiko", "acero": T("Acero", "Steel"), "no": T("Sin sonido", "No sound"),
           "normal": "Normal", "lenta": T("Lenta", "Slow"), "rapida": T("Rápida", "Fast")}


def columna(espacio):
    return Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=espacio, margin_end=12, margin_bottom=8)


def vaciar(caja):
    while hijo := caja.get_first_child():
        caja.remove(hijo)


def texto(t, titulo=False):
    e = Gtk.Label(label=t, xalign=0, wrap=True, wrap_mode=Pango.WrapMode.WORD)
    if titulo:
        e.set_markup(f"<b>{GLib.markup_escape_text(t)}</b>")
        e.set_margin_top(8)
    return e


def lineas(archivo):
    try:
        return [l.strip() for l in (J.CONF / archivo).read_text().splitlines() if l.strip() and not l.startswith(";")]
    except OSError:
        return []


class Ventana(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=T("Ajustes de Bankai Rice", "Bankai Rice Settings"), default_width=820, default_height=740)
        caja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=14, margin_bottom=14, margin_start=14, margin_end=14)
        self.set_child(caja)
        self.pintando = False

        arriba = Gtk.Box(spacing=10)
        arriba.append(Gtk.Label(label=T("Tema activado", "Theme on")))
        self.puesto = Gtk.Switch(valign=Gtk.Align.CENTER)
        self.puesto.connect("notify::active", self.alternar)
        arriba.append(self.puesto)
        arriba.append(Gtk.Box(hexpand=True))
        colores = Gtk.Button(label=T("Colores…", "Colors…"))
        colores.connect("clicked", lambda _b: subprocess.Popen([sys.executable, str(J.AQUI / "colores.py")], start_new_session=True))
        arriba.append(colores)
        self.ver = Gtk.Button(label=T("Ver la animación", "Play the animation"))
        self.ver.connect("clicked", lambda _b: subprocess.Popen([sys.executable, str(J.AQUI / "liberar.py"), "ver"], start_new_session=True))
        arriba.append(self.ver)
        caja.append(arriba)

        self.pila = Gtk.Stack(vexpand=True)
        caja.append(Gtk.StackSwitcher(stack=self.pila, halign=Gtk.Align.CENTER))
        self.lista, self.anima, self.barras, self.reloj, self.bloqueo, self.efectos = (columna(n) for n in (18, 10, 8, 10, 10, 10))
        self.hojas = (self.lista, self.anima, self.barras, self.reloj, self.bloqueo, self.efectos)
        titulos = (("bankai", "Bankai"), ("animacion", T("Animación", "Animation")), ("barra", T("Barra", "Bar")), ("reloj", T("Reloj", "Clock")),
                   ("bloqueo", T("Bloqueo", "Lock screen")), ("efectos", T("Efectos", "Effects")))
        for hoja, (nombre, titulo) in zip(self.hojas, titulos):
            rollo = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
            rollo.set_child(hoja)
            self.pila.add_titled(rollo, nombre, titulo)
        self.estilo = Gtk.CssProvider()
        Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), self.estilo, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        caja.append(self.pila)
        self.estado = Gtk.Label(xalign=0, wrap=True)
        caja.append(self.estado)

        self.botones = []
        buenos, malos = listar(J.BASE)
        for p in buenos:
            self.lista.append(self.ficha(p))
        for por in malos.values():
            self.lista.append(texto(T("No se puede usar", "Cannot be used") + f" — {por}"))
        self.pintar()
        self.marcar()
        self.estado.set_text(T("Cada Bankai recuerda sus colores, nombre, fondo, barra e iconos.", "Each Bankai remembers its colors, name, lock background, bar and icons.")
                             if J.ESTADO.exists() else T("El tema está desactivado: lo que elijas se verá al activarlo.", "The theme is off: your choices will show once you turn it on."))

    # ---- piezas comunes ----
    def pintar(self):
        """Redibuja todo con lo que hay guardado."""
        self.pintando = True
        self.puesto.set_active(J.ESTADO.exists())
        for f in (self.pintar_barras, self.pintar_animacion, self.pintar_reloj, self.pintar_bloqueo, self.pintar_efectos):
            f()
        self.pintando = False

    def foto(self, ruta, alto, desc, boton=None):
        f = Gtk.Picture.new_for_filename(str(ruta))
        f.set_content_fit(Gtk.ContentFit.CONTAIN)
        f.set_alternative_text(desc)
        if alto:
            f.set_size_request(-1, alto)
        if boton:
            self.al_pulsar(f, boton)
        return f

    def al_pulsar(self, w, boton):
        """Pulsar la imagen es pulsar su botón."""
        toque = Gtk.GestureClick()
        toque.connect("released", lambda *_: boton.get_sensitive() and boton.set_active(True))
        w.add_controller(toque)
        w.set_cursor(Gdk.Cursor.new_from_name("pointer"))

    def opciones(self, valores, puesto, hacer):
        """Botones de elección única. {clave: botón}"""
        grupo, res = None, {}
        for clave, t in valores.items():
            b = Gtk.CheckButton(label=t, group=grupo, active=clave == puesto)
            grupo = grupo or b
            b.connect("toggled", lambda b, k=clave: b.get_active() and not self.pintando and hacer(k))
            res[clave] = b
        return res

    def desplegable(self, caja, titulo, clave, valores):
        """Una fila con lista: título a la izquierda, valores de efectos.txt a la derecha."""
        fila = Gtk.Box(spacing=10)
        fila.append(Gtk.Label(label=titulo, xalign=0, hexpand=True))
        claves = list(valores)
        puesto = J.efectos.opcion(clave)
        d = Gtk.DropDown.new_from_strings(list(valores.values()))
        d.set_selected(claves.index(puesto) if puesto in claves else 0)
        d.connect("notify::selected", lambda d, _p: self.pintando or self.ordenar("ajuste", clave, claves[d.get_selected()]))
        fila.append(d)
        caja.append(fila)
        return d

    def interruptor(self, caja, clave, titulo, detalle=""):
        fila = Gtk.Box(spacing=10)
        t = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, hexpand=True)
        t.append(texto(titulo))
        if detalle:
            d = texto(detalle)
            d.add_css_class("dim-label")
            t.append(d)
        fila.append(t)
        s = Gtk.Switch(valign=Gtk.Align.CENTER, active=J.efectos.opcion(clave, "si") != "no")
        s.update_property([Gtk.AccessibleProperty.LABEL], [titulo])
        s.connect("notify::active", lambda s, _p: self.pintando or self.ordenar("ajuste", clave, "si" if s.get_active() else "no"))
        fila.append(s)
        caja.append(fila)
        return s

    def elegir_imagen(self, hacer):
        filtro = Gtk.FileFilter(name=T("Imágenes", "Images"))
        filtro.add_mime_type("image/*")
        filtros = Gio.ListStore.new(Gtk.FileFilter)
        filtros.append(filtro)

        def listo(d, r):
            try:
                hacer(d.open_finish(r).get_path())
            except GLib.Error:      # cancelado
                pass
        Gtk.FileDialog(title=T("Elige una imagen", "Choose an image"), filters=filtros).open(self, None, listo)

    # ---- pestañas ----
    def ficha(self, p):
        f = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        vista = p["carpeta"] / "vista.jpg"
        if vista.is_file():
            foto = self.foto(vista, 240, p["lectura"])
            foto.set_content_fit(Gtk.ContentFit.COVER)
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
        t = d.get("es" if ES else "en", "") if isinstance(d, dict) else ""
        if isinstance(t, str) and t:
            f.append(texto(t))
        return f

    def pintar_animacion(self):
        vaciar(self.anima)
        self.interruptor(self.anima, "animacion", T("Animación del Bankai", "Bankai animation"), T("Al desbloquear y al iniciar sesión.", "When you unlock and when you log in."))
        fila = Gtk.Box(spacing=14, homogeneous=True)
        self.estilos = self.opciones(ESTILOS, "clasico" if J.efectos.opcion("estilo") == "clasico" else "minimo", lambda k: self.ordenar("estilo", k))
        for clave, b in self.estilos.items():
            hoja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            fila.append(hoja)
            vista = activo()["carpeta"] / f"vista-{clave}.jpg"
            if vista.is_file():
                hoja.append(self.foto(vista, 0, ESTILOS[clave], b))
            hoja.append(b)
        self.anima.append(fila)
        self.desplegable(self.anima, T("Velocidad", "Speed"), "velocidad", {k: VALORES[k] for k in J.AJUSTES["velocidad"][1]})
        self.desplegable(self.anima, T("Sonido", "Sound"), "sonido", {k: VALORES[k] for k in J.AJUSTES["sonido"][1]})
        self.desplegable(self.anima, T("Aura del espadachín (versión clásica)", "Swordsman's aura (classic version)"), "aura_figura", AURAS_FIGURA)
        self.anima.append(texto(T("Nombre de tu Bankai", "Your Bankai's name"), True))
        self.anima.append(texto(T("Kanji (hasta 12) y su lectura. Vacío: el del paquete.", "Kanji (up to 12) and its reading. Empty: the pack's own.")))
        fila = Gtk.Box(spacing=8)
        ahora = lineas("bankai-nombre.txt") + ["", ""]
        self.nombre = Gtk.Entry(text=ahora[0], max_length=12, hexpand=True)
        self.lectura = Gtk.Entry(text=ahora[1], max_length=40, hexpand=True)
        guardar = Gtk.Button(label=T("Guardar", "Save"))
        for w in (self.nombre, self.lectura):
            w.connect("activate", lambda _w: guardar.emit("clicked"))
        guardar.connect("clicked", lambda _b: self.ordenar("nombre", self.nombre.get_text(), self.lectura.get_text()))
        for w in (self.nombre, self.lectura, guardar):
            fila.append(w)
        self.anima.append(fila)

    def pintar_barras(self):
        """Los diseños del Bankai puesto, dibujados con sus colores; un clic lo pone."""
        vaciar(self.barras)
        p = activo()
        c = J.resolver({**J.BASE, **p["colores"], **J.leer_colores()})
        color = {"primary": c["acento"], "on_primary": c["sobre_acento"], "secondary": c["secundario"], "tertiary": c["terciario"],
                 "surface": c["fondo"], "surface_container": c["panel"], "on_surface": c["texto"], "on_surface_variant": c["texto_suave"]}
        self.estilo.load_from_data(
            f".muestra {{ background: {color['surface']}; color: {color['on_surface']}; padding: 5px 12px; }} .icono {{ background: #1a1a1f; padding: 6px; }}"
            + "".join(f".placa-{k} {{ background: {v}; padding: 1px 13px; border: 1px solid {v}; }}" for k, v in color.items())
            + "".join(f".filo-{k} {{ border-color: {v}; }}" for k, v in color.items()), -1)
        self.barras.append(texto(T(f"Diseños para {p['nombre']}. Cada Bankai recuerda el suyo.", f"Designs for {p['nombre']}. Each Bankai remembers its own.")))
        rejilla = self.rejilla(2)
        self.barras.append(rejilla)
        todos = J.disenos(p)
        self.disenos = self.opciones({k: n for k, (n, _w) in todos.items()}, J.bankai_elegido(p), lambda k: self.ordenar("bankai", k))
        for clave, (_n, piezas) in todos.items():
            muestra = Gtk.Box(spacing=6, halign=Gtk.Align.CENTER, hexpand=True)
            for w in piezas.values():
                t = Gtk.Label(valign=Gtk.Align.CENTER)
                t.set_markup(f'<span font_family="{w["font_family"]}" size="12pt" weight="{w["font_weight"]}" '
                             f'color="{color[w["color"]]}">{GLib.markup_escape_text(w["label"])}</span>')
                if w.get("capsule"):
                    t.add_css_class("placa-" + w["capsule_fill"])
                    if "capsule_border" in w:
                        t.add_css_class("filo-" + w["capsule_border"])
                muestra.append(t)
            fondo = Gtk.Box(height_request=44)
            fondo.add_css_class("muestra")
            fondo.append(muestra)
            self.al_pulsar(fondo, self.disenos[clave])
            self.tarjeta(rejilla, fondo, self.disenos[clave])

    def rejilla(self, n):
        return Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, min_children_per_line=n, max_children_per_line=n,
                           homogeneous=True, column_spacing=10, row_spacing=10)

    def tarjeta(self, rejilla, *cosas):
        marco = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        for w in cosas:
            marco.append(w)
        hueco = Gtk.FlowBoxChild(focusable=False)      # el foco del teclado va al botón, no al hueco que lo contiene
        hueco.set_child(marco)
        rejilla.append(hueco)

    def pintar_reloj(self):
        vaciar(self.reloj)
        p, self.auras = activo(), {}
        if p["reloj"]:
            fila = Gtk.Box(spacing=18)
            if (p["carpeta"] / "vista-reloj.jpg").is_file():
                foto = self.foto(p["carpeta"] / "vista-reloj.jpg", 250, T("Reloj con su aura", "Clock with its aura"))
                foto.set_can_shrink(True)
                foto.set_size_request(180, 250)
                fila.append(foto)
            hoja = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, valign=Gtk.Align.CENTER)
            hoja.append(texto(T("Aura del reloj", "Clock aura"), True))
            puesto = J.efectos.opcion("aura_reloj")
            self.auras = self.opciones(AURAS, puesto if puesto in AURAS else "quieta", lambda k: self.ordenar("aura", k))
            for b in self.auras.values():
                hoja.append(b)
            fila.append(hoja)
            self.reloj.append(fila)
        self.interruptor(self.reloj, "viento", T("Movimiento", "Movement"), T("El reloj se mece al pulsarlo.", "The clock swings when you click it."))
        pantallas = {"auto": T("Automática (la del portátil)", "Automatic (the laptop's)"), **{m: m for m, *_ in J.monitores()}}
        elegida = J.efectos.opcion("monitor")
        if elegida:
            pantallas.setdefault(elegida, elegida + T(" (desconectada)", " (unplugged)"))
        self.monitor = self.desplegable(self.reloj, T("Pantalla", "Screen"), "monitor", pantallas)

        self.reloj.append(texto(T("Iconos", "Icons"), True))
        puestos = [x for x in lineas("iconos.txt") if x != "ninguno"][:4]
        self.reloj.append(texto(T("Hasta cuatro. Pulsa uno puesto para quitarlo.", "Up to four. Click one in use to remove it.")))
        fila = Gtk.Box(spacing=8, height_request=52)
        self.quitar, self.poner = [], {}
        poner = lambda lista: self.ordenar("iconos", *(lista or ["ninguno"]))
        for i, x in enumerate(puestos):
            b = self.icono(x, T(f"Quitar {x}", f"Remove {x}"))
            b.connect("clicked", lambda _b, i=i: poner(puestos[:i] + puestos[i + 1:]))
            self.quitar.append(b)
            fila.append(b)
        if not puestos:
            fila.append(texto(T("Ninguno", "None")))
        self.reloj.append(fila)
        lleno = len(puestos) >= 4
        rejilla = self.rejilla(8)
        rejilla.set_halign(Gtk.Align.START)
        for x in ICONOS:
            b = self.icono(x, T(f"Añadir {x}", f"Add {x}"))
            b.set_sensitive(not lleno)
            b.connect("clicked", lambda _b, x=x: poner(puestos + [x]))
            self.poner[x] = b
            hueco = Gtk.FlowBoxChild(focusable=False)
            hueco.set_child(b)
            rejilla.append(hueco)
        self.reloj.append(rejilla)
        fila = Gtk.Box(spacing=8, sensitive=not lleno)
        letra = Gtk.Entry(max_length=1, width_chars=4, max_width_chars=4, placeholder_text="侍")
        letra.update_property([Gtk.AccessibleProperty.LABEL], [T("Un kanji o letra", "A kanji or letter")])
        mas = Gtk.Button(label=T("Añadir letra o kanji", "Add letter or kanji"))
        mas.connect("clicked", lambda _b: letra.get_text().strip() and poner(puestos + [letra.get_text().strip()]))
        letra.connect("activate", lambda _e: mas.emit("clicked"))
        imagen = Gtk.Button(label=T("Añadir imagen…", "Add image…"))
        imagen.connect("clicked", lambda _b: self.elegir_imagen(lambda r: poner(puestos + [r])))
        for w in (letra, mas, imagen):
            fila.append(w)
        self.reloj.append(fila)

    def icono(self, x, desc):
        b = Gtk.Button(tooltip_text=desc, halign=Gtk.Align.START)
        ruta = VISTAS / f"iconos/{x}.png" if x in ICONOS else Path(x).expanduser()
        if len(x) > 1 and ruta.is_file():
            dentro = Gtk.Image.new_from_file(str(ruta))
            dentro.set_pixel_size(28)
        else:
            dentro = Gtk.Label(label=x[:1], width_request=28, height_request=28)
        dentro.add_css_class("muestra")
        dentro.add_css_class("icono")
        b.set_child(dentro)
        b.update_property([Gtk.AccessibleProperty.LABEL], [desc])
        return b

    def pintar_bloqueo(self):
        vaciar(self.bloqueo)
        p, puesto = activo(), J.fondo_elegido()
        nombres = {"luna": T("Luna", "Moon"), "enso": "Ensō", "sakura": "Sakura", "seleccionado": T("Mi fondo de escritorio", "My wallpaper")}
        fotos = {k: VISTAS / f"{k}.jpg" for k in ("luna", "enso", "sakura")}
        if p["fondo"] == "propio":
            nombres = {"propio": T(f"El de {p['nombre']}", f"{p['nombre']}'s own"), **nombres}
            fotos["propio"] = p["carpeta"] / "vista-bloqueo.jpg"
        elif puesto == "propio":        # sin fondo propio se dibuja la luna
            puesto = "luna"
        if puesto not in nombres:
            nombres[puesto] = T("Mi imagen", "My image")
            fotos[puesto] = Path(puesto).expanduser()
        self.bloqueo.append(texto(T("Fondo de la pantalla de bloqueo, pintado con tus colores.", "Lock screen background, painted with your colors.")))
        rejilla = self.rejilla(3)
        self.bloqueo.append(rejilla)
        self.fondos = self.opciones(nombres, puesto, lambda k: self.ordenar("fondo", k))
        for clave, b in self.fondos.items():
            vista = fotos.get(clave)
            cosa = self.foto(vista, 135, nombres[clave], b) if vista and vista.is_file() else Gtk.Box(height_request=135)
            self.tarjeta(rejilla, cosa, b)
        otra = Gtk.Button(label=T("Usar otra imagen…", "Use another image…"), halign=Gtk.Align.START)
        otra.connect("clicked", lambda _b: self.elegir_imagen(lambda r: self.ordenar("fondo", r)))
        self.bloqueo.append(otra)
        self.interruptor(self.bloqueo, "transicion", T("Entrar como tinta que se derrite", "Fade in like melting ink"),
                         T("Solo cuando la animación del Bankai está apagada.", "Only when the Bankai animation is off."))

    def pintar_efectos(self):
        vaciar(self.efectos)
        self.pequenos = {k: self.interruptor(self.efectos, k, *t) for k, t in {
            "kanji": (T("Kanji al cambiar de espacio de trabajo", "Kanji when switching workspaces"), T("Aparece un instante en el centro.", "Shows for a moment in the center.")),
            "aura": (T("Aura en la ventana activa", "Aura around the active window"), T("Un resplandor del color de acento.", "A glow in the accent color.")),
            "estela": (T("Estela del cursor en Kitty", "Cursor trail in Kitty"), T("El cursor deja un tajo al saltar.", "The cursor leaves a slash as it jumps.")),
        }.items()}

    # ---- órdenes ----
    def marcar(self, ocupado=False):
        puesto = activo()["id"]
        for i, b in self.botones:
            b.set_label(T("Puesto", "In use") if i == puesto else T("Usar", "Use"))
            b.set_sensitive(not ocupado and i != puesto)
        for w in (*self.hojas[1:], self.puesto):
            w.set_sensitive(not ocupado)
        self.ver.set_sensitive(not ocupado and J.ESTADO.exists())

    def alternar(self, s, _p):
        if not self.pintando:
            self.ordenar("activar" if s.get_active() else "desactivar")

    def elegir(self, _b, ident):
        self.ordenar("paquete", ident)

    def ordenar(self, *orden):
        self.marcar(ocupado=True)
        self.estado.set_text(T("Preparando…", "Working…"))

        def trabajo():
            r = subprocess.run([sys.executable, J.__file__, *orden], capture_output=True, text=True)
            GLib.idle_add(listo, r.returncode, (r.stdout if r.returncode == 0 else r.stderr).strip().splitlines())

        def listo(codigo, salida):
            self.marcar()
            if codigo or orden[0] in ("paquete", "activar", "desactivar", "iconos", "nombre", "fondo"):     # si falló, vuelve a marcar lo que sigue puesto
                self.pintar()
            bien = salida[-1] if ES and salida else T("Listo.", "Done.")
            self.estado.set_text(bien if codigo == 0 else salida[-1] if salida else T("No se pudo cambiar.", "It could not be changed."))
        threading.Thread(target=trabajo, daemon=True).start()


app = Gtk.Application(application_id="local.bankai_rice.selector")
app.connect("activate", lambda a: (a.get_active_window() or Ventana(a)).present())
app.run()
