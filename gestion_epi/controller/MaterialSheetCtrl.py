'''!
@author: Orlane
@version: 20261120
'''

import requests
from PyQt5.QtWidgets import QInputDialog, QMessageBox
from PyQt5.QtGui import QTextDocument
from PyQt5.QtPrintSupport import QPrinter, QPrintPreviewDialog

from api.Api import Api
from model.MaterialSheet import MaterialSheet
from view.MaterialSheetView import MaterialSheetView


class MaterialSheetCtrl(Api):
    '''!
    Contrôleur de l'impression de la fiche de vie d'un matériel
    @note: hérite de Api pour utiliser _get (lecture des ressources)
    '''

    def __init__(self):
        super().__init__()
        self.__html = ""
        self.__view = None

    def loadSheet(self, material_id:int):
        '''!
        Récupère toutes les données utiles via l'API
        @return: MaterialSheet ou None si le matériel est introuvable
        '''
        material = self._get('materials/' + str(material_id))
        if material is None:
            return None
        model = self._get('models/' + str(material.get("model_id"))) or {}
        type_ = self._get('types/' + str(model.get("type_id"))) or {}
        manu = self._get('manufacturers/' + str(model.get("manufacturer_id"))) or {}
        controls = self._get('controls?material_id=' + str(material_id)) or []
        return MaterialSheet(material, model, type_, manu, controls)

    def materialSheetUI(self):
        '''!
        Demande le numéro du matériel puis affiche la fiche
        @todo: remplacer la saisie par la sélection dans la liste de [Materiel]
        '''
        res = QInputDialog.getInt(None, "Fiche de vie",
                                  "Numéro du matériel :", 1, 1)
        if not res[1]:
            return
        try:
            sheet = self.loadSheet(res[0])
        except requests.exceptions.RequestException:
            QMessageBox.critical(None, "Fiche de vie", "Impossible de joindre le serveur API.")
            return
        if sheet is None:
            QMessageBox.warning(None, "Fiche de vie", "Matériel introuvable.")
            return
        self.__html = sheet.toHtml()
        self.__view = MaterialSheetView(self, self.__html)

    def printSheet(self):
        '''!
        Ouvre l'aperçu avant impression
        '''
        doc = QTextDocument()
        doc.setHtml(self.__html)
        printer = QPrinter()
        dialog = QPrintPreviewDialog(printer)
        dialog.paintRequested.connect(doc.print_)
        dialog.exec_()

    def closeSheetUI(self):
        '''! Ferme la fenêtre de la fiche '''
        if self.__view is not None:
            self.__view.close()