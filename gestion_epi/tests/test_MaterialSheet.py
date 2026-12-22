import unittest
from model.MaterialSheet import MaterialSheet


class TestMaterialSheet(unittest.TestCase):

    def test_html_contains_data(self):
        sheet = MaterialSheet({"id": 4, "marking": "AB12"},
                              {"name": "Nano22", "life_time": 10, "ce": 1},
                              {"name": "Mousqueton"}, {"name": "Camp"},
                              [{"date": "2026-01-10", "report": "RAS", "is_exceptional": 0}])
        html = sheet.toHtml()
        for text in ("n° 4", "Nano22", "Mousqueton", "Camp", "AB12", "2026-01-10", "RAS"):
            self.assertIn(text, html)

    def test_no_controls(self):
        self.assertIn("Aucun contrôle enregistré", MaterialSheet({"id": 1}).toHtml())

    def test_html_is_escaped(self):
        html = MaterialSheet({"id": 1, "marking": "<script>"}).toHtml()
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_missing_values_show_dash(self):
        self.assertIn("<td>-</td>", MaterialSheet({"id": 1}).toHtml())


if __name__ == '__main__':
    unittest.main()
