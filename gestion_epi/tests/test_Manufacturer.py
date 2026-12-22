import json
import unittest
from unittest.mock import patch

from model.Manufacturer import Manufacturer
from api.ManufacturerApi import ManufacturerApi


class TestManufacturer(unittest.TestCase):

    def test_constructor_and_getters(self):
        m = Manufacturer("Climbing Technology", "CT", 2)
        self.assertEqual(m.getId(), 2)
        self.assertEqual(m.getName(), "Climbing Technology")
        self.assertEqual(m.getShortName(), "CT")

    def test_default_constructor(self):
        m = Manufacturer()
        self.assertIsNone(m.getId())
        self.assertIsNone(m.getName())
        self.assertIsNone(m.getShortName())

    def test_setters(self):
        m = Manufacturer()
        m.setId(5)
        m.setName("Petzl")
        m.setShortName("PZ")
        self.assertEqual((m.getId(), m.getName(), m.getShortName()), (5, "Petzl", "PZ"))

    def test_str(self):
        text = str(Manufacturer("Camp", "CP", 1))
        for part in ("id = 1", "name = Camp", "short name = CP"):
            self.assertIn(part, text)


class TestManufacturerApi(unittest.TestCase):

    @patch('api.Api.Api._get')
    def test_readAll(self, mock_get):
        mock_get.return_value = [
            {"id": 1, "name": "Camp", "short_name": "CP"},
            {"id": 2, "name": "Petzl", "short_name": "PZ"}]
        res = ManufacturerApi().readAll()
        mock_get.assert_called_once_with('manufacturers')
        self.assertEqual([m.getName() for m in res], ["Camp", "Petzl"])
        self.assertEqual([m.getId() for m in res], [1, 2])

    @patch('api.Api.Api._post')
    def test_create(self, mock_post):
        ManufacturerApi().create(Manufacturer("Camp", "CP"))
        route, data = mock_post.call_args[0]
        self.assertEqual(route, 'manufacturers')
        self.assertEqual(json.loads(data), {"name": "Camp", "short_name": "CP"})

    @patch('api.Api.Api._put')
    def test_update(self, mock_put):
        ManufacturerApi().update(Manufacturer("Camp", "CP", 3))
        route, data, id_ = mock_put.call_args[0]
        self.assertEqual((route, id_), ('manufacturers', 3))
        self.assertEqual(json.loads(data)["name"], "Camp")

    @patch('api.Api.Api._del')
    def test_delete(self, mock_del):
        ManufacturerApi().delete(3)
        mock_del.assert_called_once_with('manufacturers', 3)


if __name__ == '__main__':
    unittest.main()
