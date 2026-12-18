'''!
@author: Gatlin.A
@version: 20261120
'''

from PyQt5.QtWidgets import (QDialog, QFormLayout, QVBoxLayout, QHBoxLayout, QLineEdit,
                             QSpinBox, QCheckBox, QComboBox, QPushButton, QMessageBox)
from PyQt5.Qt import QIcon
from model.Model import Model


class ModelEditView(QDialog):
    '''!
    Fenêtre modale de création ou de modification d'un model
    '''

    def __init__(self, manufacturers:list, types:list, model:Model=None):
        '''!
        @param manufacturers: liste de dict {id, name}
        @param types: liste de dict {id, name}
        @param model: model à modifier (None pour une création)
        '''
        super().__init__()
        self.__model = model

        self.setWindowTitle("Modification d'un modèle" if model else "Nouveau modèle")
        self.setWindowIcon(QIcon("icons/epi.png"))

        self.__edName = QLineEdit()
        self.__spLife = QSpinBox()
        self.__spLife.setRange(0, 999)
        self.__chkCe = QCheckBox("Marquage CE")
        self.__cbManufacturer = QComboBox()
        for m in manufacturers:
            self.__cbManufacturer.addItem(str(m["name"]), m["id"])
        self.__cbType = QComboBox()
        for t in types:
            self.__cbType.addItem(str(t["name"]), t["id"])

        form = QFormLayout()
        form.addRow("Nom :", self.__edName)
        form.addRow("Durée de vie :", self.__spLife)
        form.addRow("", self.__chkCe)
        form.addRow("Fabricant :", self.__cbManufacturer)
        form.addRow("Type :", self.__cbType)

        self.__butOk = QPushButton("OK")
        self.__butCancel = QPushButton("Annuler")
        buttons = QHBoxLayout()
        buttons.addWidget(self.__butOk)
        buttons.addWidget(self.__butCancel)

        lay = QVBoxLayout()
        lay.addLayout(form)
        lay.addLayout(buttons)
        self.setLayout(lay)

        # Pré-remplissage en cas de modification
        if model is not None:
            self.__edName.setText(str(model.getName()))
            self.__spLife.setValue(int(model.getLifeTime() or 0))
            self.__chkCe.setChecked(bool(model.getCe()))
            self.__cbManufacturer.setCurrentIndex(
                max(0, self.__cbManufacturer.findData(model.getManufacturerId())))
            self.__cbType.setCurrentIndex(
                max(0, self.__cbType.findData(model.getTypeId())))

        self.__butOk.clicked.connect(self.__validate)
        self.__butCancel.clicked.connect(self.reject)

    def __validate(self):
        '''! Vérifie la saisie avant de fermer la fenêtre '''
        if self.__edName.text().strip() == "":
            QMessageBox.warning(self, "Modèle", "Le nom est obligatoire.")
            return
        self.accept()

    def getModel(self) -> Model:
        '''!
        @return: le model saisi (avec l'id d'origine en cas de modification)
        '''
        return Model(self.__edName.text().strip(),
                     self.__spLife.value(),
                     self.__chkCe.isChecked(),
                     self.__cbManufacturer.currentData(),
                     self.__cbType.currentData(),
                     self.__model.getId() if self.__model else None)
