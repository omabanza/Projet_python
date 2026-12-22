'''!
Tests d'intégration : le vrai code Python (Api, ModelApi, XmlExporter...) parle
à la fausse API (tests/fake_api.py) lancée automatiquement sur un port libre.
Aucun serveur PHP ni fenêtre n'est nécessaire.
'''
import os
import tempfile
import unittest
from unittest.mock import patch

import requests

import config.config_api as CONF
from tests import fake_api
from tests.helpers import FakeServerTestCase, stubQtIfMissing, originalData
stubQtIfMissing()

from api.Api import Api
from api.ModelApi import ModelApi
from api.ManufacturerApi import ManufacturerApi
from model.Model import Model
from model.Manufacturer import Manufacturer
from model.XmlExporter import XmlExporter
from model.XmlImporter import XmlImporter
from controller.MaterialListCtrl import MaterialListCtrl
from controller.MaterialSheetCtrl import MaterialSheetCtrl


class TestApiGeneric(FakeServerTestCase):

    def test_get_list_and_one(self):
        api = Api()
        self.assertEqual(len(api._get("manufacturers")), 2)
        self.assertEqual(api._get("manufacturers/1")["name"], "Camp")

    def test_get_unknown_returns_none(self):
        self.assertIsNone(Api()._get("inconnu"))
        self.assertIsNone(Api()._get("models/999"))

    def test_post_put_delete(self):
        api = Api()
        self.assertTrue(api._post("types", '{"name": "Sangle"}'))
        new_id = api._get("types")[-1]["id"]
        self.assertTrue(api._put("types", '{"name": "Sangle plate"}', new_id))
        self.assertEqual(api._get("types/%d" % new_id)["name"], "Sangle plate")
        self.assertTrue(api._del("types", new_id))
        self.assertIsNone(api._get("types/%d" % new_id))

    def test_put_and_delete_unknown_return_none(self):
        self.assertIsNone(Api()._put("types", '{"name": "x"}', 999))
        self.assertIsNone(Api()._del("types", 999))

    def test_server_down_raises_request_exception(self):
        with patch.object(CONF, "HOST", "http://127.0.0.1:1"):
            for call in (lambda: Api()._get("models"),
                         lambda: ModelApi().readAll(),
                         lambda: XmlExporter().readAll()):
                with self.assertRaises(requests.exceptions.RequestException):
                    call()


class TestModelApiIntegration(FakeServerTestCase):

    def test_full_crud(self):
        api = ModelApi()
        self.assertEqual([m.getName() for m in api.readAll()], ["Nano22"])

        self.assertTrue(api.create(Model("Oval", 5, False, 2, 1)))
        models = api.readAll()
        self.assertEqual([m.getName() for m in models], ["Nano22", "Oval"])
        created = models[-1]
        self.assertEqual((created.getLifeTime(), created.getCe(),
                          created.getManufacturerId(), created.getTypeId()), (5, False, 2, 1))

        created.setName("Oval 2")
        created.setCe(True)
        self.assertTrue(api.update(created))
        again = api.readOne(created.getId())
        self.assertEqual(again.getName(), "Oval 2")
        self.assertTrue(again.getCe())

        self.assertTrue(api.delete(created.getId()))
        self.assertIsNone(api.readOne(created.getId()))
        self.assertEqual(len(api.readAll()), 1)

    def test_unknown_model(self):
        self.assertIsNone(ModelApi().readOne(999))
        self.assertIsNone(ModelApi().update(Model("x", 1, True, 1, 1, 999)))

    def test_ids_are_unique_and_increasing(self):
        api = ModelApi()
        for i in range(3):
            api.create(Model("M%d" % i, 1, True, 1, 1))
        ids = [m.getId() for m in api.readAll()]
        self.assertEqual(ids, sorted(set(ids)))

    def test_quotes_and_accents_survive(self):
        api = ModelApi()
        api.create(Model('Éclair "Pro" d\'été', 3, True, 1, 1))
        self.assertEqual(api.readAll()[-1].getName(), 'Éclair "Pro" d\'été')


class TestManufacturerApiIntegration(FakeServerTestCase):

    def test_read_create_update_delete(self):
        api = ManufacturerApi()
        self.assertEqual([m.getName() for m in api.readAll()], ["Camp", "Petzl"])
        api.create(Manufacturer("Beal", "BL"))
        beal = api.readAll()[-1]
        self.assertEqual(beal.getShortName(), "BL")
        beal.setName("Béal")
        api.update(beal)
        self.assertEqual(api.readAll()[-1].getName(), "Béal")
        api.delete(beal.getId())
        self.assertEqual(len(api.readAll()), 2)


