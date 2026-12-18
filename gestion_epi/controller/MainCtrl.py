'''!
@author: V. Verdon (adapté par le groupe [Model])
@version: 20261120
'''

import sys
from view.ManufacturerView import ManufacturerView
from controller.ManufacturerCtrl import ManufacturerCtrl
from controller.ModelCtrl import ModelCtrl
from controller.MaterialSheetCtrl import MaterialSheetCtrl
from controller.MaterialListCtrl import MaterialListCtrl
from controller.BackupCtrl import BackupCtrl


class MainCtrl():
    '''!
    Contrôleur gérant la fenêtre principale MainView
    @see view.MainView
    '''

    def __init__(self):
        '''
        Constructor
        '''

    def manufacturerUI(self):
        '''!
        Affiche la vue de gestion des manufacturers
        @see view.ManufacturerView
        '''
        man_ctrl = ManufacturerCtrl()
        list = man_ctrl.getManufacturersList()
        self.__manView = ManufacturerView(man_ctrl, list)

    def modelUI(self):
        '''! Affiche la vue de gestion des models de matériel '''
        self.__modelCtrl = ModelCtrl()
        self.__modelCtrl.modelUI()

    def materialSheetUI(self):
        '''! Affiche la fiche de vie d'un matériel (impression) '''
        self.__sheetCtrl = MaterialSheetCtrl()
        self.__sheetCtrl.materialSheetUI()

    def materialListUI(self):
        '''! Affiche la recherche / impression de la liste de matériel '''
        self.__listCtrl = MaterialListCtrl()
        self.__listCtrl.materialListUI()

    def backupUI(self):
        '''! Affiche la fenêtre de sauvegarde (import / export XML) '''
        self.__backupCtrl = BackupCtrl()
        self.__backupCtrl.backupUI()

    def quit(self):
        '''!
        Gestion de la fermeture
        @note: provisoire, il faudra gérer la fermeture de l'appli plus proprement
        '''
        sys.exit(0)