import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Mi App (GTK 4)")

        # --- AQUÍ VAN TUS LAYOUTS Y WIDGETS ---
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        # 2. Crear los Gtk.CheckButton
        self.mi_checkbox = Gtk.CheckButton(label="Aceptar condiciones")
        self.mi_checkbox2 = Gtk.CheckButton(label="Aceptar condiciones otra vez")

        # 3. Añadirlos al layout
        layout_principal.append(self.mi_checkbox)
        layout_principal.append(self.mi_checkbox2)

        self.set_child(layout_principal)


class AplicacionCheckBox(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.checkbox.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionCheckBox()
    sys.exit(app.run(sys.argv))