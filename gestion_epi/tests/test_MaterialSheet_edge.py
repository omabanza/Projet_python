import unittest
from model.MaterialSheet import MaterialSheet


def cell(html, label):
    '''Retourne le contenu de la cellule qui suit le libellé donné'''
    start = html.index(">" + label + "</th><td>") + len(">" + label + "</th><td>")
    return html[start:html.index("</td>", start)]


class TestMaterialSheetEdge(unittest.TestCase):

    def test_yes_no_variants(self):
        for value, expected in ((1, "Oui"), ("1", "Oui"), (True, "Oui"), ("true", "Oui"),
                                ("True", "Oui"), (0, "Non"), ("0", "Non"), (False, "Non"),
                                ("false", "Non"), (None, "Non"), ("", "Non")):
            html = MaterialSheet({"id": 1, "is_lost": value}).toHtml()
            self.assertEqual(cell(html, "Perdu"), expected, msg=repr(value))

    def test_zero_is_displayed(self):
        html = MaterialSheet({"id": 1, "group_number": 0}).toHtml()
        self.assertEqual(cell(html, "Numéro de lot"), "0")

    def test_empty_string_shows_dash(self):
        html = MaterialSheet({"id": 1, "distinctive_sign": ""}).toHtml()
        self.assertEqual(cell(html, "Signe distinctif"), "-")

    def test_empty_material(self):
        html = MaterialSheet({}).toHtml()
        self.assertIn("n° -", html)

    def test_all_sections_present(self):
        html = MaterialSheet({"id": 1}).toHtml()
        self.assertIn("Identification", html)
        self.assertIn("Contrôles périodiques", html)

    def test_all_identification_labels(self):
        html = MaterialSheet({"id": 1}).toHtml()
        for label in ("Type", "Fabricant", "Modèle", "Durée de vie", "Marquage CE",
                      "Marquage", "Signe distinctif", "Date de fabrication",
                      "Date d'acquisition", "Date de mise en service",
                      "Numéro de lot", "Perdu", "Réformé"):
            self.assertIn(">" + label + "</th>", html, msg=label)

    def test_several_controls_all_listed(self):
        controls = [{"date": "2025-01-01", "report": "A", "is_exceptional": 0},
                    {"date": "2026-02-02", "report": "B", "is_exceptional": 1},
                    {"date": "2027-03-03", "report": "C", "is_exceptional": 0}]
        html = MaterialSheet({"id": 1}, controls=controls).toHtml()
        for text in ("2025-01-01", "2026-02-02", "2027-03-03", ">A<", ">B<", ">C<"):
            self.assertIn(text, html)
        self.assertNotIn("Aucun contrôle", html)
        self.assertEqual(html.count("bgcolor='#eef2ff'"), 3)   # 2e ligne : 3 cellules colorées

    def test_exceptional_control_flag(self):
        html = MaterialSheet({"id": 1}, controls=[{"date": "d", "report": "r", "is_exceptional": 1}]).toHtml()
        self.assertIn("<td>Oui</td>", html)

    def test_control_report_is_escaped(self):
        html = MaterialSheet({"id": 1}, controls=[{"date": "d", "report": "<img src=x>"}]).toHtml()
        self.assertNotIn("<img", html)

    def test_model_type_manufacturer_none(self):
        html = MaterialSheet({"id": 1}, None, None, None, None).toHtml()
        self.assertEqual(cell(html, "Type"), "-")
        self.assertEqual(cell(html, "Fabricant"), "-")


if __name__ == '__main__':
    unittest.main()
