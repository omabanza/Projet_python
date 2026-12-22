'''!
@author: groupe [Model]
@version: 20261121
Feuille de style (QSS) commune à toute l'application
'''

from PyQt5.QtWidgets import QApplication

BLUE_DARK = "#1e3a8a"
BLUE = "#2563eb"
BLUE_HOVER = "#1d4ed8"
BLUE_LIGHT = "#dbeafe"
BG = "#f3f4f6"
BORDER = "#cbd5e1"
TEXT = "#1f2937"

STYLE = """
QWidget {
    background-color: %(BG)s;
    color: %(TEXT)s;
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 10pt;
}
QLabel { background: transparent; }
QCheckBox { background: transparent; spacing: 8px; }

/* Menus */
QMenuBar { background-color: %(BLUE_DARK)s; color: white; padding: 2px; }
QMenuBar::item { background: transparent; color: white; padding: 6px 12px; border-radius: 4px; }
QMenuBar::item:selected { background-color: %(BLUE)s; }
QMenu { background-color: white; border: 1px solid %(BORDER)s; padding: 4px; }
QMenu::item { padding: 6px 24px; border-radius: 4px; }
QMenu::item:selected { background-color: %(BLUE_LIGHT)s; color: %(TEXT)s; }

/* Barre d'outils */
QToolBar { background-color: white; border-bottom: 1px solid %(BORDER)s; spacing: 6px; padding: 4px; }
QToolButton { background: transparent; border: 1px solid transparent; border-radius: 6px; padding: 6px 10px; }
QToolButton:hover { background-color: %(BLUE_LIGHT)s; border-color: %(BORDER)s; }

/* Boutons */
QPushButton {
    background-color: %(BLUE)s; color: white; border: none;
    border-radius: 6px; padding: 7px 16px; font-weight: 600; min-width: 80px;
}
QPushButton:hover { background-color: %(BLUE_HOVER)s; }
QPushButton:pressed { background-color: %(BLUE_DARK)s; }
QPushButton:disabled { background-color: #9ca3af; color: #e5e7eb; }

/* Champs de saisie */
QLineEdit, QSpinBox, QComboBox, QTextBrowser {
    background-color: white; border: 1px solid %(BORDER)s;
    border-radius: 6px; padding: 5px 8px;
    selection-background-color: %(BLUE)s; selection-color: white;
}
QLineEdit:focus, QSpinBox:focus, QComboBox:focus { border: 1px solid %(BLUE)s; }
QComboBox QAbstractItemView {
    background-color: white; border: 1px solid %(BORDER)s;
    selection-background-color: %(BLUE_LIGHT)s; selection-color: %(TEXT)s;
}

/* Tableaux */
QTableWidget {
    background-color: white; alternate-background-color: #eef2ff;
    border: 1px solid %(BORDER)s; border-radius: 6px;
    gridline-color: #e5e7eb;
    selection-background-color: %(BLUE_LIGHT)s; selection-color: %(TEXT)s;
}
QHeaderView::section {
    background-color: %(BLUE_DARK)s; color: white; padding: 7px;
    border: none; border-right: 1px solid %(BLUE)s; font-weight: 600;
}

/* Barres de défilement */
QScrollBar:vertical { background: transparent; width: 12px; margin: 0; }
QScrollBar::handle:vertical { background: #94a3b8; border-radius: 5px; min-height: 24px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 0; }
QScrollBar::handle:horizontal { background: #94a3b8; border-radius: 5px; min-width: 24px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0; }

QToolTip { background-color: %(BLUE_DARK)s; color: white; border: none; padding: 4px; }
""" % {"BG": BG, "TEXT": TEXT, "BLUE": BLUE, "BLUE_DARK": BLUE_DARK,
       "BLUE_HOVER": BLUE_HOVER, "BLUE_LIGHT": BLUE_LIGHT, "BORDER": BORDER}


def applyStyle():
    '''!
    Applique le style à toute l'application (à appeler une fois la QApplication créée)
    '''
    app = QApplication.instance()
    if app is not None:
        app.setStyle("Fusion")
        app.setStyleSheet(STYLE)
