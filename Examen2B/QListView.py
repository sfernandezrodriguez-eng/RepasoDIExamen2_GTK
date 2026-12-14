import sys
import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gio, GObject, Gtk


class FilaAlbara(GObject.Object):
    """Fila de datos compatible con Gio.ListStore y Gtk.ColumnView."""

    def __init__(self, valores):
        super().__init__()
        self.valores = list(valores)


class ModeloTabla(GObject.Object):
    """Modelo de tabla para GTK 4 basado en Gio.ListStore."""

    def __init__(self, cabeceras, datos):
        super().__init__()
        self.cabeceras = list(cabeceras)
        self.datos = [list(fila) for fila in datos]
        self.store = Gio.ListStore(item_type=FilaAlbara)
        self.sincronizar()

    def sincronizar(self):
        self.store.remove_all()
        for fila in self.datos:
            self.store.append(FilaAlbara(fila))

    def engadir_fila(self, nova_fila):
        fila_copia = list(nova_fila)
        self.datos.append(fila_copia)
        self.store.append(FilaAlbara(fila_copia))


class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app)

        self.set_title("Fiesta Principal (GTK 4)")
        self.set_size_request(800, 200)
        self.set_default_size(880, 520)

        gridPrincipal = Gtk.Grid(column_spacing=8, row_spacing=8)
        gridPrincipal.set_margin_top(10)
        gridPrincipal.set_margin_bottom(10)
        gridPrincipal.set_margin_start(10)
        gridPrincipal.set_margin_end(10)

        self.codigoProduto = Gtk.ComboBoxText()
        self.codigoProduto.set_hexpand(True)

        self.artigo = Gtk.Entry()
        self.artigo.set_hexpand(True)

        self.prezoUnitario = Gtk.Entry()
        self.prezoUnitario.set_hexpand(True)

        self.cantidade = Gtk.Entry()
        self.cantidade.set_hexpand(True)

        self.ive = Gtk.Entry()
        self.ive.set_hexpand(True)

        self.prezoTotal = Gtk.Entry()
        self.prezoTotal.set_hexpand(True)

        # attach(widget, col, row, width, height)
        gridPrincipal.attach(Gtk.Label(label="Albará", xalign=0), 0, 0, 1, 1)

        gridPrincipal.attach(Gtk.Label(label="Codigo Produto", xalign=0), 0, 1, 1, 1)
        gridPrincipal.attach(self.codigoProduto, 1, 1, 3, 1)

        gridPrincipal.attach(Gtk.Label(label="Artigo", xalign=0), 4, 1, 1, 1)
        gridPrincipal.attach(self.artigo, 5, 1, 3, 1)

        gridPrincipal.attach(Gtk.Label(label="Prezo Unitario", xalign=0), 0, 2, 1, 1)
        gridPrincipal.attach(self.prezoUnitario, 1, 2, 3, 1)

        gridPrincipal.attach(Gtk.Label(label="Cantidade", xalign=0), 4, 2, 1, 1)
        gridPrincipal.attach(self.cantidade, 5, 2, 3, 1)

        gridPrincipal.attach(Gtk.Label(label="Ive", xalign=0), 0, 3, 1, 1)
        gridPrincipal.attach(self.ive, 1, 3, 7, 1)

        gridPrincipal.attach(Gtk.Label(label="Prezo Total", xalign=0), 0, 4, 1, 1)
        gridPrincipal.attach(self.prezoTotal, 1, 4, 7, 1)

        self.cabeceras = [
            "Cod producto",
            "Articulo",
            "Cantidade",
            "Prezo Unitario",
            "Ive",
            "Prezo Total",
        ]

        self.datos = [
            ["1", "Vespa 150", "1", "10000.0", "2100.0", "12100.0"],
            ["2", "Seat 600", "2", "20000.0", "4200.0", "24200.0"],
            ["3", "Citroën 2 CV", "2", "15000.0", "3150.0", "18150.0"],
        ]

        self.modelo = ModeloTabla(self.cabeceras, self.datos)

        selection = Gtk.SingleSelection(model=self.modelo.store)
        self.tvwTaboa = Gtk.ColumnView(model=selection)
        self.tvwTaboa.set_hexpand(True)
        self.tvwTaboa.set_vexpand(True)

        for col_idx, titulo in enumerate(self.cabeceras):
            self.tvwTaboa.append_column(self._crear_columna(col_idx, titulo))

        scroller = Gtk.ScrolledWindow()
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        scroller.set_child(self.tvwTaboa)

        gridPrincipal.attach(scroller, 0, 5, 7, 6)

        self.btnEngadir = Gtk.Button(label="Engadir")
        self.btnEditar = Gtk.Button(label="Editar")
        self.btnBorrar = Gtk.Button(label="Borrar")

        gridPrincipal.attach(self.btnEngadir, 7, 5, 1, 1)
        gridPrincipal.attach(self.btnEditar, 7, 6, 1, 1)
        gridPrincipal.attach(self.btnBorrar, 7, 7, 1, 1)

        self.btnCancelar = Gtk.Button(label="Cancelar")
        self.btnAceptar = Gtk.Button(label="Aceptar")
        self.btnAceptar.connect("clicked", self.insertarDatos)

        gridPrincipal.attach(self.btnCancelar, 6, 11, 1, 1)
        gridPrincipal.attach(self.btnAceptar, 7, 11, 1, 1)

        self.btnCancelar.set_sensitive(False)

        self.set_child(gridPrincipal)

        for dato in self.datos:
            self.codigoProduto.append_text(str(dato[0]))

        self.codigoProduto.connect("changed", self.mostrarDatos)

        # Seleccionar el primer elemento y cargar sus datos iniciales
        self.codigoProduto.set_active(0)
        self.mostrarDatos(self.codigoProduto)

    def _crear_columna(self, col_idx, titulo):
        factory = Gtk.SignalListItemFactory()

        def setup(_factory, list_item):
            label = Gtk.Label(xalign=0.5)
            label.set_hexpand(True)
            list_item.set_child(label)

        def bind(_factory, list_item):
            pos = list_item.get_position()
            label = list_item.get_child()
            if 0 <= pos < len(self.modelo.datos):
                fila = self.modelo.datos[pos]
                valor = fila[col_idx] if col_idx < len(fila) else ""
                label.set_text(str(valor))

        factory.connect("setup", setup)
        factory.connect("bind", bind)

        col = Gtk.ColumnViewColumn(title=titulo, factory=factory)
        col.set_expand(True)
        return col

    def insertarDatos(self, _boton=None):
        codigo = self.datos[-1][0]
        codigoProducto = int(codigo) + 1
        codigoTexto = str(codigoProducto)

        artigo = self.artigo.get_text()
        precioUnitario = self.prezoUnitario.get_text()
        cantidade = self.cantidade.get_text()
        ive = self.ive.get_text()
        prezoTotal = self.prezoTotal.get_text()

        if artigo == "":
            self.artigo.set_text("ARTIGO NO VACÍO")
        elif precioUnitario == "":
            self.prezoUnitario.set_text("PREZO NO VACÍO")
        elif cantidade == "":
            self.cantidade.set_text("CANTIDADE NO VACÍA")
        elif ive == "":
            self.ive.set_text("IVE NO VACíA")
        elif prezoTotal == "":
            self.prezoTotal.set_text("PREXO NO VACÍO")
        else:
            nova_fila = [codigoTexto, artigo, cantidade, precioUnitario, ive, prezoTotal]
            self.datos.append(nova_fila)
            self.modelo.engadir_fila(nova_fila)
            self.codigoProduto.append_text(codigoTexto)

            self.artigo.set_text("")
            self.prezoUnitario.set_text("")
            self.cantidade.set_text("")
            self.ive.set_text("")
            self.prezoTotal.set_text("")

    def mostrarDatos(self, _combo=None):
        idx = self.codigoProduto.get_active()
        if idx is not None and 0 <= idx < len(self.datos):
            self.artigo.set_text(str(self.datos[idx][1]))
            self.cantidade.set_text(str(self.datos[idx][2]))
            self.prezoUnitario.set_text(str(self.datos[idx][3]))
            self.ive.set_text(str(self.datos[idx][4]))
            self.prezoTotal.set_text(str(self.datos[idx][5]))


class AplicacionAlbara(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="es.examen.albara.gtk4")

    def do_activate(self):
        win = self.props.active_window
        if not win:
            win = FiestraPrincipal(self)
        win.present()


if __name__ == "__main__":
    aplicacion = AplicacionAlbara()
    sys.exit(aplicacion.run(sys.argv))