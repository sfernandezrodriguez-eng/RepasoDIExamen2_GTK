import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Ejemplo ComboBox + Layouts (GTK 4)")

        # 1. LAYOUT PRINCIPAL (Vertical: arriba el ComboBox, abajo las pantallas)
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        layout_principal.set_margin_top(10)
        layout_principal.set_margin_bottom(10)
        layout_principal.set_margin_start(10)
        layout_principal.set_margin_end(10)

        # Crear el desplegable
        self.combo = Gtk.ComboBoxText()
        self.combo.append_text("Pantalla Checkboxes")
        self.combo.append_text("Pantalla Botones")
        self.combo.set_active(0)
        layout_principal.append(self.combo)

        # 2. PANTALLA 1 (Layout vertical con CheckButtons)
        pantalla1 = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        pantalla1.append(Gtk.CheckButton(label="Opción A"))
        pantalla1.append(Gtk.CheckButton(label="Opción B"))

        # 3. PANTALLA 2 (Layout horizontal con Buttons)
        pantalla2 = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        pantalla2.append(Gtk.Button(label="Botón 1"))
        pantalla2.append(Gtk.Button(label="Botón 2"))

        # 4. BARAJA DE PANTALLAS (Gtk.Stack)
        self.baraja = Gtk.Stack()
        self.baraja.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.baraja.add_named(pantalla1, "pantalla1")
        self.baraja.add_named(pantalla2, "pantalla2")
        self.baraja.set_visible_child_name("pantalla1")

        layout_principal.append(self.baraja)

        # 5. CONECTAR EL COMBOBOX CON LA BARAJA
        self.combo.connect("changed", self._on_combo_cambiado)

        self.set_child(layout_principal)

    def _on_combo_cambiado(self, combo):
        idx = combo.get_active()
        self.baraja.set_visible_child_name("pantalla1" if idx == 0 else "pantalla2")


class AplicacionComboLayouts(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.combolayouts.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionComboLayouts()
    sys.exit(app.run(sys.argv))