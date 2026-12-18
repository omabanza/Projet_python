'''!
@author: Orlane
@version: 20261120
'''

class Model():
    '''!
    Classe métier représentant un modèle de matériel chez un fabricant
    Ex : Nano22 est un mousqueton fabriqué par Camp
    '''

    def __init__(self, name:str=None, life_time:int=None, ce:bool=None,
                 manufacturer_id:int=None, type_id:int=None, id:int=None):
        '''!
        Constructeur
        '''
        self.__id = id
        self.__name = name
        self.__lifeTime = life_time
        self.__ce = ce
        self.__manufacturerId = manufacturer_id
        self.__typeId = type_id

    def __str__(self) -> str:
        return ("id = " + str(self.__id) + " ; name = " + str(self.__name)
                + " ; life time = " + str(self.__lifeTime)
                + " ; ce = " + str(self.__ce))

    def getId(self): return self.__id
    def getName(self): return self.__name
    def getLifeTime(self): return self.__lifeTime
    def getCe(self): return self.__ce
    def getManufacturerId(self): return self.__manufacturerId
    def getTypeId(self): return self.__typeId

    def setId(self, value): self.__id = value
    def setName(self, value): self.__name = value
    def setLifeTime(self, value): self.__lifeTime = value
    def setCe(self, value): self.__ce = value
    def setManufacturerId(self, value): self.__manufacturerId = value
    def setTypeId(self, value): self.__typeId = value