import unittest
from model.MaterialList import MaterialList

MATERIALS = [
    {"id": 1, "model_id": 1, "marking": "AB12", "date": "2024-03-01", "next_control_date": "2027-01-10"},
    {"id": 2, "model_id": 9, "marking": "<b>", "date": None},
]
MODELS = [{"id": 1, "name": "Nano22", "type_id": 1, "manufacturer_id": 1}]
TYPES = [{"id": 1, "name": "Mousqueton"}]
MANUFACTURERS = [{"id": 1, "name": "Camp"}]


class TestMaterialList(unittest.TestCase):

    def test_build_query_ignores_empty(self):
        q = MaterialList.buildQuery({"manufacturer_id": 2, "type_id": None,
                                     "year": "", "user_id": 5, "autre": "x"})
        self.assertEqual(q, "manufacturer_id=2&user_id=5")

    def test_build_query_empty(self):
        self.assertEqual(MaterialList.buildQuery({}), "")

    def test_validate_criteria(self):
        self.assertIsNone(MaterialList.validateCriteria({"year": "2024", "next_control_date": "2027-03-15"}))
        self.assertIsNone(MaterialList.validateCriteria({"year": "", "next_control_date": ""}))
        self.assertIsNotNone(MaterialList.validateCriteria({"year": "24"}))
        self.assertIsNotNone(MaterialList.validateCriteria({"year": "abcd"}))
        self.assertIsNotNone(MaterialList.validateCriteria({"next_control_date": "15/03/2027"}))

    def test_rows(self):
        rows = MaterialList(MATERIALS, MODELS, TYPES, MANUFACTURERS).getRows()
        self.assertEqual(rows[0], ["1", "Mousqueton", "Camp", "Nano22", "AB12", "2024-03-01", "2027-01-10"])
        # modèle inconnu et valeurs vides -> "-"
        self.assertEqual(rows[1][1:4], ["-", "-", "-"])
        self.assertEqual(rows[1][5], "-")

    def test_html(self):
        html = MaterialList(MATERIALS, MODELS, TYPES, MANUFACTURERS).toHtml("Fabricant : Camp")
        self.assertIn("Fabricant : Camp", html)
        self.assertIn("Nano22", html)
        self.assertIn("2 matériel(s)", html)
        self.assertNotIn("<b>", html)

    def test_html_no_criteria_and_empty(self):
        html = MaterialList([]).toHtml()
        self.assertIn("liste complète", html)
        self.assertIn("Aucun matériel", html)


if __name__ == '__main__':
    unittest.main()
