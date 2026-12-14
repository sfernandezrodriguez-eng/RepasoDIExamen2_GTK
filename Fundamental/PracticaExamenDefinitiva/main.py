import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaConsola(GObject.Object):
    zona = GObject.Property(type=str, default="")
    hora = GObject.Property(type=str, default="")
    duracion = GObject.Property(type=str, default="")
    activada = GObject.Property(type=bool, default=False)
    granjero = GObject.Property(type=str, default="")
    genero = GObject.Property(type=str, default="")
    dias = GObject.Property(type=str, default="")
    opcions = GObject.Property(type=str, default="")

    def __init__(self, fila):
        super().__init__()
        self.zona = str(fila[0])
        self.hora = str(fila[1])
        self.duracion = str(fila[2])
        self.activada = bool(fila[3])
        self.granjero = str(fila[4])
        self.genero = str(fila[5])
        self.dias = str(fila[6])
        self.opcions = str(fila[7])


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Simulacro Completo de Examen (GTK 4)")
        self.set_default_size(780, 520)
        self.set_size_request(720, 480)

        self.css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self.css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        # 1. LAYOUT GENERAL
        layout_general = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        layout_general.set_margin_top(14)
        layout_general.set_margin_bottom(14)
        layout_general.set_margin_start(14)
        layout_general.set_margin_end(14)

        self.combo = Gtk.ComboBoxText()
        for item in ["Zoa 1", "Zoa 2", "Consola"]:
            self.combo.append_text(item)
        self.combo.set_active(0)
        layout_general.append(self.combo)

        # Memoria independiente para que Zoa 1 y Zoa 2 recuerden sus datos al cambiar
        self.memoria_zonas = {
            "Zoa 1": {
                "activa": False,
                "hora": "",
                "duracion": 0,
                "diario": False,
                "semanal": False,
                "antixiada": False,
                "chuvia": False,
                "dias": [False] * 7,
                "granjero": "",
                "genero": "",
            },
            "Zoa 2": {
                "activa": False,
                "hora": "",
                "duracion": 0,
                "diario": False,
                "semanal": False,
                "antixiada": False,
                "chuvia": False,
                "dias": [False] * 7,
                "granjero": "",
                "genero": "",
            },
        }
        self.zona_actual = "Zoa 1"
        self._cargando_memoria = False

        # ==========================================
        # PANTALLA 0: FORMULARIO (Zoa 1 y Zoa 2)
        # ==========================================
        grid_form = Gtk.Grid(column_spacing=12, row_spacing=10)

        # Fila 0: Activada y título Opcións
        grid_form.attach(Gtk.Label(label="Zoa activada", xalign=0), 0, 0, 1, 1)
        self.chk_activada = Gtk.CheckButton()
        grid_form.attach(self.chk_activada, 1, 0, 1, 1)
        grid_form.attach(Gtk.Label(label="Opcións", xalign=0), 2, 0, 1, 1)

        # Fila 1: Hora + Panel vertical de opciones
        grid_form.attach(Gtk.Label(label="Hora de comezo (hh:mm)", xalign=0), 0, 1, 1, 1)
        self.txt_hora = Gtk.Entry()
        self.txt_hora.set_placeholder_text("08:30")
        self.txt_hora.set_hexpand(True)
        grid_form.attach(self.txt_hora, 1, 1, 1, 1)

        layout_opcions = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.rad_diario = Gtk.CheckButton(label="Diario")
        self.rad_semanal = Gtk.CheckButton(label="Semanal")
        self.rad_semanal.set_group(self.rad_diario)
        self.chk_antixiada = Gtk.CheckButton(label="Antixiada")
        self.chk_chuvia = Gtk.CheckButton(label="Chuvia")
        for w in [self.rad_diario, self.rad_semanal, self.chk_antixiada, self.chk_chuvia]:
            layout_opcions.append(w)
        grid_form.attach(layout_opcions, 2, 1, 1, 2)

        # Fila 2: Duración + Scale (equivalente a QDial)
        self.lbl_duracion = Gtk.Label(label="Duración rego: 0 min", xalign=0)
        grid_form.attach(self.lbl_duracion, 0, 2, 1, 1)
        adj = Gtk.Adjustment(value=0, lower=0, upper=400, step_increment=1, page_increment=10, page_size=0)
        self.dial = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=adj)
        self.dial.set_digits(0)
        self.dial.set_hexpand(True)
        grid_form.attach(self.dial, 1, 2, 1, 1)

        # Fila 3 y 4: Días de la semana
        grid_form.attach(Gtk.Label(label="Días", xalign=0), 0, 3, 1, 1)
        layout_dias = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        nombres_dias = ["Luns", "Martes", "Mércores", "Xoves", "Venres", "Sábado", "Domingo"]
        self.lista_dias = []
        for nombre in nombres_dias:
            chk = Gtk.CheckButton(label=nombre)
            self.lista_dias.append(chk)
            layout_dias.append(chk)
        grid_form.attach(layout_dias, 0, 4, 3, 1)

        # Fila 5: Granjero (Nombre)
        grid_form.attach(Gtk.Label(label="Granjero (Nombre)", xalign=0), 0, 5, 1, 1)
        self.txt_granjero = Gtk.Entry()
        self.txt_granjero.set_placeholder_text("Nombre del responsable")
        self.txt_granjero.set_hexpand(True)
        grid_form.attach(self.txt_granjero, 1, 5, 2, 1)

        # Fila 6: Género + Botón Aceptar
        grid_form.attach(Gtk.Label(label="Género", xalign=0), 0, 6, 1, 1)
        layout_genero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        self.rad_home = Gtk.CheckButton(label="Home")
        self.rad_muller = Gtk.CheckButton(label="Muller")
        self.rad_muller.set_group(self.rad_home)
        layout_genero.append(self.rad_home)
        layout_genero.append(self.rad_muller)
        grid_form.attach(layout_genero, 1, 6, 1, 1)

        self.btn_aceptar = Gtk.Button(label="Aceptar")
        grid_form.attach(self.btn_aceptar, 2, 6, 1, 1)

        # ==========================================
        # PANTALLA 1: CONSOLA
        # ==========================================
        layout_consola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layout_consola.set_vexpand(True)

        layout_busqueda = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        layout_busqueda.append(Gtk.Label(label="Filtrar por granjero:"))
        self.txt_buscar = Gtk.Entry()
        self.txt_buscar.set_placeholder_text("Escribe un nombre para filtrar...")
        self.txt_buscar.set_hexpand(True)
        layout_busqueda.append(self.txt_buscar)
        layout_consola.append(layout_busqueda)

        self.datos_maestros = [
            ["Zona", "Hora", "Duración", "Activada", "Granjero", "Género", "Días", "Opcións"],
            ["Zoa 1", "08:30", "45 min", True, "Ana Perez", "Muller", "L M X", "Semanal Chuvia"],
            ["Zoa 2", "21:00", "150 min", False, "Paco Porras", "Home", "Todos", "Diario Antixiada"],
        ]

        self.filas_visibles = [list(f) for f in self.datos_maestros[1:]]
        self.store = Gio.ListStore(item_type=FilaConsola)
        for fila in self.filas_visibles:
            self.store.append(FilaConsola(fila))

        self.selection_model = Gtk.SingleSelection(model=self.store)
        self.tvwTaboa = Gtk.ColumnView(model=self.selection_model)
        self.tvwTaboa.set_vexpand(True)

        columnas = [
            ("Zona", "zona"),
            ("Hora", "hora"),
            ("Duración", "duracion"),
            ("Activada", "activada"),
            ("Granjero", "granjero"),
            ("Género", "genero"),
            ("Días", "dias"),
            ("Opcións", "opcions"),
        ]
        for titulo, prop_name in columnas:
            self.tvwTaboa.append_column(self._crear_columna(titulo, prop_name))

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        layout_consola.append(scroller)

        layout_pie = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.lbl_totales = Gtk.Label(label="Zonas activadas visibles: 0")
        self.btn_eliminar = Gtk.Button(label="Eliminar fila seleccionada")
        layout_pie.append(self.lbl_totales)
        layout_pie.append(self.btn_eliminar)
        layout_consola.append(layout_pie)

        # ==========================================
        # BARAJA (STACK) Y CONEXIONES
        # ==========================================
        self.baraja = Gtk.Stack()
        self.baraja.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.baraja.add_named(grid_form, "form")
        self.baraja.add_named(layout_consola, "consola")
        layout_general.append(self.baraja)

        self.combo.connect("changed", self.gestionar_cambio_combo)
        self.chk_activada.connect("toggled", self._on_activar_toggled)
        self.rad_diario.connect("toggled", self._on_diario_toggled)
        self.dial.connect("value-changed", self.actualizar_dial)
        self.txt_hora.connect("activate", self.comprobar_enter_hora)
        self.btn_aceptar.connect("clicked", self.guardar_registro)

        self.txt_buscar.connect("changed", self._on_buscar_changed)
        self.btn_eliminar.connect("clicked", self.borrar_fila)
        self.tvwTaboa.connect("activate", self._on_fila_activada)
        self.selection_model.connect("selection-changed", self._on_seleccion_cambiada)

        # Estado inicial
        self.bloquear_controles(False)
        self.recalcular_totales()

        self.set_child(layout_general)

    def _crear_columna(self, titulo, prop_name):
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            label = Gtk.Label(xalign=0)
            label.set_margin_start(6)
            label.set_margin_end(6)
            list_item.set_child(label)

        def bind(_factory, list_item):
            label = list_item.get_child()
            item = list_item.get_item()
            label.set_text(str(item.get_property(prop_name)))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        col = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        col.set_expand(True)
        return col

    def _aplicar_estilo_entrada(self, widget, color_css):
        nombre = f"entrada_{id(widget)}"
        widget.set_name(nombre)
        if not color_css:
            self.css_provider.load_from_string("")
            return
        self.css_provider.load_from_string(
            f"entry#{nombre} {{ background-color: {color_css}; }}"
        )

    def _mostrar_aviso(self, mensaje):
        dialog = Gtk.AlertDialog(message="Error")
        dialog.set_detail(mensaje)
        dialog.show(self)

    # --- LÓGICA DEL FORMULARIO ---

    def _on_activar_toggled(self, check_btn):
        self.bloquear_controles(check_btn.get_active())

    def bloquear_controles(self, activo):
        widgets = [
            self.txt_hora,
            self.dial,
            self.rad_diario,
            self.rad_semanal,
            self.chk_antixiada,
            self.chk_chuvia,
            self.txt_granjero,
            self.rad_home,
            self.rad_muller,
            self.btn_aceptar,
        ]
        for w in widgets:
            w.set_sensitive(activo)

        for chk in self.lista_dias:
            chk.set_sensitive(activo and not self.rad_diario.get_active())

    def _on_diario_toggled(self, check_btn):
        self.alternar_dias(check_btn.get_active())

    def alternar_dias(self, es_diario):
        if self.chk_activada.get_active():
            for chk in self.lista_dias:
                chk.set_sensitive(not es_diario)
                if es_diario and not self._cargando_memoria:
                    chk.set_active(False)

    def actualizar_dial(self, scale):
        valor = int(round(scale.get_value()))
        self.lbl_duracion.set_text(f"Duración rego: {valor} min")

    def es_hora_valida(self, texto):
        if len(texto) != 5 or texto[2] != ":":
            return False
        try:
            h, m = int(texto[:2]), int(texto[3:])
            return 0 <= h <= 23 and 0 <= m <= 59
        except ValueError:
            return False

    def comprobar_enter_hora(self, _entry):
        if self.es_hora_valida(self.txt_hora.get_text()):
            self._aplicar_estilo_entrada(self.txt_hora, "lightgreen")
        else:
            self._aplicar_estilo_entrada(self.txt_hora, "#ffcccc")

    def gestionar_cambio_combo(self, combo):
        nueva_opcion = combo.get_active_text()
        if not nueva_opcion:
            return

        if self.zona_actual in self.memoria_zonas:
            self.memoria_zonas[self.zona_actual] = {
                "activa": self.chk_activada.get_active(),
                "hora": self.txt_hora.get_text(),
                "duracion": int(round(self.dial.get_value())),
                "diario": self.rad_diario.get_active(),
                "semanal": self.rad_semanal.get_active(),
                "antixiada": self.chk_antixiada.get_active(),
                "chuvia": self.chk_chuvia.get_active(),
                "dias": [chk.get_active() for chk in self.lista_dias],
                "granjero": self.txt_granjero.get_text(),
                "genero": "Home" if self.rad_home.get_active() else ("Muller" if self.rad_muller.get_active() else ""),
            }

        if nueva_opcion == "Consola":
            self.baraja.set_visible_child_name("consola")
        else:
            self.baraja.set_visible_child_name("form")
            self.zona_actual = nueva_opcion
            d = self.memoria_zonas[nueva_opcion]

            self._cargando_memoria = True
            self.chk_activada.set_active(d["activa"])
            self.txt_hora.set_text(d["hora"])
            self.dial.set_value(d["duracion"])
            self.rad_diario.set_active(d["diario"])
            self.rad_semanal.set_active(d["semanal"])
            self.chk_antixiada.set_active(d["antixiada"])
            self.chk_chuvia.set_active(d["chuvia"])
            for chk, marcado in zip(self.lista_dias, d["dias"]):
                chk.set_active(marcado)
            self.txt_granjero.set_text(d["granjero"])
            self.rad_home.set_active(d["genero"] == "Home")
            self.rad_muller.set_active(d["genero"] == "Muller")
            self._cargando_memoria = False

            self.bloquear_controles(d["activa"])
            self.actualizar_dial(self.dial)

    def guardar_registro(self, _boton):
        hora = self.txt_hora.get_text()
        nombre = self.txt_granjero.get_text().strip()

        if not self.es_hora_valida(hora):
            self._aplicar_estilo_entrada(self.txt_hora, "#ffcccc")
            self._mostrar_aviso("Formato de hora inválido (debe ser hh:mm).")
            return
        self._aplicar_estilo_entrada(self.txt_hora, "")

        if nombre == "":
            self._aplicar_estilo_entrada(self.txt_granjero, "#ffcccc")
            self._mostrar_aviso("Debes indicar el nombre del granjero.")
            return
        self._aplicar_estilo_entrada(self.txt_granjero, "")

        if self.rad_home.get_active():
            genero = "Home"
        elif self.rad_muller.get_active():
            genero = "Muller"
        else:
            self._mostrar_aviso("Es obligatorio seleccionar un género.")
            return

        dias_txt = (
            "Todos"
            if self.rad_diario.get_active()
            else " ".join([chk.get_label()[:2] for chk in self.lista_dias if chk.get_active()])
        )
        opcions = []
        if self.rad_diario.get_active():
            opcions.append("Diario")
        if self.rad_semanal.get_active():
            opcions.append("Semanal")
        if self.chk_antixiada.get_active():
            opcions.append("Antixiada")
        if self.chk_chuvia.get_active():
            opcions.append("Chuvia")

        nova_fila = [
            self.zona_actual,
            hora,
            f"{int(round(self.dial.get_value()))} min",
            self.chk_activada.get_active(),
            nombre.capitalize(),
            genero,
            dias_txt if dias_txt != "" else "Ninguno",
            " ".join(opcions),
        ]

        self.datos_maestros.append(nova_fila)
        self.txt_buscar.set_text("")
        self.filtrar_tabla("")
        self.combo.set_active(2)  # "Consola"

    # --- LÓGICA DE LA TABLA ---

    def _on_buscar_changed(self, entry):
        self.filtrar_tabla(entry.get_text())

    def filtrar_tabla(self, texto):
        filtradas = [
            list(fila)
            for fila in self.datos_maestros[1:]
            if texto.lower() in str(fila[4]).lower()
        ]
        self.filas_visibles = filtradas
        self.store.remove_all()
        for fila in self.filas_visibles:
            self.store.append(FilaConsola(fila))
        self.recalcular_totales()

    def _on_seleccion_cambiada(self, selection_model, _pos, _n_items):
        pos = selection_model.get_selected()
        if pos != Gtk.INVALID_LIST_POSITION and 0 <= pos < len(self.filas_visibles):
            self.cargar_fila_en_formulario(pos)

    def _on_fila_activada(self, _column_view, pos):
        if 0 <= pos < len(self.filas_visibles):
            self.cargar_fila_en_formulario(pos)

    def borrar_fila(self, _boton):
        fila_sel = self.selection_model.get_selected()
        if fila_sel != Gtk.INVALID_LIST_POSITION and 0 <= fila_sel < len(self.filas_visibles):
            fila_datos = self.filas_visibles.pop(fila_sel)
            if fila_datos in self.datos_maestros:
                self.datos_maestros.remove(fila_datos)
            self.store.remove(fila_sel)
            self.recalcular_totales()

    def cargar_fila_en_formulario(self, indice):
        fila = self.filas_visibles[indice]
        zona = fila[0]
        if zona in self.memoria_zonas:
            self.memoria_zonas[zona]["activa"] = bool(fila[3])
            self.memoria_zonas[zona]["hora"] = str(fila[1])
            dur_str = str(fila[2]).replace(" min", "").strip()
            self.memoria_zonas[zona]["duracion"] = int(dur_str) if dur_str.isdigit() else 0
            self.memoria_zonas[zona]["granjero"] = str(fila[4])
            self.memoria_zonas[zona]["genero"] = str(fila[5])

    def recalcular_totales(self):
        activas = sum(1 for fila in self.filas_visibles if bool(fila[3]) is True)
        self.lbl_totales.set_text(f"Zonas activadas visibles: {activas}")


class AplicacionSimulacro(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.simulacro.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionSimulacro()
    sys.exit(app.run(sys.argv))