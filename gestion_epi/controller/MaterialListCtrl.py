'''!
@author: Gatlin.A
@version: 20261120
'''

import requests
from PyQt5.QtWidgets import QMessageBox
from PyQt5.QtGui import QTextDocument
from PyQt5.QtPrintSupport import QPrinter, QPrintPreviewDialog

from api.Api import Api
from model.MaterialList import MaterialList
from view.MaterialListView import MaterialListView


class MaterialListCtrl(Api):
    '''!
    Contrôleur de l'impression de la liste de matériel (complète ou filtrée)
    @note: hérite de Api pour utiliser _get
    '''

    def __init__(self):
        super().__init__()
        self.__view = None
        self.__materialList = None
        self.__criteriaText = ""

    def search(self, criteria:dict):
        '''!
        Interroge l'API avec les critères puis assemble la liste
        @return: MaterialList, ou None si l'API n'a pas répondu
        '''
        query = MaterialList.buildQuery(criteria)
        route = 'materials' + ('?' + query if query else '')
        materials = self._get(route)
        if materials is None:
            return None
        models = self._get('models') or []
        types = self._get('types') or []
        manufacturers = self._get('manufacturers') or []
        return MaterialList(materials, models, types, manufacturers)

    def materialListUI(self):
        '''!
        Affiche la fenêtre de recherche / impression de la liste
        '''
        try:
            manufacturers = self._get('manufacturers') or []
            types = self._get('types') or []
            users = self._get('users') or []
        except requests.exceptions.RequestException:
            QMessageBox.critical(None, "Liste du matériel", "Impossible de joindre le serveur API.")
            return
        self.__view = MaterialListView(self, manufacturers, types, users)

    def searchProcess(self):
        '''!
        Lance la recherche avec les critères saisis dans la vue
        '''
        criteria = self.__view.getCriteria()
        error = MaterialList.validateCriteria(criteria)
        if error:
            QMessageBox.warning(self.__view, "Liste du matériel", error)
            return
        try:
            result = self.search(criteria)
        except requests.exceptions.RequestException:
            QMessageBox.critical(self.__view, "Liste du matériel", "Impossible de joindre le serveur API.")
            return
        if result is None:
            QMessageBox.warning(self.__view, "Liste du matériel", "La recherche a échoué.")
            return
        self.__materialList = result
        self.__criteriaText = self.__view.getCriteriaText()
        self.__view.displayRows(MaterialList.HEADERS, result.getRows())

    def printProcess(self):
        '''!
        Ouvre l'aperçu avant impression de la dernière recherche
        '''
        if self.__materialList is None:
            QMessageBox.information(self.__view, "Liste du matériel",
                                    "Lancez d'abord une recherche.")
            return
        doc = QTextDocument()
        doc.setHtml(self.__materialList.toHtml(self.__criteriaText))
        printer = QPrinter()
        dialog = QPrintPreviewDialog(printer)
        dialog.paintRequested.connect(doc.print_)
        dialog.exec_()

    def closeUI(self):
        '''! Ferme la fenêtre '''
        if self.__view is not None:
            self.__view.close()
