import unittest
from model.Model import Model


class TestModel(unittest.TestCase):

    def test_constructor_and_getters(self):
        m = Model("Nano22", 10, True, 2, 3, 1)
        self.assertEqual(m.getId(), 1)
        self.assertEqual(m.getName(), "Nano22")
        self.assertEqual(m.getLifeTime(), 10)
        self.assertTrue(m.getCe())
        self.assertEqual(m.getManufacturerId(), 2)
        self.assertEqual(m.getTypeId(), 3)

    def test_default_constructor(self):
        m = Model()
        self.assertIsNone(m.getId())
        self.assertIsNone(m.getName())

    def test_setters(self):
        m = Model()
        m.setName("Oval")
        m.setLifeTime(5)
        m.setCe(False)
        m.setManufacturerId(7)
        m.setTypeId(8)
        m.setId(9)
        self.assertEqual(m.getName(), "Oval")
        self.assertEqual(m.getLifeTime(), 5)
        self.assertFalse(m.getCe())
        self.assertEqual((m.getManufacturerId(), m.getTypeId(), m.getId()), (7, 8, 9))

    def test_str(self):
        self.assertIn("Nano22", str(Model("Nano22", 10, True, 2, 3, 1)))


if __name__ == '__main__':
    unittest.main()