class TestListSearchIntegration(FakeServerTestCase):

    def count(self, **criteria):
        return MaterialListCtrl().search(criteria).count()

    def test_full_list(self):
        self.assertEqual(self.count(), 2)

    def test_filter_manufacturer(self):
        self.assertEqual(self.count(manufacturer_id=1), 2)
        self.assertEqual(self.count(manufacturer_id=2), 0)

    def test_filter_type(self):
        self.assertEqual(self.count(type_id=1), 2)
        self.assertEqual(self.count(type_id=2), 0)

    def test_filter_year(self):
        self.assertEqual(self.count(year="2024"), 1)
        self.assertEqual(self.count(year="2025"), 1)
        self.assertEqual(self.count(year="2023"), 0)

    def test_filter_creator(self):
        self.assertEqual(self.count(user_id=1), 2)
        self.assertEqual(self.count(user_id=99), 0)

    def test_filter_next_control_date(self):
        self.assertEqual(self.count(next_control_date="2026-12-31"), 1)
        self.assertEqual(self.count(next_control_date="2030-01-01"), 2)
        self.assertEqual(self.count(next_control_date="2020-01-01"), 0)

    def test_combined_filters(self):
        result = MaterialListCtrl().search({"manufacturer_id": 1, "year": "2025"})
        self.assertEqual(result.count(), 1)
        self.assertEqual(result.getRows()[0][0], "2")

    def test_rows_are_complete(self):
        row = MaterialListCtrl().search({}).getRows()[0]
        self.assertEqual(row, ["1", "Mousqueton", "Camp", "Nano22", "AB12", "2024-03-01", "2027-01-10"])

    def test_html_of_filtered_list(self):
        html = MaterialListCtrl().search({"year": "2025"}).toHtml("Année : 2025")
        self.assertIn("CD34", html)
        self.assertNotIn("AB12", html)
        self.assertIn("1 matériel(s)", html)


class TestSheetIntegration(FakeServerTestCase):

    def test_sheet_of_existing_material(self):
        html = MaterialSheetCtrl().loadSheet(1).toHtml()
        for text in ("n° 1", "Camp", "Mousqueton", "Nano22", "AB12", "Ruban rouge", "2026-01-10", "RAS"):
            self.assertIn(text, html)

    def test_sheet_without_controls(self):
        html = MaterialSheetCtrl().loadSheet(2).toHtml()
        self.assertIn("Aucun contrôle enregistré", html)

    def test_sheet_of_unknown_material(self):
        self.assertIsNone(MaterialSheetCtrl().loadSheet(99))


class TestBackupIntegration(FakeServerTestCase):

    def setUp(self):
        super().setUp()
        fd, self.path = tempfile.mkstemp(suffix=".xml")
        os.close(fd)

    def tearDown(self):
        os.remove(self.path)

    def test_export_contains_all_resources(self):
        XmlExporter().exportToFile(self.path)
        data = XmlImporter.parseFile(self.path)
        self.assertEqual(data, originalData())

    def test_export_then_import_restores_everything(self):
        XmlExporter().exportToFile(self.path)

        # on abîme la base
        fake_api.DATA["models"].clear()
        fake_api.DATA["materials"].append({"id": 77, "marking": "INTRUS"})
        fake_api.DATA["manufacturers"][0]["name"] = "Modifié"

        self.assertTrue(XmlImporter().importFromFile(self.path))
        self.assertEqual(XmlExporter().readAll(), originalData())

    def test_import_keeps_ids(self):
        XmlExporter().exportToFile(self.path)
        XmlImporter().importFromFile(self.path)
        self.assertEqual([m["id"] for m in fake_api.DATA["materials"]], [1, 2])

    def test_import_into_empty_database(self):
        XmlExporter().exportToFile(self.path)
        for name in fake_api.DATA:
            fake_api.DATA[name] = []
        XmlImporter().importFromFile(self.path)
        self.assertEqual(len(fake_api.DATA["materials"]), 2)
        self.assertEqual(len(fake_api.DATA["manufacturers"]), 2)


if __name__ == '__main__':
    unittest.main()
