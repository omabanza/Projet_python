'''!
@author: Gatlin
@version: 20261120
'''

from datetime import datetime
from html import escape
from urllib.parse import urlencode


class MaterialList():
    '''!
    Liste de matériels à afficher ou imprimer.
    Les paramètres sont des listes de dictionnaires issues de l'API.
    '''

    HEADERS = ["N°", "Type", "Fabricant", "Modèle", "Marquage",
               "Date de fabrication", "Prochain contrôle"]

    ## Noms des paramètres de filtre attendus par l'API du groupe [Materiel]
    ## @todo: à ajuster avec leur contrat d'API
    CRITERIA_KEYS = ("manufacturer_id", "type_id", "year", "user_id", "next_control_date")

    def __init__(self, materials:list, models:list=None, types:list=None,
                 manufacturers:list=None):
        self.__materials = materials or []
        self.__models = {m["id"]: m for m in (models or [])}
        self.__types = {t["id"]: t for t in (types or [])}
        self.__manufacturers = {m["id"]: m for m in (manufacturers or [])}

    @staticmethod
    def buildQuery(criteria:dict) -> str:
        '''!
        Fabrique la chaîne de paramètres d'URL à partir des critères saisis
        Les critères vides sont ignorés.
        '''
        clean = {k: v for k, v in criteria.items()
                 if k in MaterialList.CRITERIA_KEYS and v not in (None, "")}
        return urlencode(clean)

    @staticmethod
    def validateCriteria(criteria:dict):
        '''!
        @return: un message d'erreur, ou None si les critères sont valides
        '''
        year = criteria.get("year")
        if year not in (None, "") and not (str(year).isdigit() and len(str(year)) == 4):
            return "L'année doit comporter 4 chiffres (ex : 2024)."
        date = criteria.get("next_control_date")
        if date not in (None, ""):
            try:
                datetime.strptime(str(date), "%Y-%m-%d")
            except ValueError:
                return "La date doit être au format AAAA-MM-JJ (ex : 2027-03-15)."
        return None

    def getRows(self) -> list:
        '''!
        @return: une liste de lignes (liste de textes) correspondant à HEADERS
        '''
        rows = []
        for mat in self.__materials:
            model = self.__models.get(mat.get("model_id"), {})
            type_ = self.__types.get(model.get("type_id"), {})
            manu = self.__manufacturers.get(model.get("manufacturer_id"), {})
            rows.append([
                self.__txt(mat.get("id")),
                self.__txt(type_.get("name")),
                self.__txt(manu.get("name")),
                self.__txt(model.get("name")),
                self.__txt(mat.get("marking")),
                self.__txt(mat.get("date")),
                self.__txt(mat.get("next_control_date")),
            ])
        return rows

    def count(self) -> int:
        return len(self.__materials)

    @staticmethod
    def __txt(value) -> str:
        return "-" if value is None or value == "" else str(value)

    def toHtml(self, criteria_text:str="") -> str:
        '''!
        @param criteria_text: description des critères, imprimée sous le titre
        @return: la liste au format HTML pour impression
        '''
        html = "<style>h1 { color: #1e3a8a; }</style>"
        html += "<h1>Liste du matériel</h1>"
        html += "<p>Édité le " + datetime.now().strftime("%d/%m/%Y") + "</p>"
        html += "<p>Critères : " + (escape(criteria_text) if criteria_text else "aucun (liste complète)") + "</p>"
        if not self.__materials:
            return html + "<p>Aucun matériel ne correspond.</p>"
        html += "<table border='1' cellpadding='6' cellspacing='0' width='100%'><tr>"
        for h in MaterialList.HEADERS:
            html += "<th bgcolor='#1e3a8a'><font color='#ffffff'>" + escape(h) + "</font></th>"
        html += "</tr>"
        for i, row in enumerate(self.getRows()):
            bg = " bgcolor='#eef2ff'" if i % 2 else ""
            html += "<tr>" + "".join("<td" + bg + ">" + escape(c) + "</td>" for c in row) + "</tr>"
        html += "</table>"
        html += "<p>" + str(self.count()) + " matériel(s)</p>"
        return html
