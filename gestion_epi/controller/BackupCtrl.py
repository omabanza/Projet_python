'''!
@author: Mareme
@version: 20261120
'''

import requests
from PyQt5.QtWidgets import QFileDialog, QMessageBox

from model.XmlExporter import XmlExporter, XmlExportError
from model.XmlImporter import XmlImporter, XmlImportError
from view.BackupView import BackupView


class BackupCtrl():
    '''!
    Contrôleur de la sauvegarde (import / export XML)
    '''

    def __init__(self):
        self.__view = None

    def backupUI(self):
        '''! Affiche la fenêtre de sauvegarde '''
        self.__view = BackupView(self)

    def exportProcess(self):
        '''!
        Demande le fichier de destination puis exporte toutes les données
        '''
        path, _ = QFileDialog.getSaveFileName(self.__view, "Exporter les données",
                                              "epi_backup.xml", "Fichiers XML (*.xml)")
        if not path:
            return
        try:
            XmlExporter().exportToFile(path)
        except XmlExportError as e:
            QMessageBox.critical(self.__view, "Export", str(e))
            return
        except requests.exceptions.RequestException:
            QMessageBox.critical(self.__view, "Export", "Impossible de joindre le serveur API.")
            return
        QMessageBox.information(self.__view, "Export", "Export terminé :\n" + path)

    def importProcess(self):
        '''!
        Demande le fichier à importer, le valide, puis l'envoie au serveur
        '''
        path, _ = QFileDialog.getOpenFileName(self.__view, "Importer une sauvegarde",
                                              "", "Fichiers XML (*.xml)")
        if not path:
            return
        try:
            data = XmlImporter.parseFile(path)
        except XmlImportError as e:
            QMessageBox.critical(self.__view, "Import", str(e))
            return
        total = sum(len(items) for items in data.values())
        answer = QMessageBox.question(self.__view, "Import",
            str(total) + " élément(s) vont être envoyés au serveur. Continuer ?")
        if answer != QMessageBox.Yes:
            return
        try:
            ok = XmlImporter().sendToApi(data)
        except requests.exceptions.RequestException:
            QMessageBox.critical(self.__view, "Import", "Impossible de joindre le serveur API.")
            return
        if ok:
            QMessageBox.information(self.__view, "Import", "Import terminé.")
        else:
            QMessageBox.warning(self.__view, "Import", "Le serveur a refusé l'import.")

    def closeBackupUI(self):
        '''! Ferme la fenêtre '''
        if self.__view is not None:
            self.__view.close()