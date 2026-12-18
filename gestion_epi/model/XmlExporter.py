'''!
@author: Mareme
@version: 20261120
'''

import json
import xml.etree.ElementTree as ET

from api.Api import Api
from model.XmlFormat import ROOT_TAG, VERSION, RESOURCES


class XmlExportError(Exception):
    '''! Erreur lors de l'export XML '''


class XmlExporter(Api):
    '''!
    Exporte toutes les données de l'application dans un fichier XML
    Chaque valeur est écrite avec un attribut "type" (int, float, bool, str,
    null, json) pour que l'import restitue exactement les mêmes données.
    '''

    def __init__(self):
        super().__init__()

    def readAll(self) -> dict:
        '''!
        Lit toutes les ressources via l'API
        @return: dict {nom de ressource: liste de dict}
        @raise XmlExportError: si une ressource est illisible
        '''
        data = {}
        for plural, _ in RESOURCES:
            res = self._get(plural)
            if res is None:
                raise XmlExportError("Impossible de lire la ressource : " + plural)
            data[plural] = res
        return data

    @staticmethod
    def __setValue(el:ET.Element, value):
        if value is None:
            el.set("type", "null")
        elif isinstance(value, bool):
            el.set("type", "bool")
            el.text = "true" if value else "false"
        elif isinstance(value, int):
            el.set("type", "int")
            el.text = str(value)
        elif isinstance(value, float):
            el.set("type", "float")
            el.text = repr(value)
        elif isinstance(value, str):
            el.set("type", "str")
            el.text = value
        else:
            el.set("type", "json")
            el.text = json.dumps(value)

    @staticmethod
    def toXml(data:dict) -> ET.ElementTree:
        '''!
        Construit l'arbre XML à partir des données
        '''
        root = ET.Element(ROOT_TAG, {"version": VERSION})
        for plural, singular in RESOURCES:
            section = ET.SubElement(root, plural)
            for item in data.get(plural, []):
                el = ET.SubElement(section, singular)
                for key, value in item.items():
                    XmlExporter.__setValue(ET.SubElement(el, key), value)
        return ET.ElementTree(root)

    @staticmethod
    def writeFile(data:dict, path:str):
        '''!
        Écrit les données dans un fichier XML (UTF-8)
        '''
        tree = XmlExporter.toXml(data)
        ET.indent(tree, space="  ")
        try:
            tree.write(path, encoding="utf-8", xml_declaration=True)
        except OSError as e:
            raise XmlExportError("Impossible d'écrire le fichier : " + str(e))

    def exportToFile(self, path:str):
        '''!
        Lit toutes les données via l'API puis les écrit dans le fichier
        '''
        XmlExporter.writeFile(self.readAll(), path)