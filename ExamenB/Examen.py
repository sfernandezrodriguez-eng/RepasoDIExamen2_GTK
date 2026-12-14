import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("ExamenB (GTK 4)")
        self.set_default_size(680, 440)
        self.set_size_request(100, 100)

        # Organizador principal de toda la ventana (de arriba a abajo)
        maia = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        maia.set_margin_top(12)
        maia.set_margin_bottom(12)
        maia.set_margin_start(12)
        maia.set_margin_end(12)

        # =========================================================================
        # PANTALLA 0: CONFIGURACIÓN (Formulario principal)
        # =========================================================================
        pantalla_conf = Gtk.Grid(column_spacing=12, row_spacing=10)

        # --- Fila 0 ---
        self.activada = Gtk.Label(label="Activada", xalign=0)
        pantalla_conf.attach(self.activada, 0, 0, 1, 1)

        self.checkbox = Gtk.CheckButton()
        pantalla_conf.attach(self.checkbox, 1, 0, 1, 1)

        # --- Fila 1 ---
        self.hora_rego = Gtk.Label(label="Hora de comenzo do rego", xalign=0)
        pantalla_conf.attach(self.hora_rego, 0, 1, 1, 1)

        self.text = Gtk.Entry()
        self.text.set_hexpand(True)
        pantalla_conf.attach(self.text, 1, 1, 1, 1)

        # --- Bloque derecho: Días en una mini-tabla de 2 columnas + Aceptar ---
        vertical = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)

        dias = Gtk.Label(label="Dias", xalign=0)
        vertical.append(dias)

        verticalGrid = Gtk.Grid(column_spacing=10, row_spacing=4)

        self.checkboxL = Gtk.CheckButton(label="Lunes")
        self.checkboxM = Gtk.CheckButton(label="Martes")
        self.checkboxX = Gtk.CheckButton(label="Miercoles")
        self.checkboxJ = Gtk.CheckButton(label="Jueves")
        self.checkboxV = Gtk.CheckButton(label="Viernes")
        self.checkboxS = Gtk.CheckButton(label="Sabado")
        self.checkboxD = Gtk.CheckButton(label="Domingo")

        verticalGrid.attach(self.checkboxL, 0, 0, 1, 1)
        verticalGrid.attach(self.checkboxM, 1, 0, 1, 1)
        verticalGrid.attach(self.checkboxX, 0, 1, 1, 1)
        verticalGrid.attach(self.checkboxJ, 1, 1, 1, 1)
        verticalGrid.attach(self.checkboxV, 0, 2, 1, 1)
        verticalGrid.attach(self.checkboxS, 1, 2, 1, 1)
        verticalGrid.attach(self.checkboxD, 0, 3, 1, 1)

        vertical.append(verticalGrid)

        self.aceptar = Gtk.Button(label="Aceptar")
        vertical.append(self.aceptar)

        pantalla_conf.attach(vertical, 3, 2, 1, 3)

        # --- Fila 2 (Izquierda): Barra deslizante (Gtk.Scale horizontal) ---
        self.duracion_rego = Gtk.Label(label="Duracion Rego 0", xalign=0)
        pantalla_conf.attach(self.duracion_rego, 0, 2, 1, 1)

        adj = Gtk.Adjustment(value=0, lower=0, upper=600, step_increment=1, page_increment=10, page_size=0)
        self.slide = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=adj)
        self.slide.set_digits(0)
        self.slide.set_hexpand(True)
        pantalla_conf.attach(self.slide, 1, 2, 1, 1)

        # --- Fila 3 y 4: Opciones y Desplegable ---
        self.opcions = Gtk.Label(label="Opcions", xalign=0)
        pantalla_conf.attach(self.opcions, 0, 3, 1, 1)

        horizontal = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        self.antixiada = Gtk.CheckButton(label="Antixiada")
        self.chuvia = Gtk.CheckButton(label="Chuvia")

        self.dropMenu = Gtk.ComboBoxText()
        self.dropMenu.append_text("Semanal")
        self.dropMenu.append_text("Diario")
        self.dropMenu.set_active(0)

        horizontal.append(self.dropMenu)
        horizontal.append(self.antixiada)
        horizontal.append(self.chuvia)

        pantalla_conf.attach(horizontal, 0, 4, 3, 1)

        # =========================================================================
        # PANTALLA 1: ZOA 2
        # =========================================================================
        pantalla_zoa = Gtk.Grid(column_spacing=10, row_spacing=10)
        etiqueta = Gtk.Label(label="Etiqueta", xalign=0)
        pantalla_zoa.attach(etiqueta, 0, 0, 1, 1)

        # =========================================================================
        # PANTALLA 2: CONSOLA
        # =========================================================================
        pantalla_consola = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        pantalla_consola.set_vexpand(True)

        self.texto = Gtk.TextView()
        self.texto.set_editable(True)
        self.texto.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.texto.set_vexpand(True)
        self.buffer_consola = self.texto.get_buffer()

        scroller = Gtk.ScrolledWindow()
        scroller.set_vexpand(True)
        scroller.set_child(self.texto)
        pantalla_consola.append(scroller)

        # =========================================================================
        # BARAJA DE PANTALLAS (Gtk.Stack) Y BOTONES INFERIORES
        # =========================================================================
        self.tarxetas = Gtk.Stack()
        self.tarxetas.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.tarxetas.add_named(pantalla_conf, "conf")
        self.tarxetas.add_named(pantalla_zoa, "zoa")
        self.tarxetas.add_named(pantalla_consola, "consola")
        self.tarxetas.set_vexpand(True)
        self.tarxetas.set_visible_child_name("conf")

        botones = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.conf1 = Gtk.Button(label="Configuracion 1")
        self.conf2 = Gtk.Button(label="Configuracion 2")
        self.console = Gtk.Button(label="Consola")

        for btn in (self.conf1, self.conf2, self.console):
            btn.set_hexpand(True)
            botones.append(btn)

        maia.append(self.tarxetas)
        maia.append(botones)
        self.set_child(maia)

        # =========================================================================
        # CONEXIÓN DE EVENTOS
        # =========================================================================
        self.conf1.connect("clicked", self.mostrarConf1)
        self.conf2.connect("clicked", self.mostrarConf2)
        self.console.connect("clicked", self.mostrarConsola)

        self.checkbox.connect("toggled", self.printActivada)
        self.slide.connect("value-changed", self.textoRego)
        self.dropMenu.connect("changed", self._on_dropmenu_changed)

        # Estado inicial según dropMenu en índice 0 ("Semanal")
        self.bloquear(self.dropMenu.get_active())

    def _append_consola(self, texto_a_anadir):
        inicio, fin = self.buffer_consola.get_bounds()
        contenido_actual = self.buffer_consola.get_text(inicio, fin, True)
        self.buffer_consola.set_text(contenido_actual + texto_a_anadir)

    def printActivada(self, _check_btn):
        self._append_consola("Zoa activada\n")

    def textoRego(self, scale):
        estado = int(round(scale.get_value()))
        self.duracion_rego.set_text("Duracion Rego " + str(estado))

    def _on_dropmenu_changed(self, combo):
        self.bloquear(combo.get_active())

    def bloquear(self, index):
        habilitado = index != 0
        for chk in (
            self.checkboxL,
            self.checkboxM,
            self.checkboxX,
            self.checkboxJ,
            self.checkboxV,
            self.checkboxS,
            self.checkboxD,
        ):
            chk.set_sensitive(habilitado)

    def mostrarConf1(self, _boton):
        self.tarxetas.set_visible_child_name("conf")

    def mostrarConf2(self, _boton):
        self.tarxetas.set_visible_child_name("zoa")

    def mostrarConsola(self, _boton):
        self.tarxetas.set_visible_child_name("consola")


class AplicacionExamenB(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.examenb.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionExamenB()
    sys.exit(app.run(sys.argv))