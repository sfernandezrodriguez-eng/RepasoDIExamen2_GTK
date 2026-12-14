import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("Mi App (GTK 4)")

        # Cuadrícula Gtk.Grid
        layout_principal = Gtk.Grid(column_spacing=8, row_spacing=8)
        layout_principal.set_margin_top(10)
        layout_principal.set_margin_bottom(10)
        layout_principal.set_margin_start(10)
        layout_principal.set_margin_end(10)

        self.mi_checkbox = Gtk.CheckButton(label="Aceptar condiciones")
        self.mi_checkbox2 = Gtk.CheckButton(label="Aceptar condiciones otra vez")
        self.mi_checkbox3 = Gtk.CheckButton(label="Debajo del primero")

        # attach(widget, columna, fila, ancho_cols, alto_filas)
        layout_principal.attach(self.mi_checkbox, 0, 0, 1, 1)   # Fila 0, Col 0
        layout_principal.attach(self.mi_checkbox2, 1, 0, 1, 1)  # Fila 0, Col 1 (a la derecha del 1)
        layout_principal.attach(self.mi_checkbox3, 0, 1, 1, 1)  # Fila 1, Col 0 (debajo del 1)

        self.set_child(layout_principal)


class AplicacionGrid(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.grid.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionGrid()
    sys.exit(app.run(sys.argv))