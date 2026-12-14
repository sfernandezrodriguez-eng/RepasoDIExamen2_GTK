import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Mi App (GTK 4)")

        # Contenedor principal horizontal
        layout_principal = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)

        # Columna vertical izquierda
        columna_izquierda = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        # Crear los Gtk.CheckButton
        self.mi_checkbox = Gtk.CheckButton(label="Aceptar condiciones")
        self.mi_checkbox2 = Gtk.CheckButton(label="Aceptar condiciones otra vez")
        self.mi_checkbox3 = Gtk.CheckButton(label="Aceptar condiciones otra vez")

        columna_izquierda.append(self.mi_checkbox)
        columna_izquierda.append(self.mi_checkbox3)

        # Añadir la columna izquierda y el checkbox derecho al contenedor principal
        layout_principal.append(columna_izquierda)
        layout_principal.append(self.mi_checkbox2)

        self.set_child(layout_principal)


class AplicacionAnidada(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.anidada.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionAnidada()
    sys.exit(app.run(sys.argv))