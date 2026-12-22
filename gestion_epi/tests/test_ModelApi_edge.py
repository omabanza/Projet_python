import json
import unittest
from unittest.mock import patch

from api.ModelApi import ModelApi
from model.Model import Model


def row(**kw):
    base = {"id": 1, "name": "N", "life_time": 5, "ce": 1, "manufacturer_id": 1, "type_id": 1}
    base.update(kw)
    return base


class TestModelApiEdge(unittest.TestCase):

    @patch('api.Api.Api._get')
    def test_ce_values(self, mock_get):
        mock_get.return_value = [row(ce=0), row(ce=1), row(ce=True),
                                 row(ce=False), row(ce="0"), row(ce="1"), row(ce=None)]
        ces = [m.getCe() for m in ModelApi().readAll()]
        self.assertEqual(ces, [False, True, True, False, False, True, False])

    @patch('api.Api.Api._get')
    def test_readAll_keeps_order_and_ids(self, mock_get):
        mock_get.return_value = [row(id=3, name="C"), row(id=1, name="A"), row(id=2, name="B")]
        res = ModelApi().readAll()
        self.assertEqual([m.getId() for m in res], [3, 1, 2])
        self.assertEqual([m.getName() for m in res], ["C", "A", "B"])

    @patch('api.Api.Api._get')
    def test_readAll_empty_list(self, mock_get):
        mock_get.return_value = []
        self.assertEqual(ModelApi().readAll(), [])

    @patch('api.Api.Api._get')
    def test_readAll_tolerates_missing_fields(self, mock_get):
        mock_get.return_value = [{"id": 8}]
        m = ModelApi().readAll()[0]
        self.assertEqual(m.getId(), 8)
        self.assertIsNone(m.getName())
        self.assertFalse(m.getCe())

    @patch('api.Api.Api._post')
    def test_create_payload_has_no_id(self, mock_post):
        ModelApi().create(Model("Nano22", 10, True, 2, 3, 99))
        payload = json.loads(mock_post.call_args[0][1])
        self.assertNotIn("id", payload)
        self.assertEqual(set(payload), {"name", "life_time", "ce", "manufacturer_id", "type_id"})

    @patch('api.Api.Api._post')
    def test_create_handles_quotes_in_name(self, mock_post):
        ModelApi().create(Model('Nano "22"', 10, True, 2, 3))
        self.assertEqual(json.loads(mock_post.call_args[0][1])["name"], 'Nano "22"')

    @patch('api.Api.Api._post')
    def test_create_returns_api_result(self, mock_post):
        mock_post.return_value = True
        self.assertTrue(ModelApi().create(Model("A", 1, False, 1, 1)))
        mock_post.return_value = None
        self.assertIsNone(ModelApi().create(Model("A", 1, False, 1, 1)))

    @patch('api.Api.Api._put')
    def test_update_uses_model_id(self, mock_put):
        ModelApi().update(Model("A", 1, False, 1, 1, 42))
        self.assertEqual(mock_put.call_args[0][2], 42)

    @patch('api.Api.Api._get')
    def test_readOne_route(self, mock_get):
        mock_get.return_value = row(id=12)
        self.assertEqual(ModelApi().readOne(12).getId(), 12)
        mock_get.assert_called_once_with('models/12')


if __name__ == '__main__':
    unittest.main()
