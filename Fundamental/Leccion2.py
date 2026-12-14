import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Mi App (GTK 4)")

        # Usamos Gtk.Box horizontal para colocarlos en fila
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)

        # Crear los Gtk.CheckButton
        self.mi_checkbox = Gtk.CheckButton(label="Aceptar condiciones")
        self.mi_checkbox2 = Gtk.CheckButton(label="Aceptar condiciones otra vez")

        # Añadirlos al contenedor
        layout_principal.append(self.mi_checkbox)
        layout_principal.append(self.mi_checkbox2)

        self.set_child(layout_principal)


class AplicacionHorizontal(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.horizontal.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionHorizontal()
    sys.exit(app.run(sys.argv))