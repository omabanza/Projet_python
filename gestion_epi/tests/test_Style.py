import re
import unittest

from tests.helpers import stubQtIfMissing
stubQtIfMissing()

from view import Style


class TestStyle(unittest.TestCase):

    def test_braces_are_balanced(self):
        self.assertEqual(Style.STYLE.count("{"), Style.STYLE.count("}"))

    def test_no_unresolved_placeholder(self):
        self.assertNotIn("%(", Style.STYLE)

    def test_colors_are_valid_hex(self):
        for name in ("BLUE_DARK", "BLUE", "BLUE_HOVER", "BLUE_LIGHT", "BG", "BORDER", "TEXT"):
            self.assertRegex(getattr(Style, name), r"^#[0-9a-fA-F]{6}$", msg=name)

    def test_colors_are_used_in_stylesheet(self):
        for name in ("BLUE_DARK", "BLUE", "BLUE_LIGHT", "BG"):
            self.assertIn(getattr(Style, name), Style.STYLE, msg=name)

    def test_main_widgets_are_styled(self):
        for selector in ("QWidget", "QPushButton", "QLineEdit", "QComboBox", "QTableWidget",
                         "QHeaderView::section", "QMenuBar", "QMenu", "QToolBar", "QScrollBar"):
            self.assertIn(selector, Style.STYLE, msg=selector)

    def test_every_rule_ends_properly(self):
        body = re.sub(r"/\*.*?\*/", "", Style.STYLE, flags=re.S)
        for rule in re.findall(r"\{([^{}]*)\}", body):
            for decl in [d.strip() for d in rule.split(";") if d.strip()]:
                self.assertIn(":", decl, msg=decl)

    def test_apply_style_does_not_crash_without_application(self):
        Style.applyStyle()


if __name__ == '__main__':
    unittest.main()
