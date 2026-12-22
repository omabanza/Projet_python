'''!
@author: Gatlin
@version: 20261120
'''

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox,
                             QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
                             QAbstractItemView)
from PyQt5.Qt import QIcon


class MaterialListView(QWidget):
    '''!
    Vue de recherche (par critères) et d'impression de la liste de matériel
    '''

    def __init__(self, ctrl, manufacturers:list, types:list, users:list):
        '''!
        @param manufacturers: liste de dict {id, name}
        @param types: liste de dict {id, name}
        @param users: liste de dict {id, first_name, last_name, login}
        '''
        super().__init__()
        self.__ctrl = ctrl

        self.setWindowTitle("Liste du matériel")
        self.setWindowIcon(QIcon("icons/epi.png"))
        self.resize(900, 600)

        # Critères
        self.__cbManufacturer = self.__makeCombo(manufacturers, lambda m: m["name"])
        self.__cbType = self.__makeCombo(types, lambda t: t["name"])
        self.__cbUser = self.__makeCombo(users, MaterialListView.__userName)
        self.__edYear = QLineEdit()
        self.__edYear.setPlaceholderText("AAAA")
        self.__edDate = QLineEdit()
        self.__edDate.setPlaceholderText("AAAA-MM-JJ")

        form = QFormLayout()
        form.addRow("Fabricant (marque) :", self.__cbManufacturer)
        form.addRow("Type :", self.__cbType)
        form.addRow("Année :", self.__edYear)
        form.addRow("Créateur :", self.__cbUser)
        form.addRow("Prochain contrôle avant le :", self.__edDate)

        # Résultats
        self.__grid = QTableWidget()
        self.__grid.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.__grid.verticalHeader().setVisible(False)
        self.__grid.setAlternatingRowColors(True)

        # Boutons
        self.__butSearch = QPushButton("Rechercher")
        self.__butPrint = QPushButton("Imprimer")
        self.__butClose = QPushButton("Fermer")
        buttons = QHBoxLayout()
        buttons.addWidget(self.__butSearch)
        buttons.addWidget(self.__butPrint)
        buttons.addWidget(self.__butClose)

        lay = QVBoxLayout()
        lay.addLayout(form)
        lay.addLayout(buttons)
        lay.addWidget(self.__grid)
        self.setLayout(lay)

        self.__butSearch.clicked.connect(self.__ctrl.searchProcess)
        self.__butPrint.clicked.connect(self.__ctrl.printProcess)
        self.__butClose.clicked.connect(self.__ctrl.closeUI)

        self.show()

    @staticmethod
    def __userName(u:dict) -> str:
        full = (str(u.get("last_name") or "") + " " + str(u.get("first_name") or "")).strip()
        return full if full else str(u.get("login") or u.get("id"))

    @staticmethod
    def __makeCombo(items:list, label) -> QComboBox:
        combo = QComboBox()
        combo.addItem("Tous", None)
        for it in items:
            combo.addItem(str(label(it)), it["id"])
        return combo

    def getCriteria(self) -> dict:
        '''!
        @return: dict des critères saisis (valeur vide ou None si non renseigné)
        '''
        return {
            "manufacturer_id": self.__cbManufacturer.currentData(),
            "type_id": self.__cbType.currentData(),
            "year": self.__edYear.text().strip(),
            "user_id": self.__cbUser.currentData(),
            "next_control_date": self.__edDate.text().strip(),
        }

    def getCriteriaText(self) -> str:
        '''!
        @return: description lisible des critères (pour l'impression)
        '''
        parts = []
        if self.__cbManufacturer.currentData() is not None:
            parts.append("Fabricant : " + self.__cbManufacturer.currentText())
        if self.__cbType.currentData() is not None:
            parts.append("Type : " + self.__cbType.currentText())
        if self.__edYear.text().strip():
            parts.append("Année : " + self.__edYear.text().strip())
        if self.__cbUser.currentData() is not None:
            parts.append("Créateur : " + self.__cbUser.currentText())
        if self.__edDate.text().strip():
            parts.append("Prochain contrôle avant le " + self.__edDate.text().strip())
        return " ; ".join(parts)

    def displayRows(self, headers:list, rows:list):
        '''!
        Affiche le résultat de la recherche
        '''
        self.__grid.clear()
        self.__grid.setColumnCount(len(headers))
        self.__grid.setHorizontalHeaderLabels(headers)
        self.__grid.setRowCount(len(rows))
        for r, row in enumerate(rows):
            for c, value in enumerate(row):
                self.__grid.setItem(r, c, QTableWidgetItem(value))
        self.__grid.resizeColumnsToContents()
