import os
import tempfile
import unittest
from unittest.mock import patch

from model.XmlExporter import XmlExporter, XmlExportError
from model.XmlImporter import XmlImporter, XmlImportError
from model.XmlFormat import RESOURCES

SAMPLE = {
    "manufacturers": [{"id": 1, "name": "Camp & Co", "short_name": None}],
    "types": [{"id": 1, "name": "Mousqueton"}],
    "models": [{"id": 1, "name": "Nano22", "life_time": 10, "ce": True,
                "manufacturer_id": 1, "type_id": 1}],
    "users": [{"id": 1, "first_name": "Éloïse", "last_name": "Dupont", "login": "edupont"}],
    "materials": [{"id": 1, "model_id": 1, "marking": "0123", "weight": 1.5,
                   "is_lost": False, "tags": ["a", "b"]}],
    "controls": [],
}


class TestXml(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".xml")
        os.close(fd)

    def tearDown(self):
        os.remove(self.path)

    def write(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def test_round_trip(self):
        XmlExporter.writeFile(SAMPLE, self.path)
        self.assertEqual(XmlImporter.parseFile(self.path), SAMPLE)

    def test_round_trip_keeps_string_digits(self):
        XmlExporter.writeFile(SAMPLE, self.path)
        data = XmlImporter.parseFile(self.path)
        self.assertEqual(data["materials"][0]["marking"], "0123")
        self.assertIs(data["materials"][0]["is_lost"], False)

    def test_not_xml(self):
        self.write("ceci n'est pas du xml")
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(self.path)

    def test_missing_file(self):
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(self.path + ".absent")

    def test_wrong_root(self):
        self.write("<autre/>")
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(self.path)

    def test_missing_section(self):
        self.write('<epi_backup version="1"><manufacturers/></epi_backup>')
        with self.assertRaises(XmlImportError) as ctx:
            XmlImporter.parseFile(self.path)
        self.assertIn("types", str(ctx.exception))

    def test_bad_value(self):
        XmlExporter.writeFile(SAMPLE, self.path)
        with open(self.path, encoding="utf-8") as f:
            content = f.read().replace('<life_time type="int">10<', '<life_time type="int">dix<')
        self.write(content)
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(self.path)

    @patch('api.Api.Api._get')
    def test_export_reads_every_resource(self, mock_get):
        mock_get.return_value = []
        data = XmlExporter().readAll()
        routes = [c[0][0] for c in mock_get.call_args_list]
        self.assertEqual(routes, [r[0] for r in RESOURCES])
        self.assertEqual(set(data), set(r[0] for r in RESOURCES))

    @patch('api.Api.Api._get')
    def test_export_fails_if_resource_unreadable(self, mock_get):
        mock_get.side_effect = lambda route: None if route == "users" else []
        with self.assertRaises(XmlExportError) as ctx:
            XmlExporter().readAll()
        self.assertIn("users", str(ctx.exception))

    @patch('api.Api.Api._post')
    def test_send_to_api(self, mock_post):
        mock_post.return_value = True
        self.assertTrue(XmlImporter().sendToApi(SAMPLE))
        route, body = mock_post.call_args[0]
        self.assertEqual(route, 'import')
        self.assertIn('"Nano22"', body)

    @patch('api.Api.Api._post')
    def test_send_to_api_refused(self, mock_post):
        mock_post.return_value = None
        self.assertFalse(XmlImporter().sendToApi(SAMPLE))


if __name__ == '__main__':
    unittest.main()
