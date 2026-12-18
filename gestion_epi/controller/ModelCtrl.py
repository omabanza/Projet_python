'''!
@author: Gatlin.A
@version: 20261120
'''

import requests
from PyQt5.QtWidgets import QMessageBox, QDialog

from api.Api import Api
from api.ModelApi import ModelApi
from view.ModelView import ModelView
from view.ModelEditView import ModelEditView


class ModelCtrl():
    '''!
    Contrôleur pour les vues de gestion des models de matériel
    '''

    def __init__(self):
        self.__api = ModelApi()
        self.__view = None

    def __loadRefs(self):
        '''!
        Charge les fabricants et les types (liste de dict {id, name})
        @note: les types sont gérés par le groupe [Type]
        '''
        raw = Api()
        manufacturers = raw._get('manufacturers') or []
        types = raw._get('types') or []
        return manufacturers, types

    def modelUI(self):
        '''!
        Affiche la vue de gestion des models
        '''
        self.__view = ModelView(self)
        self.refresh()

    def refresh(self):
        '''!
        Recharge la liste des models dans la vue
        '''
        try:
            models = self.__api.readAll()
            manufacturers, types = self.__loadRefs()
        except requests.exceptions.RequestException:
            self.__connectionError()
            return
        man_names = {m["id"]: m["name"] for m in manufacturers}
        type_names = {t["id"]: t["name"] for t in types}
        self.__view.displayList(models, man_names, type_names)

    def createModelUI(self):
        '''!
        Fenêtre de création d'un model puis enregistrement
        '''
        try:
            manufacturers, types = self.__loadRefs()
        except requests.exceptions.RequestException:
            self.__connectionError()
            return
        if not self.__refsOk(manufacturers, types):
            return
        dialog = ModelEditView(manufacturers, types)
        if dialog.exec_() == QDialog.Accepted:
            self.__send(lambda: self.__api.create(dialog.getModel()))

    def updateModelUI(self):
        '''!
        Fenêtre de modification du model sélectionné puis enregistrement
        '''
        model_id = self.__view.getSelectedId()
        if model_id is None:
            QMessageBox.information(None, "Modèles", "Sélectionnez d'abord un modèle dans la liste.")
            return
        try:
            model = self.__api.readOne(model_id)
            manufacturers, types = self.__loadRefs()
        except requests.exceptions.RequestException:
            self.__connectionError()
            return
        if model is None:
            QMessageBox.warning(None, "Modèles", "Ce modèle n'existe plus.")
            self.refresh()
            return
        dialog = ModelEditView(manufacturers, types, model)
        if dialog.exec_() == QDialog.Accepted:
            self.__send(lambda: self.__api.update(dialog.getModel()))

    def deleteModelUI(self):
        '''!
        Suppression du model sélectionné après confirmation
        '''
        model_id = self.__view.getSelectedId()
        if model_id is None:
            QMessageBox.information(None, "Modèles", "Sélectionnez d'abord un modèle dans la liste.")
            return
        answer = QMessageBox.question(None, "Supprimer un modèle",
                                      "Supprimer le modèle n° " + str(model_id) + " ?")
        if answer == QMessageBox.Yes:
            self.__send(lambda: self.__api.delete(model_id))

    def __send(self, action):
        '''!
        Exécute une écriture via l'API, signale l'erreur, puis rafraîchit
        '''
        try:
            ok = action()
        except requests.exceptions.RequestException:
            self.__connectionError()
            return
        if not ok:
            QMessageBox.warning(None, "Modèles", "Le serveur a refusé l'opération.")
        self.refresh()

    def __refsOk(self, manufacturers, types) -> bool:
        if not manufacturers or not types:
            QMessageBox.warning(None, "Modèles",
                "Il faut au moins un fabricant et un type de matériel avant de créer un modèle.")
            return False
        return True

    def __connectionError(self):
        QMessageBox.critical(None, "Modèles", "Impossible de joindre le serveur API.")
