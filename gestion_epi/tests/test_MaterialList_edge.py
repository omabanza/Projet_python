import unittest
from datetime import datetime
from model.MaterialList import MaterialList


class TestMaterialListEdge(unittest.TestCase):

    def test_build_query_encodes_values(self):
        self.assertEqual(MaterialList.buildQuery({"user_id": "a b"}), "user_id=a+b")

    def test_build_query_keeps_zero(self):
        self.assertEqual(MaterialList.buildQuery({"type_id": 0}), "type_id=0")

    def test_build_query_all_criteria(self):
        q = MaterialList.buildQuery({"manufacturer_id": 1, "type_id": 2, "year": "2024",
                                     "user_id": 3, "next_control_date": "2027-03-15"})
        for part in ("manufacturer_id=1", "type_id=2", "year=2024", "user_id=3",
                     "next_control_date=2027-03-15"):
            self.assertIn(part, q)

    def test_validate_year(self):
        self.assertIsNone(MaterialList.validateCriteria({"year": 2024}))
        self.assertIsNone(MaterialList.validateCriteria({"year": None}))
        for bad in ("202", "20245", "20a4", " 2024", "-202"):
            self.assertIsNotNone(MaterialList.validateCriteria({"year": bad}), msg=bad)

    def test_validate_date(self):
        self.assertIsNone(MaterialList.validateCriteria({"next_control_date": "2028-02-29"}))
        for bad in ("2027-02-30", "2027-13-01", "27-01-01", "2027/01/01", "hier"):
            self.assertIsNotNone(MaterialList.validateCriteria({"next_control_date": bad}), msg=bad)

    def test_validate_empty_criteria(self):
        self.assertIsNone(MaterialList.validateCriteria({}))

    def test_none_materials(self):
        ml = MaterialList(None)
        self.assertEqual(ml.count(), 0)
        self.assertEqual(ml.getRows(), [])

    def test_row_length_matches_headers(self):
        ml = MaterialList([{"id": 1}], [], [], [])
        self.assertEqual(len(ml.getRows()[0]), len(MaterialList.HEADERS))

    def test_zero_value_is_displayed(self):
        ml = MaterialList([{"id": 0, "marking": 0}])
        self.assertEqual(ml.getRows()[0][0], "0")
        self.assertEqual(ml.getRows()[0][4], "0")

    def test_html_criteria_escaped(self):
        html = MaterialList([]).toHtml("<script>alert(1)</script>")
        self.assertNotIn("<script>", html)

    def test_html_contains_today(self):
        self.assertIn(datetime.now().strftime("%d/%m/%Y"), MaterialList([]).toHtml())

    def test_html_one_line_per_material(self):
        ml = MaterialList([{"id": i} for i in range(1, 6)])
        html = ml.toHtml()
        self.assertEqual(html.count("<tr>"), 6)        # 5 lignes + l'en-tête
        self.assertIn("5 matériel(s)", html)

    def test_html_headers_present(self):
        html = MaterialList([{"id": 1}]).toHtml()
        for h in MaterialList.HEADERS:
            self.assertIn(h, html)

    def test_unknown_model_or_type(self):
        ml = MaterialList([{"id": 1, "model_id": 5}], [{"id": 5, "name": "M", "type_id": 9}], [], [])
        row = ml.getRows()[0]
        self.assertEqual(row[3], "M")
        self.assertEqual(row[1], "-")       # type inconnu
        self.assertEqual(row[2], "-")       # fabricant inconnu


if __name__ == '__main__':
    unittest.main()
