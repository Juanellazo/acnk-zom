# -*- coding: utf-8 -*-
"""
ACNK Diagram GUI — Diagrama A/CNK vs A/NK (proporciones molares) con
interfaz gráfica.

Basado en: Diagrama ACNK.py (JMHC_, abr 2025).
Diseño UI: misma plantilla que spider_gui.py / tas_gui.py (repo arachnotron).

Estructura:
- Barra de menú gris: Archivo | Edicion | Opciones | Ayuda
- Panel izquierdo "Base de Datos": tabla EDITABLE
- Panel derecho "Visualización de datos": canvas matplotlib
- Opciones: líneas divisorias y etiquetas de campos

Uso:
  conda activate docto_env
  python acnk_gui.py
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("QtAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QFont
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QSplitter, QLabel, QToolBar, QTableWidget, QTableWidgetItem,
    QHeaderView, QFileDialog, QMessageBox, QAbstractItemView, QSizePolicy,
    QInputDialog, QDialog, QComboBox, QDoubleSpinBox, QSpinBox, QFormLayout,
    QGroupBox, QDialogButtonBox, QMenu,
)

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
APP_NAME = "ACNK Zom"

# Directorio de la aplicación: carpeta del .exe (congelado) o del script (fuente)
if getattr(sys, "frozen", False):  # PyInstaller
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

NOMBRE_DATOS = "muestras_mayores.xlsx"


def datos_iniciales():
    """Datos de ejemplo: data/ junto al programa, la carpeta padre (scripts/)
    o embebidos dentro del .exe."""
    rutas = [
        APP_DIR / "data" / NOMBRE_DATOS,
        APP_DIR.parent / NOMBRE_DATOS,  # .../scripts/muestras_mayores.xlsx
    ]
    meipass = getattr(sys, "_MEIPASS", None)  # carpeta temporal de PyInstaller
    if meipass:
        rutas += [
            Path(meipass) / "data" / NOMBRE_DATOS,
            Path(meipass).parent / NOMBRE_DATOS,
        ]
    return next((r for r in rutas if r.exists()), None)


GRUPO_COL = "Grupo"


def _grupos(data_base):
    """(serie de grupos, grupos en orden de primera aparición)."""
    if GRUPO_COL in data_base.columns:
        grupo_ser = data_base[GRUPO_COL].astype(str)
    else:
        grupo_ser = pd.Series(data_base.index.astype(str),
                              index=data_base.index)
    return grupo_ser, list(dict.fromkeys(grupo_ser))

OXIDOS = ['SiO2', 'Al2O3', 'Fe2O3T', 'CaO', 'MgO', 'Na2O', 'K2O',
          'TiO2', 'MnO', 'P2O5']
COLUMNAS_REQUERIDAS = OXIDOS + ['LOI']

OPCIONES_MENU = [
    ("divisorias", "Líneas divisorias (A/CNK=1, A/NK=1, diagonal)"),
    ("campos", "Etiquetas de campos"),
]

# Pesos atómicos (g/mol) para las proporciones molares
PESOS_ATOMICOS = {
    'sio2': 60.08, 'al2o3': 101.96, 'fe2o3t': 159.69, 'cao': 56.08,
    'mgo': 40.3, 'na2o': 61.97, 'k2o': 94.2, 'tio2': 79.87,
    'mno': 70.94, 'p2o5': 283.89,
}

# Etiquetas de los campos del diagrama (x, y, texto)
LIMITES_ANK = [
    (0.7, 3.1, "Metaluminoso"),
    (0.6, 0.85, "Peralcalino"),
    (1.3, 3.1, "Peraluminoso"),
]

COLGRES = [
    'salmon', 'teal', 'purple', 'black', 'orange', 'deepskyblue',
    'limegreen', 'magenta', 'brown', 'gray'
]
MARCADORES = ['X', 'P', 'D', 'p', 's', '^', 'v', '<', '>', 'h']

ESTILO_DEF = {
    'line_style': '-',
    'line_color': 'auto',
    'line_width': 1.4,
    'marker': 'auto',
    'marker_color': 'auto',
    'marker_size': 6,
}


# ---------------------------------------------------------------------------
# Lectura de archivos (xlsx, xls, csv, txt/tsv, json)
# ---------------------------------------------------------------------------
def leer_archivo(path):
    path = Path(path)
    ext = path.suffix.lower()

    if ext in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    elif ext in (".csv",):
        df = pd.read_csv(path)
    elif ext in (".txt", ".tsv", ".dat", ".tab"):
        contenido = path.read_text(encoding="utf-8", errors="replace")
        sep = "\t" if "\t" in contenido else ("," if "," in contenido else r"\s+")
        df = pd.read_csv(path, sep=sep, engine="python")
    elif ext in (".json",):
        df = pd.read_json(path)
    else:
        raise ValueError(f"Extensión no soportada: {ext}")

    df.columns = [str(c).strip() for c in df.columns]
    lower = {c.lower(): c for c in df.columns}

    grupo_col = lower.get(GRUPO_COL.lower())

    muestra_col = None
    for nombre in ("muestra", "sample", "id", "nombre", "rock"):
        if nombre in lower and lower[nombre] != grupo_col:
            muestra_col = lower[nombre]
            break

    if grupo_col is None:
        first = df.columns[0]
        df = df.rename(columns={first: GRUPO_COL})
        grupo_col = GRUPO_COL
        if muestra_col == first:
            muestra_col = None

    if muestra_col is not None:
        df = df.set_index(muestra_col)
        df.index.name = muestra_col
    else:
        df = df.set_index(grupo_col)
        df.index.name = GRUPO_COL

    return df


# ---------------------------------------------------------------------------
# Lógica del diagrama
# ---------------------------------------------------------------------------
def plot_acnk(ax, data_base, lineas=None, estilo=None):
    ax.clear()
    estilo = {**ESTILO_DEF, **(estilo or {})}
    lineas = lineas or {clave: True for clave, _ in OPCIONES_MENU}

    if data_base is None or data_base.empty:
        ax.text(0.5, 0.5, "Sin datos para graficar",
                ha="center", va="center", transform=ax.transAxes)
        return

    lower = {str(c).lower(): c for c in data_base.columns}
    req = [c.lower() for c in COLUMNAS_REQUERIDAS]
    faltan = [c for c in req if c not in lower]
    if faltan:
        ax.text(0.5, 0.5,
                "Sin columnas requeridas para el ACNK\n(SiO2, Al2O3, "
                "Fe2O3T, CaO, MgO, Na2O, K2O, TiO2, MnO, P2O5, LOI)",
                ha="center", va="center", transform=ax.transAxes)
        return

    # -- Normalización a base anhidra ----------------------------------------
    dfx = data_base[[lower[c] for c in req]].apply(
        pd.to_numeric, errors="coerce")
    dfx.columns = req
    suma = dfx.sum(axis=1, skipna=True)
    factor = 100.0 / (suma - dfx["loi"]).replace(0, np.nan)
    n = dfx.mul(factor, axis=0)

    # -- Proporciones molares y coordenadas A/CNK - A/NK ----------------------
    mol = {k: n[k] / PESOS_ATOMICOS[k] for k in PESOS_ATOMICOS}
    A = mol["al2o3"]
    cnk = mol["cao"] + mol["na2o"] + mol["k2o"]
    nk = mol["na2o"] + mol["k2o"]
    x_acnk = (A / cnk).replace([np.inf, -np.inf], np.nan)
    y_an = (A / nk).replace([np.inf, -np.inf], np.nan)

    # -- Grupos ----------------------------------------------------------------
    grupo_ser, grupos = _grupos(data_base)
    for idx, grupo in enumerate(grupos):
        mask = (grupo_ser == grupo).to_numpy() & x_acnk.notna().to_numpy() \
            & y_an.notna().to_numpy()
        color = (estilo['marker_color'] if estilo['marker_color'] != 'auto'
                 else COLGRES[idx % len(COLGRES)])
        marcador = (estilo['marker'] if estilo['marker'] != 'auto'
                    else MARCADORES[idx % len(MARCADORES)])
        if marcador == 'none':
            marcador = None
        ax.scatter(x_acnk[mask], y_an[mask],
                   marker=marcador, color=color, facecolors=color,
                   edgecolors=color, s=estilo['marker_size'],
                   linewidths=1.0, label=grupo, zorder=3)

    # -- Líneas divisorias ------------------------------------------------------
    color_ref = (estilo['line_color'] if estilo['line_color'] != 'auto'
                 else 'black')
    ls_ref = estilo['line_style']
    lw_ref = estilo['line_width']
    if lineas.get("divisorias", True):
        ax.axhline(1, color=color_ref, linestyle=ls_ref, linewidth=lw_ref,
                   label='_nolegend_', zorder=2)
        ax.axvline(1, color=color_ref, linestyle=ls_ref, linewidth=lw_ref,
                   label='_nolegend_', zorder=2)
        p = np.linspace(0, 10, 100)
        ax.plot(p, p, color=color_ref, linestyle=ls_ref, linewidth=lw_ref,
                label='_nolegend_', zorder=2)

    # -- Etiquetas de campos (sin caja, lección del TAS) ------------------------
    if lineas.get("campos", True):
        for x, y, texto in LIMITES_ANK:
            ax.text(x, y, texto, fontsize=12, ha='center', va='center')

    handles, labels = ax.get_legend_handles_labels()
    if handles:
        ax.legend(handles, labels, loc="best", title="Grupos",
                  title_fontsize=12)

    ax.set_xlim(0.5, 1.5)
    ax.set_ylim(0.5, 4)
    ax.set_xlabel("A/CNK", fontsize=12)
    ax.set_ylabel("A/NK", fontsize=12)
    ax.grid(True, linewidth=0.5)


# ---------------------------------------------------------------------------
# Subventana de estilo (líneas y marcadores)
# ---------------------------------------------------------------------------
class EstiloDialog(QDialog):
    ESTILOS_LINEA = [
        ("Sólida", "-"), ("Discontinua", "--"),
        ("Punteada", ":"), ("Trait punto", "-.")
    ]
    ESTILOS_MARCADOR = [
        ("Automático (por grupo)", "auto"), ("Ninguno", "none"),
        ("Equis (X)", "X"), ("Triángulo inv. (P)", "P"),
        ("Rombo (D)", "D"), ("Rombo min. (p)", "p"),
        ("Cuadrado (s)", "s"), ("Círculo (o)", "o"),
        ("Triángulo (^)", "^"), ("Triángulo inv. (v)", "v"),
        ("Cruz (+)", "+"), ("Asterisco (*)", "*"),
        ("Hexágono (h)", "h"), ("Pentágono (Y)", "Y"),
        ("Estrella (8)", "8")
    ]
    COLORES = [
        ("Automático (por grupo)", "auto"), ("Negro", "black"),
        ("Salmón", "salmon"), ("Verde azulado", "teal"),
        ("Morado", "purple"), ("Naranja", "orange"),
        ("Azul cielo", "deepskyblue"), ("Verde limón", "limegreen"),
        ("Magenta", "magenta"), ("Café", "brown"), ("Gris", "gray"),
        ("Rojo", "red"), ("Azul", "blue"), ("Verde", "green"),
        ("Dorado", "gold")
    ]

    def __init__(self, parent, estilo=None):
        super().__init__(parent)
        estilo = {**ESTILO_DEF, **(estilo or {})}
        self.setWindowTitle("Estilo de líneas y marcadores")
        self.setMinimumWidth(400)
        lay = QVBoxLayout(self)

        gb_lineas = QGroupBox("Líneas (divisorias y diagonal)")
        f1 = QFormLayout(gb_lineas)
        self.cb_line_style = QComboBox()
        for nombre, _ in self.ESTILOS_LINEA:
            self.cb_line_style.addItem(nombre)
        self.cb_line_color = QComboBox()
        for nombre, _ in self.COLORES:
            self.cb_line_color.addItem(nombre)
        self.sp_width = QDoubleSpinBox()
        self.sp_width.setRange(0.1, 8.0)
        self.sp_width.setSingleStep(0.1)
        self.sp_width.setDecimals(1)
        self.sp_width.setValue(estilo['line_width'])
        f1.addRow("Estilo:", self.cb_line_style)
        f1.addRow("Color:", self.cb_line_color)
        f1.addRow("Grosor:", self.sp_width)
        lay.addWidget(gb_lineas)

        gb_marc = QGroupBox("Marcadores (puntos de datos)")
        f2 = QFormLayout(gb_marc)
        self.cb_marker = QComboBox()
        for nombre, _ in self.ESTILOS_MARCADOR:
            self.cb_marker.addItem(nombre)
        self.cb_marker_color = QComboBox()
        for nombre, _ in self.COLORES:
            self.cb_marker_color.addItem(nombre)
        self.sp_msize = QSpinBox()
        self.sp_msize.setRange(2, 24)
        self.sp_msize.setValue(estilo['marker_size'])
        f2.addRow("Estilo:", self.cb_marker)
        f2.addRow("Color:", self.cb_marker_color)
        f2.addRow("Tamaño:", self.sp_msize)
        lay.addWidget(gb_marc)

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        btns.button(QDialogButtonBox.Ok).setText("Aplicar")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)

        self.cb_line_style.setCurrentIndex(
            self._indice(self.ESTILOS_LINEA, estilo['line_style'])
        )
        self.cb_line_color.setCurrentIndex(
            self._indice(self.COLORES, estilo['line_color'])
        )
        self.cb_marker.setCurrentIndex(
            self._indice(self.ESTILOS_MARCADOR, estilo['marker'])
        )
        self.cb_marker_color.setCurrentIndex(
            self._indice(self.COLORES, estilo['marker_color'])
        )

    @staticmethod
    def _indice(lista, valor):
        for i, (_, v) in enumerate(lista):
            if v == valor:
                return i
        return 0

    def valores(self):
        return {
            'line_style': self.ESTILOS_LINEA[self.cb_line_style.currentIndex()][1],
            'line_color': self.COLORES[self.cb_line_color.currentIndex()][1],
            'line_width': self.sp_width.value(),
            'marker': self.ESTILOS_MARCADOR[self.cb_marker.currentIndex()][1],
            'marker_color': self.COLORES[self.cb_marker_color.currentIndex()][1],
            'marker_size': self.sp_msize.value(),
        }


# ---------------------------------------------------------------------------
# Ventana principal
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    MAX_UNDO = 50

    def __init__(self):
        super().__init__()
        self.setWindowTitle(APP_NAME)
        self.resize(1200, 680)
        self.data_base = None
        self.archivo_path = None
        self.lineas = {clave: True for clave, _ in OPCIONES_MENU}
        self.estilo = dict(ESTILO_DEF)
        self._cargando = False
        self._undo_stack = []
        self._redo_stack = []
        self._pre_agrupar = None
        self._build_menu()
        self._build_toolbar()
        self._build_central()
        self._apply_styles()

        inicial = datos_iniciales()
        if inicial is not None:
            self.cargar_archivo(inicial)
        else:
            self.nueva_base()

    def _build_menu(self):
        mb = self.menuBar()

        m_archivo = mb.addMenu("Archivo")
        act_nuevo = QAction("Nueva base de datos (vacía)", self)
        act_nuevo.setShortcut("Ctrl+N")
        act_nuevo.triggered.connect(self.nueva_base)

        act_abrir = QAction("Abrir datos...", self)
        act_abrir.setShortcut("Ctrl+O")
        act_abrir.triggered.connect(self.abrir_archivo)

        act_guardar = QAction("Guardar tabla como...", self)
        act_guardar.setShortcut("Ctrl+S")
        act_guardar.triggered.connect(self.guardar_tabla)

        act_recalcular = QAction("Recalcular diagrama", self)
        act_recalcular.setShortcut("Ctrl+R")
        act_recalcular.triggered.connect(self.recalcular)

        act_salir = QAction("Salir", self)
        act_salir.setShortcut("Ctrl+Q")
        act_salir.triggered.connect(self.close)

        m_archivo.addActions([act_nuevo, act_abrir, act_guardar])
        m_archivo.addSeparator()
        m_archivo.addAction(act_recalcular)
        m_archivo.addSeparator()
        m_archivo.addAction(act_salir)

        m_edicion = mb.addMenu("Edicion")
        act_deshacer = QAction("Deshacer", self)
        act_deshacer.setShortcut("Ctrl+Z")
        act_deshacer.triggered.connect(self.deshacer)

        act_rehacer = QAction("Rehacer", self)
        act_rehacer.setShortcut("Ctrl+Y")
        act_rehacer.triggered.connect(self.rehacer)

        m_edicion.addActions([act_deshacer, act_rehacer])
        m_edicion.addSeparator()

        act_agrupar = QAction("Agrupar datos", self)
        act_agrupar.triggered.connect(self.agrupar_datos)

        act_desagrupar = QAction("Desagrupar", self)
        act_desagrupar.triggered.connect(self.desagrupar)

        m_edicion.addActions([act_agrupar, act_desagrupar])
        m_edicion.addSeparator()

        act_fila = QAction("Agregar fila", self)
        act_fila.triggered.connect(self.agregar_fila)

        act_col = QAction("Agregar columna", self)
        act_col.triggered.connect(self.agregar_columna)

        act_del_fila = QAction("Eliminar fila(s)", self)
        act_del_fila.triggered.connect(self.eliminar_filas)

        act_del_col = QAction("Eliminar columna(s)", self)
        act_del_col.triggered.connect(self.eliminar_columnas)

        m_edicion.addActions([act_fila, act_col, act_del_fila, act_del_col])
        m_edicion.addSeparator()

        act_estilo = QAction("Estilo...", self)
        act_estilo.setShortcut("Ctrl+E")
        act_estilo.triggered.connect(self.abrir_estilo)
        m_edicion.addAction(act_estilo)

        m_opciones = mb.addMenu("Opciones")
        self._act_lineas = {}
        for clave, etiqueta_menu in OPCIONES_MENU:
            act = QAction(etiqueta_menu, self)
            act.setCheckable(True)
            act.setChecked(self.lineas[clave])
            act.triggered.connect(
                lambda checked, c=clave: self._cambiar_linea(c, checked)
            )
            m_opciones.addAction(act)

        m_opciones.addSeparator()
        act_export = QAction("Exportar figura (PNG)...", self)
        act_export.triggered.connect(self.export_png)
        m_opciones.addAction(act_export)

        m_ayuda = mb.addMenu("Ayuda")
        act_acerca = QAction("Acerca de...", self)
        act_acerca.triggered.connect(self.acerca_de)
        m_ayuda.addAction(act_acerca)

    def _build_toolbar(self):
        tb = QToolBar("Herramientas")
        tb.setMovable(False)
        self.addToolBar(tb)
        self.lbl_archivo = QLabel("  sin archivo  ")
        tb.addWidget(self.lbl_archivo)

    def _build_central(self):
        splitter = QSplitter(Qt.Horizontal)

        left = QWidget()
        lv = QVBoxLayout(left)
        lv.setContentsMargins(6, 6, 6, 6)
        lbl_db = QLabel("Base de Datos")
        lbl_db.setAlignment(Qt.AlignCenter)
        lbl_db.setObjectName("PanelTitle")
        lv.addWidget(lbl_db)

        self.tabla = QTableWidget()
        self.tabla.setEditTriggers(
            QAbstractItemView.DoubleClicked |
            QAbstractItemView.EditKeyPressed |
            QAbstractItemView.SelectedClicked
        )
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectItems)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.itemChanged.connect(self._on_celda_editada)
        # Edición con un solo clic: el editor se abre al pulsar la celda
        # (F2 y doble clic siguen funcionando).
        self.tabla.itemClicked.connect(lambda item: self.tabla.editItem(item))
        # Menú contextual: agregar/eliminar fila o columna bajo el cursor
        self.tabla.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tabla.customContextMenuRequested.connect(self._menu_contexto_tabla)
        lv.addWidget(self.tabla)
        splitter.addWidget(left)

        right = QWidget()
        right.setObjectName("VizPanel")
        rv = QVBoxLayout(right)
        rv.setContentsMargins(6, 6, 6, 6)
        lbl_viz = QLabel("Visualización de datos")
        lbl_viz.setAlignment(Qt.AlignCenter)
        lbl_viz.setObjectName("PanelTitle")
        rv.addWidget(lbl_viz)

        # Figure() directo, NO plt.subplots(): pyplot registra la figura en su
        # Gcf y el manager Qt crea un canvas huérfano titulado "Figure 1"
        # que Spyder muestra como ventana extra.
        self.fig = Figure(figsize=(8, 6), constrained_layout=True)
        self.ax = self.fig.add_subplot(111)
        self.fig.patch.set_facecolor("#ffffff")
        self.canvas = FigureCanvas(self.fig)
        self.canvas.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        rv.addWidget(self.canvas, stretch=1)
        splitter.addWidget(right)

        splitter.setSizes([460, 740])
        self.setCentralWidget(splitter)

    def _apply_styles(self):
        self.setStyleSheet("""
            QMainWindow { background: #1e1e24; color: #e2e8f0; }
            QMenuBar { background: #16161a; color: #e2e8f0; }
            QMenuBar::item:selected { background: #2d2d39; }
            QMenu { background: #25252d; color: #e2e8f0; border: 1px solid #383846; }
            QMenu::item:selected { background: #3b82f6; color: #ffffff; }
            QToolBar { background: #25252d; border-bottom: 1px solid #32323e; padding: 3px; }
            QLabel { color: #e2e8f0; }
            QLabel#PanelTitle { font-weight: bold; font-size: 13px; padding: 4px; color: #f8fafc; }
            QWidget#VizPanel { background: #16161a; border: 1px solid #2d2d39; }
            QTableWidget {
                background: #25252d;
                color: #e2e8f0;
                gridline-color: #32323e;
                border: 1px solid #32323e;
            }
            QHeaderView::section {
                background: #1b1b20;
                color: #94a3b8;
                padding: 4px;
                border: 1px solid #32323e;
            }
        """)

    # -- Carga y guardado ----------------------------------------------------
    def abrir_archivo(self):
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getOpenFileName(
            self, "Abrir datos", start,
            "Datos (*.xlsx *.xls *.csv *.txt *.tsv *.json);;Todos (*)"
        )
        if path:
            self.cargar_archivo(Path(path))

    def _nuevo_documento(self):
        self._undo_stack.clear()
        self._redo_stack.clear()
        self._pre_agrupar = None

    def cargar_archivo(self, path):
        path = Path(path)
        try:
            df = leer_archivo(path)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo leer el archivo:\n{e}")
            return
        self.data_base = df
        self.archivo_path = path
        self.lbl_archivo.setText(f"  {path.name}  ")
        self._nuevo_documento()
        self._llenar_tabla()
        self.recalcular()

    def nueva_base(self):
        idx = pd.Index(["Grupo I"], name=GRUPO_COL)
        df = pd.DataFrame(index=idx, columns=OXIDOS + ["LOI"])
        df.iloc[0] = ""
        self.data_base = df
        self.archivo_path = None
        self.lbl_archivo.setText("  (nueva, sin guardar)  ")
        self._nuevo_documento()
        self._llenar_tabla()
        self.recalcular()

    def guardar_tabla(self):
        df = self._tabla_a_dataframe()
        if df is None:
            return
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getSaveFileName(
            self, "Guardar base de datos", start,
            "Excel (*.xlsx);;CSV (*.csv);;JSON (*.json);;Texto (*.txt)"
        )
        if not path:
            return
        path = Path(path)
        ext = path.suffix.lower()
        try:
            if ext == ".xlsx":
                df.to_excel(path)
            elif ext == ".csv":
                df.to_csv(path, index=True)
            elif ext == ".json":
                df.reset_index().to_json(
                    path, orient="records", indent=2, force_ascii=False
                )
            else:
                df.to_csv(path, sep="\t", index=True)
            self.archivo_path = path
            self.lbl_archivo.setText(f"  {path.name}  ")
            QMessageBox.information(self, "Guardar", f"Base de datos guardada en:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"No se pudo guardar:\n{e}")

    # -- Tabla <-> DataFrame -------------------------------------------------
    @staticmethod
    def _texto_celda(val):
        if val is None:
            return ""
        if isinstance(val, (int, float, np.floating)) and not isinstance(val, bool):
            if pd.isna(val):
                return ""
            return f"{val:g}"
        s = str(val)
        if s.strip().lower() in ("nan", "nat", "none"):
            return ""
        return s

    def _columnas_tabla(self):
        df = self.data_base
        idx_name = df.index.name
        tiene_muestra = idx_name != GRUPO_COL
        if tiene_muestra:
            data_cols = [c for c in df.columns if str(c) != GRUPO_COL]
            return tiene_muestra, data_cols
        return False, list(df.columns)

    def _llenar_tabla(self):
        if self.data_base is None:
            return
        df = self.data_base
        self._cargando = True
        try:
            self.tabla.clearContents()
            tiene_muestra, data_cols = self._columnas_tabla()
            idx_name = df.index.name
            headers = (
                [GRUPO_COL]
                + ([str(idx_name)] if tiene_muestra else [])
                + [str(c) for c in data_cols]
            )
            self.tabla.setColumnCount(len(headers))
            self.tabla.setHorizontalHeaderLabels(headers)
            self.tabla.setRowCount(len(df))

            fuente_negrita = QFont()
            fuente_negrita.setBold(True)

            for r in range(len(df)):
                fila_vals = df.iloc[r]
                if tiene_muestra:
                    grupo_val = (
                        fila_vals[GRUPO_COL]
                        if GRUPO_COL in df.columns
                        else df.index[r]
                    )
                    valores = [grupo_val, df.index[r]] + [fila_vals[c] for c in data_cols]
                else:
                    valores = [df.index[r]] + [fila_vals[c] for c in data_cols]

                for ci, val in enumerate(valores):
                    it = QTableWidgetItem(self._texto_celda(val))
                    if ci == 0:
                        it.setFont(fuente_negrita)
                    else:
                        it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                    self.tabla.setItem(r, ci, it)

            self.tabla.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeToContents
            )
        finally:
            self._cargando = False

    def _tabla_a_dataframe(self):
        if self.tabla.rowCount() == 0:
            return None
        headers = [
            self.tabla.horizontalHeaderItem(c).text()
            for c in range(self.tabla.columnCount())
        ]
        filas, grupo_vals = [], []
        for r in range(self.tabla.rowCount()):
            fila = []
            for c in range(self.tabla.columnCount()):
                it = self.tabla.item(r, c)
                fila.append(it.text().strip() if it is not None else "")
            filas.append(fila)
            grupo_vals.append(fila[0])

        tiene_muestra = len(headers) > 1 and headers[1].lower() in (
            "muestra", "sample", "id", "nombre", "rock"
        )
        if tiene_muestra:
            muestra_vals = [f[1] for f in filas]
            cols = headers[2:]
            data_rows = [f[2:] for f in filas]
            df = pd.DataFrame(data_rows, columns=cols, index=muestra_vals)
            df.index.name = headers[1]
            if GRUPO_COL not in df.columns:
                df.insert(0, GRUPO_COL, grupo_vals)
        else:
            cols = headers[1:]
            data_rows = [f[1:] for f in filas]
            df = pd.DataFrame(data_rows, columns=cols, index=grupo_vals)
            df.index.name = GRUPO_COL

        for col in df.columns:
            num = pd.to_numeric(df[col], errors="coerce")
            if num.notna().sum() > 0:
                df[col] = num
        return df

    def _on_celda_editada(self, item):
        if self._cargando:
            return
        self._push_undo()
        df = self._tabla_a_dataframe()
        if df is not None:
            self.data_base = df
            self.recalcular()

    # -- Deshacer / Rehacer ------------------------------------------------
    def _push_undo(self):
        if self.data_base is None:
            return
        self._undo_stack.append(self.data_base.copy(deep=True))
        if len(self._undo_stack) > self.MAX_UNDO:
            self._undo_stack.pop(0)
        self._redo_stack.clear()

    def _restore(self, df):
        self.data_base = df
        self._llenar_tabla()
        self.recalcular()

    def deshacer(self):
        if not self._undo_stack:
            return
        self._redo_stack.append(self.data_base.copy(deep=True))
        self._restore(self._undo_stack.pop())

    def rehacer(self):
        if not self._redo_stack:
            return
        self._undo_stack.append(self.data_base.copy(deep=True))
        self._restore(self._redo_stack.pop())

    # -- Agrupar / Desagrupar ----------------------------------------------
    def agrupar_datos(self):
        if self.data_base is None:
            return
        df = self.data_base
        if GRUPO_COL in df.columns:
            grupo = df[GRUPO_COL].astype(str)
        else:
            grupo = pd.Series(df.index.astype(str), index=df.index)
        self._push_undo()
        if self._pre_agrupar is None:
            self._pre_agrupar = df.copy()
        apar = {g: i for i, g in enumerate(dict.fromkeys(grupo))}
        claves = grupo.map(apar).to_numpy()
        orden = np.argsort(claves, kind="stable")
        self.data_base = df.iloc[orden].copy()
        self._llenar_tabla()
        self.recalcular()

    def desagrupar(self):
        if self._pre_agrupar is None:
            QMessageBox.information(
                self, "Desagrupar",
                "Los datos ya están en su orden original\n(no hay un agrupamiento que deshacer)."
            )
            return
        self._push_undo()
        self.data_base = self._pre_agrupar
        self._pre_agrupar = None
        self._llenar_tabla()
        self.recalcular()

    # -- Edición manual ----------------------------------------------------
    def agregar_fila(self):
        self._push_undo()
        self._cargando = True
        try:
            r = self.tabla.rowCount()
            self.tabla.insertRow(r)
            fuente_negrita = QFont()
            fuente_negrita.setBold(True)
            for c in range(self.tabla.columnCount()):
                it = QTableWidgetItem("" if c > 0 else f"Grupo {r + 1}")
                if c == 0:
                    it.setFont(fuente_negrita)
                else:
                    it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(r, c, it)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    def agregar_columna(self):
        nombre, ok = QInputDialog.getText(
            self, "Agregar columna", "Nombre de la columna (óxido):"
        )
        if not ok or not nombre.strip():
            return
        self._push_undo()
        self._cargando = True
        try:
            c = self.tabla.columnCount()
            self.tabla.insertColumn(c)
            self.tabla.setHorizontalHeaderItem(c, QTableWidgetItem(nombre.strip()))
            for r in range(self.tabla.rowCount()):
                it = QTableWidgetItem("")
                it.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.tabla.setItem(r, c, it)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    # -- Eliminar filas / columnas -------------------------------------------
    def _filas_objetivo(self, fila_cursor=None):
        """Filas a eliminar: la del cursor (menú contextual) si no está
        incluida en la selección; si no, las filas seleccionadas; en último
        caso la fila actual."""
        sel = {it.row() for it in self.tabla.selectedItems()}
        if fila_cursor is not None and fila_cursor not in sel:
            return [fila_cursor]
        if sel:
            return sorted(sel)
        if fila_cursor is not None:
            return [fila_cursor]
        cur = self.tabla.currentRow()
        return [cur] if cur >= 0 else []

    def _columnas_objetivo(self, col_cursor=None):
        """Idem _filas_objetivo para columnas."""
        sel = {it.column() for it in self.tabla.selectedItems()}
        if col_cursor is not None and col_cursor not in sel:
            return [col_cursor]
        if sel:
            return sorted(sel)
        if col_cursor is not None:
            return [col_cursor]
        cur = self.tabla.currentColumn()
        return [cur] if cur >= 0 else []

    def eliminar_filas(self, fila_cursor=None):
        filas = self._filas_objetivo(fila_cursor)
        if not filas or self.tabla.rowCount() == 0:
            return
        self._push_undo()
        self._cargando = True
        try:
            for r in sorted(filas, reverse=True):
                self.tabla.removeRow(r)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    def eliminar_columnas(self, col_cursor=None):
        cols = self._columnas_objetivo(col_cursor)
        if not cols or self.tabla.columnCount() == 0:
            return
        self._push_undo()
        self._cargando = True
        try:
            for c in sorted(cols, reverse=True):
                self.tabla.removeColumn(c)
        finally:
            self._cargando = False
        self.data_base = self._tabla_a_dataframe()
        self.recalcular()

    def _menu_contexto_tabla(self, pos):
        menu = self._menu_tabla(pos)
        menu.exec(self.tabla.viewport().mapToGlobal(pos))

    def _menu_tabla(self, pos):
        """Menú contextual de la tabla (separado de exec() para pruebas).
        pos es un QPoint del viewport: fila/columna vía itemAt()."""
        idx = self.tabla.itemAt(pos)
        fila = idx.row() if idx is not None else self.tabla.currentRow()
        col = idx.column() if idx is not None else self.tabla.currentColumn()
        fila = fila if fila is not None and fila >= 0 else None
        col = col if col is not None and col >= 0 else None
        menu = QMenu(self)
        act_add_fila = menu.addAction("Agregar fila")
        act_add_col = menu.addAction("Agregar columna")
        menu.addSeparator()
        act_del_fila = menu.addAction("Eliminar fila(s)")
        act_del_col = menu.addAction("Eliminar columna(s)")
        act_add_fila.triggered.connect(self.agregar_fila)
        act_add_col.triggered.connect(self.agregar_columna)
        act_del_fila.triggered.connect(lambda: self.eliminar_filas(fila))
        act_del_col.triggered.connect(lambda: self.eliminar_columnas(col))
        return menu

    def abrir_estilo(self):
        dlg = EstiloDialog(self, self.estilo)
        if dlg.exec() == QDialog.Accepted:
            self.estilo = dlg.valores()
            self.recalcular()

    # -- Opciones y diagrama -----------------------------------------------
    def _cambiar_linea(self, clave, checked):
        self.lineas[clave] = bool(checked)
        self.recalcular()

    def export_png(self):
        start = str(self.archivo_path.parent) if self.archivo_path else str(APP_DIR)
        path, _ = QFileDialog.getSaveFileName(
            self, "Exportar figura", start, "PNG (*.png)"
        )
        if path:
            if not path.lower().endswith(".png"):
                path += ".png"
            self.fig.savefig(path, dpi=300, facecolor=self.fig.get_facecolor())
            QMessageBox.information(self, "Exportar", f"Figura guardada en:\n{path}")

    def recalcular(self):
        plot_acnk(self.ax, self.data_base, lineas=self.lineas, estilo=self.estilo)
        self.canvas.draw_idle()

    def acerca_de(self):
        QMessageBox.about(
            self, f"Acerca de {APP_NAME}",
            f"<b>{APP_NAME}</b><br>Diagrama A/CNK vs A/NK de rocas ígneas "
            f"(proporciones molares, base anhidra) con los campos "
            f"metaluminoso, peraluminoso y percalcinado, realizado con "
            f"PySide6 y Matplotlib.<br>Este aún es un programa de prueba y "
            f"puede contener errores.<br>Cualquier reporte o sugerencia para "
            f"mejorar el programa, favor de contactar a juan.hernandez@unison.mx"
        )


def main():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()