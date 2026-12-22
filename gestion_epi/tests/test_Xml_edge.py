import json
import os
import tempfile
import unittest
from unittest.mock import patch

from model.XmlExporter import XmlExporter, XmlExportError
from model.XmlImporter import XmlImporter, XmlImportError
from model.XmlFormat import RESOURCES, ROOT_TAG, VERSION


def empty():
    return {plural: [] for plural, _ in RESOURCES}


class TestXmlEdge(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".xml")
        os.close(fd)

    def tearDown(self):
        os.remove(self.path)

    def write(self, text):
        with open(self.path, "w", encoding="utf-8") as f:
            f.write(text)

    def roundTrip(self, data):
        XmlExporter.writeFile(data, self.path)
        return XmlImporter.parseFile(self.path)

    # ---------- export ----------
    def test_root_and_section_order(self):
        root = XmlExporter.toXml(empty()).getroot()
        self.assertEqual(root.tag, ROOT_TAG)
        self.assertEqual(root.get("version"), VERSION)
        self.assertEqual([c.tag for c in root], [r[0] for r in RESOURCES])

    def test_empty_database_round_trip(self):
        self.assertEqual(self.roundTrip(empty()), empty())

    def test_missing_resource_exported_as_empty_section(self):
        data = self.roundTrip({"manufacturers": [{"id": 1, "name": "X"}]})
        self.assertEqual(data["manufacturers"], [{"id": 1, "name": "X"}])
        self.assertEqual(data["controls"], [])

    def test_file_is_utf8_xml(self):
        data = empty()
        data["users"] = [{"id": 1, "last_name": "Éloïse Çelik"}]
        XmlExporter.writeFile(data, self.path)
        with open(self.path, encoding="utf-8") as f:
            content = f.read()
        self.assertTrue(content.startswith("<?xml"))
        self.assertIn("Éloïse Çelik", content)

    def test_write_in_missing_directory(self):
        with self.assertRaises(XmlExportError):
            XmlExporter.writeFile(empty(), os.path.join(self.path + "_absent", "x.xml"))

    # ---------- types de valeurs ----------
    def test_special_characters(self):
        value = "a<b>&c \"d\" 'e' é\nligne 2"
        data = empty()
        data["types"] = [{"id": 1, "name": value}]
        self.assertEqual(self.roundTrip(data)["types"][0]["name"], value)

    def test_surrounding_spaces_kept(self):
        data = empty()
        data["types"] = [{"id": 1, "name": "  espaces  "}]
        self.assertEqual(self.roundTrip(data)["types"][0]["name"], "  espaces  ")

    def test_empty_string_and_none_are_different(self):
        data = empty()
        data["materials"] = [{"id": 1, "a": "", "b": None}]
        item = self.roundTrip(data)["materials"][0]
        self.assertEqual(item["a"], "")
        self.assertIsNone(item["b"])

    def test_numbers_and_booleans(self):
        item = {"i": 0, "big": 10 ** 15, "neg": -7, "f": 1.5, "tiny": 1e-07,
                "t": True, "f2": False}
        data = empty()
        data["models"] = [dict(id=1, **item)]
        got = self.roundTrip(data)["models"][0]
        for key, value in item.items():
            self.assertEqual(got[key], value, msg=key)
            self.assertIs(type(got[key]), type(value), msg=key)

    def test_nested_json_value(self):
        data = empty()
        data["models"] = [{"id": 1, "extra": {"a": [1, 2, {"b": None}], "c": "é"}}]
        self.assertEqual(self.roundTrip(data), data)

    def test_many_items(self):
        data = empty()
        data["materials"] = [{"id": i, "marking": "M%03d" % i} for i in range(500)]
        self.assertEqual(self.roundTrip(data), data)

    # ---------- import : fichiers invalides ----------
    def test_directory_instead_of_file(self):
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(tempfile.gettempdir())

    def test_empty_file(self):
        self.write("")
        with self.assertRaises(XmlImportError):
            XmlImporter.parseFile(self.path)

    def test_unknown_value_type(self):
        data = empty()
        data["types"] = [{"id": 1, "name": "x"}]
        XmlExporter.writeFile(data, self.path)
        with open(self.path, encoding="utf-8") as f:
            content = f.read().replace('type="str"', 'type="date"')
        self.write(content)
        with self.assertRaises(XmlImportError) as ctx:
            XmlImporter.parseFile(self.path)
        self.assertIn("date", str(ctx.exception))

    def test_invalid_bool_and_float(self):
        for kind, text in (("bool", "oui"), ("float", "abc"), ("int", "1.5"), ("json", "{oops")):
            self.write('<epi_backup version="1">' +
                       "".join("<%s>%s</%s>" % (p, ('<%s><v type="%s">%s</v></%s>' % (s, kind, text, s))
                                                if p == "types" else "", p) for p, s in RESOURCES) +
                       "</epi_backup>")
            with self.assertRaises(XmlImportError, msg=kind):
                XmlImporter.parseFile(self.path)

    def test_unexpected_element_in_section(self):
        content = '<epi_backup version="1">' + "".join(
            "<%s>%s</%s>" % (p, "<intrus/>" if p == "types" else "", p) for p, _ in RESOURCES) + "</epi_backup>"
        self.write(content)
        with self.assertRaises(XmlImportError) as ctx:
            XmlImporter.parseFile(self.path)
        self.assertIn("intrus", str(ctx.exception))

    def test_each_missing_section_is_reported(self):
        for plural, _ in RESOURCES:
            content = '<epi_backup version="1">' + "".join(
                "<%s/>" % p for p, _ in RESOURCES if p != plural) + "</epi_backup>"
            self.write(content)
            with self.assertRaises(XmlImportError, msg=plural) as ctx:
                XmlImporter.parseFile(self.path)
            self.assertIn(plural, str(ctx.exception))

    def test_unknown_extra_section_is_ignored(self):
        XmlExporter.writeFile(empty(), self.path)
        with open(self.path, encoding="utf-8") as f:
            content = f.read().replace("</epi_backup>", "<divers/></epi_backup>")
        self.write(content)
        self.assertEqual(XmlImporter.parseFile(self.path), empty())

    def test_default_type_is_string(self):
        content = '<epi_backup version="1">' + "".join(
            "<%s>%s</%s>" % (p, "<type><name>sans attribut</name></type>" if p == "types" else "", p)
            for p, _ in RESOURCES) + "</epi_backup>"
        self.write(content)
        self.assertEqual(XmlImporter.parseFile(self.path)["types"], [{"name": "sans attribut"}])

    # ---------- envoi à l'API ----------
    @patch('api.Api.Api._post')
    def test_send_payload_is_valid_json(self, mock_post):
        mock_post.return_value = True
        data = empty()
        data["users"] = [{"id": 1, "last_name": "Éloïse"}]
        XmlImporter().sendToApi(data)
        route, body = mock_post.call_args[0]
        self.assertEqual(route, "import")
        self.assertEqual(json.loads(body), data)

    @patch('api.Api.Api._post')
    def test_import_from_file(self, mock_post):
        mock_post.return_value = True
        XmlExporter.writeFile(empty(), self.path)
        self.assertTrue(XmlImporter().importFromFile(self.path))
        self.assertEqual(mock_post.call_count, 1)

    @patch('api.Api.Api._post')
    def test_invalid_file_never_reaches_the_api(self, mock_post):
        self.write("pas du xml")
        with self.assertRaises(XmlImportError):
            XmlImporter().importFromFile(self.path)
        mock_post.assert_not_called()


if __name__ == '__main__':
    unittest.main()
