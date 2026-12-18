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

    def toHtml(self) -> str:
        '''!
        @return: la fiche de vie au format HTML
        '''
        t = MaterialSheet.__txt
        yn = MaterialSheet.__yesNo
        m, mod = self.__material, self.__model

        html = "<h1>Fiche de vie du matériel n° " + t(m.get("id")) + "</h1>"
        html += "<h2>Identification</h2><table border='1' cellpadding='4'>"
        html += "<tr><td>Type</td><td>" + t(self.__type.get("name")) + "</td></tr>"
        html += "<tr><td>Fabricant</td><td>" + t(self.__manufacturer.get("name")) + "</td></tr>"
        html += "<tr><td>Modèle</td><td>" + t(mod.get("name")) + "</td></tr>"
        html += "<tr><td>Durée de vie</td><td>" + t(mod.get("life_time")) + "</td></tr>"
        html += "<tr><td>Marquage CE</td><td>" + yn(mod.get("ce")) + "</td></tr>"
        html += "<tr><td>Marquage</td><td>" + t(m.get("marking")) + "</td></tr>"
        html += "<tr><td>Signe distinctif</td><td>" + t(m.get("distinctive_sign")) + "</td></tr>"
        html += "<tr><td>Date de fabrication</td><td>" + t(m.get("date")) + "</td></tr>"
        html += "<tr><td>Date d'acquisition</td><td>" + t(m.get("acquisition_date")) + "</td></tr>"
        html += "<tr><td>Date de mise en service</td><td>" + t(m.get("service_date")) + "</td></tr>"
        html += "<tr><td>Numéro de lot</td><td>" + t(m.get("group_number")) + "</td></tr>"
        html += "<tr><td>Perdu</td><td>" + yn(m.get("is_lost")) + "</td></tr>"
        html += "<tr><td>Réformé</td><td>" + yn(m.get("is_reformed")) + "</td></tr>"
        html += "</table>"

        html += "<h2>Contrôles périodiques</h2>"
        if not self.__controls:
            html += "<p>Aucun contrôle enregistré.</p>"
        else:
            html += "<table border='1' cellpadding='4'>"
            html += "<tr><th>Date</th><th>Rapport</th><th>Exceptionnel</th></tr>"
            for c in self.__controls:
                html += ("<tr><td>" + t(c.get("date")) + "</td><td>" + t(c.get("report"))
                         + "</td><td>" + yn(c.get("is_exceptional")) + "</td></tr>")
            html += "</table>"
        return html