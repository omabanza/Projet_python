'''!
@author: Orlane
@version: 20261120
'''

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTextBrowser
from PyQt5.Qt import QIcon


class MaterialSheetView(QWidget):
    '''!
    Vue affichant la fiche de vie d'un matériel avec bouton d'impression
    '''

    def __init__(self, ctrl, html:str):
        super().__init__()
        self.__ctrl = ctrl

        self.setWindowTitle("Fiche de vie d'un matériel")
        self.setWindowIcon(QIcon("icons/epi.png"))
        self.resize(600, 700)

        lay = QVBoxLayout()
        self.setLayout(lay)
        self.__browser = QTextBrowser()
        self.__browser.setHtml(html)
        lay.addWidget(self.__browser)

        buttons = QHBoxLayout()
        lay.addLayout(buttons)
        self.__butPrint = QPushButton("Imprimer")
        self.__butClose = QPushButton("Fermer")
        buttons.addWidget(self.__butPrint)
        buttons.addWidget(self.__butClose)

        self.__butPrint.clicked.connect(self.__ctrl.printSheet)
        self.__butClose.clicked.connect(self.__ctrl.closeSheetUI)

        self.show()