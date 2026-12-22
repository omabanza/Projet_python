'''!
@author: Gatlin
@version: 20261120
'''

from PyQt5.QtWidgets import (QMainWindow, QToolBar, QTableWidget,
                             QTableWidgetItem, QAbstractItemView)
from PyQt5.Qt import QIcon


class ModelView(QMainWindow):
    '''!
    Vue principale affichant la liste des models et permettant ajout, modif, suppression
    '''

    def __init__(self, ctrl):
        super().__init__()
        self.__ctrl = ctrl

        self.setWindowTitle("Gestion des modèles de matériel")
        self.setWindowIcon(QIcon("icons/epi.png"))
        self.resize(800, 400)

        # Barre d'outils
        self.__bar = QToolBar("Barre d'outils")
        self.addToolBar(self.__bar)
        self.__actionNew = self.__bar.addAction(QIcon("icons/new.png"), "&Ajouter modèle")
        self.__actionMod = self.__bar.addAction(QIcon("icons/edit.png"), "&Modifier modèle")
        self.__actionDel = self.__bar.addAction(QIcon("icons/delete.png"), "&Supprimer modèle")
        self.__actionNew.triggered.connect(self.__ctrl.createModelUI)
        self.__actionMod.triggered.connect(self.__ctrl.updateModelUI)
        self.__actionDel.triggered.connect(self.__ctrl.deleteModelUI)

        # Tableau
        self.__grid = QTableWidget(self)
        self.setCentralWidget(self.__grid)
        self.__grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.__grid.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.__grid.setSelectionMode(QAbstractItemView.SingleSelection)
        self.__grid.setColumnCount(6)
        self.__grid.setHorizontalHeaderLabels(
            ["Numéro", "Nom", "Durée de vie", "CE", "Fabricant", "Type"])
        self.__grid.verticalHeader().setVisible(False)
        self.__grid.setAlternatingRowColors(True)

        self.show()

    def displayList(self, models:list, man_names:dict, type_names:dict):
        '''!
        Affiche la liste des models
        @param models: liste d'objets Model
        @param man_names: dict id fabricant -> nom
        @param type_names: dict id type -> nom
        '''
        self.__grid.setRowCount(0)
        for mod in models:
            row = self.__grid.rowCount()
            self.__grid.setRowCount(row + 1)
            self.__grid.setItem(row, 0, QTableWidgetItem(str(mod.getId())))
            self.__grid.setItem(row, 1, QTableWidgetItem(str(mod.getName())))
            self.__grid.setItem(row, 2, QTableWidgetItem(str(mod.getLifeTime())))
            self.__grid.setItem(row, 3, QTableWidgetItem("Oui" if mod.getCe() else "Non"))
            self.__grid.setItem(row, 4, QTableWidgetItem(
                str(man_names.get(mod.getManufacturerId(), "?"))))
            self.__grid.setItem(row, 5, QTableWidgetItem(
                str(type_names.get(mod.getTypeId(), "?"))))
        self.__grid.resizeColumnsToContents()

    def getSelectedId(self):
        '''!
        @return: l'id du model sélectionné, None si aucune sélection
        '''
        row = self.__grid.currentRow()
        if row < 0:
            return None
        return int(self.__grid.item(row, 0).text())
