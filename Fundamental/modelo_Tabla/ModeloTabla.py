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

    def _aplicar_estilo_fila(self, fila_idx):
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