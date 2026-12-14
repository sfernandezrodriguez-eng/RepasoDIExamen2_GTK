import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class ElementoTabla(GObject.Object):
    zona = GObject.Property(type=str, default="")
    hora = GObject.Property(type=str, default="")
    duracion = GObject.Property(type=str, default="")
    activada = GObject.Property(type=bool, default=False)
    granjero = GObject.Property(type=str, default="")
    genero = GObject.Property(type=str, default="")

    def __init__(self, zona, hora, duracion, activada, granjero, genero):
        super().__init__()
        self.zona = str(zona)
        self.hora = str(hora)
        self.duracion = str(duracion)
        self.activada = bool(activada)
        self.granjero = str(granjero)
        self.genero = str(genero)


class ModeloTabla(GObject.Object):
    """Adaptación de ModeloTabla (PyQt6) para GTK 4 usando Gio.ListStore."""

    def __init__(self, tabla):
        super().__init__()
        self.tabla = tabla
        self.store = Gio.ListStore(item_type=ElementoTabla)

        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        # Carga filas omitiendo la cabecera en self.tabla[0]
        for fila in self.tabla[1:]:
            self.store.append(ElementoTabla(*fila))

        self._refrescar_estilos()

    def rowCount(self, _indice=None):
        return max(0, len(self.tabla) - 1)

    def columnCount(self, _indice=None):
        return len(self.tabla[0]) if self.tabla else 0

    def headerData(self, seccion, _orientacion=None, _rol=None):
        if self.tabla and 0 <= seccion < len(self.tabla[0]):
            return self.tabla[0][seccion]
        return ""

    def _es_hora_valida(self, valor):
        if len(valor) != 5 or valor[2] != ":":
            return False
        try:
            h, m = int(valor[:2]), int(valor[3:])
            return 0 <= h <= 23 and 0 <= m <= 59
        except ValueError:
            return False

    def _color_celda(self, fila_idx, col):
        fila = self.tabla[fila_idx + 1]
        # Columnas 4 (Granjero) y 5 (Género): Azul si Muller, Rosa si Home
        if col in (4, 5):
            genero = fila[5]
            if genero == "Home":
                return "pink"
            if genero == "Muller":
                return "lightblue"
            return None

        # Resto de columnas (0 a 3): color según la Zona
        zona = fila[0]
        if zona == "Zona 1":
            return "lightgreen"
        if zona == "Zona 2":
            return "lightyellow"
        return None

    def _refrescar_estilos(self):
        reglas = []
        num_filas = self.rowCount()
        num_cols = self.columnCount()

        for f in range(num_filas):
            for c in range(num_cols):
                color = self._color_celda(f, c)
                if color:
                    clase = f"celda_{f}_{c}"
                    reglas.append(f".{clase} {{ background-color: {color}; }}")

        self._css_provider.load_from_string("\n".join(reglas))

    def _aplicar_clase_celda(self, widget, fila_idx, col):
        # Limpia clases anteriores de celda
        for css_class in list(widget.get_css_classes()):
            if css_class.startswith("celda_"):
                widget.remove_css_class(css_class)

        if self._color_celda(fila_idx, col):
            widget.add_css_class(f"celda_{fila_idx}_{col}")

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
                label = Gtk.Label(xalign=0)
                label.set_margin_start(6)
                label.set_margin_end(6)
                list_item.set_child(label)

        def bind(_factory, list_item):
            pos = list_item.get_position()
            item = list_item.get_item()
            widget = list_item.get_child()

            # Desconecta manejadores previos si el item se recicla
            prev_handler = getattr(widget, "_handler_id", None)
            if prev_handler is not None and widget.handler_is_connected(prev_handler):
                widget.disconnect(prev_handler)
                widget._handler_id = None

            self._aplicar_clase_celda(widget, pos, col_idx)

            if col_idx == 3:
                widget.set_active(bool(item.activada))

                def on_toggled(btn):
                    idx_actual = list_item.get_position()
                    nuevo_estado = btn.get_active()
                    self.tabla[idx_actual + 1][3] = nuevo_estado
                    item.activada = nuevo_estado
                    self._refrescar_estilos()
                    self._aplicar_clase_celda(btn, idx_actual, col_idx)

                widget._handler_id = widget.connect("toggled", on_toggled)

            elif col_idx in (1, 4, 5):
                prop_map = {1: "hora", 4: "granjero", 5: "genero"}
                prop_name = prop_map[col_idx]
                widget.set_text(str(item.get_property(prop_name)))

                def on_editing_changed(editable_widget, _pspec):
                    if editable_widget.get_editing():
                        return
                    idx_actual = list_item.get_position()
                    nuevo_texto = editable_widget.get_text()

                    if col_idx == 1 and self._es_hora_valida(nuevo_texto):
                        self.tabla[idx_actual + 1][1] = nuevo_texto
                        item.hora = nuevo_texto
                    elif col_idx == 4 and nuevo_texto.strip() != "":
                        limpio = nuevo_texto.strip().capitalize()
                        self.tabla[idx_actual + 1][4] = limpio
                        item.granjero = limpio
                        editable_widget.set_text(limpio)
                    elif col_idx == 5 and nuevo_texto.strip().lower() in ("home", "muller"):
                        limpio = nuevo_texto.strip().capitalize()
                        self.tabla[idx_actual + 1][5] = limpio
                        item.genero = limpio
                        editable_widget.set_text(limpio)
                        self._refrescar_estilos()
                    else:
                        # Restaura el valor válido si la edición no pasa la validación
                        editable_widget.set_text(str(self.tabla[idx_actual + 1][col_idx]))

                    self._aplicar_clase_celda(editable_widget, idx_actual, col_idx)

                widget._handler_id = widget.connect("notify::editing", on_editing_changed)

            else:
                prop_map = {0: "zona", 2: "duracion"}
                widget.set_text(str(item.get_property(prop_map[col_idx])))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        columna = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        columna.set_expand(True)
        return columna

    def engadirFila(self, nova_fila):
        self.tabla.append(nova_fila)
        self.store.append(ElementoTabla(*nova_fila))
        self._refrescar_estilos()