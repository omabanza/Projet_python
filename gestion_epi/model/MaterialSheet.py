'''!
@author: Orlane
@version: 20261120
'''

from html import escape


class MaterialSheet():
    '''!
    Fiche de vie d'un matériel : regroupe les données et fabrique le HTML
    à imprimer. Les paramètres sont des dictionnaires issus de l'API.
    '''

    def __init__(self, material:dict, model:dict=None, type_:dict=None,
                 manufacturer:dict=None, controls:list=None):
        self.__material = material or {}
        self.__model = model or {}
        self.__type = type_ or {}
        self.__manufacturer = manufacturer or {}
        self.__controls = controls or []

    @staticmethod
    def __txt(value) -> str:
        '''Texte sûr pour le HTML ("-" si vide)'''
        if value is None or value == "":
            return "-"
        return escape(str(value))

    @staticmethod
    def __yesNo(value) -> str:
        return "Oui" if str(value).lower() in ("1", "true") else "Non"

    @staticmethod
    def __row(label:str, value:str) -> str:
        return ("<tr><th align='left' bgcolor='#e8eefc' width='35%'>" + label
                + "</th><td>" + value + "</td></tr>")

    def toHtml(self) -> str:
        '''!
        @return: la fiche de vie au format HTML
        '''
        t = MaterialSheet.__txt
        yn = MaterialSheet.__yesNo
        row = MaterialSheet.__row
        m, mod = self.__material, self.__model

        html = "<style>h1, h2 { color: #1e3a8a; }</style>"
        html += "<h1>Fiche de vie du matériel n° " + t(m.get("id")) + "</h1>"
        html += "<h2>Identification</h2>"
        html += "<table border='1' cellpadding='6' cellspacing='0' width='100%'>"
        html += row("Type", t(self.__type.get("name")))
        html += row("Fabricant", t(self.__manufacturer.get("name")))
        html += row("Modèle", t(mod.get("name")))
        html += row("Durée de vie", t(mod.get("life_time")))
        html += row("Marquage CE", yn(mod.get("ce")))
        html += row("Marquage", t(m.get("marking")))
        html += row("Signe distinctif", t(m.get("distinctive_sign")))
        html += row("Date de fabrication", t(m.get("date")))
        html += row("Date d'acquisition", t(m.get("acquisition_date")))
        html += row("Date de mise en service", t(m.get("service_date")))
        html += row("Numéro de lot", t(m.get("group_number")))
        html += row("Perdu", yn(m.get("is_lost")))
        html += row("Réformé", yn(m.get("is_reformed")))
        html += "</table>"

        html += "<h2>Contrôles périodiques</h2>"
        if not self.__controls:
            html += "<p>Aucun contrôle enregistré.</p>"
        else:
            html += "<table border='1' cellpadding='6' cellspacing='0' width='100%'><tr>"
            for h in ("Date", "Rapport", "Exceptionnel"):
                html += "<th bgcolor='#1e3a8a'><font color='#ffffff'>" + h + "</font></th>"
            html += "</tr>"
            for i, c in enumerate(self.__controls):
                bg = " bgcolor='#eef2ff'" if i % 2 else ""
                html += ("<tr><td" + bg + ">" + t(c.get("date")) + "</td><td" + bg + ">" + t(c.get("report"))
                         + "</td><td" + bg + ">" + yn(c.get("is_exceptional")) + "</td></tr>")
            html += "</table>"
        return html
