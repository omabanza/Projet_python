'''!
Tests de la logique des contrôleurs (sans ouvrir de fenêtre ni appeler le vrai serveur)
'''
import unittest
from unittest.mock import patch

from tests.helpers import stubQtIfMissing
stubQtIfMissing()

from controller.MaterialListCtrl import MaterialListCtrl
from controller.MaterialSheetCtrl import MaterialSheetCtrl


class TestMaterialListCtrlSearch(unittest.TestCase):

    def fakeGet(self, calls):
        data = {"models": [{"id": 1, "name": "Nano22", "type_id": 1, "manufacturer_id": 1}],
                "types": [{"id": 1, "name": "Mousqueton"}],
                "manufacturers": [{"id": 1, "name": "Camp"}]}

        def get(route):
            calls.append(route)
            if route.startswith("materials"):
                return [{"id": 1, "model_id": 1, "marking": "AB12"}]
            return data.get(route)
        return get

    def test_route_without_criteria(self):
        calls = []
        with patch('api.Api.Api._get', side_effect=self.fakeGet(calls)):
            result = MaterialListCtrl().search({})
        self.assertEqual(calls[0], "materials")
        self.assertEqual(result.count(), 1)
        self.assertEqual(result.getRows()[0][1:4], ["Mousqueton", "Camp", "Nano22"])

    def test_route_with_criteria(self):
        calls = []
        with patch('api.Api.Api._get', side_effect=self.fakeGet(calls)):
            MaterialListCtrl().search({"manufacturer_id": 1, "year": "2024", "type_id": None, "user_id": ""})
        self.assertEqual(calls[0], "materials?manufacturer_id=1&year=2024")

    def test_loads_references_once(self):
        calls = []
        with patch('api.Api.Api._get', side_effect=self.fakeGet(calls)):
            MaterialListCtrl().search({})
        self.assertEqual(sorted(calls[1:]), ["manufacturers", "models", "types"])

    def test_returns_none_when_api_fails(self):
        calls = []
        with patch('api.Api.Api._get', side_effect=lambda r: calls.append(r)):
            self.assertIsNone(MaterialListCtrl().search({}))
        self.assertEqual(calls, ["materials"])      # pas d'appels inutiles

    def test_missing_references_do_not_crash(self):
        def get(route):
            return [{"id": 1, "model_id": 1}] if route.startswith("materials") else None
        with patch('api.Api.Api._get', side_effect=get):
            result = MaterialListCtrl().search({})
        self.assertEqual(result.getRows()[0][1:4], ["-", "-", "-"])


class TestMaterialSheetCtrlLoad(unittest.TestCase):

    DATA = {
        "materials/4": {"id": 4, "model_id": 2, "marking": "ZZ9"},
        "models/2": {"id": 2, "name": "Oval", "type_id": 3, "manufacturer_id": 5, "life_time": 7, "ce": 1},
        "types/3": {"id": 3, "name": "Casque"},
        "manufacturers/5": {"id": 5, "name": "Petzl"},
        "controls?material_id=4": [{"date": "2026-05-05", "report": "OK", "is_exceptional": 0}],
    }

    def test_all_routes_are_called(self):
        calls = []

        def get(route):
            calls.append(route)
            return self.DATA.get(route)
        with patch('api.Api.Api._get', side_effect=get):
            sheet = MaterialSheetCtrl().loadSheet(4)
        self.assertEqual(calls, ["materials/4", "models/2", "types/3",
                                 "manufacturers/5", "controls?material_id=4"])
        html = sheet.toHtml()
        for text in ("n° 4", "Oval", "Casque", "Petzl", "ZZ9", "2026-05-05", "OK"):
            self.assertIn(text, html)

    def test_unknown_material(self):
        calls = []
        with patch('api.Api.Api._get', side_effect=lambda r: calls.append(r)):
            self.assertIsNone(MaterialSheetCtrl().loadSheet(99))
        self.assertEqual(calls, ["materials/99"])

    def test_missing_sub_resources(self):
        def get(route):
            return {"id": 4, "model_id": 2} if route == "materials/4" else None
        with patch('api.Api.Api._get', side_effect=get):
            html = MaterialSheetCtrl().loadSheet(4).toHtml()
        self.assertIn("n° 4", html)
        self.assertIn("Aucun contrôle enregistré", html)


if __name__ == '__main__':
    unittest.main()
