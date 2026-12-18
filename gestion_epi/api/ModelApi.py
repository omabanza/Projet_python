'''!
@author: Orlane
@version: 20261120
'''

import json
from api.Api import Api
from model.Model import Model


class ModelApi(Api):
    '''!
    Classe donnant accès à l'API REST distante pour la gestion des models
    '''

    def __init__(self):
        '''!
        @note: appel du constructeur parent obligatoire !
        '''
        super().__init__()

    def __toJson(self, mod:Model) -> str:
        return json.dumps({
            "name": mod.getName(),
            "life_time": mod.getLifeTime(),
            "ce": mod.getCe(),
            "manufacturer_id": mod.getManufacturerId(),
            "type_id": mod.getTypeId()
        })

    def __fromDict(self, d:dict) -> Model:
        return Model(d.get("name"), d.get("life_time"), bool(int(d.get("ce") or 0)),
                     d.get("manufacturer_id"), d.get("type_id"), d.get("id"))

    def readAll(self):
        '''!
        Récupère la liste des models ([] si l'API ne répond pas)
        '''
        res = self._get('models')
        if res is None:
            return []
        return [self.__fromDict(m) for m in res]

    def readOne(self, id:int):
        '''!
        Récupère un model par son id (None si introuvable)
        '''
        res = self._get('models/' + str(id))
        if res is None:
            return None
        return self.__fromDict(res)

    def create(self, mod:Model):
        '''! Enregistre un nouveau model '''
        return self._post('models', self.__toJson(mod))

    def update(self, mod:Model):
        '''! Met à jour un model '''
        return self._put('models', self.__toJson(mod), mod.getId())

    def delete(self, id:int):
        '''! Supprime un model '''
        return self._del('models', id)