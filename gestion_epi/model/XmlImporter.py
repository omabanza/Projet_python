'''!
@author: Mareme
@version: 20261120
'''

import json
import xml.etree.ElementTree as ET

from api.Api import Api
from model.XmlFormat import ROOT_TAG, RESOURCES


class XmlImportError(ValueError):
    '''! Erreur lors de la lecture d'un fichier XML de sauvegarde '''


class XmlImporter(Api):
    '''!
    Importe un fichier XML de sauvegarde
    @note: l'envoi au serveur se fait en un seul POST sur la route "import"
           (le serveur doit conserver les ids et respecter l'ordre des
           dépendances : manufacturers, types, models, users, materials, controls)
    '''

    def __init__(self):
        super().__init__()

    @staticmethod
    def __getValue(el:ET.Element):
        kind = el.get("type", "str")
        text = el.text if el.text is not None else ""
        try:
            if kind == "null":
                return None
            if kind == "int":
                return int(text)
            if kind == "float":
                return float(text)
            if kind == "bool":
                if text not in ("true", "false"):
                    raise ValueError(text)
                return text == "true"
            if kind == "str":
                return text
            if kind == "json":
                return json.loads(text)
        except ValueError:
            raise XmlImportError("Valeur invalide '" + text + "' pour <" + el.tag + "> (type " + kind + ")")
        raise XmlImportError("Type inconnu '" + kind + "' pour <" + el.tag + ">")

    @staticmethod
    def parseFile(path:str) -> dict:
        '''!
        Lit et valide un fichier XML de sauvegarde
        @return: dict {nom de ressource: liste de dict}
        @raise XmlImportError: si le fichier est illisible ou invalide
        '''
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as e:
            raise XmlImportError("Fichier XML invalide : " + str(e))
        except OSError as e:
            raise XmlImportError("Fichier illisible : " + str(e))

        if root.tag != ROOT_TAG:
            raise XmlImportError("Ce fichier n'est pas une sauvegarde EPI (balise racine : " + root.tag + ")")

        data = {}
        for plural, singular in RESOURCES:
            section = root.find(plural)
            if section is None:
                raise XmlImportError("Section manquante : " + plural)
            items = []
            for el in section:
                if el.tag != singular:
                    raise XmlImportError("Élément inattendu <" + el.tag + "> dans <" + plural + ">")
                items.append({child.tag: XmlImporter.__getValue(child) for child in el})
            data[plural] = items
        return data

    def sendToApi(self, data:dict) -> bool:
        '''!
        Envoie toutes les données au serveur
        @return: True si le serveur a accepté l'import
        '''
        return bool(self._post('import', json.dumps(data)))

    def importFromFile(self, path:str) -> bool:
        '''!
        Lit le fichier, le valide, puis l'envoie au serveur
        @raise XmlImportError: si le fichier est invalide
        '''
        return self.sendToApi(XmlImporter.parseFile(path))