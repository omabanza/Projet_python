'''!
Outils communs aux tests :
 - stubQtIfMissing() : remplace PyQt5 par des maquettes si PyQt5 n'est pas installé
   (permet de tester les contrôleurs sans interface graphique)
 - FakeServerTestCase : démarre la fausse API (tests/fake_api.py) sur un port libre
   et redirige config_api vers elle pour la durée des tests
'''

import copy
import importlib.util
import sys
import threading
import unittest
from http.server import HTTPServer
from unittest.mock import MagicMock

import config.config_api as CONF
from tests import fake_api

HAS_QT = importlib.util.find_spec("PyQt5") is not None

_ORIGINAL_DATA = copy.deepcopy(fake_api.DATA)


def stubQtIfMissing():
    '''! Installe des maquettes PyQt5 si la bibliothèque est absente '''
    if HAS_QT:
        return
    for name in ("PyQt5", "PyQt5.QtWidgets", "PyQt5.QtGui",
                 "PyQt5.QtPrintSupport", "PyQt5.Qt"):
        sys.modules.setdefault(name, MagicMock())


def originalData() -> dict:
    '''! @return: une copie des données de départ de la fausse API '''
    return copy.deepcopy(_ORIGINAL_DATA)


class FakeServerTestCase(unittest.TestCase):
    '''!
    Classe de base : chaque test dispose d'une fausse API neuve (données d'origine)
    '''

    @classmethod
    def setUpClass(cls):
        fake_api.Handler.log_message = lambda *args, **kwargs: None   # pas de bruit
        cls.server = HTTPServer(("127.0.0.1", 0), fake_api.Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls._oldConf = (CONF.HOST, CONF.API_DIR)
        CONF.HOST = "http://127.0.0.1:%d" % cls.server.server_address[1]
        CONF.API_DIR = "/api"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        CONF.HOST, CONF.API_DIR = cls._oldConf

    def setUp(self):
        fake_api.DATA.clear()
        fake_api.DATA.update(originalData())
