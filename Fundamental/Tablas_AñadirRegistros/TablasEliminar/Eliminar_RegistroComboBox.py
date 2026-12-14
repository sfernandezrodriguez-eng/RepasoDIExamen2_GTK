import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaRexistroV3Baixas(GObject.Object):
    """Fila de datos compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)


class ModeloTaboa(GObject.Object):
    """Adaptación de ModeloTaboa (PyQt6) a GTK 4 con borrado por DNI."""

    def __init__(self, datos):
        super().__init__()
        self._datos = [list(fila) for fila in datos]
        self.store = Gio.ListStore(item_type=FilaRexistroV3Baixas)

        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        for fila in self._datos:
            self.store.append(FilaRexistroV3Baixas(fila))

        self._refrescar_estilos()

    def rowCount(self, _index=None):
        return len(self._datos)

    def columnCount(self, _index=None):
        return len(self._datos[0]) if self._datos else 0

    def _color_celda(self, fila, columna):
        if fila > 0 and len(self._datos[fila]) > 2:
            xenero = self._datos[fila][2]
            if xenero == "Muller":
                return "#FFC0CB"
            if xenero == "Home":
                return "#ADD8E6"
        return None

    def _refrescar_estilos(self):
        reglas = []
        for f in range(self.rowCount()):
            for c in range(self.columnCount()):
                color = self._color_celda(f, c)
                if color:
                    reglas.append(f".celda_{f}_{c} {{ background-color: {color}; }}")
        self._css_provider.load_from_string("\n".join(reglas))

    def _aplicar_clase_celda(self, widget, fila, col):
        for css_class in list(widget.get_css_classes()):
            if css_class.startswith("celda_"):
                widget.remove_css_class(css_class)
        if self._color_celda(fila, col):
            widget.add_css_class(f"celda_{fila}_{col}")

    def crear_columna(self, col_idx, titulo=None):
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            box.set_halign(Gtk.Align.CENTER)

            check = Gtk.CheckButton()
            label = Gtk.Label(xalign=0.5)
            label.set_hexpand(True)

            box.append(check)
            box.append(label)
            list_item.set_child(box)

        def bind(_factory, list_item):
            pos = list_item.get_position()
            box = list_item.get_child()
            check = box.get_first_child()
            label = check.get_next_sibling()

            prev_handler = getattr(check, "_handler_id", None)
            if prev_handler is not None and check.handler_is_connected(prev_handler):
                check.disconnect(prev_handler)
                check._handler_id = None

            self._aplicar_clase_celda(box, pos, col_idx)

            fila_datos = self._datos[pos]
            valor = fila_datos[col_idx] if col_idx < len(fila_datos) else ""

            if isinstance(valor, bool):
                label.set_visible(False)
                check.set_visible(True)
                check.set_active(valor)

                def on_toggled(btn):
                    idx_actual = list_item.get_position()
                    estado = bool(btn.get_active())
                    self._datos[idx_actual][col_idx] = estado
                    item = self.store.get_item(idx_actual)
                    if item is not None:
                        item.valores[col_idx] = estado
                    self._refrescar_estilos()
                    self._aplicar_clase_celda(box, idx_actual, col_idx)

                check._handler_id = check.connect("toggled", on_toggled)
            else:
                check.set_visible(False)
                label.set_visible(True)
                label.set_text(str(valor))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        col = Gtk.ColumnViewColumn(title=titulo or f"Col {col_idx}", factory=factory)
        col.set_expand(True)
        return col

    def engadir_fila(self, nova_fila):
        fila_copia = list(nova_fila)
        self._datos.append(fila_copia)
        self.store.append(FilaRexistroV3Baixas(fila_copia))
        self._refrescar_estilos()

    def eliminar_por_dni(self, dni):
        dni_buscado = dni.lower()
        for fila in range(1, len(self._datos)):
            if str(self._datos[fila][1]).lower() == dni_buscado:
                del self._datos[fila]
                self.store.remove(fila)
                self._refrescar_estilos()
                return True
        return False


class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("V3: Selector Despregrable (GTK 4)")
        self.set_default_size(540, 400)

        datos = [
            ["Nome", "Dni", "Xenero", "Falecido"],
            ["Ana Perez", "1111R", "Muller", False],
            ["Paco Porras", "2222T", "Home", True],
            ["Roque Vila", "3333H", "Home", False],
        ]

        self.modelo = ModeloTaboa(datos)
        caixaPrincipal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        caixaPrincipal.set_margin_top(12)
        caixaPrincipal.set_margin_bottom(12)
        caixaPrincipal.set_margin_start(12)
        caixaPrincipal.set_margin_end(12)

        # Desplegable superior
        barraSelector = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        barraSelector.append(Gtk.Label(label="Pantalla:", xalign=0))

        self.cmbPantallas = Gtk.ComboBoxText()
        self.cmbPantallas.append_text("1. Táboa e Baixas")
        self.cmbPantallas.append_text("2. Novo Rexistro")
        self.cmbPantallas.set_active(0)
        self.cmbPantallas.set_hexpand(True)
        barraSelector.append(self.cmbPantallas)
        caixaPrincipal.append(barraSelector)

        self.paxinas = Gtk.Stack()
        self.paxinas.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.paxinas.set_vexpand(True)

        # PANTALLA 0: Tabla + Eliminar
        layoutTaboa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layoutTaboa.set_vexpand(True)

        selection = Gtk.NoSelection(model=self.modelo.store)
        self.tvwTaboa = Gtk.ColumnView(model=selection)
        self.tvwTaboa.set_vexpand(True)

        for col_idx in range(self.modelo.columnCount()):
            self.tvwTaboa.append_column(
                self.modelo.crear_columna(col_idx, f"Columna {col_idx + 1}")
            )

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        layoutTaboa.append(scroller)

        grupoEliminar = Gtk.Frame(label="Eliminar Rexistro")
        caixaEliminar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        caixaEliminar.set_margin_top(8)
        caixaEliminar.set_margin_bottom(8)
        caixaEliminar.set_margin_start(8)
        caixaEliminar.set_margin_end(8)

        self.txtEliminarDni = Gtk.Entry()
        self.txtEliminarDni.set_placeholder_text("Escribe o DNI a eliminar...")
        self.txtEliminarDni.set_hexpand(True)
        self.txtEliminarDni.connect("activate", self.eliminar_rexistro)

        self.btnEliminar = Gtk.Button(label="Eliminar")
        self.btnEliminar.connect("clicked", self.eliminar_rexistro)

        caixaEliminar.append(self.txtEliminarDni)
        caixaEliminar.append(self.btnEliminar)
        grupoEliminar.set_child(caixaEliminar)
        layoutTaboa.append(grupoEliminar)

        # PANTALLA 1: Formulario
        layoutForm = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

        grupoForm = Gtk.Frame(label="Datos do Rexistro")
        formulario = Gtk.Grid(column_spacing=10, row_spacing=10)
        formulario.set_margin_top(10)
        formulario.set_margin_bottom(10)
        formulario.set_margin_start(10)
        formulario.set_margin_end(10)

        self.txtNome = Gtk.Entry()
        self.txtNome.set_hexpand(True)
        self.txtDni = Gtk.Entry()
        self.txtDni.set_hexpand(True)
        self.cmbXenero = Gtk.ComboBoxText()
        self.cmbXenero.append_text("Muller")
        self.cmbXenero.append_text("Home")
        self.cmbXenero.set_active(0)
        self.chkFalecido = Gtk.CheckButton()

        formulario.attach(Gtk.Label(label="Nome:", xalign=0), 0, 0, 1, 1)
        formulario.attach(self.txtNome, 1, 0, 1, 1)

        formulario.attach(Gtk.Label(label="DNI:", xalign=0), 0, 1, 1, 1)
        formulario.attach(self.txtDni, 1, 1, 1, 1)

        formulario.attach(Gtk.Label(label="Xénero:", xalign=0), 0, 2, 1, 1)
        formulario.attach(self.cmbXenero, 1, 2, 1, 1)

        formulario.attach(Gtk.Label(label="Falecido:", xalign=0), 0, 3, 1, 1)
        formulario.attach(self.chkFalecido, 1, 3, 1, 1)

        grupoForm.set_child(formulario)
        layoutForm.append(grupoForm)

        caixaBotons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.btnAceptar = Gtk.Button(label="Aceptar")
        self.btnCancelar = Gtk.Button(label="Cancelar")
        self.btnAceptar.set_hexpand(True)
        self.btnCancelar.set_hexpand(True)

        self.btnAceptar.connect("clicked", self.gardar_datos)
        self.btnCancelar.connect("clicked", self.limpar_formulario)

        caixaBotons.append(self.btnAceptar)
        caixaBotons.append(self.btnCancelar)
        layoutForm.append(caixaBotons)

        self.paxinas.add_named(layoutTaboa, "taboa")
        self.paxinas.add_named(layoutForm, "formulario")
        self.paxinas.set_visible_child_name("taboa")

        self.cmbPantallas.connect("changed", self._on_pantalla_cambiada)

        caixaPrincipal.append(self.paxinas)
        self.set_child(caixaPrincipal)

    def _on_pantalla_cambiada(self, combo):
        idx = combo.get_active()
        self.paxinas.set_visible_child_name("taboa" if idx == 0 else "formulario")

    def _mostrar_aviso(self, titulo, mensaxe):
        dialog = Gtk.AlertDialog(message=titulo)
        dialog.set_detail(mensaxe)
        dialog.show(self)

    def gardar_datos(self, _boton):
        nome = self.txtNome.get_text().strip()
        dni = self.txtDni.get_text().strip()
        if not nome or not dni:
            self._mostrar_aviso("Aviso", "Cubre Nome e DNI.")
            return

        xenero = self.cmbXenero.get_active_text() or ""
        self.modelo.engadir_fila([nome, dni, xenero, self.chkFalecido.get_active()])
        self.limpar_formulario()
        self.cmbPantallas.set_active(0)

    def limpar_formulario(self, _boton=None):
        self.txtNome.set_text("")
        self.txtDni.set_text("")
        self.cmbXenero.set_active(0)
        self.chkFalecido.set_active(False)

    def eliminar_rexistro(self, _widget=None):
        dni = self.txtEliminarDni.get_text().strip()
        if not dni:
            return
        if self.modelo.eliminar_por_dni(dni):
            self.txtEliminarDni.set_text("")
        else:
            self._mostrar_aviso("Erro", "DNI non atopado.")


class AplicacionV3Baixas(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.v3baixas.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = FiestraPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionV3Baixas()
    sys.exit(app.run(sys.argv))