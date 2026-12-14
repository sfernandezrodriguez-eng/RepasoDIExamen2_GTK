import math
import sys
from datetime import datetime
import gi

gi.require_version("Gdk", "4.0")
gi.require_version("Gtk", "4.0")
from gi.repository import Gdk, Gio, GObject, Gtk


# 1. WIDGET CUSTOM: Dial circular con indicador central dinámico
class DialCaudal(Gtk.DrawingArea):
    __gsignals__ = {
        "value-changed": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self):
        super().__init__()
        self._valor = 0
        self._minimo = 0
        self._maximo = 100
        self.set_size_request(130, 130)
        self.set_draw_func(self._dibujar)

        drag = Gtk.GestureDrag()
        drag.connect("drag-begin", self._on_drag_begin)
        drag.connect("drag-update", self._on_drag_update)
        self.add_controller(drag)

        scroll = Gtk.EventControllerScroll.new(
            Gtk.EventControllerScrollFlags.VERTICAL
        )
        scroll.connect("scroll", self._on_scroll)
        self.add_controller(scroll)

    def get_value(self):
        return self._valor

    def set_value(self, valor):
        valor_acotado = max(self._minimo, min(self._maximo, int(round(valor))))
        if valor_acotado != self._valor:
            self._valor = valor_acotado
            self.queue_draw()
            self.emit("value-changed")
        else:
            self.queue_draw()

    def _valor_desde_punto(self, x, y, ancho, alto):
        cx = ancho / 2.0
        cy = alto / 2.0
        dx = x - cx
        dy = y - cy

        # Ángulo desde arriba en sentido horario: 0 -> -135°, 100 -> +135°
        angulo_deg = math.degrees(math.atan2(dx, -dy))
        if angulo_deg < -135.0:
            angulo_deg = -135.0
        elif angulo_deg > 135.0:
            angulo_deg = 135.0

        fraccion = (angulo_deg + 135.0) / 270.0
        return self._minimo + fraccion * (self._maximo - self._minimo)

    def _on_drag_begin(self, _gesture, start_x, start_y):
        if not self.get_sensitive():
            return
        ancho = self.get_width()
        alto = self.get_height()
        self.set_value(self._valor_desde_punto(start_x, start_y, ancho, alto))

    def _on_drag_update(self, gesture, offset_x, offset_y):
        if not self.get_sensitive():
            return
        ok, start_x, start_y = gesture.get_start_point()
        if not ok:
            return
        ancho = self.get_width()
        alto = self.get_height()
        self.set_value(
            self._valor_desde_punto(start_x + offset_x, start_y + offset_y, ancho, alto)
        )

    def _on_scroll(self, _controller, _dx, dy):
        if not self.get_sensitive():
            return False
        paso = -1 if dy > 0 else (1 if dy < 0 else 0)
        if paso != 0:
            self.set_value(self._valor + paso)
            return True
        return False

    def _dibujar(self, _area, cr, ancho, alto):
        cx = ancho / 2.0
        cy = alto / 2.0
        radio_ext = min(ancho, alto) / 2.0 - 8.0

        # Aro exterior
        cr.set_line_width(3.0)
        cr.set_source_rgba(0.45, 0.45, 0.45, 1.0 if self.get_sensitive() else 0.5)
        cr.arc(cx, cy, radio_ext, 0, 2.0 * math.pi)
        cr.stroke()

        # Marcas alrededor del dial
        num_marcas = 11
        for i in range(num_marcas):
            frac = i / (num_marcas - 1)
            angulo = math.radians(-225.0 + frac * 270.0)
            r_ini = radio_ext - 8.0
            r_fin = radio_ext - 2.0
            x1 = cx + r_ini * math.cos(angulo)
            y1 = cy + r_ini * math.sin(angulo)
            x2 = cx + r_fin * math.cos(angulo)
            y2 = cy + r_fin * math.sin(angulo)
            cr.set_line_width(1.5)
            cr.move_to(x1, y1)
            cr.line_to(x2, y2)
            cr.stroke()

        # Indicador de posición en el aro
        frac_val = (self._valor - self._minimo) / float(self._maximo - self._minimo)
        angulo_ind = math.radians(-225.0 + frac_val * 270.0)
        r_ind = radio_ext - 12.0
        ix = cx + r_ind * math.cos(angulo_ind)
        iy = cy + r_ind * math.sin(angulo_ind)
        cr.set_source_rgb(0.2, 0.2, 0.2)
        cr.arc(ix, iy, 4.0, 0, 2.0 * math.pi)
        cr.fill()

        # Color del círculo central según el caudal
        valor = self._valor
        if valor < 50:
            r, g, b = (0x28 / 255.0, 0xA7 / 255.0, 0x45 / 255.0)  # Verde
        elif valor <= 80:
            r, g, b = (0xFD / 255.0, 0x7E / 255.0, 0x14 / 255.0)  # Naranja
        else:
            r, g, b = (0xDC / 255.0, 0x35 / 255.0, 0x45 / 255.0)  # Rojo

        radio_centro = 26.0
        cr.set_source_rgba(r, g, b, 1.0 if self.get_sensitive() else 0.65)
        cr.arc(cx, cy, radio_centro, 0, 2.0 * math.pi)
        cr.fill_preserve()
        cr.set_line_width(2.0)
        cr.set_source_rgb(0.35, 0.35, 0.35)
        cr.stroke()

        # Texto blanco centrado con el valor numérico
        layout = self.create_pango_layout(str(valor))
        layout.set_markup(f"<b><span size='11500'>{valor}</span></b>")
        tw, th = layout.get_pixel_size()
        cr.set_source_rgb(1.0, 1.0, 1.0)
        cr.move_to(cx - tw / 2.0, cy - th / 2.0)
        cr.show_layout(layout)


