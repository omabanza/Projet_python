import json
import unittest
from unittest.mock import patch
from api.ModelApi import ModelApi
from model.Model import Model


class TestModelApi(unittest.TestCase):

    @patch('api.Api.Api._get')
    def test_readAll(self, mock_get):
        mock_get.return_value = [
            {"id": 1, "name": "Nano22", "life_time": 10, "ce": 1,
             "manufacturer_id": 2, "type_id": 3}]
        res = ModelApi().readAll()
        mock_get.assert_called_once_with('models')
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0].getName(), "Nano22")
        self.assertTrue(res[0].getCe())

    @patch('api.Api.Api._get')
    def test_readAll_api_down(self, mock_get):
        mock_get.return_value = None
        self.assertEqual(ModelApi().readAll(), [])

    @patch('api.Api.Api._get')
    def test_readOne(self, mock_get):
        mock_get.return_value = {"id": 4, "name": "X", "life_time": 1, "ce": 0,
                                 "manufacturer_id": 1, "type_id": 1}
        mod = ModelApi().readOne(4)
        mock_get.assert_called_once_with('models/4')
        self.assertFalse(mod.getCe())

    @patch('api.Api.Api._get')
    def test_readOne_not_found(self, mock_get):
        mock_get.return_value = None
        self.assertIsNone(ModelApi().readOne(99))

    @patch('api.Api.Api._post')
    def test_create(self, mock_post):
        ModelApi().create(Model("Nano22", 10, True, 2, 3))
        route, data = mock_post.call_args[0]
        self.assertEqual(route, 'models')
        self.assertEqual(json.loads(data), {"name": "Nano22", "life_time": 10,
                                            "ce": True, "manufacturer_id": 2, "type_id": 3})

    @patch('api.Api.Api._put')
    def test_update(self, mock_put):
        ModelApi().update(Model("Nano23", 10, False, 2, 3, 5))
        route, data, id_ = mock_put.call_args[0]
        self.assertEqual((route, id_), ('models', 5))
        self.assertEqual(json.loads(data)["name"], "Nano23")

    @patch('api.Api.Api._del')
    def test_delete(self, mock_del):
        ModelApi().delete(5)
        mock_del.assert_called_once_with('models', 5)


if __name__ == '__main__':
    unittest.main()
