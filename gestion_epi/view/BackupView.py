'''!
@author: Mareme
@version: 20261120
'''

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt5.Qt import QIcon


class BackupView(QWidget):
    '''!
    Vue de sauvegarde : export et import des données au format XML
    '''

    def __init__(self, ctrl):
        super().__init__()
        self.__ctrl = ctrl

        self.setWindowTitle("Sauvegarde des données")
        self.setWindowIcon(QIcon("icons/epi.png"))

        lay = QVBoxLayout()
        self.setLayout(lay)
        lay.addWidget(QLabel("Sauvegarde et restauration au format XML"))
        self.__butExport = QPushButton("Exporter les données vers un fichier XML")
        self.__butImport = QPushButton("Importer un fichier XML")
        self.__butClose = QPushButton("Fermer")
        lay.addWidget(self.__butExport)
        lay.addWidget(self.__butImport)
        lay.addWidget(self.__butClose)

        self.__butExport.clicked.connect(self.__ctrl.exportProcess)
        self.__butImport.clicked.connect(self.__ctrl.importProcess)
        self.__butClose.clicked.connect(self.__ctrl.closeBackupUI)

        self.show()