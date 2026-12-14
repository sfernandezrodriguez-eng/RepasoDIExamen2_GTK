import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


class FilaModos(GObject.Object):
    """Fila de datos compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)


class ModeloTaboa(GObject.Object):
    """Adaptación de ModeloTaboa (PyQt6) a GTK 4 con añadir, modificar y borrar."""

    def __init__(self, datos):
        super().__init__()
        self._datos = [list(fila) for fila in datos]
        self.store = Gio.ListStore(item_type=FilaModos)

        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        for fila in self._datos:
            self.store.append(FilaModos(fila))

        self._refrescar_estilos()

    def rowCount(self, _index=None):
        return len(self._datos)

    def columnCount(self, _index=None):
        return len(self._datos[0]) if self._datos else 0

    def _color_celda(self, fila, _columna):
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
        self.store.append(FilaModos(fila_copia))
        self._refrescar_estilos()

    def modificar_fila(self, fila, novos_datos):
        if 0 < fila < len(self._datos):
            fila_copia = list(novos_datos)
            self._datos[fila] = fila_copia
            item = self.store.get_item(fila)
            if item is not None:
                item.valores = list(fila_copia)
            self.store.splice(fila, 1, [FilaModos(fila_copia)])
            self._refrescar_estilos()

    def eliminar_fila(self, fila):
        if 0 < fila < len(self._datos):
            del self._datos[fila]
            self.store.remove(fila)
            self._refrescar_estilos()


class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("V2: Xestión por Modos (GTK 4)")
        self.set_default_size(580, 500)

        self.modo_actual = None  # "novo", "modificar", "borrar" o None
        self.fila_seleccionada = None
        self._actualizando_modos = False

        datos = [
            ["Nome", "Dni", "Xenero", "Falecido"],
            ["Ana Perez", "1111R", "Muller", False],
            ["Paco Porras", "2222T", "Home", True],
            ["Roque Vila", "3333H", "Home", False],
        ]

        self.modelo = ModeloTaboa(datos)
        caixaV = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        caixaV.set_margin_top(12)
        caixaV.set_margin_bottom(12)
        caixaV.set_margin_start(12)
        caixaV.set_margin_end(12)

        # 1. Tabla superior
        self.selection_model = Gtk.SingleSelection(model=self.modelo.store)
        self.selection_model.set_autoselect(False)
        self.selection_model.connect("selection-changed", self._on_seleccion_cambiada)

        self.tvwTaboa = Gtk.ColumnView(model=self.selection_model)
        self.tvwTaboa.set_vexpand(True)

        for col_idx in range(self.modelo.columnCount()):
            self.tvwTaboa.append_column(
                self.modelo.crear_columna(col_idx, f"Columna {col_idx + 1}")
            )

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        caixaV.append(scroller)

        # 2. Botones de selección de modo (excluyentes)
        caixaModos = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.btnModoNovo = Gtk.ToggleButton(label="Novo Usuario")
        self.btnModoModificar = Gtk.ToggleButton(label="Modificar")
        self.btnModoBorrar = Gtk.ToggleButton(label="Borrar")

        self.btnModoModificar.set_group(self.btnModoNovo)
        self.btnModoBorrar.set_group(self.btnModoNovo)

        for btn in (self.btnModoNovo, self.btnModoModificar, self.btnModoBorrar):
            btn.set_active(False)
            btn.set_hexpand(True)
            caixaModos.append(btn)

        self.btnModoNovo.connect("toggled", lambda b: self._on_modo_toggled(b, "novo"))
        self.btnModoModificar.connect("toggled", lambda b: self._on_modo_toggled(b, "modificar"))
        self.btnModoBorrar.connect("toggled", lambda b: self._on_modo_toggled(b, "borrar"))

        caixaV.append(caixaModos)

        # 3. Etiqueta indicadora de modo
        self.lblModo = Gtk.Label(label="Modo: Ningún modo seleccionado", xalign=0)
        self.lblModo.add_css_class("modo-titulo")
        caixaV.append(self.lblModo)

        self._modo_css = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._modo_css,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )
            self._modo_css.load_from_string(
                ".modo-titulo { font-weight: bold; margin-top: 4px; }"
            )

        # 4. Formulario inferior
        self.grupoForm = Gtk.Frame()
        layoutForm = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layoutForm.set_margin_top(10)
        layoutForm.set_margin_bottom(10)
        layoutForm.set_margin_start(10)
        layoutForm.set_margin_end(10)

        grid = Gtk.Grid(column_spacing=10, row_spacing=8)

        self.txtNome = Gtk.Entry()
        self.txtNome.set_hexpand(True)
        self.txtDni = Gtk.Entry()
        self.txtDni.set_hexpand(True)
        self.cmbXenero = Gtk.ComboBoxText()
        self.cmbXenero.append_text("Muller")
        self.cmbXenero.append_text("Home")
        self.cmbXenero.set_active(0)
        self.chkFalecido = Gtk.CheckButton(label="Falecido")

        grid.attach(Gtk.Label(label="Nome:", xalign=0), 0, 0, 1, 1)
        grid.attach(self.txtNome, 1, 0, 2, 1)

        grid.attach(Gtk.Label(label="DNI:", xalign=0), 0, 1, 1, 1)
        grid.attach(self.txtDni, 1, 1, 2, 1)

        grid.attach(Gtk.Label(label="Xénero:", xalign=0), 0, 2, 1, 1)
        grid.attach(self.cmbXenero, 1, 2, 1, 1)
        grid.attach(self.chkFalecido, 2, 2, 1, 1)

        layoutForm.append(grid)

        caixaBotons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.btnAceptar = Gtk.Button(label="Aceptar")
        self.btnCancelar = Gtk.Button(label="Cancelar")
        self.btnAceptar.set_hexpand(True)
        self.btnCancelar.set_hexpand(True)

        self.btnAceptar.connect("clicked", self.executar_accion)
        self.btnCancelar.connect("clicked", self.cancelar_accion)

        caixaBotons.append(self.btnAceptar)
        caixaBotons.append(self.btnCancelar)
        layoutForm.append(caixaBotons)

        self.grupoForm.set_child(layoutForm)
        caixaV.append(self.grupoForm)

        self.set_child(caixaV)

        # Estado inicial bloqueado hasta elegir modo
        self.actualizar_estado_controles()

    def _on_modo_toggled(self, boton, modo):
        if self._actualizando_modos:
            return
        if boton.get_active():
            self.cambiar_modo(modo)

    def _limpiar_seleccion_tabla(self):
        self.selection_model.unselect_all()

    def cambiar_modo(self, modo):
        self.modo_actual = modo
        self.fila_seleccionada = None
        self._limpiar_seleccion_tabla()
        self.limpar_formulario()

        textos_modo = {
            "novo": "Modo: Novo Usuario",
            "modificar": "Modo: Modificar (selecciona unha fila na táboa)",
            "borrar": "Modo: Borrar (selecciona unha fila na táboa)",
        }
        self.lblModo.set_text(textos_modo[modo])
        self.actualizar_estado_controles()

        if modo == "novo":
            self.txtNome.grab_focus()

    def actualizar_estado_controles(self):
        if self.modo_actual is None:
            self.set_campos_habilitados(False)
            self.btnAceptar.set_sensitive(False)
            self.btnCancelar.set_sensitive(False)
            return

        if self.modo_actual == "novo":
            self.set_campos_habilitados(True)
            self.btnAceptar.set_sensitive(True)
            self.btnCancelar.set_sensitive(True)

        elif self.modo_actual == "modificar":
            ten_fila = self.fila_seleccionada is not None
            self.set_campos_habilitados(ten_fila)
            self.btnAceptar.set_sensitive(ten_fila)
            self.btnCancelar.set_sensitive(ten_fila)

        elif self.modo_actual == "borrar":
            ten_fila = self.fila_seleccionada is not None
            self.set_campos_habilitados(False)
            self.btnAceptar.set_sensitive(ten_fila)
            self.btnCancelar.set_sensitive(ten_fila)

    def set_campos_habilitados(self, estado):
        activo = bool(estado)
        self.txtNome.set_sensitive(activo)
        self.txtDni.set_sensitive(activo)
        self.cmbXenero.set_sensitive(activo)
        self.chkFalecido.set_sensitive(activo)

    def _on_seleccion_cambiada(self, selection_model, _pos, _n_items):
        pos = selection_model.get_selected()
        if pos == Gtk.INVALID_LIST_POSITION or pos == 0:
            return
        self.al_seleccionar_fila(pos)

    def al_seleccionar_fila(self, fila):
        if fila == 0:
            return

        if self.modo_actual in ("modificar", "borrar"):
            self.fila_seleccionada = fila
            self.cargar_datos_fila(fila)
            self.actualizar_estado_controles()

    def cargar_datos_fila(self, fila):
        datos_fila = self.modelo._datos[fila]
        self.txtNome.set_text(str(datos_fila[0]))
        self.txtDni.set_text(str(datos_fila[1]))
        xenero = str(datos_fila[2])
        self.cmbXenero.set_active(0 if xenero == "Muller" else (1 if xenero == "Home" else 0))
        self.chkFalecido.set_active(bool(datos_fila[3]))

    def _mostrar_aviso(self, titulo, mensaxe):
        dialog = Gtk.AlertDialog(message=titulo)
        dialog.set_detail(mensaxe)
        dialog.show(self)

    def executar_accion(self, _boton):
        if self.modo_actual == "novo":
            nome = self.txtNome.get_text().strip()
            dni = self.txtDni.get_text().strip()
            if not nome or not dni:
                self._mostrar_aviso("Aviso", "Cubre Nome e DNI.")
                return
            xenero = self.cmbXenero.get_active_text() or "Muller"
            self.modelo.engadir_fila(
                [nome, dni, xenero, self.chkFalecido.get_active()]
            )
            self.limpar_formulario()
            self.txtNome.grab_focus()

        elif self.modo_actual == "modificar" and self.fila_seleccionada is not None:
            nome = self.txtNome.get_text().strip()
            dni = self.txtDni.get_text().strip()
            if not nome or not dni:
                self._mostrar_aviso("Aviso", "Cubre Nome e DNI.")
                return
            xenero = self.cmbXenero.get_active_text() or "Muller"
            self.modelo.modificar_fila(
                self.fila_seleccionada,
                [nome, dni, xenero, self.chkFalecido.get_active()],
            )
            self.limpar_seleccion_e_formulario()

        elif self.modo_actual == "borrar" and self.fila_seleccionada is not None:
            self.modelo.eliminar_fila(self.fila_seleccionada)
            self.limpar_seleccion_e_formulario()

    def cancelar_accion(self, _boton):
        if self.modo_actual == "novo":
            self.limpar_formulario()
            self.txtNome.grab_focus()
        elif self.modo_actual in ("modificar", "borrar"):
            self.limpar_seleccion_e_formulario()

    def limpar_seleccion_e_formulario(self):
        self.fila_seleccionada = None
        self._limpiar_seleccion_tabla()
        self.limpar_formulario()
        self.actualizar_estado_controles()

    def limpar_formulario(self):
        self.txtNome.set_text("")
        self.txtDni.set_text("")
        self.cmbXenero.set_active(0)
        self.chkFalecido.set_active(False)


class AplicacionModos(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.modos.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = FiestraPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionModos()
    sys.exit(app.run(sys.argv))