# 2. MODELO DE TABLA COMPLETO
class FilaTurno(GObject.Object):
    """Fila de datos compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)


class ModeloTaboa(GObject.Object):
    """Adaptación de ModeloTaboa (PyQt6) a GTK 4 con filtrado y estadísticas."""

    __gsignals__ = {
        "datos-cambiados": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self, datos, cabeceiras):
        super().__init__()
        self._cabeceiras = list(cabeceiras)
        self._datos_orixinais = [list(f) for f in datos]
        self._datos = [list(f) for f in datos]
        self._filtro_actual = ""

        self.store = Gio.ListStore(item_type=FilaTurno)
        self._css_provider = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._css_provider,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )

        self._poblar_store_y_estilos()

    def _color_fila(self, rexistro):
        caudal = int(rexistro[3])
        emerxencia = bool(rexistro[4])
        if emerxencia:
            return "#FFCCCC"
        if caudal < 30:
            return "#CCE5FF"
        return None

    def _refrescar_estilos(self):
        reglas = []
        for idx, rexistro in enumerate(self._datos):
            color = self._color_fila(rexistro)
            emerxencia = bool(rexistro[4])
            if color or emerxencia:
                partes = []
                if color:
                    partes.append(f"background-color: {color};")
                if emerxencia:
                    partes.append("font-weight: bold;")
                reglas.append(f".fila_reactor_{idx} {{ {' '.join(partes)} }}")
        self._css_provider.load_from_string("\n".join(reglas))

    def _aplicar_clase_fila(self, widget, fila_idx):
        for css_class in list(widget.get_css_classes()):
            if css_class.startswith("fila_reactor_"):
                widget.remove_css_class(css_class)
        if 0 <= fila_idx < len(self._datos):
            rexistro = self._datos[fila_idx]
            if self._color_fila(rexistro) or bool(rexistro[4]):
                widget.add_css_class(f"fila_reactor_{fila_idx}")

    def _poblar_store_y_estilos(self):
        self.store.remove_all()
        for rexistro in self._datos:
            self.store.append(FilaTurno(rexistro))
        self._refrescar_estilos()

    def rowCount(self):
        return len(self._datos)

    def columnCount(self):
        return len(self._cabeceiras)

    def headerData(self, section):
        return self._cabeceiras[section]

    def crear_columna(self, col_idx):
        titulo = self._cabeceiras[col_idx]
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=4)
            box.set_hexpand(True)

            check = Gtk.CheckButton()
            check.set_halign(Gtk.Align.CENTER)

            label = Gtk.Label()
            label.set_hexpand(True)
            if col_idx == 3:
                label.set_xalign(1.0)
                label.set_halign(Gtk.Align.FILL)
            else:
                label.set_xalign(0.5)
                label.set_halign(Gtk.Align.CENTER)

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

            self._aplicar_clase_fila(box, pos)

            if pos < 0 or pos >= len(self._datos):
                return

            rexistro = self._datos[pos]
            valor = rexistro[col_idx]

            if col_idx == 4:
                label.set_visible(False)
                check.set_visible(True)
                check.set_active(bool(valor))

                def on_toggled(btn):
                    idx_actual = list_item.get_position()
                    if 0 <= idx_actual < len(self._datos):
                        nuevo_estado = bool(btn.get_active())
                        self._datos[idx_actual][4] = nuevo_estado
                        item = self.store.get_item(idx_actual)
                        if item is not None:
                            item.valores[4] = nuevo_estado
                        self._refrescar_estilos()
                        self._aplicar_clase_fila(box, idx_actual)
                        self.emit("datos-cambiados")

                check._handler_id = check.connect("toggled", on_toggled)
            else:
                check.set_visible(False)
                label.set_visible(True)
                label.set_text(str(valor))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        col = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        col.set_expand(True)
        return col

    def engadir_fila(self, nova_fila):
        self._datos_orixinais.append(list(nova_fila))
        self.aplicar_filtro(self._filtro_actual)

    def eliminar_fila(self, fila_visible):
        if 0 <= fila_visible < len(self._datos):
            rexistro = self._datos[fila_visible]
            if rexistro in self._datos_orixinais:
                self._datos_orixinais.remove(rexistro)
            self.aplicar_filtro(self._filtro_actual)

    def aplicar_filtro(self, texto):
        self._filtro_actual = (texto or "").strip().lower()
        if not self._filtro_actual:
            self._datos = [list(f) for f in self._datos_orixinais]
        else:
            self._datos = [
                list(f)
                for f in self._datos_orixinais
                if self._filtro_actual in str(f[0]).lower()
                or self._filtro_actual in str(f[1]).lower()
            ]
        self._poblar_store_y_estilos()
        self.emit("datos-cambiados")

    def obter_estatisticas(self):
        total = len(self._datos_orixinais)
        if total == 0:
            return 0, 0.0, 0
        media = sum(int(f[3]) for f in self._datos_orixinais) / total
        alertas = sum(1 for f in self._datos_orixinais if bool(f[4]))
        return total, media, alertas


# 3. VENTANA PRINCIPAL
class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Panel de Control de Reactor Térmico (GTK 4)")
        self.set_default_size(880, 500)

        cabeceiras = ["Turno", "Sector", "Hora Inicio", "Caudal (%)", "Emergencia"]
        datos = [
            ["TUR001", "Núcleo", "14:30", 85, True],
            ["TUR002", "Sur", "10:00", 25, False],
            ["TUR003", "Norte", "08:00", 40, False],
        ]

        self.modelo = ModeloTaboa(datos, cabeceiras)

        # Layout raíz vertical (arriba los 2 paneles, abajo la barra de totales)
        layoutPrincipal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layoutPrincipal.set_margin_top(12)
        layoutPrincipal.set_margin_bottom(12)
        layoutPrincipal.set_margin_start(12)
        layoutPrincipal.set_margin_end(12)

        caixaSuperior = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        caixaSuperior.set_vexpand(True)

        # --- PANEL IZQUIERDO: Panel de Control ---
        grupoForm = Gtk.Frame(label="Panel de Control")
        grupoForm.set_hexpand(True)

        layoutForm = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layoutForm.set_margin_top(10)
        layoutForm.set_margin_bottom(10)
        layoutForm.set_margin_start(10)
        layoutForm.set_margin_end(10)

        formulario = Gtk.Grid(column_spacing=10, row_spacing=8)

        self.txtTurno = Gtk.Entry()
        self.txtTurno.set_hexpand(True)

        self.cmbSector = Gtk.ComboBoxText()
        for sector in ("Norte", "Sur", "Núcleo"):
            self.cmbSector.append_text(sector)
        self.cmbSector.set_active(0)
        self.cmbSector.set_hexpand(True)

        self.txtHora = Gtk.Entry()
        self.txtHora.set_placeholder_text("HH:MM (ej. 14:30)")
        self.txtHora.set_hexpand(True)

        self.dialCaudal = DialCaudal()
        self.progressCaudal = Gtk.ProgressBar()
        self.progressCaudal.set_show_text(True)
        self.progressCaudal.set_hexpand(True)

        self.chkEmerxencia = Gtk.CheckButton(label="Modo Emergencia")

        filas_form = [
            ("Identificador de turno:", self.txtTurno),
            ("Sector:", self.cmbSector),
            ("Hora Inicio:", self.txtHora),
            ("Caudal (%):", self.dialCaudal),
            ("Carga Térmica:", self.progressCaudal),
            ("", self.chkEmerxencia),
        ]
        for fila_idx, (etiqueta, widget) in enumerate(filas_form):
            formulario.attach(Gtk.Label(label=etiqueta, xalign=0), 0, fila_idx, 1, 1)
            formulario.attach(widget, 1, fila_idx, 1, 1)

        layoutForm.append(formulario)

        self.btnAceptar = Gtk.Button(label="Añadir Turno")
        layoutForm.append(self.btnAceptar)
        grupoForm.set_child(layoutForm)
        caixaSuperior.append(grupoForm)

        # --- PANEL DERECHO: Registro de Turnos (Buscador + Tabla) ---
        grupoTaboa = Gtk.Frame(label="Registro de Turnos")
        grupoTaboa.set_hexpand(True)
        grupoTaboa.set_vexpand(True)

        layoutTaboa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        layoutTaboa.set_margin_top(10)
        layoutTaboa.set_margin_bottom(10)
        layoutTaboa.set_margin_start(10)
        layoutTaboa.set_margin_end(10)
        layoutTaboa.set_vexpand(True)

        self.txtBuscar = Gtk.Entry()
        self.txtBuscar.set_placeholder_text("Buscar por turno o sector...")
        layoutTaboa.append(self.txtBuscar)

        self.selection_model = Gtk.SingleSelection(model=self.modelo.store)
        self.selection_model.set_autoselect(False)

        self.tvwTaboa = Gtk.ColumnView(model=self.selection_model)
        self.tvwTaboa.set_vexpand(True)

        for col_idx in range(self.modelo.columnCount()):
            self.tvwTaboa.append_column(self.modelo.crear_columna(col_idx))

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)
        layoutTaboa.append(scroller)

        grupoTaboa.set_child(layoutTaboa)
        caixaSuperior.append(grupoTaboa)

        layoutPrincipal.append(caixaSuperior)

        # --- BARRA INFERIOR DE RESUMEN ---
        self.lblResumo = Gtk.Label(xalign=0)
        self.lblResumo.add_css_class("resumo-reactor")
        layoutPrincipal.append(self.lblResumo)

        self._resumo_css = Gtk.CssProvider()
        display = Gdk.Display.get_default()
        if display is not None:
            Gtk.StyleContext.add_provider_for_display(
                display,
                self._resumo_css,
                Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION,
            )
            self._resumo_css.load_from_string(
                ".resumo-reactor { font-weight: bold; padding: 4px; }"
            )

        self.set_child(layoutPrincipal)

        # Tecla Supr / Delete sobre la tabla para borrar la fila seleccionada
        key_ctrl = Gtk.EventControllerKey()
        key_ctrl.connect("key-pressed", self._on_key_pressed)
        self.tvwTaboa.add_controller(key_ctrl)

        # --- CONEXIÓN DE SEÑALES ---
        self.dialCaudal.connect("value-changed", self.sincronizar_caudal)
        self.chkEmerxencia.connect("toggled", self.alternar_emerxencia)
        self.btnAceptar.connect("clicked", self.gardar_datos)
        self.txtBuscar.connect("changed", self._on_buscar_cambiado)
        self.modelo.connect("datos-cambiados", self.actualizar_resumo)

        # Estado inicial
        self.sincronizar_caudal(self.dialCaudal)
        self.actualizar_resumo()

    def _on_buscar_cambiado(self, entry):
        self.modelo.aplicar_filtro(entry.get_text())

    def _on_key_pressed(self, _controller, keyval, _keycode, _state):
        if keyval in (Gdk.KEY_Delete, Gdk.KEY_KP_Delete):
            pos = self.selection_model.get_selected()
            if pos != Gtk.INVALID_LIST_POSITION:
                self.modelo.eliminar_fila(pos)
                return True
        return False

    def sincronizar_caudal(self, _dial):
        valor = self.dialCaudal.get_value()
        self.progressCaudal.set_fraction(valor / 100.0)
        self.progressCaudal.set_text(f"{valor}%")
        # Invertir barra si supera 80
        self.progressCaudal.set_inverted(valor > 80)

    def alternar_emerxencia(self, check):
        activo = bool(check.get_active())
        if activo:
            self.dialCaudal.set_value(100)
            self.dialCaudal.set_sensitive(False)
            self.cmbSector.set_active(2)  # "Núcleo"
            self.cmbSector.set_sensitive(False)
            self.btnAceptar.set_label("REGISTRAR EMERGENCIA")
        else:
            self.dialCaudal.set_sensitive(True)
            self.cmbSector.set_sensitive(True)
            self.btnAceptar.set_label("Añadir Turno")

    def _mostrar_aviso(self, titulo, mensaxe):
        dialog = Gtk.AlertDialog(message=titulo)
        dialog.set_detail(mensaxe)
        dialog.show(self)

    def _hora_valida_hhmm(self, texto):
        if len(texto) != 5 or texto[2] != ":":
            return False
        try:
            datetime.strptime(texto, "%H:%M")
            return True
        except ValueError:
            return False

    def gardar_datos(self, _boton):
        turno = self.txtTurno.get_text().strip()
        hora_txt = self.txtHora.get_text().strip()

        if not turno:
            self._mostrar_aviso("Aviso", "El identificador de turno es obligatorio.")
            return

        if not self._hora_valida_hhmm(hora_txt):
            self._mostrar_aviso(
                "Hora inválida",
                "Introduce una hora válida en formato HH:MM (00:00 a 23:59).",
            )
            return

        sector = self.cmbSector.get_active_text() or "Norte"
        nova_fila = [
            turno,
            sector,
            hora_txt,
            self.dialCaudal.get_value(),
            self.chkEmerxencia.get_active(),
        ]
        self.modelo.engadir_fila(nova_fila)
        self.limpar_formulario()

    def limpar_formulario(self):
        self.txtTurno.set_text("")
        self.txtHora.set_text("")
        self.chkEmerxencia.set_active(False)
        self.dialCaudal.set_value(0)
        self.cmbSector.set_active(0)
        self.txtTurno.grab_focus()

    def actualizar_resumo(self, _modelo=None):
        total, media, alertas = self.modelo.obter_estatisticas()
        self.lblResumo.set_text(
            f"Total Turnos: {total} | Caudal Medio: {media:.1f}% | Alertas Activas: {alertas}"
        )


class AplicacionReactor(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.reactor.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = FiestraPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionReactor()
    sys.exit(app.run(sys.argv))