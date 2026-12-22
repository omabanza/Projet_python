'''!
@author: V. Verdon (adapté par le groupe [Model])
@version: 20261120
'''

from PyQt5.QtWidgets import QMainWindow, QMenuBar, QMenu
from PyQt5.Qt import QIcon

from controller.MainCtrl import MainCtrl
from view.Style import applyStyle


class MainView(QMainWindow):

    TITRE_FENETRE = "GestionEPI"

    def __init__(self, ctrl:MainCtrl):
        super().__init__()
        self.__ctrl = ctrl
        applyStyle()

        self.setWindowTitle(MainView.TITRE_FENETRE)
        self.setWindowIcon(QIcon("icons/epi.png"))
        self.resize(900, 500)

        # Barre de menus
        self.__menub = QMenuBar()
        self.setMenuBar(self.__menub)

        # Menu Fichier
        self.__m1 = QMenu("&Fichier")
        self.__menub.addMenu(self.__m1)
        self.__act_quit = self.__m1.addAction(QIcon("icons/exit.png"), "&Quitter")

        # Menu Gestion
        self.__m2 = QMenu("&Gestion")
        self.__menub.addMenu(self.__m2)
        self.__actionCreateManUI = self.__m2.addAction(QIcon("icons/manage.png"), "Gestion &fabricants")
        self.__actionModelUI = self.__m2.addAction(QIcon("icons/manage.png"), "Gestion &modèles")

        # Menu Impression
        self.__m3 = QMenu("&Impression")
        self.__menub.addMenu(self.__m3)
        self.__actionSheet = self.__m3.addAction(QIcon("icons/print.png"), "&Fiche de vie d'un matériel")
        self.__actionList = self.__m3.addAction(QIcon("icons/print.png"), "&Liste du matériel")

        # Menu Sauvegarde
        self.__m4 = QMenu("&Sauvegarde")
        self.__menub.addMenu(self.__m4)
        self.__actionBackup = self.__m4.addAction(QIcon("icons/save.png"), "Import / &export XML")

        # Événements
        self.__actionCreateManUI.triggered.connect(self.__ctrl.manufacturerUI)
        self.__actionModelUI.triggered.connect(self.__ctrl.modelUI)
        self.__actionSheet.triggered.connect(self.__ctrl.materialSheetUI)
        self.__actionList.triggered.connect(self.__ctrl.materialListUI)
        self.__actionBackup.triggered.connect(self.__ctrl.backupUI)
        self.__act_quit.triggered.connect(self.__ctrl.quit)

        self.show()

    def closeEvent(self, event):
        '''!
        Gestion événement si l'on ferme la fenêtre en cliquant sur la croix
        '''
        self.__ctrl.quit()
