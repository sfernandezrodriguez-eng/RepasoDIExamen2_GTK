import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaRiego(GObject.Object):
    zona = GObject.Property(type=str, default="")
    hora = GObject.Property(type=str, default="")
    duracion = GObject.Property(type=str, default="")
    activada = GObject.Property(type=bool, default=False)
    granjero = GObject.Property(type=str, default="")
    genero = GObject.Property(type=str, default="")

    def __init__(self, zona, hora, duracion, activada, granjero, genero):
        super().__init__()
        self.zona = zona
        self.hora = hora
        self.duracion = duracion
        self.activada = bool(activada)
        self.granjero = granjero
        self.genero = genero


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Examen Unido: Riego + Granjeros + Tabla (GTK 4)")
        self.set_default_size(680, 440)
        self.set_size_request(620, 400)

        # Proveedor CSS para resaltar validaciones en entradas de texto
        self.css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self.css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        # 1. LAYOUT PRINCIPAL
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        layout_principal.set_margin_top(16)
        layout_principal.set_margin_bottom(16)
        layout_principal.set_margin_start(16)
        layout_principal.set_margin_end(16)

        self.combo = Gtk.ComboBoxText()
        self.combo.append_text("Configuración Zoa 1")
        self.combo.append_text("Consola (Tabla)")
        self.combo.set_active(0)
        layout_principal.append(self.combo)

        # ==========================================
        # PANTALLA 1: FORMULARIO
        # ==========================================
        grid_form = Gtk.Grid(column_spacing=12, row_spacing=12)

        # Fila 0: Activada
        grid_form.attach(Gtk.Label(label="Zoa activada:", xalign=0), 0, 0, 1, 1)
        self.chk_activar = Gtk.CheckButton()
        grid_form.attach(self.chk_activar, 1, 0, 1, 1)

        # Fila 1: Hora
        grid_form.attach(Gtk.Label(label="Hora (hh:mm):", xalign=0), 0, 1, 1, 1)
        self.txt_hora = Gtk.Entry()
        self.txt_hora.set_placeholder_text("Ej: 08:30")
        self.txt_hora.set_hexpand(True)
        grid_form.attach(self.txt_hora, 1, 1, 1, 1)

        # Fila 2: Duración (equivalente práctico a QDial en GTK 4)
        self.lbl_duracion = Gtk.Label(label="Duración: 0", xalign=0)
        grid_form.attach(self.lbl_duracion, 0, 2, 1, 1)
        adjustment = Gtk.Adjustment(value=0, lower=0, upper=400, step_increment=1, page_increment=10, page_size=0)
        self.dial = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=adjustment)
        self.dial.set_digits(0)
        self.dial.set_hexpand(True)
        grid_form.attach(self.dial, 1, 2, 1, 1)

        # Fila 3: Granjero (Nombre)
        grid_form.attach(Gtk.Label(label="Granjero (Nombre):", xalign=0), 0, 3, 1, 1)
        self.txt_granjero = Gtk.Entry()
        self.txt_granjero.set_placeholder_text("Introduce nombre")
        self.txt_granjero.set_hexpand(True)
        grid_form.attach(self.txt_granjero, 1, 3, 1, 1)

        # Fila 4: Género del Granjero (RadioButtons agrupados)
        grid_form.attach(Gtk.Label(label="Género:", xalign=0), 0, 4, 1, 1)
        layout_genero = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        self.rad_home = Gtk.CheckButton(label="Home")
        self.rad_muller = Gtk.CheckButton(label="Muller")
        self.rad_muller.set_group(self.rad_home)
        layout_genero.append(self.rad_home)
        layout_genero.append(self.rad_muller)
        grid_form.attach(layout_genero, 1, 4, 1, 1)

        # Fila 5: Botón Aceptar
        self.btn_aceptar = Gtk.Button(label="Aceptar")
        self.btn_aceptar.set_halign(Gtk.Align.START)
        grid_form.attach(self.btn_aceptar, 1, 5, 1, 1)

        # ==========================================
        # PANTALLA 2: TABLA (Consola)
        # ==========================================
        layout_tabla = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        layout_tabla.set_vexpand(True)

        self.store = Gio.ListStore(item_type=FilaRiego)
        datos_iniciales = [
            ["Zona 1", "08:30", "45 min", True, "Ana Perez", "Muller"],
            ["Zona 2", "21:00", "120 min", False, "Paco Porras", "Home"],
        ]
        for fila in datos_iniciales:
            self.store.append(FilaRiego(*fila))

        selection_model = Gtk.SingleSelection(model=self.store)
        self.tvwTaboa = Gtk.ColumnView(model=selection_model)
        self.tvwTaboa.set_vexpand(True)

        columnas = [
            ("Zona", "zona"),
            ("Hora", "hora"),
            ("Duración", "duracion"),
            ("Activada", "activada"),
            ("Granjero", "granjero"),
            ("Género", "genero"),
        ]
        for titulo, prop_name in columnas:
            columna = self._crear_columna(titulo, prop_name)
            self.tvwTaboa.append_column(columna)

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        layout_tabla.append(scroller)

        # ==========================================
        # BARAJA (STACK) Y CONEXIONES
        # ==========================================
        self.baraja = Gtk.Stack()
        self.baraja.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.baraja.add_named(grid_form, "form")
        self.baraja.add_named(layout_tabla, "tabla")
        layout_principal.append(self.baraja)

        self.combo.connect("changed", self._on_combo_changed)
        self.chk_activar.connect("toggled", self._on_activar_toggled)
        self.dial.connect("value-changed", self.actualizar_dial)
        self.txt_hora.connect("activate", self.comprobar_enter_hora)
        self.btn_aceptar.connect("clicked", self.guardar_en_tabla)

        # Arrancar con controles bloqueados hasta marcar el checkbox
        self.bloquear_controles(False)

        self.set_child(layout_principal)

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
            valor = item.get_property(prop_name)
            label.set_text(str(valor))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        col = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        col.set_expand(True)
        return col

    def _aplicar_estilo_entrada(self, widget, color_css):
        widget.set_name("")
        if not color_css:
            self.css_provider.load_from_string("")
            return
        nombre = f"entrada_{id(widget)}"
        widget.set_name(nombre)
        self.css_provider.load_from_string(
            f"entry#{nombre} {{ background-color: {color_css}; }}"
        )

    # --- LÓGICA Y VALIDACIONES ---

    def _on_combo_changed(self, combo):
        idx = combo.get_active()
        self.baraja.set_visible_child_name("form" if idx == 0 else "tabla")

    def _on_activar_toggled(self, check_button):
        self.bloquear_controles(check_button.get_active())

    def bloquear_controles(self, activo):
        self.txt_hora.set_sensitive(activo)
        self.dial.set_sensitive(activo)
        self.txt_granjero.set_sensitive(activo)
        self.rad_home.set_sensitive(activo)
        self.rad_muller.set_sensitive(activo)
        self.btn_aceptar.set_sensitive(activo)

    def actualizar_dial(self, scale):
        valor = int(round(scale.get_value()))
        self.lbl_duracion.set_text(f"Duración: {valor}")

    def es_hora_valida(self, texto):
        if len(texto) != 5 or texto[2] != ":":
            return False
        try:
            horas = int(texto[:2])
            minutos = int(texto[3:])
            return 0 <= horas <= 23 and 0 <= minutos <= 59
        except ValueError:
            return False

    def comprobar_enter_hora(self, _entry):
        hora = self.txt_hora.get_text()
        if self.es_hora_valida(hora):
            self._aplicar_estilo_entrada(self.txt_hora, "lightgreen")
        else:
            self._aplicar_estilo_entrada(self.txt_hora, "#ffcccc")

    def _mostrar_aviso(self, mensaje):
        dialog = Gtk.AlertDialog(message="Error")
        dialog.set_detail(mensaje)
        dialog.show(self)

    def guardar_en_tabla(self, _boton):
        hora = self.txt_hora.get_text()
        nombre = self.txt_granjero.get_text().strip()

        # 1. Validar Hora (hh:mm)
        if not self.es_hora_valida(hora):
            self._aplicar_estilo_entrada(self.txt_hora, "#ffcccc")
            self._mostrar_aviso("La hora debe tener el formato válido hh:mm (00:00 - 23:59).")
            return
        self._aplicar_estilo_entrada(self.txt_hora, "")

        # 2. Validar Nombre del Granjero
        if nombre == "":
            self._aplicar_estilo_entrada(self.txt_granjero, "#ffcccc")
            self._mostrar_aviso("Debes escribir el nombre del granjero.")
            return
        self._aplicar_estilo_entrada(self.txt_granjero, "")

        # 3. Validar Género obligatorio
        if self.rad_home.get_active():
            genero = "Home"
        elif self.rad_muller.get_active():
            genero = "Muller"
        else:
            self._mostrar_aviso("Es obligatorio seleccionar un género (Home o Muller).")
            return

        # 4. Guardar fila y cambiar a la vista de la tabla
        zona = "Zona 1"
        duracion = f"{int(round(self.dial.get_value()))} min"
        activada = self.chk_activar.get_active()

        self.store.append(FilaRiego(zona, hora, duracion, activada, nombre.capitalize(), genero))
        self.combo.set_active(1)


class AplicacionRiego(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.riego.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionRiego()
    sys.exit(app.run(sys.argv))