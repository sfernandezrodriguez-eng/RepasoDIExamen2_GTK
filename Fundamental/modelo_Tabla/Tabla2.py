import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaPersona(GObject.Object):
    """Representa una fila de datos compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)

    def get_col(self, idx):
        if 0 <= idx < len(self.valores):
            return self.valores[idx]
        return ""

    def set_col(self, idx, valor):
        if 0 <= idx < len(self.valores):
            self.valores[idx] = valor


class ModeloTabla(GObject.Object):
    """Adaptación de ModeloTabla (PyQt6) a GTK 4 con colores por género y estado."""

    def __init__(self, tabla):
        super().__init__()
        self.tabla = list(tabla)
        self.store = Gio.ListStore(item_type=FilaPersona)

        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        for fila in self.tabla[1:]:
            self.store.append(FilaPersona(fila))

        self._refrescar_estilos()

    def rowCount(self, _indice=None):
        return max(0, len(self.tabla) - 1)

    def columnCount(self, _indice=None):
        return len(self.tabla[0]) if self.tabla else 0

    def headerData(self, seccion, _orientacion=None, _rol=None):
        if self.tabla and 0 <= seccion < len(self.tabla[0]):
            return str(self.tabla[0][seccion])
        return ""

    def _color_fila(self, fila_idx):
        fila = self.tabla[fila_idx + 1]
        genero = fila[2] if len(fila) > 2 else ""
        fallecido = bool(fila[3]) if len(fila) > 3 else False

        if fallecido:
            return "lightgray"
        if genero == "Home":
            return "pink"
        if genero == "Muller":
            return "lightblue"
        if genero == "Outro":
            return "darkgreen"
        return None

    def _refrescar_estilos(self):
        reglas = []
        num_filas = self.rowCount()
        num_cols = self.columnCount()

        for f in range(num_filas):
            color = self._color_fila(f)
            if color:
                for c in range(num_cols):
                    reglas.append(f".celda_{f}_{c} {{ background-color: {color}; }}")

        self._css_provider.load_from_string("\n".join(reglas))

    def _aplicar_estilo_fila(self, _fila_idx):
        self._refrescar_estilos()

    def _aplicar_clase_celda(self, widget, fila_idx, col):
        for css_class in list(widget.get_css_classes()):
            if css_class.startswith("celda_"):
                widget.remove_css_class(css_class)

        if self._color_fila(fila_idx):
            widget.add_css_class(f"celda_{fila_idx}_{col}")

    def _actualizar_tupla_fila(self, fila_idx, col, nuevo_valor):
        fila_actual = list(self.tabla[fila_idx + 1])
        fila_actual[col] = nuevo_valor
        self.tabla[fila_idx + 1] = tuple(fila_actual)

        item = self.store.get_item(fila_idx)
        if item is not None:
            item.set_col(col, nuevo_valor)

    def crear_columna(self, col_idx):
        titulo = self.headerData(col_idx)
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            if col_idx == 3:
                check = Gtk.CheckButton()
                check.set_halign(Gtk.Align.CENTER)
                list_item.set_child(check)
            elif col_idx in (0, 2):
                editable = Gtk.EditableLabel()
                editable.set_hexpand(True)
                list_item.set_child(editable)
            else:
                label = Gtk.Label(xalign=0)
                label.set_margin_start(6)
                label.set_margin_end(6)
                list_item.set_child(label)

        def bind(_factory, list_item):
            pos = list_item.get_position()
            widget = list_item.get_child()

            prev_handler = getattr(widget, "_handler_id", None)
            if prev_handler is not None and widget.handler_is_connected(prev_handler):
                widget.disconnect(prev_handler)
                widget._handler_id = None

            self._aplicar_clase_celda(widget, pos, col_idx)
            valor_actual = self.tabla[pos + 1][col_idx]

            if col_idx == 3:
                widget.set_active(bool(valor_actual))

                def on_toggled(btn):
                    idx_actual = list_item.get_position()
                    estado = bool(btn.get_active())
                    self._actualizar_tupla_fila(idx_actual, 3, estado)
                    self._aplicar_estilo_fila(idx_actual)
                    self._aplicar_clase_celda(btn, idx_actual, col_idx)

                widget._handler_id = widget.connect("toggled", on_toggled)

            elif col_idx in (0, 2):
                widget.set_text(str(valor_actual))

                def on_editing_changed(editable_widget, _pspec):
                    if editable_widget.get_editing():
                        return
                    idx_actual = list_item.get_position()
                    texto = editable_widget.get_text()
                    valido = False

                    if col_idx == 0 and texto != "":
                        limpio = texto.capitalize()
                        self._actualizar_tupla_fila(idx_actual, 0, limpio)
                        editable_widget.set_text(limpio)
                        valido = True

                    elif col_idx == 2 and texto.lower() in ("home", "muller", "outro"):
                        limpio = texto.capitalize()
                        self._actualizar_tupla_fila(idx_actual, 2, limpio)
                        editable_widget.set_text(limpio)
                        self._aplicar_estilo_fila(idx_actual)
                        valido = True

                    if not valido:
                        editable_widget.set_text(str(self.tabla[idx_actual + 1][col_idx]))

                    self._aplicar_clase_celda(editable_widget, idx_actual, col_idx)

                widget._handler_id = widget.connect("notify::editing", on_editing_changed)

            else:
                widget.set_text(str(valor_actual))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        columna = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        columna.set_expand(True)
        return columna

    def engadirFila(self, nova_fila):
        tupla_fila = tuple(nova_fila)
        self.tabla.append(tupla_fila)
        self.store.append(FilaPersona(tupla_fila))
        self._refrescar_estilos()


class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)

        self.set_title("Fiesta Principal")
        self.set_default_size(560, 420)
        self.set_size_request(425, 200)

        caixaV = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        caixaV.set_margin_top(12)
        caixaV.set_margin_bottom(12)
        caixaV.set_margin_start(12)
        caixaV.set_margin_end(12)

        self.datos = [
            ("Nome", "DNI", "Xenero", "Falecimiento"),
            ("Ana Perez", "1111R", "Muller", False),
            ("Paco Porras", "2222T", "Home", True),
            ("Roque Vila", "3333H", "Home", False),
        ]

        self.modelo = ModeloTabla(self.datos)

        selection = Gtk.SingleSelection(model=self.modelo.store)
        self.tvwTaboa = Gtk.ColumnView(model=selection)
        self.tvwTaboa.set_vexpand(True)
        for col_idx in range(self.modelo.columnCount()):
            self.tvwTaboa.append_column(self.modelo.crear_columna(col_idx))

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        caixaV.append(scroller)

        grid = Gtk.Grid(column_spacing=10, row_spacing=8)

        nuevo = Gtk.Label(label="Nuevo Usuario", xalign=0)
        grid.attach(nuevo, 0, 0, 1, 1)

        nome = Gtk.Label(label="Nome", xalign=0)
        grid.attach(nome, 0, 1, 1, 1)
        self.nome_txt = Gtk.Entry()
        self.nome_txt.set_hexpand(True)
        grid.attach(self.nome_txt, 1, 1, 2, 1)

        dni = Gtk.Label(label="DNI", xalign=0)
        grid.attach(dni, 0, 2, 1, 1)
        self.dni_txt = Gtk.Entry()
        self.dni_txt.set_hexpand(True)
        grid.attach(self.dni_txt, 1, 2, 2, 1)

        xenero = Gtk.Label(label="Xenero", xalign=0)
        grid.attach(xenero, 0, 3, 1, 1)
        self.xeneros = Gtk.ComboBoxText()
        for opcion in ("Muller", "Home", "Outro"):
            self.xeneros.append_text(opcion)
        self.xeneros.set_active(-1)
        self.xeneros.set_hexpand(True)
        grid.attach(self.xeneros, 1, 3, 1, 1)

        self.fallecido = Gtk.CheckButton(label="Falecimiento")
        grid.attach(self.fallecido, 2, 3, 1, 1)

        self.aceptar = Gtk.Button(label="Aceptar")
        grid.attach(self.aceptar, 1, 4, 1, 1)
        self.cancelar = Gtk.Button(label="Cancelar")
        grid.attach(self.cancelar, 2, 4, 1, 1)

        caixaV.append(grid)

        self.aceptar.connect("clicked", self.btnAceptar_clicked)
        self.cancelar.connect("clicked", self.btnCancelar_clicked)

        self.set_child(caixaV)

    def btnAceptar_clicked(self, _boton):
        nome = self.nome_txt.get_text()
        dni = self.dni_txt.get_text()
        xenero = self.xeneros.get_active_text() or ""
        fallecido = self.fallecido.get_active()

        if nome != "" and dni != "" and xenero != "":
            self.modelo.engadirFila((nome, dni, xenero, fallecido))

            self.nome_txt.set_text("")
            self.dni_txt.set_text("")
            self.xeneros.set_active(-1)
            self.fallecido.set_active(fallecido)

    def btnCancelar_clicked(self, _boton):
        self.nome_txt.set_text("")
        self.dni_txt.set_text("")
        self.xeneros.set_active(-1)
        self.fallecido.set_active(False)


class AplicacionFiestra(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.fiesta.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = FiestraPrincipal(self)
        win.present()


if __name__ == "__main__":
    aplicacion = AplicacionFiestra()
    sys.exit(aplicacion.run(sys.argv))