import re
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaModeloExamen(GObject.Object):
    """Elemento de fila compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)


class ModeloTabla(GObject.Object):
    """Adaptación completa de ModeloTabla (PyQt6) a GTK 4."""

    def __init__(self, tabla):
        super().__init__()
        self.tabla = list(tabla)
        self.store = Gio.ListStore(item_type=FilaModeloExamen)

        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        for fila in self.tabla[1:]:
            self.store.append(FilaModeloExamen(fila))

        self._refrescar_estilos()

    def rowCount(self, _indice=None):
        return max(0, len(self.tabla) - 1)

    def columnCount(self, _indice=None):
        return len(self.tabla[0]) if self.tabla else 0

    def headerData(self, seccion, _orientacion=None, _rol=None):
        if self.tabla and 0 <= seccion < len(self.tabla[0]):
            return str(self.tabla[0][seccion])
        return ""

    def _extraer_minutos(self, valor):
        match = re.search(r"-?\d+", str(valor))
        if match:
            try:
                return int(match.group(0))
            except ValueError:
                return 0
        return 0

    def _es_duracion_alta(self, fila_idx):
        if len(self.tabla[fila_idx + 1]) > 2:
            return self._extraer_minutos(self.tabla[fila_idx + 1][2]) > 100
        return False

    def _color_celda(self, fila_idx, col):
        fila = self.tabla[fila_idx + 1]
        if col in (4, 5):
            genero = fila[5] if len(fila) > 5 else ""
            if genero == "Home":
                return "pink"
            if genero == "Muller":
                return "lightblue"
            return None

        zona = fila[0] if len(fila) > 0 else ""
        if zona == "Zoa 1":
            return "lightgreen"
        if zona == "Zoa 2":
            return "lightyellow"
        return None

    def _refrescar_estilos(self):
        reglas = []
        num_filas = self.rowCount()
        num_cols = self.columnCount()

        for f in range(num_filas):
            negrita = self._es_duracion_alta(f)
            for c in range(num_cols):
                color = self._color_celda(f, c)
                propiedades = []
                if color:
                    propiedades.append(f"background-color: {color};")
                if c == 2 and negrita:
                    propiedades.append("font-weight: bold;")
                if propiedades:
                    clase = f"celda_{f}_{c}"
                    reglas.append(f".{clase} {{ {' '.join(propiedades)} }}")

        self._css_provider.load_from_string("\n".join(reglas))

    def _aplicar_clase_celda(self, widget, fila_idx, col):
        for css_class in list(widget.get_css_classes()):
            if css_class.startswith("celda_"):
                widget.remove_css_class(css_class)

        if self._color_celda(fila_idx, col) or (col == 2 and self._es_duracion_alta(fila_idx)):
            widget.add_css_class(f"celda_{fila_idx}_{col}")

    def _es_hora_valida(self, valor):
        if len(valor) != 5 or valor[2] != ":":
            return False
        try:
            h, m = int(valor[:2]), int(valor[3:])
            return 0 <= h <= 23 and 0 <= m <= 59
        except ValueError:
            return False

    def _sincronizar_store_fila(self, fila_idx):
        item = self.store.get_item(fila_idx)
        if item is not None:
            item.valores = list(self.tabla[fila_idx + 1])

    def _refrescar_fila_widgets(self, fila_idx):
        self._refrescar_estilos()
        self._sincronizar_store_fila(fila_idx)

    def crear_columna(self, col_idx):
        titulo = self.headerData(col_idx)
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            if col_idx == 3:
                check = Gtk.CheckButton()
                check.set_halign(Gtk.Align.CENTER)
                list_item.set_child(check)
            elif col_idx in (1, 4, 5):
                editable = Gtk.EditableLabel()
                editable.set_hexpand(True)
                list_item.set_child(editable)
            else:
                xalign = 1.0 if col_idx == 2 else 0.0
                label = Gtk.Label(xalign=xalign)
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

            fila_datos = self.tabla[pos + 1]
            esta_activada = bool(fila_datos[3]) if len(fila_datos) > 3 else False
            valor_actual = fila_datos[col_idx] if col_idx < len(fila_datos) else ""

            if col_idx == 3:
                widget.set_active(bool(valor_actual))
                widget.set_sensitive(True)

                def on_toggled(btn):
                    idx_actual = list_item.get_position()
                    nuevo_estado = bool(btn.get_active())
                    self.tabla[idx_actual + 1][3] = nuevo_estado
                    self._refrescar_fila_widgets(idx_actual)
                    self._aplicar_clase_celda(btn, idx_actual, col_idx)

                widget._handler_id = widget.connect("toggled", on_toggled)

            elif col_idx in (1, 4, 5):
                widget.set_text(str(valor_actual))
                puede_editar = not esta_activada
                widget.set_editable(puede_editar)
                widget.set_sensitive(puede_editar)

                def on_editing_changed(editable_widget, _pspec):
                    if editable_widget.get_editing():
                        return
                    idx_actual = list_item.get_position()
                    fila_actual = self.tabla[idx_actual + 1]
                    if bool(fila_actual[3]):
                        editable_widget.set_text(str(fila_actual[col_idx]))
                        return

                    texto = editable_widget.get_text()
                    valido = False

                    if col_idx == 1 and self._es_hora_valida(texto):
                        fila_actual[1] = texto
                        valido = True

                    elif col_idx == 4 and texto.strip() != "":
                        limpio = texto.strip().capitalize()
                        fila_actual[4] = limpio
                        editable_widget.set_text(limpio)
                        valido = True

                    elif col_idx == 5 and texto.strip().lower() in ("home", "muller"):
                        limpio = texto.strip().capitalize()
                        fila_actual[5] = limpio
                        editable_widget.set_text(limpio)
                        valido = True

                    if not valido:
                        editable_widget.set_text(str(fila_actual[col_idx]))

                    self._refrescar_fila_widgets(idx_actual)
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
        fila_copia = list(nova_fila)
        self.tabla.append(fila_copia)
        self.store.append(FilaModeloExamen(fila_copia))
        self._refrescar_estilos()

    def eliminarFila(self, fila_vista):
        if 0 <= fila_vista < self.rowCount():
            self.tabla.pop(fila_vista + 1)
            self.store.remove(fila_vista)
            self._refrescar_estilos()