'''!
Tests des fenêtres PyQt5 (en mode "offscreen" : rien ne s'affiche à l'écran).
Ignorés automatiquement si PyQt5 n'est pas installé.
'''
import os
import unittest

from tests.helpers import HAS_QT

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


class DummyCtrl():
    '''Faux contrôleur : fournit les méthodes que les vues connectent à leurs boutons'''
    def createModelUI(self): pass
    def updateModelUI(self): pass
    def deleteModelUI(self): pass
    def searchProcess(self): pass
    def printProcess(self): pass
    def closeUI(self): pass
    def printSheet(self): pass
    def closeSheetUI(self): pass
    def exportProcess(self): pass
    def importProcess(self): pass
    def closeBackupUI(self): pass


@unittest.skipUnless(HAS_QT, "PyQt5 n'est pas installé")
class TestViews(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        from PyQt5.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])
        from view.Style import applyStyle
        applyStyle()

    MANUFACTURERS = [{"id": 1, "name": "Camp"}, {"id": 2, "name": "Petzl"}]
    TYPES = [{"id": 5, "name": "Corde"}, {"id": 6, "name": "Casque"}]

    def test_model_edit_view_creation_defaults(self):
        from view.ModelEditView import ModelEditView
        mod = ModelEditView(self.MANUFACTURERS, self.TYPES).getModel()
        self.assertEqual(mod.getName(), "")
        self.assertIsNone(mod.getId())
        self.assertEqual(mod.getManufacturerId(), 1)    # premier de la liste
        self.assertEqual(mod.getTypeId(), 5)
        self.assertFalse(mod.getCe())

    def test_model_edit_view_prefilled(self):
        from view.ModelEditView import ModelEditView
        from model.Model import Model
        dialog = ModelEditView(self.MANUFACTURERS, self.TYPES, Model("Nano22", 10, True, 2, 6, 7))
        mod = dialog.getModel()
        self.assertEqual((mod.getName(), mod.getLifeTime(), mod.getCe()), ("Nano22", 10, True))
        self.assertEqual((mod.getManufacturerId(), mod.getTypeId(), mod.getId()), (2, 6, 7))

    def test_model_view_list_and_selection(self):
        from view.ModelView import ModelView
        from model.Model import Model
        view = ModelView(DummyCtrl())
        self.assertIsNone(view.getSelectedId())
        view.displayList([Model("Nano22", 10, True, 1, 5, 3), Model("Oval", 4, False, 2, 6, 8)],
                         {1: "Camp", 2: "Petzl"}, {5: "Corde", 6: "Casque"})
        grid = view._ModelView__grid
        self.assertEqual(grid.rowCount(), 2)
        self.assertEqual(grid.item(0, 1).text(), "Nano22")
        self.assertEqual(grid.item(0, 3).text(), "Oui")
        self.assertEqual(grid.item(1, 3).text(), "Non")
        self.assertEqual(grid.item(1, 4).text(), "Petzl")
        grid.setCurrentCell(1, 0)
        self.assertEqual(view.getSelectedId(), 8)
        view.displayList([], {}, {})
        self.assertEqual(grid.rowCount(), 0)
        view.close()

    def test_material_list_view_criteria(self):
        from view.MaterialListView import MaterialListView
        users = [{"id": 1, "first_name": "Alice", "last_name": "Martin", "login": "am"},
                 {"id": 2, "login": "bob"}]
        view = MaterialListView(DummyCtrl(), self.MANUFACTURERS, self.TYPES, users)
        self.assertEqual(view.getCriteria(), {"manufacturer_id": None, "type_id": None, "year": "",
                                              "user_id": None, "next_control_date": ""})
        self.assertEqual(view.getCriteriaText(), "")
        combo = view._MaterialListView__cbUser
        self.assertEqual([combo.itemText(i) for i in range(combo.count())], ["Tous", "Martin Alice", "bob"])
        view._MaterialListView__cbManufacturer.setCurrentIndex(2)
        view._MaterialListView__edYear.setText(" 2024 ")
        criteria = view.getCriteria()
        self.assertEqual(criteria["manufacturer_id"], 2)
        self.assertEqual(criteria["year"], "2024")
        self.assertEqual(view.getCriteriaText(), "Fabricant : Petzl ; Année : 2024")
        view.close()

    def test_material_list_view_display_rows(self):
        from view.MaterialListView import MaterialListView
        from model.MaterialList import MaterialList
        view = MaterialListView(DummyCtrl(), [], [], [])
        view.displayRows(MaterialList.HEADERS, [["1", "a", "b", "c", "d", "e", "f"]] * 3)
        grid = view._MaterialListView__grid
        self.assertEqual((grid.rowCount(), grid.columnCount()), (3, len(MaterialList.HEADERS)))
        view.displayRows(MaterialList.HEADERS, [])
        self.assertEqual(grid.rowCount(), 0)
        view.close()

    def test_material_sheet_view_shows_html(self):
        from view.MaterialSheetView import MaterialSheetView
        view = MaterialSheetView(DummyCtrl(), "<h1>Fiche test</h1>")
        self.assertIn("Fiche test", view._MaterialSheetView__browser.toPlainText())
        view.close()

    def test_backup_view_opens(self):
        from view.BackupView import BackupView
        view = BackupView(DummyCtrl())
        self.assertEqual(view.windowTitle(), "Sauvegarde des données")
        view.close()


if __name__ == '__main__':
    unittest.main()
