import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk


class VentanaPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)
        self.set_title("ExamenA (GTK 4)")
        self.set_default_size(640, 420)
        self.set_size_request(100, 100)

        # Organizador principal vertical
        maia = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        maia.set_margin_top(12)
        maia.set_margin_bottom(12)
        maia.set_margin_start(12)
        maia.set_margin_end(12)

        # DESPLEGABLE SUPERIOR (3 pantallas)
        self.selec = Gtk.ComboBoxText()
        for opcion in ["Configuración zoa 1", "Zoa 2", "Consola"]:
            self.selec.append_text(opcion)
        self.selec.set_active(0)
        maia.append(self.selec)

        # =========================================================================
        # PANTALLA 0: CONFIGURACIÓN (Formulario principal)
        # =========================================================================
        pantalla_conf = Gtk.Grid(column_spacing=10, row_spacing=10)

        # --- Fila 0 ---
        self.activada = Gtk.Label(label="Activada", xalign=0)
        pantalla_conf.attach(self.activada, 0, 0, 1, 1)

        self.checkbox = Gtk.CheckButton()
        pantalla_conf.attach(self.checkbox, 1, 0, 1, 1)

        self.opcions = Gtk.Label(label="Opcions", xalign=0)
        pantalla_conf.attach(self.opcions, 2, 0, 1, 1)

        # --- Fila 1 ---
        self.hora_rego = Gtk.Label(label="Hora de comenzo do rego", xalign=0)
        pantalla_conf.attach(self.hora_rego, 0, 1, 1, 1)

        self.text = Gtk.Entry()
        self.text.set_hexpand(True)
        pantalla_conf.attach(self.text, 1, 1, 1, 1)

        vertical = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.diario = Gtk.CheckButton(label="Diario")
        self.semanal = Gtk.CheckButton(label="Semanal")
        self.semanal.set_group(self.diario)
        self.antixiada = Gtk.CheckButton(label="Antixiada")
        self.chuvia = Gtk.CheckButton(label="Chuvia")

        for w in (self.diario, self.semanal, self.antixiada, self.chuvia):
            vertical.append(w)

        pantalla_conf.attach(vertical, 2, 1, 3, 1)

        # --- Fila 2 ---
        self.duracion_rego = Gtk.Label(label="Duracion rego", xalign=0)
        pantalla_conf.attach(self.duracion_rego, 0, 2, 1, 1)

        adj = Gtk.Adjustment(value=0, lower=0, upper=400, step_increment=1, page_increment=10, page_size=0)
        self.dial = Gtk.Scale(orientation=Gtk.Orientation.HORIZONTAL, adjustment=adj)
        self.dial.set_digits(0)
        self.dial.set_hexpand(True)
        pantalla_conf.attach(self.dial, 1, 2, 1, 1)

        # --- Fila 3 ---
        self.dias = Gtk.Label(label="Dias", xalign=0)
        pantalla_conf.attach(self.dias, 0, 3, 1, 1)

        # --- Fila 4: Los 7 días de la semana en horizontal ---
        horizontal = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.checkboxL = Gtk.CheckButton(label="Lunes")
        self.checkboxM = Gtk.CheckButton(label="Martes")
        self.checkboxX = Gtk.CheckButton(label="Miercoles")
        self.checkboxJ = Gtk.CheckButton(label="Jueves")
        self.checkboxV = Gtk.CheckButton(label="Viernes")
        self.checkboxS = Gtk.CheckButton(label="Sabado")
        self.checkboxD = Gtk.CheckButton(label="Domingo")

        for dia_chk in (
            self.checkboxL,
            self.checkboxM,
            self.checkboxX,
            self.checkboxJ,
            self.checkboxV,
            self.checkboxS,
            self.checkboxD,
        ):
            horizontal.append(dia_chk)

        pantalla_conf.attach(horizontal, 0, 4, 3, 1)

        # --- Fila 5: Botón Aceptar ---
        self.aceptar = Gtk.Button(label="Aceptar")
        pantalla_conf.attach(self.aceptar, 2, 5, 1, 1)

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
        # BARAJA DE PANTALLAS (Gtk.Stack) Y CONEXIONES
        # =========================================================================
        self.tarxetas = Gtk.Stack()
        self.tarxetas.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.tarxetas.add_named(pantalla_conf, "conf")
        self.tarxetas.add_named(pantalla_zoa, "zoa")
        self.tarxetas.add_named(pantalla_consola, "consola")
        self.tarxetas.set_vexpand(True)

        maia.append(self.tarxetas)
        self.set_child(maia)

        # Conexiones de eventos
        self.checkbox.connect("toggled", self._on_checkbox_toggled)
        self.dial.connect("value-changed", self.textoRego)
        self.text.connect("activate", self.comporbarHora)
        self.aceptar.connect("clicked", self.activarAceptar)
        self.selec.connect("changed", self.cambiarFormulario)

        # Estado inicial desactivado y pantalla 0 visible
        self.activarZoa(False)
        self.cambiarFormulario(self.selec)

    def _append_consola(self, texto_a_anadir):
        inicio, fin = self.buffer_consola.get_bounds()
        contenido_actual = self.buffer_consola.get_text(inicio, fin, True)
        self.buffer_consola.set_text(contenido_actual + texto_a_anadir)

    def cambiarFormulario(self, combo):
        indice = combo.get_active()
        nombres = {0: "conf", 1: "zoa", 2: "consola"}
        if indice in nombres:
            self.tarxetas.set_visible_child_name(nombres[indice])

    def _on_checkbox_toggled(self, check_btn):
        self.activarZoa(check_btn.get_active())

    def activarZoa(self, activo):
        estado = bool(activo)
        controles = [
            self.hora_rego,
            self.text,
            self.diario,
            self.semanal,
            self.antixiada,
            self.chuvia,
            self.dial,
            self.checkboxL,
            self.checkboxM,
            self.checkboxX,
            self.checkboxJ,
            self.checkboxV,
            self.checkboxS,
            self.checkboxD,
            self.aceptar,
        ]
        for w in controles:
            w.set_sensitive(estado)

    def textoRego(self, scale):
        valor = int(round(scale.get_value()))
        self.duracion_rego.set_text("Duracion Rego " + str(valor))

    def comporbarHora(self, _entry):
        hora = self.text.get_text()
        if len(hora) != 5 or hora[2] != ":":
            self._append_consola(hora + "\nError, formato invalido\n")
            return

        try:
            horas = int(hora[0] + hora[1])
            minutos = int(hora[3] + hora[4])
            if horas > 23 or minutos > 59:
                self._append_consola(hora + "\nError, formato invalido\n")
            else:
                self._append_consola(hora + "\nCorrecto\n")
        except ValueError:
            self._append_consola(hora + "\nError, formato invalido\n")

    def activarAceptar(self, _boton):
        num_zona = "Zona 1"
        hora_comezo = self.text.get_text()
        duracion = self.duracion_rego.get_label()

        dias = ""
        if self.checkboxL.get_active():
            dias += "L "
        if self.checkboxM.get_active():
            dias += "M "
        if self.checkboxX.get_active():
            dias += "X "
        if self.checkboxJ.get_active():
            dias += "J "
        if self.checkboxV.get_active():
            dias += "V "
        if self.checkboxS.get_active():
            dias += "S "
        if self.checkboxD.get_active():
            dias += "D "

        opcions = ""
        if self.diario.get_active():
            opcions += "Diario "
        if self.semanal.get_active():
            opcions += "Semana "
        if self.antixiada.get_active():
            opcions += "Antixiada "
        if self.chuvia.get_active():
            opcions += "Chuvia "

        resumen = (
            num_zona
            + "\n"
            + hora_comezo
            + "\n"
            + duracion
            + "\n"
            + dias
            + "\n"
            + opcions
        )
        self._append_consola(resumen)


class AplicacionExamenA(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.examena.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = VentanaPrincipal(self)
        win.present()


if __name__ == "__main__":
    app = AplicacionExamenA()
    sys.exit(app.run(sys.argv))