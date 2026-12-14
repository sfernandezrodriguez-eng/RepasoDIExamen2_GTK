import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Ejemplo Intermedio (GTK 4)")
        self.set_default_size(460, 340)

        # 1. LAYOUT PRINCIPAL (Combo arriba, baraja abajo)
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layout_principal.set_margin_top(10)
        layout_principal.set_margin_bottom(10)
        layout_principal.set_margin_start(10)
        layout_principal.set_margin_end(10)

        self.combo = Gtk.ComboBoxText()
        self.combo.append_text("Configuración")
        self.combo.append_text("Consola")
        self.combo.set_active(0)
        layout_principal.append(self.combo)

        # ==========================================
        # PANTALLA 1: FORMULARIO (Gtk.Grid)
        # ==========================================
        grid_form = Gtk.Grid(column_spacing=10, row_spacing=10)

        grid_form.attach(Gtk.Label(label="Activar zona:", xalign=0), 0, 0, 1, 1)
        self.chk_activar = Gtk.CheckButton()
        grid_form.attach(self.chk_activar, 1, 0, 1, 1)

        grid_form.attach(Gtk.Label(label="Hora (hh:mm):", xalign=0), 0, 1, 1, 1)
        self.txt_hora = Gtk.Entry()
        self.txt_hora.set_hexpand(True)
        grid_form.attach(self.txt_hora, 1, 1, 1, 1)

        self.lbl_duracion = Gtk.Label(label="Duración: 0", xalign=0)
        grid_form.attach(self.lbl_duracion, 0, 2, 1, 1)

        ajuste_duracion = Gtk.Adjustment(
            value=0,
            lower=0,
            upper=100,
            step_increment=1,
            page_increment=10,
            page_size=0,
        )
        self.dial = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=ajuste_duracion)
        self.dial.set_digits(0)
        self.dial.set_hexpand(True)
        grid_form.attach(self.dial, 1, 2, 1, 1)

        self.btn_aceptar = Gtk.Button(label="Aceptar")
        grid_form.attach(self.btn_aceptar, 1, 3, 1, 1)

        # ==========================================
        # PANTALLA 2: CONSOLA (Gtk.TextView)
        # ==========================================
        pantalla_consola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        pantalla_consola.set_vexpand(True)

        self.consola = Gtk.TextView()
        self.consola.set_editable(False)
        self.consola.set_monospace(True)
        self._buffer_consola = self.consola.get_buffer()

        scroller_consola = Gtk.ScrolledWindow()
        scroller_consola.set_vexpand(True)
        scroller_consola.set_child(self.consola)
        pantalla_consola.append(scroller_consola)

        # ==========================================
        # BARAJA Y CONEXIONES
        # ==========================================
        self.baraja = Gtk.Stack()
        self.baraja.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.baraja.set_vexpand(True)
        self.baraja.add_named(grid_form, "configuracion")
        self.baraja.add_named(pantalla_consola, "consola")
        self.baraja.set_visible_child_name("configuracion")

        layout_principal.append(self.baraja)

        self.combo.connect("changed", self._on_combo_cambiado)
        self.chk_activar.connect("toggled", self.bloquear_controles)
        self.dial.connect("value-changed", self.actualizar_dial)
        self.btn_aceptar.connect("clicked", self.enviar_a_consola)

        # Arrancar con los controles bloqueados (porque el check empieza desmarcado)
        self.bloquear_controles(self.chk_activar)

        self.set_child(layout_principal)

    # --- FUNCIONES DE LÓGICA ---

    def _on_combo_cambiado(self, combo):
        idx = combo.get_active()
        self.baraja.set_visible_child_name("configuracion" if idx == 0 else "consola")

    def bloquear_controles(self, check):
        activo = bool(check.get_active())
        self.txt_hora.set_sensitive(activo)
        self.dial.set_sensitive(activo)
        self.btn_aceptar.set_sensitive(activo)

    def actualizar_dial(self, escala):
        valor = int(round(escala.get_value()))
        self.lbl_duracion.set_text(f"Duración: {valor}")

    def enviar_a_consola(self, _boton):
        hora = self.txt_hora.get_text()
        duracion = int(round(self.dial.get_value()))
        linea = f"Hora: {hora} | Duración: {duracion} min\n"
        end_iter = self._buffer_consola.get_end_iter()
        self._buffer_consola.insert(end_iter, linea)


class AplicacionIntermedia(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.intermedio.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionIntermedia()
    sys.exit(app.run(sys.argv))